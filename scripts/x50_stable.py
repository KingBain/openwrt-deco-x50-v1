"""Apply the local 25.12 port and the separately verified switch driver."""
from pathlib import Path
import shutil
import subprocess

DTS = Path("target/linux/qualcommax/files/arch/arm64/boot/dts/qcom/ipq5018-deco-x50-v1.dts")
BASE = Path("target/linux/qualcommax/ipq50xx/base-files")


def once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"unexpected upstream context: {old}")
    return text.replace(old, new)


def edit(path, old, new):
    path.write_text(once(path.read_text(), old, new))


PATCHES = Path(__file__).resolve().parents[1] / "patches/x50"
DRIVERS = ("rtl8367.h", "rtl8367b.c")


PEER_PATCH = "999-x50-ath11k-peer-per-radio.patch"


def install_peer_patch(tree):
    dest = tree / "package/kernel/mac80211/patches/ath11k" / PEER_PATCH
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("xb") as out:
        out.write((PATCHES / PEER_PATCH).read_bytes())


def adapt(tree, patch_file, full):
    # Restrict the external patch to the two GPL kernel driver files.
    paths = [f"target/linux/generic/files/drivers/net/phy/{name}" for name in DRIVERS]
    subprocess.run(["git", "apply", *("--include=" + path for path in paths),
                    str(patch_file.resolve())], cwd=tree, check=True)
    for path in paths:
        if "RTL8367D_EXTIF_MODE_HSGMII" not in (tree / path).read_text():
            raise ValueError(f"switch patch missing from {path}")

    series = ["010-board.patch"]
    if full:
        series.append("020-persistent.patch")
    for name in series:
        subprocess.run(["git", "apply", str(PATCHES / name)], cwd=tree, check=True)
    with (tree / DTS).open("xb") as out:
        with (PATCHES / DTS.name).open("rb") as source:
            shutil.copyfileobj(source, out)
    if not full:
        return
    install_peer_patch(tree)
    hooks = Path(__file__).resolve().parents[1] / "config/x50"
    factory = tree / BASE / "lib/preinit/09_mount_factory_data"
    factory.parent.mkdir(exist_ok=True)
    with factory.open("x") as f:
        f.write((hooks / factory.name).read_text())
    upgrade = tree / BASE / "lib/upgrade/platform.sh"
    anchor = 'platform_do_upgrade() {\n\tcase "$(board_name)" in\n'
    edit(upgrade, anchor, anchor + (hooks / "upgrade.case").read_text())
