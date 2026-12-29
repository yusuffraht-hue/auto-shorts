from datetime import date, datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from release_buffer import build, media_hash
from shorts_release import identity


class ReleaseBufferTest(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        validation = patch("release_buffer.verify_media", return_value=None)
        validation.start()
        self.addCleanup(validation.stop)
        self.start = date(2026, 12, 10)
        self.now = datetime(2026, 12, 9, tzinfo=timezone.utc)

    def candidate(self, title="A new world", kind="world", approved=True):
        path = Path(self.tmp.name) / title
        path.write_text(title)
        metadata = {"snippet": {"title": title}, "status": {
            "privacyStatus": "private", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True,
        }}
        return {"format": kind, "quality_passed": True, "editorial_approved": approved,
                "metadata": metadata, "content_key": identity({"metadata": metadata}),
                "media_path": str(path), "sha256": media_hash(path)}

    def test_two_future_days_and_local_copy_is_never_counted_twice(self):
        x = build(self.start, self.now, [], [self.candidate()])
        self.assertEqual(x["counts"], {"local_ready_not_scheduled": 1, "missing_reviewed_media": 7})
        self.assertEqual(x["slots"][0]["publish_at"], "2026-12-10T14:00:00Z")
        self.assertEqual(x["slots"][4]["slot"], "2026-12-11:world")

    def test_exact_hosted_state_is_a_separate_counter(self):
        row = {"slot": "2026-12-10:world", "state": "scheduled_verified", "video_id": "abcdefghijk",
               "channel_id": "right", "privacy_status": "private", "processed": True,
               "publish_at": "2026-12-10T08:00:00-06:00"}
        self.assertEqual(build(self.start, self.now, [row], [], channel_id="right")["slots"][0]["state"],
                         "scheduled_verified")
        for changes in ({"publish_at": "2026-12-10T07:00:00-06:00"}, {"channel_id": "other"},
                        {"privacy_status": "public"}, {"processed": False}, {"state": "reserved"}):
            result = build(self.start, self.now, [{**row, **changes}], [], channel_id="right")
            self.assertEqual(result["slots"][0]["state"], "needs_reconciliation")

    def test_unreviewed_tampered_or_reused_content_never_queues(self):
        unreviewed = self.candidate("Unreviewed", approved=False)
        tampered = self.candidate("Tampered")
        Path(tampered["media_path"]).write_text("not the reviewed file")
        prior = self.candidate("Previously uploaded")
        unauthorized = self.candidate("Already public")
        unauthorized["metadata"]["status"]["privacyStatus"] = "public"
        x = build(self.start, self.now,
                  [{"slot": "2026-12-07:world", "content_key": prior["content_key"]}],
                  [unreviewed, tampered, prior, unauthorized])
        self.assertEqual(x["counts"], {"missing_reviewed_media": 8})

    def test_hash_matching_nonvideo_rejected_by_media_validator(self):
        with patch("release_buffer.verify_media", side_effect=ValueError):
            result = build(self.start, self.now, [], [self.candidate()])
        self.assertEqual(result["counts"], {"missing_reviewed_media": 8})

    def test_late_never_falls_back_to_immediate_publish(self):
        now = datetime(2026, 12, 10, 13, tzinfo=timezone.utc)
        x = build(self.start, now, [], [self.candidate()])
        self.assertEqual(x["slots"][0]["state"], "too_close_for_ahead_schedule")
        self.assertEqual(x["slots"][4]["state"], "local_ready_not_scheduled")
        self.assertEqual(x["mode"], "read_only")


if __name__ == "__main__":
    unittest.main()
