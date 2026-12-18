from datetime import datetime
import hashlib,json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from pilot_rehearsal import rehearse

class RehearsalTests(unittest.TestCase):
    def setUp(self):
        self.e=json.loads(Path(__file__).with_name("world_artifact_fixture.json").read_text())
        self.now=datetime.fromisoformat("2026-12-08T14:50:00+00:00")
        t=TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.archive=Path(t.name)/"review.zip"
        title="The Park Where Shadows Stayed"
        with ZipFile(self.archive,"w") as z:
            z.writestr("final.mp4",b"small simulated movie")
            z.writestr("story.txt",title+"\n")
            z.writestr("quality-report.json",'{"passed":true}')
        prior=self.e["pin"]["archive_sha256"]
        current=hashlib.sha256(self.archive.read_bytes()).hexdigest()
        self.e["pin"]["archive_sha256"]=current
        self.e["artifact"]["digest"]="sha256:"+current
        self.e["job_log"]=self.e["job_log"].replace(prior,current)
        self.reviewed={"slot":"2026-12-10:world","channel_id":"UC"+"B"*22,"title":title,
            "description":"One shadow can replay once.",
            "media_sha256":hashlib.sha256(b"small simulated movie").hexdigest(),
            "archive_sha256":current,"artifact_id":self.e["pin"]["artifact_id"],"run_id":self.e["pin"]["run_id"]}

    def run_case(self,**kw):
        with patch("pilot_intake.local_candidate",return_value=True),patch("buffer_flow.local_candidate",return_value=True):
            return rehearse(self.e,self.reviewed,self.archive,self.now,**kw)

    def test_exact_hand_off_and_duplicate(self):
        x=self.run_case()
        self.assertEqual(x["events"].count("upload_private"),1)
        self.assertEqual(x["events"].count("schedule_same_id"),1)
        self.assertEqual(x["simulated_before_due"],"scheduled_verified")
        self.assertEqual(x["simulated_after_due"],"published")
        self.assertTrue(x["duplicate_blocked"])

    def test_lost_response_never_repeats_status_write(self):
        x=self.run_case(lose_schedule_response=True)
        self.assertEqual(x["events"].count("schedule_same_id"),1)
        self.assertEqual(x["simulated_before_due"],"schedule_attempted")
        self.assertEqual(x["simulated_after_due"],"published")

    def test_no_real_account_in_rehearsal(self):
        self.reviewed["channel_id"]="UC"+"C"*22
        with self.assertRaisesRegex(ValueError,"dummy"):
            self.run_case()

if __name__=="__main__":unittest.main()
