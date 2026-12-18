from copy import deepcopy
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

import schedule_pilot
import shorts_release


class BufferCutoverTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name)
        self.slot = "2026-12-09:world"
        self.marker = "title:" + "e" * 64
        self.expected_id = "abcdefghijk"
        self.row = {"slot": self.slot, "format": "world", "state": "scheduled_verified",
                    "content_key": self.marker, "video_id": self.expected_id,
                    "channel_id": "expected", "publish_at": "2026-12-09T14:00:00Z"}
        self.provider = Mock()
        self.provider.channel_id = "expected"
        self.provider._proxy.return_value = {"items": [{"id": self.expected_id,
            "snippet": {"channelId": "expected", "description":
                        f"Preview\nAuto Shorts release: {self.slot}/{self.marker}"},
            "status": {"privacyStatus": "public", "uploadStatus": "processed"}}]}

    def test_real_cron_router_skips_the_shared_ledger_slot(self):
        ledger = self.path / "history" / "production"
        ledger.mkdir(parents=True)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(self.path)
        def git(*args):
            subprocess.run(["git", *args], check=True, capture_output=True)
        git("init")
        git("config", "user.email", "test@local.invalid")
        git("config", "user.name", "test")
        (ledger / "2026-12-09-world.json").write_text(json.dumps(self.row))
        git("add", ".")
        git("commit", "-m", "Mock ahead-scheduled reservation")
        git("fetch", ".", "HEAD")
        output = self.path / "route.txt"
        with patch.dict(os.environ, {"REQUESTED_FORMAT": "", "RECOVERY_SLOT": "", "GITHUB_OUTPUT": str(output),
                                     "RUN_CREATED_AT": "2026-12-09T14:02:00+00:00", "CRON": "0 14 * * *"}):
            shorts_release.route()
        self.assertIn(f"slot={self.slot}", output.read_text())
        self.assertIn("proceed=false", output.read_text())
        self.provider._proxy.assert_not_called()

    def test_due_exact_public_id_updates_shared_record_without_a_second_upload(self):
        observed = schedule_pilot.observe_due_public(
            self.provider, self.row, zero_cost_confirmed=True,
            clock=lambda: datetime(2026, 12, 9, 14, 1, tzinfo=timezone.utc),
        )
        self.assertEqual(observed["state"], "published")
        self.assertEqual(observed["content_key"], self.marker)
        self.assertEqual(observed["video_id"], self.expected_id)
        self.assertEqual(self.provider._proxy.call_args.args[1], "GET")
        self.provider.publish.assert_not_called()

    def test_not_due_still_private_and_mismatched_video_do_not_count(self):
        def observe(hour):
            return schedule_pilot.observe_due_public(
                self.provider, self.row, zero_cost_confirmed=True,
                clock=lambda: datetime(2026, 12, 9, hour, tzinfo=timezone.utc))
        self.assertIs(observe(13), self.row)
        self.provider._proxy.assert_not_called()
        private = deepcopy(self.provider._proxy.return_value)
        private["items"][0]["status"]["privacyStatus"] = "private"
        self.provider._proxy.return_value = private
        self.assertIs(observe(14), self.row)
        private["items"][0]["id"] = "other123456"
        with self.assertRaises(RuntimeError):
            observe(14)


if __name__ == "__main__":
    unittest.main()
