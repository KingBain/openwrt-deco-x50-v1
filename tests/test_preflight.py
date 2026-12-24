import json
import unittest
from unittest.mock import patch

from scripts import preflight as check


class Preflight(unittest.TestCase):
    def setUp(self):
        self.lock = json.loads((check.ROOT / "upstream.json").read_text())
        self.sha = self.lock["commit"]
        self.feeds = "\n".join(f"src-git {k} https://example.org/{k}^{v}"
                               for k, v in self.lock["feeds"].items())

    def test_lock(self):
        check.validate(self.lock)

    def test_floating_pin(self):
        self.lock["feeds"]["luci"] = "main"
        with self.assertRaises(ValueError):
            check.validate(self.lock)

    def test_wrong_commit(self):
        with patch.object(check, "git", return_value="wrong"), self.assertRaisesRegex(ValueError, "commit"):
            check.verify(self.lock, ".")

    def test_moved_tag(self):
        with patch.object(check, "git", side_effect=[self.sha, "other"]), self.assertRaisesRegex(ValueError, "tag"):
            check.verify(self.lock, ".")

    def test_feed_drift(self):
        changed = self.feeds.replace(self.lock["feeds"]["luci"], "0" * 40)
        with patch.object(check, "git", side_effect=[self.sha, self.sha, changed]), self.assertRaisesRegex(ValueError, "Feed"):
            check.verify(self.lock, ".")

    def test_new_profile(self):
        with patch.object(check, "git", side_effect=[self.sha, self.sha, self.feeds, "tplink_deco-x50-v1"]):
            with self.assertRaisesRegex(ValueError, "profile"):
                check.verify(self.lock, ".")

    def test_numeric_version(self):
        self.assertGreater(check.version("v25.12.10"), check.version("v25.12.9"))
