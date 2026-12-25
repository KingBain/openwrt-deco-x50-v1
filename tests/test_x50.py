import hashlib
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.prepare_x50 import LOCK, ROOT, once, prepare_ap, verify


class BuildInputs(unittest.TestCase):
    def test_pins_and_integrity(self):
        data = b"fixture"
        lock = dict(LOCK, patch_sha256=hashlib.sha256(data).hexdigest())
        verify(lock, data)
        for key in ["oein", "openwrt"]:
            with self.assertRaises(ValueError):
                verify({**lock, key: "main"}, data)
        with self.assertRaises(ValueError):
            verify(lock, b"changed")
        with self.assertRaises(ValueError):
            verify(dict(lock, feeds={}), data)

    def test_reject_overlay_drift(self):
        self.assertEqual(once("a", "a", "b"), "b")
        for source in ["missing", "aa"]:
            with self.assertRaises(ValueError):
                once(source, "a", "b")

    def test_board_integrity(self):
        from scripts.x50_radio import checked
        self.assertEqual(set(LOCK["boards"]), {"IPQ5018", "QCN6122"})
        data = b"board"
        digest = hashlib.sha256(data).hexdigest()
        self.assertEqual(checked(data, digest), data)
        with self.assertRaises(ValueError):
            checked(data + b"!", digest)

    def test_full_seed(self):
        seed = (ROOT / "config/x50/seed-full").read_text().splitlines()
        for option in ("TARGET_ROOTFS_INITRAMFS", "TARGET_ROOTFS_SQUASHFS",
                       "PACKAGE_uboot-envtools", "PACKAGE_kmod-ath11k-ahb",
                       "PACKAGE_luci", "PACKAGE_dropbear", "PACKAGE_wpad-mbedtls"):
            self.assertIn(f"CONFIG_{option}=y", seed)
        self.assertIn("# CONFIG_PACKAGE_wpad-basic-mbedtls is not set", seed)
        self.assertNotIn("CONFIG_PACKAGE_wpad-basic-mbedtls=y", seed)
        self.assertNotIn("CONFIG_PACKAGE_wpad-mbedtls=y", (ROOT / "config/x50/seed").read_text())

    def test_ap_boot_modes(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp)
            script = tree / "target/linux/qualcommax/ipq50xx/base-files/etc/board.d/02_network"
            script.parent.mkdir(parents=True)
            script.write_text(
                'ucidef_add_switch "switch0" \\\n\t\t\t"2:lan" "1:lan" "0:wan" "6t@eth0"\n'
                'ipq50xx_setup_macs() {\ncase "$1" in\ntplink,deco-x50-v1)\n'
                'ucidef_set_interface_macaddr "wan" "$(macaddr_add "$label_mac" 1)"\n'
                ';;\nesac\n}\nipq50xx_setup_macs tplink,deco-x50-v1\n')
            prepare_ap(tree)
            defaults = tree / "files/etc/uci-defaults/zz-x50-ap"
            hook = (tree / "files/lib/preinit/81_x50_ap").read_text()
            stub = """
boot_hook_add() { "$2"; }
ucidef_add_switch() { echo "$@"; }
ucidef_set_interface_lan() { echo "$@"; }
ucidef_set_interface_macaddr() { echo "$@"; }
macaddr_add() { echo test; }
uci() { if [ "$2" = get ]; then echo dhcp; else cat; fi; }
"""
            command = (stub + script.read_text() + hook + defaults.read_text()).replace(
                "/proc/mounts", "./mounts").replace("/etc/config/network", "./network").replace(
                "/tmp/x50-new-ap", "./marker")

            def run():
                return subprocess.check_output(["sh", "-ec", 'INITRAMFS=; if [ -f initramfs ]; then INITRAMFS=1; fi\n' + command], cwd=tmp, text=True)

            (tree / "mounts").write_text("rootfs / rootfs rw 0 0")
            (tree / "initramfs").touch()
            self.assertEqual(run(), "switch0 2:lan 1:lan 0:wan 6t@eth0\nwan test\n")
            (tree / "initramfs").unlink()
            (tree / "mounts").write_text("/dev/root /rom squashfs ro 0 0")
            (tree / "network").write_text("saved")
            expected = "switch0 2:lan 1:lan 0:lan 6t@eth0\neth0.1 dhcp\n"
            self.assertEqual(run(), expected)
            (tree / "network").unlink()
            (tree / "mounts").write_text("/dev/root / squashfs ro 0 0")
            fresh = run()
            self.assertTrue(fresh.startswith(expected))
            self.assertIn("set dhcp.lan.ignore='1'", fresh)
            for option in ("dhcpv4", "dhcpv6", "ra", "ndp"):
                self.assertIn(f"set dhcp.lan.{option}='disabled'", fresh)
