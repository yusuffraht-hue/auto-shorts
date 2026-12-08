from datetime import datetime
import unittest
from unittest.mock import patch
from pilot_owner_packet import packet,render_private_summary

class OwnerPacketTests(unittest.TestCase):
    def setUp(self):
        self.r=dict(slot="2026-12-10:world",channel_id="UC"+"A"*22,title="One exact video",
            description="Approved description.",media_sha256="a"*64,archive_sha256="b"*64,
            run_id=1,artifact_id=2)
        self.e={k:{} for k in ("pin","run","job","artifact","checkout","job_log")}
        self.proof={"run_id":1,"artifact_id":2,"expires_at":"2026-12-10T14:15:38Z"}
        self.now=datetime.fromisoformat("2026-12-08T16:20:00+00:00")
    def build(self,**changes):
        with patch("pilot_owner_packet.verify_provenance",return_value=self.proof),patch(
             "pilot_owner_packet.intake_pinned",return_value={"slot":self.r["slot"]}):
            return packet(self.r,self.e,archive=None,now=changes.get("now",self.now))
    def test_real_slots_and_cutoff_and_permitted_scope(self):
        a=self.build()
        self.assertEqual(a["mode"],"proposal_only")
        self.assertEqual(a["target"],"2026-12-10T08:00:00-06:00")
        self.assertEqual(a["last_start_before"],"2026-12-09T20:00:00-06:00")
        self.assertFalse(a["deployed"])
        self.assertFalse(a["provider_verified"])
        self.assertIn("Nothing has been uploaded or scheduled",render_private_summary(a))
        self.assertNotIn(self.r["channel_id"],render_private_summary(a))
    def test_shorter_artifact_expiry_wins(self):
        self.proof["expires_at"]="2026-12-09T21:10:00Z"
        self.assertEqual(self.build()["last_start_before"],"2026-12-09T15:10:00-06:00")
    def test_too_close_for_review_fails_without_suggesting_new_time(self):
        with self.assertRaisesRegex(ValueError,"Not enough time"):
            self.build(now=datetime.fromisoformat("2026-12-10T01:54:00Z"))
if __name__=="__main__":unittest.main()
