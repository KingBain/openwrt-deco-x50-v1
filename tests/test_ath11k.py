from pathlib import Path
import unittest

from patches.x50 import q6
from scripts.x50_stable import PEER_PATCH


QUEUE = Path(q6.__file__).parent / "ath11k"


class RecoveryQueue(unittest.TestCase):
    def test_full_build_queue(self):
        self.assertEqual(tuple(sorted(p.name for p in QUEUE.glob("*.patch"))), q6.LOCAL)
        self.assertFalse({"953", "959", "961", "962", "963"} & q6.HASHES.keys())
        self.assertEqual([int(p[:3]) for p in q6.LOCAL],
                         [964, *range(971, 977), *range(978, 986), 999])
        self.assertGreater(q6.LOCAL[-1], PEER_PATCH)
        for name in q6.LOCAL:
            self.assertIn("--- a/drivers/net/wireless/ath/ath11k/",
                          (QUEUE / name).read_text())

    def test_duplicate_diagnostic_is_per_call(self):
        patch = (QUEUE / q6.LOCAL[-1]).read_text()
        self.assertIn("bool duplicate = false;", patch)
        self.assertEqual(patch.count("*duplicate = true;"), 1)
        self.assertIn("if (peer->pdev_idx == ar->pdev_idx) {", patch)
        self.assertIn("if (*duplicate)", patch)
        self.assertIn("if (ret && !duplicate)", patch)
        self.assertIn("goto free_rx_stats;", patch)
        self.assertIn("return -EINVAL;", patch)
        self.assertNotIn("ret != -EINVAL", patch)
