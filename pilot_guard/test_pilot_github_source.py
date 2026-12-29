from datetime import datetime
import json
from pathlib import Path
import unittest
from pilot_github_source import load_source

class ExactSourceTest(unittest.TestCase):
    def setUp(self):
        adjacent=Path(__file__).resolve().parents[1]/"world_artifact_fixture.json"
        p=adjacent
        self.e=json.loads(p.read_text())
        self.p=self.e["pin"]
        self.now=datetime.fromisoformat("2026-12-08T16:30:00+00:00")
        root="/repos/"+self.p["repo"]
        self.run=f"{root}/actions/runs/{self.p['run_id']}"
        self.jobs=self.run+f"/attempts/{self.p['attempt']}/jobs?per_page=100"
        self.art=f"{root}/actions/artifacts/{self.p['artifact_id']}"
        self.commit=f"{root}/git/commits/{self.p['checkout']}"
        self.log=f"{root}/actions/jobs/{self.p['job_id']}/logs"
        self.responses={self.run:self.e["run"],self.jobs:{"jobs":[self.e["job"]]},self.art:self.e["artifact"],self.commit:self.e["checkout"]}
        self.calls=[]
    def get(self,url):
        self.calls.append(url)
        return self.responses[url]
    def logs(self,url):
        self.calls.append(url)
        if url!=self.log: raise AssertionError("Wrong URL")
        return self.e["job_log"]
    def test_exact_endpoints_no_latest_or_dispatch(self):
        e=load_source(self.p,self.get,self.logs,self.now)
        self.assertEqual(e["artifact"]["id"],16176590554)
        self.assertEqual(self.calls,[self.run,self.jobs,self.art,self.commit,self.log])
    def test_rerun_short_circuits_before_fetching_artifact(self):
        self.responses[self.run]={**self.e["run"],"run_attempt":2}
        with self.assertRaisesRegex(ValueError,"No rerun"):
            load_source(self.p,self.get,self.logs,self.now)
        self.assertEqual(self.calls,[self.run])
    def test_generic_same_run_cannot_pass(self):
        self.responses[self.art]=self.e["generic"]
        with self.assertRaisesRegex(ValueError,"not the reviewed"):
            load_source(self.p,self.get,self.logs,self.now)
    def test_url_override_rejected_before_request(self):
        with self.assertRaisesRegex(ValueError,"repository"):
            load_source({**self.p,"repo":"https://untrusted.invalid/owner/repo"},self.get,self.logs,self.now)
        self.assertEqual(self.calls,[])
if __name__=="__main__":unittest.main()
