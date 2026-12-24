"""Apply the verified Oein patch in a disposable OpenWrt checkout."""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCK = json.loads((ROOT / "config/x50/lock.json").read_text())
PATCH = "0001-qualcommax-ipq50xx-add-TP-Link-Deco-X50-v1.patch"


def verify(lock, patch):
    if set(lock["feeds"]) != {"packages", "luci", "routing", "telephony", "video"}:
        raise ValueError("unexpected feeds")
    for pin in (lock["openwrt"], lock["oein"], *lock["feeds"].values()):
        if not re.fullmatch("[a-f0-9]{40}", pin):
            raise ValueError("invalid commit")
    if hashlib.sha256(patch).hexdigest() != lock["patch_sha256"]:
        raise ValueError("Oein patch digest mismatch")


def once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"unexpected upstream context: {old}")
    return text.replace(old, new)


def prepare(tree, patch, mode="ram"):
    if mode not in ("ram", "full"):
        raise ValueError("expected ram or full")

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=tree, text=True).strip()

    verify(LOCK, patch.read_bytes())
    if git("rev-parse", "HEAD") != LOCK["openwrt"] or git("status", "--porcelain"):
        raise ValueError("expected clean Build 2 OpenWrt base")
    if any((tree / name).exists() for name in ("files", "feeds", "feeds.conf", ".config", "bin", "build_dir")):
        raise ValueError("use a fresh checkout")
    git("apply", "--check", str(patch))
    git("apply", str(patch))
    if mode == "ram":
        restrict_to_ram(tree, git)
    (tree / "feeds.conf").write_text("".join(
        f"src-git {name} https://github.com/openwrt/{name}.git^{sha}\n"
        for name, sha in LOCK["feeds"].items()))
    board = tree / "files/etc/board.d/99_x50_country"
    board.parent.mkdir(parents=True)
    board.write_text("#!/bin/sh\n. /lib/functions/uci-defaults.sh\nboard_config_update\n"
                     "ucidef_set_country CA\nboard_config_flush\n")
    board.chmod(0o755)
    shadow = (tree / "package/base-files/files/etc/shadow").read_text()
    dest = tree / "files/etc/shadow"
    dest.write_text(once(shadow, "root::", "root:!:"))
    dest.chmod(0o600)


def restrict_to_ram(tree, git):
    target = tree / "target/linux/qualcommax"
    profile = target / "image/ipq50xx.mk"
    text = profile.read_text()
    start = text.index("define Device/tplink_deco-x50-v1\n")
    end = text.index("\nendef", start)
    block = text[start:end]
    block = once(block, "$(call Device/UbiFit)", "IMAGES :=")
    block = block[:block.index("DEVICE_PACKAGES :=")] + "DEVICE_PACKAGES := kmod-switch-rtl8367b swconfig"
    profile.write_text(text[:start] + block + text[end:])

    dts = target / "dts/ipq5018-deco-x50-v1.dts"
    text = once(dts.read_text(), " root=/dev/ubiblock0_1", "")
    for node in ("qpic_nand", "q6v5_wcss", "wifi", "wifi1"):
        prefix, rest = text.split("&" + node + " {\n")
        body, tail = rest.split("\n};", 1)
        body = once(body, 'status = "okay";', 'status = "disabled";')
        text = prefix + "&" + node + " {\n" + body + "\n};" + tail
    dts.write_text(text)
    # Avoid UBI attach and environment operations in this RAM build.
    git("restore", "--", "target/linux/qualcommax/ipq50xx/base-files/lib/preinit/09_mount_factory_data",
        "package/boot/uboot-tools/uboot-envtools/files/qualcommax_ipq50xx",
        "target/linux/qualcommax/ipq50xx/base-files/lib/upgrade/platform.sh")


if __name__ == "__main__":
    prepare(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), *sys.argv[3:])
