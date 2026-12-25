import json
import subprocess
import unittest

from scripts.prepare_x50 import LOCK, ROOT, STABLE
from scripts.x50_radio import check_feeds
from scripts.x50_stable import additions


class Stable(unittest.TestCase):
    def test_single_release_lock(self):
        hardware = json.loads((ROOT / "config/x50/lock.json").read_text())
        self.assertFalse({"openwrt", "feeds"} & hardware.keys())
        self.assertEqual(LOCK["openwrt"], STABLE["commit"])
        self.assertEqual(LOCK["feeds"], STABLE["feeds"])

    def test_release_feeds(self):
        release = STABLE["release"][1:]
        valid = f"https://downloads.openwrt.org/releases/{release}/packages/test/packages.adb"
        check_feeds(valid, release)
        for extra in ("snapshots", "releases/0.0.0"):
            with self.assertRaises(ValueError):
                check_feeds(valid + "\nhttps://downloads.openwrt.org/" + extra + "/", release)
        with self.assertRaises(ValueError):
            check_feeds("# disabled", release)

    def test_patch_drift(self):
        patch = "+++ b/test\n@@ -1 +1 @@\n context\n+added\n"
        self.assertEqual(additions(patch, "test"), ["added\n"])
        with self.assertRaises(ValueError):
            additions(patch + "-removed\n", "test")

    def test_slot_selection_without_flash(self):
        fragment = (ROOT / "config/x50/upgrade.case").read_text()
        script = """
find_mtd_index() { echo 9; }
fw_setenv() { echo "$@"; }
remove_oem_ubi_volume() { :; }
nand_do_upgrade() { echo "$CI_UBIPART"; }
upgrade() {
case tplink,deco-x50-v1 in
""" + fragment.replace("$(cat /proc/cmdline)", "$1") + """
esac
}
upgrade "$1"
"""
        for marker, expected in [
            ("ubi.mtd=rootfs", "tp_boot_idx 1\nrootfs_1\n"),
            ("ubi.mtd=rootfs_1,2048", "tp_boot_idx 0\nrootfs\n"),
            ("", ""), ("ubi.mtd=rootfs_10", ""),
            ("ubi.mtd=rootfs ubi.mtd=rootfs_1", ""),
        ]:
            run = subprocess.run(["sh", "-c", script, "test", marker],
                                 capture_output=True, text=True)
            self.assertEqual(run.stdout, expected)
            self.assertEqual(run.returncode, 0 if expected else 1)
