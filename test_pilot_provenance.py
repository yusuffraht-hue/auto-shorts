from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from pilot_provenance import intake_pinned,verify_provenance

class RealWorldRenderEvidence(unittest.TestCase):
    def setUp(self):
        self.e=json.loads(Path(__file__).with_name('world_artifact_fixture.json').read_text())
        self.now=datetime.fromisoformat('2026-12-08T14:43:00+00:00')
    def verify(self,**changes):
        e={**self.e,**changes}
        return verify_provenance(*(e[k] for k in ("pin","run","job","artifact","checkout","job_log")),self.now)
    def test_named_asset_and_two_distinct_commit_ids(self):
        v=self.verify()
        self.assertNotEqual(v['pr_head'],v['checkout'])
        self.assertEqual((v['run_id'],v['artifact_id']),(48078649695,16176590554))
    def test_generic_same_job_and_run_cannot_substitute(self):
        with self.assertRaisesRegex(ValueError,'reviewed file'):
            self.verify(artifact=self.e['generic'])
    def test_re_run_same_id_is_not_same_evidence(self):
        with self.assertRaisesRegex(ValueError,'repeated'):
            self.verify(run={**self.e['run'],'run_attempt':2})
    def test_exact_expiry_boundary(self):
        self.now=datetime.fromisoformat(self.e['artifact']['expires_at'])
        with self.assertRaisesRegex(ValueError,'expired'):
            self.verify()
    def test_pr_head_is_not_accepted_as_checked_out_merge(self):
        with self.assertRaisesRegex(ValueError,'prove the rendered checkout'):
            self.verify(job_log=self.e['job_log'].replace(self.e['pin']['checkout'],self.e['pin']['pr_head']))
    def test_named_upload_cannot_borrow_digest_from_other_upload(self):
        log=self.e['job_log'].replace(self.e['pin']['archive_sha256'],'a'*64)
        with self.assertRaisesRegex(ValueError,'archive digest'):
            self.verify(job_log=log)
    def test_intake_never_substitutes_latest_duplicate(self):
        p=self.verify()
        decision={k:p[k] for k in ("run_id","artifact_id","archive_sha256")}
        with patch("pilot_intake.intake") as read:
            with self.assertRaisesRegex(ValueError,"pin differ"):
                intake_pinned(p,{**decision,"artifact_id":self.e["generic"]["id"]},None,None,self.now)
            read.assert_not_called()
if __name__=="__main__":unittest.main()
