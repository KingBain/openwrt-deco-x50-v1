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
