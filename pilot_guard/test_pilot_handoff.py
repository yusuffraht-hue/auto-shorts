from copy import deepcopy
from contextlib import redirect_stdout,redirect_stderr
from datetime import datetime
import hashlib,io,json
from pathlib import Path
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import test_sealed_git_ledger as fixture
from pilot_handoff import run_scoped_review
from pilot_policy import release_scope
from post_youtube import YouTubePublisher
from sealed_git_ledger import SealedGitLedger

class DryPublisher(YouTubePublisher):
    def __init__(self,channel):
        super().__init__("dummy","dummy",channel)
        self.calls=[]
        self.item=None
    def preflight(self):
        self.calls.append("checked")
    def _stage(self,path):
        self.calls.append("staged")
        return {}
    def _execute(self,tool,args):
        if self.item is not None:raise RuntimeError("unexpected duplicate")
        self.calls.append("private")
        self.item={"id":"dryRunVid01","snippet":{"channelId":self.channel_id,"description":args["description"]},
                   "status":{"privacyStatus":"private","uploadStatus":"processed"}}
        return {"id":self.item["id"]}
    def _proxy(self,resource,method,query,body=None):
        if method=="PUT":
            changes=body["status"]
            self.calls.append("time" if "publishAt" in changes else "disclose")
            self.item["status"].update(changes)
            return {"id":self.item["id"],"status":self.item["status"].copy()}
        self.calls.append("read")
        return {"items":[deepcopy(self.item)]}

class CompletePilotTest(unittest.TestCase):
    def setUp(self):
        f=fixture.SealedGitTests("test_existing_cron_reads_reservations_but_only_key_holders_recover_private_id")
        f.setUp();self.addCleanup(f.doCleanups);self.f=f
        self.now=datetime.fromisoformat("2026-12-08T16:00:00+00:00")
        self.e=json.loads(Path(__file__).resolve().parents[1].joinpath("world_artifact_fixture.json").read_text())
        self.archive=f.d/"test.zip"
        with ZipFile(self.archive,"w") as z:
            z.writestr("final.mp4",b"mock approved video")
            z.writestr("story.txt","The Park Where Shadows Stayed\n")
            z.writestr("quality-report.json",'{"passed":true}')
        old=self.e["pin"]["archive_sha256"]
        raw=hashlib.sha256(self.archive.read_bytes()).hexdigest()
        self.e["pin"]["archive_sha256"]=raw
        self.e["artifact"]["digest"]="sha256:"+raw
        self.e["job_log"]=self.e["job_log"].replace(old,raw)
        self.reviewed={k:self.e["pin"][k] for k in ("run_id","artifact_id","archive_sha256")}
        self.reviewed.update(title="The Park Where Shadows Stayed",description="One memory, seen once.",
            channel_id="UC"+"B"*22,slot="2026-12-10:world",media_sha256=hashlib.sha256(b"mock approved video").hexdigest())
        self.ledger=SealedGitLedger(f.repo,f.key)
        self.provider=DryPublisher(self.reviewed["channel_id"])
        self.pinned=release_scope(self.reviewed)
    def run_test(self,name="test_stage"):
        stage=self.f.d/name;stage.mkdir()
        def approved(record,now):
            return {"slot":"2026-12-10:world","channel_id":"UC"+"B"*22,
                    "scope_sha256":self.pinned,"mode":"scope_verified_only"}
        with patch("pilot_intake.local_candidate",return_value=True):
            return run_scoped_review(self.reviewed,self.e,self.archive,stage,self.provider,self.ledger,approved,clock=lambda:self.now)
    def test_full_path_hides_provider_receipt_and_cannot_duplicate(self):
        out=io.StringIO()
        with redirect_stdout(out),redirect_stderr(out):
            z=self.run_test()
        self.assertEqual(z["state"],"scheduled_verified")
        self.assertEqual(out.getvalue(),"")
        self.assertEqual(self.provider.calls.count("private"),1)
        self.assertEqual(self.provider.calls.count("time"),1)
        calls=self.provider.calls.copy()
        with self.assertRaisesRegex(RuntimeError,"Duplicate"):
            self.run_test("retry_stage")
        self.assertEqual(self.provider.calls,calls)
        self.assertNotIn("dryRunVid01",json.dumps(self.ledger.public_snapshot(self.ledger.fetch())))
    def test_changed_description_stops_before_preflight(self):
        self.reviewed["description"]="Not what was approved"
        with self.assertRaisesRegex(ValueError,"trusted approval"):
            self.run_test()
        self.assertEqual(self.provider.calls,[])
if __name__=="__main__":unittest.main()
