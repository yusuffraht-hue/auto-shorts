from copy import deepcopy
from datetime import datetime
import unittest
from pilot_github_review import github_review_scope
from pilot_policy import release_scope

class GithubReviewNormalizerTests(unittest.TestCase):
    def setUp(self):
        self.reviewed=dict(slot="2026-12-10:world",channel_id="UC"+"B"*22,title="One reviewed story",
            description="One approved description.",media_sha256="a"*64,archive_sha256="b"*64,run_id=5,artifact_id=6)
        self.sha="c"*40
        self.expected=dict(repository="owner/repo",repository_id=10,workflow_id=20,owner_id=30,
                           environment="protected-shorts",environment_id=40)
        self.run=dict(id=50,event="workflow_dispatch",head_branch="main",run_attempt=1,workflow_id=20,
          head_sha=self.sha,repository={"id":10,"full_name":"owner/repo"},head_repository={"id":10},
          actor={"id":30},triggering_actor={"id":30},created_at="2026-12-08T16:10:00Z")
        self.reviews=[{"environments":[{"id":40,"name":"protected-shorts"}],"user":{"id":30},"state":"approved",
          "comment":"Approve one $0 Shorts pilot "+release_scope(self.reviewed)}]
        self.provider={"hard_zero_cost_confirmed":True,"channel_id":self.reviewed["channel_id"],"active_quota_hold":False}
        self.now=datetime.fromisoformat("2026-12-08T16:12:00+00:00")
    def verify(self,**kw):
        params={k:getattr(self,k) for k in ("reviewed","run","reviews","provider","now","expected")}
        params.update(pinned_sha=self.sha)
        return github_review_scope(**(params|kw))
    def test_authenticated_fixture_normalizes_one_exact_scope(self):
        x=self.verify()
        self.assertEqual((x["run_id"],x["mode"]),(50,"scope_verified_only"))
        self.assertEqual(x["scope_sha256"],release_scope(self.reviewed))
    def test_wrong_same_named_environment_or_changed_description(self):
        r=deepcopy(self.reviews);r[0]["environments"][0]["id"]=41
        with self.assertRaisesRegex(ValueError,"one clear"):
            self.verify(reviews=r)
        with self.assertRaisesRegex(ValueError,"exact scope"):
            self.verify(reviewed={**self.reviewed,"description":"Not approved"})
    def test_decisions_cannot_be_reordered_to_bypass_rejection(self):
        for rs in [self.reviews+[{**self.reviews[0],"state":"rejected"}],[]]:
            with self.assertRaisesRegex(ValueError,"one clear"):
                self.verify(reviews=rs)
    def test_unrelated_run_or_rerun_and_approval_expiry(self):
        with self.assertRaisesRegex(ValueError,"protected"):
            self.verify(run={**self.run,"triggering_actor":{"id":31}})
        with self.assertRaisesRegex(ValueError,"first owner"):
            self.verify(run={**self.run,"run_attempt":2})
        with self.assertRaisesRegex(ValueError,"expired"):
            self.verify(now=datetime.fromisoformat("2026-12-08T22:10:00+00:00"))
if __name__=="__main__":unittest.main()
