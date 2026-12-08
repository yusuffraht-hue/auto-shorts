from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock

from schedule_pilot import schedule_existing


class SchedulePilotTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.receipt = Path(temp.name) / "attempt.json"
        self.publisher = Mock()
        self.publisher.channel_id = "target"
        self.video_id = "abcdefghijk"
        self.key = "title:" + "a" * 64
        self.when = "2026-12-10T14:00:00Z"
        self.reservation = {"state": "private_verified", "never_published": True,
                            "slot": "2026-12-10:world", "video_id": self.video_id,
                            "content_key": self.key, "channel_id": "target",
                            "made_for_kids": False, "disclosure_verified": True}
        self.read = {"items": [{"id": self.video_id, "snippet": {"channelId": "target",
            "description": f"Description\nAuto Shorts release: 2026-12-10:world/{self.key}"},
            "status": {"privacyStatus": "private", "uploadStatus": "processed"}}]}
        self.write = {"id": self.video_id, "status": {"privacyStatus": "private",
            "publishAt": self.when, "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True}}
        self.observed = deepcopy(self.read)
        self.observed["items"][0]["status"]["publishAt"] = "2026-12-10T08:00:00-06:00"

    def run_pilot(self, cost=True, clock=None):
        return schedule_existing(self.publisher, self.reservation, self.receipt,
                                 zero_cost_confirmed=cost,
                                 clock=clock or (lambda: datetime(2026, 12, 9, tzinfo=timezone.utc)))

    def test_uses_get_put_get_and_records_exact_confirmed_time(self):
        self.publisher._proxy.side_effect = [self.read, self.write, self.observed]
        result = self.run_pilot()
        self.assertEqual(result["state"], "scheduled_verified")
        calls = [c.args for c in self.publisher._proxy.call_args_list]
        self.assertEqual([c[1] for c in calls], ["GET", "PUT", "GET"])
        self.assertEqual(calls[1][3]["status"], self.write["status"])
        self.assertEqual(json.loads(self.receipt.read_text()), result)
        self.publisher.publish.assert_not_called()

    def test_stale_or_unverified_free_access_is_blocked_before_any_call(self):
        with self.assertRaises(RuntimeError):
            self.run_pilot(cost=False)
        with self.assertRaises(RuntimeError):
            self.run_pilot(clock=lambda: datetime(2026, 12, 10, 14, tzinfo=timezone.utc))
        self.publisher._proxy.assert_not_called()

    def test_wrong_owner_public_already_scheduled_and_wrong_marker_do_not_write(self):
        for part, field, value in [
            ("snippet", "channelId", "another"),
            ("snippet", "description", "other item"),
            ("status", "privacyStatus", "public"),
            ("status", "publishAt", self.when),
        ]:
            row = deepcopy(self.read)
            row["items"][0][part][field] = value
            self.publisher._proxy.return_value = row
            with self.assertRaises(RuntimeError):
                self.run_pilot()
        self.assertTrue(all(c.args[1] == "GET" for c in self.publisher._proxy.call_args_list))
        self.assertFalse(self.receipt.exists())

    def test_clock_rechecked_after_private_read(self):
        self.publisher._proxy.return_value = self.read
        times = iter((datetime(2026, 12, 9, tzinfo=timezone.utc),
                      datetime(2026, 12, 10, 14, tzinfo=timezone.utc)))
        with self.assertRaises(RuntimeError):
            self.run_pilot(clock=lambda: next(times))
        self.assertEqual(self.publisher._proxy.call_count, 1)
        self.assertFalse(self.receipt.exists())

    def test_failed_processing_cannot_pass_even_with_a_conflicting_success_flag(self):
        observed = deepcopy(self.observed)
        observed["items"][0]["processingDetails"] = {"processingStatus": "terminated"}
        self.publisher._proxy.side_effect = [self.read, self.write, observed]
        with self.assertRaisesRegex(RuntimeError, "rejected"):
            self.run_pilot()
        self.assertEqual(json.loads(self.receipt.read_text())["state"], "schedule_attempted")

    def test_uncertain_result_remains_attempted_and_cannot_retry(self):
        self.publisher._proxy.side_effect = [self.read, self.write, self.read]
        with self.assertRaisesRegex(RuntimeError, "read-back"):
            self.run_pilot()
        self.assertEqual(json.loads(self.receipt.read_text())["state"], "schedule_attempted")
        with self.assertRaisesRegex(RuntimeError, "reconcile"):
            self.run_pilot()
        self.assertEqual(self.publisher._proxy.call_count, 3)


if __name__ == "__main__":
    unittest.main()
