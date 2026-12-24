import hashlib
import unittest

from scripts.prepare_x50 import LOCK, once, verify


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
        from scripts.prepare_x50 import ROOT
        seed = (ROOT / "config/x50/seed-full").read_text().splitlines()
        for option in ("TARGET_ROOTFS_INITRAMFS", "TARGET_ROOTFS_SQUASHFS",
                       "PACKAGE_uboot-envtools", "PACKAGE_kmod-ath11k-ahb",
                       "PACKAGE_luci", "PACKAGE_wpad-basic-mbedtls"):
            self.assertIn(f"CONFIG_{option}=y", seed)
