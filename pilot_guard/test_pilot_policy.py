from datetime import datetime
import unittest
from pilot_policy import admit_manual_request,release_scope

class ManualReviewGateTest(unittest.TestCase):
    def setUp(self):
        self.now=datetime.fromisoformat("2026-12-08T15:00:00+00:00")
        self.review=dict(slot="2026-12-10:world",channel_id="UC"+"B"*22,title="An exact story",
            description="The description the owner saw.",media_sha256="a"*64,archive_sha256="b"*64,
            run_id=5,artifact_id=6)
        self.expected=dict(repository_id=10,workflow_id=20,owner_id=30,environment="approved-one-pilot")
        self.event=dict(name="workflow_dispatch",ref="refs/heads/main",run_attempt=1,
            repository_id=10,workflow_id=20,actor_id=30,run_id=44,sha="c"*40)
        self.approval=dict(run_id=44,reviewer_id=30,state="approved",environment="approved-one-pilot",
            sha="c"*40,scope_sha256=release_scope(self.review),expires_at="2026-12-09T03:00:00Z")
        self.provider=dict(hard_zero_cost_confirmed=True,channel_id=self.review["channel_id"],active_quota_hold=False)
    def check(self,**kw):
        args={k:getattr(self,k) for k in ("event","approval","provider","now","expected")}
        return admit_manual_request(kw.pop("review",self.review),**(args|kw))
    def test_returns_scope_not_publish_permission_or_outcome(self):
        r=self.check()
        self.assertEqual(r["mode"],"scope_verified_only")
        self.assertEqual(r["scope_sha256"],self.approval["scope_sha256"])
    def test_no_pr_no_scheduler_no_retry(self):
        for k,v in [("name","schedule"),("name","pull_request"),("ref","refs/heads/feature"),("run_attempt",2)]:
            with self.subTest(k=k,v=v),self.assertRaisesRegex(ValueError,"manual dispatch"):
                self.check(event={**self.event,k:v})
    def test_operator_or_fabricated_input_cannot_stand_in_for_protected_review(self):
        with self.assertRaisesRegex(ValueError,"both required"):
            self.check(event={**self.event,"actor_id":31})
        with self.assertRaisesRegex(ValueError,"lacks protected"):
            self.check(approval={**self.approval,"state":"requested"})
        with self.assertRaisesRegex(ValueError,"lacks protected"):
            self.check(approval={**self.approval,"run_id":45})
    def test_slot_text_destination_or_media_cannot_change_after_approval(self):
        for k,v in [("slot","2026-12-11:world"),("description","Replacement"),
                    ("channel_id","UC"+"C"*22),("archive_sha256","d"*64)]:
            with self.subTest(k=k),self.assertRaisesRegex(ValueError,"scope does not match"):
                self.check(review={**self.review,k:v})
    def test_stale_approval_hold_or_spend_fail_closed(self):
        with self.assertRaisesRegex(ValueError,"approval expired"):
            self.check(now=datetime.fromisoformat(self.approval["expires_at"]))
        for k,v in [("hard_zero_cost_confirmed",False),("active_quota_hold",True),("channel_id","UC"+"C"*22)]:
            with self.subTest(k=k),self.assertRaisesRegex(ValueError,"Verified"):
                self.check(provider={**self.provider,k:v})
if __name__=="__main__": unittest.main()
