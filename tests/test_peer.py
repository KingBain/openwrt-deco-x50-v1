from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scripts.x50_stable import install_peer_patch, PEER_PATCH


class PeerPatch(unittest.TestCase):
    def test_stage_in_mac80211_and_reject_collision(self):
        with TemporaryDirectory() as work:
            tree = Path(work)
            install_peer_patch(tree)
            patch = tree / "package/kernel/mac80211/patches/ath11k" / PEER_PATCH
            changes = [line for line in patch.read_text().splitlines()
                       if line.startswith(("+\t", "-\t"))]
            self.assertEqual(changes, [
                "-\t\tif (peer->vdev_id == param->vdev_id) {",
                "+\t\tif (peer->pdev_idx == ar->pdev_idx) {",
            ])
            with self.assertRaises(FileExistsError):
                install_peer_patch(tree)
