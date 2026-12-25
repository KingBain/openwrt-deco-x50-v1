"""Adapt the hash-verified Oein Build 2 patch to the 25.12 IPQ50xx layout."""
from pathlib import Path
import re
import subprocess

DTS = Path("target/linux/qualcommax/files/arch/arm64/boot/dts/qcom/ipq5018-deco-x50-v1.dts")
BASE = Path("target/linux/qualcommax/ipq50xx/base-files")


def once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"unexpected upstream context: {old}")
    return text.replace(old, new)


def edit(path, old, new):
    path.write_text(once(path.read_text(), old, new))


def additions(patch, path):
    """Return one block per Oein hunk. Only used for additive changes."""
    part = patch.split(f"+++ b/{path}\n")[1].split("diff --git ", 1)[0]
    if re.search(r"^-", part, re.M):
        raise ValueError(f"expected additive hunks for {path}")
    return ["".join(line[1:] for line in h.splitlines(True) if line.startswith("+"))
            for h in re.split(r"^@@ .*?@@.*?\n", part, flags=re.M)[1:]]


def adapt(tree, patch_file, full):
    # Driver hunks still apply exactly. The kernel DTS directory moved.
    subprocess.run(["git", "apply", "--include=target/linux/generic/files/drivers/net/phy/rtl8367*",
                    str(patch_file.resolve())], cwd=tree, check=True)
    patch = patch_file.read_text()
    dts, = additions(patch, "target/linux/qualcommax/dts/" + DTS.name)
    start = dts.index("&uniphy0 {")
    end = dts.index("&mdio1 {", start)
    # 6.12 uses QCA SSDK and NSS-DP instead of the snapshot's stmmac.
    ess = (Path(__file__).resolve().parents[1] / "config/x50/ess.dtsi").read_text()
    dts = dts[:start] + ess + "\n" + dts[end:]
    dts = once(dts, "qcom,rproc = <&q6_wcss_pd1>;",
               'qcom,rproc = <&q6_wcss_pd1>;\n\tqcom,userpd-subsys-name = "q6v5_wcss_userpd1";')
    with (tree / DTS).open("x") as f:
        f.write(dts)

    profile = Path("target/linux/qualcommax/image/ipq50xx.mk")
    device, = additions(patch, profile)
    anchor = "define Device/zyxel_scr50axe"
    edit(tree / profile, anchor, device + anchor)
    wifi = Path("package/firmware/ipq-wifi/Makefile")
    prepare, board, package = additions(patch, wifi)
    for anchor, block in (("define Build/Compile", prepare), ("\ttplink_archer-c59-v1 ", board),
                          ("$(eval $(call generate-ipq-wifi-package,tplink_archer-c59-v1,", package)):
        edit(tree / wifi, anchor, block + anchor)

    network = BASE / "etc/board.d/02_network"
    ports, mac = additions(patch, network)
    edit(tree / network, "case $board in\n", "case $board in\n" + ports)
    if not full:
        return
    edit(tree / network, "board_config_update\n",
         'ipq50xx_setup_macs() {\n\tlocal label_mac\n\tcase "$1" in\n' + mac +
         '\tesac\n}\n\nboard_config_update\n')
    edit(tree / network, "board_config_flush", 'ipq50xx_setup_macs "$board"\nboard_config_flush')
    cal = BASE / "etc/hotplug.d/firmware/11-ath11k-caldata"
    low, high = additions(patch, cal)
    for radio, block in (("IPQ5018/hw1.0/cal-ahb-c000000", low),
                         ("QCN6122/hw1.0/cal-ahb-b00a040", high)):
        anchor = f'"ath11k/{radio}.wifi.bin")\n\tcase "$board" in\n'
        edit(tree / cal, anchor, anchor + block)
    env = Path("package/boot/uboot-tools/uboot-envtools/files/qualcommax_ipq50xx")
    case, = additions(patch, env)
    edit(tree / env, "glinet,gl-b3000)", case + "glinet,gl-b3000)")
    hooks = Path(__file__).resolve().parents[1] / "config/x50"
    factory = tree / BASE / "lib/preinit/09_mount_factory_data"
    factory.parent.mkdir(exist_ok=True)
    with factory.open("x") as f:
        f.write((hooks / factory.name).read_text())
    upgrade = tree / BASE / "lib/upgrade/platform.sh"
    anchor = 'platform_do_upgrade() {\n\tcase "$(board_name)" in\n'
    edit(upgrade, anchor, anchor + (hooks / "upgrade.case").read_text())
