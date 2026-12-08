from copy import deepcopy
from datetime import datetime, timezone
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

import buffer_flow
from buffer_git_ledger import GitBufferLedger
import shorts_release


class FakeLedger:
    def __init__(self):
        self.row = None
        self.trace = []

    def admit(self, row, now):
        if self.row:
            raise RuntimeError("Duplicate reservation; reconcile")

    def reserve(self, record, *, now=None):
        if self.row:
            raise RuntimeError("Duplicate reservation")
        self.row = deepcopy(record)
        self.trace.append(record["state"])

    def transition(self, before, after):
        if self.row != before:
            raise RuntimeError("Concurrent reservation change")
        self.row = deepcopy(after)
        self.trace.append(after["state"])


class BufferFlowTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.work = Path(directory.name)
        self.provider = Mock()
        self.provider.channel_id = "confirmed-channel"
        self.ledger = FakeLedger()
        self.slot = "2026-12-10:world"
        self.key = "title:" + "c" * 64
        self.candidate = {"format": "world", "content_key": self.key,
                          "media_sha256": "unused", "sha256": "d" * 64, "media_path": "fake.mp4",
                          "metadata": {"snippet": {"title": "Review", "description": "An original world."},
                                       "status": {"privacyStatus": "private", "containsSyntheticMedia": True,
                                                  "selfDeclaredMadeForKids": False}}}
        self.clock = lambda: datetime(2026, 12, 9, tzinfo=timezone.utc)
        gate = patch("buffer_flow.local_candidate", return_value=True)
        gate.start()
        self.addCleanup(gate.stop)

        def private(path, metadata, receipt):
            self.assertEqual(self.ledger.row["state"], "reserved")
            self.assertIn(f"Auto Shorts release: {self.slot}/{self.key}", metadata["snippet"]["description"])
            self.assertEqual(metadata["status"]["privacyStatus"], "private")
            receipt.write_text(json.dumps({"state": "verified", "video_id": "abcdefghijk", **metadata["status"]}))
        self.provider.publish.side_effect = private

        self.message = {"id": "abcdefghijk", "snippet": {"channelId": "confirmed-channel",
                          "description": f"An original world.\n\nAuto Shorts release: {self.slot}/{self.key}"},
                        "status": {"privacyStatus": "private", "uploadStatus": "processed"}}
        self.scheduled = {"id": "abcdefghijk", "status": {"privacyStatus": "private",
                         "publishAt": "2026-12-10T14:00:00Z", "selfDeclaredMadeForKids": False,
                         "containsSyntheticMedia": True}}
        future = deepcopy(self.message)
        future["status"]["publishAt"] = "2026-12-10T14:00:00Z"
        self.provider._proxy.side_effect = [{"items": [self.message]}, self.scheduled, {"items": [future]}]

    def seed(self, clock=None):
        return buffer_flow.seed_one(self.provider, self.ledger, self.slot, self.candidate, self.work,
                                    zero_cost_confirmed=True, clock=clock or self.clock)

    def test_one_full_path_then_exact_due_public_transition(self):
        scheduled = self.seed()
        self.assertEqual(self.ledger.trace, ["reserved", "private_verified", "schedule_attempted", "scheduled_verified"])
        self.assertEqual(self.ledger.row, scheduled)
        self.assertTrue(shorts_release.already_reserved("world", self.slot, self.key, {}, [scheduled]))
        self.assertEqual(self.provider.publish.call_count, 1)
        public = deepcopy(self.message)
        public["status"]["privacyStatus"] = "public"
        self.provider._proxy.side_effect = [{"items": [public]}]
        confirmed = buffer_flow.verify_due(self.ledger, self.provider, scheduled, zero_cost_confirmed=True,
                                          clock=lambda: datetime(2026, 12, 10, 14, 1, tzinfo=timezone.utc))
        self.assertEqual(self.ledger.row["state"], "published")
        self.assertEqual(confirmed["video_id"], scheduled["video_id"])
        self.assertEqual(self.provider.publish.call_count, 1)

    def test_git_ledger_end_to_end_with_mocked_youtube(self):
        root = self.work
        remote = root / "shared.git"
        clone = root / "clone"
        def git(cwd, *args):
            return subprocess.check_output(["git", *args], cwd=cwd, stderr=subprocess.STDOUT, text=True).strip()
        git(root, "init", "--bare", "--initial-branch=main", str(remote))
        git(root, "clone", str(remote), str(clone))
        git(clone, "config", "user.email", "local@example.invalid")
        git(clone, "config", "user.name", "Local Test")
        git(clone, "commit", "--allow-empty", "-m", "local mock production")
        git(clone, "push", "origin", "main")
        self.ledger = GitBufferLedger(clone)
        def private(_path, metadata, receipt):
            ledger_row = self.ledger.snapshot(self.ledger.fetch())
            self.assertEqual(next(iter(ledger_row.values()))["state"], "reserved")
            receipt.write_text(json.dumps({"state": "verified", "video_id": "abcdefghijk", **metadata["status"]}))
        self.provider.publish.side_effect = private
        scheduled = self.seed()
        hosted = deepcopy(self.message)
        hosted["status"]["privacyStatus"] = "public"
        self.provider._proxy.side_effect = [{"items": [hosted]}]
        result = buffer_flow.verify_due(self.ledger,self.provider,scheduled,zero_cost_confirmed=True,
            clock=lambda: datetime(2026, 12, 10, 14, 2, tzinfo=timezone.utc))
        self.assertEqual(result["state"], "published")
        self.assertEqual(self.ledger.snapshot(self.ledger.fetch())[self.ledger.path(result)],result)
        self.assertEqual(self.provider.publish.call_count,1)
        self.assertEqual(git(clone,"status","--porcelain"),"")

    def test_provider_quota_before_reservation_has_no_side_effect(self):
        self.provider.preflight.side_effect = RuntimeError("quota")
        with self.assertRaisesRegex(RuntimeError, "quota"):
            self.seed()
        self.assertIsNone(self.ledger.row)
        self.provider.publish.assert_not_called()
        self.provider._proxy.assert_not_called()

    def test_duplicate_and_active_quota_are_free_of_provider_calls(self):
        self.ledger.admit = Mock(side_effect=RuntimeError("active quota"))
        with self.assertRaisesRegex(RuntimeError, "active quota"):
            self.seed()
        self.provider.preflight.assert_not_called()
        self.provider.publish.assert_not_called()
        self.provider._proxy.assert_not_called()
        self.assertIsNone(self.ledger.row)

    def test_fresh_reserve_can_reject_change_after_read_only_admission(self):
        self.ledger.reserve = Mock(side_effect=RuntimeError("quota became active"))
        with self.assertRaisesRegex(RuntimeError, "quota became active"):
            self.seed()
        self.provider.preflight.assert_called_once()
        self.provider.publish.assert_not_called()

    def test_expiry_during_private_processing_blocks_schedule_and_duplicate(self):
        slots = iter([self.clock()] * 3 + [datetime(2026, 12, 10, 14, tzinfo=timezone.utc)])
        with self.assertRaisesRegex(RuntimeError, "past"):
            self.seed(clock=lambda: next(slots))
        self.provider._proxy.assert_not_called()
        self.assertEqual(self.ledger.row["video_id"], "abcdefghijk")
        self.assertTrue(shorts_release.already_reserved("world", self.slot, self.key, {}, [self.ledger.row]))

    def test_lost_schedule_response_keeps_shared_attempt_record(self):
        self.provider._proxy.side_effect = [{"items": [self.message]}, RuntimeError("no write response")]
        with self.assertRaisesRegex(RuntimeError, "no write response"):
            self.seed()
        self.assertEqual(self.ledger.row["state"], "schedule_attempted")
        self.assertEqual(self.ledger.row["video_id"], "abcdefghijk")
        self.assertEqual(self.provider.publish.call_count, 1)
        with self.assertRaisesRegex(RuntimeError, "reconcile"):
            self.seed()
        self.assertEqual(self.provider.publish.call_count, 1)


if __name__ == "__main__":
    unittest.main()
