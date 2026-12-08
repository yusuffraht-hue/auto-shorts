from copy import deepcopy
from datetime import datetime,timezone
import json
import unittest
from unittest.mock import Mock
import test_sealed_git_ledger as fixture_cls
from pilot_protected_schedule import protected_observe_due,protected_schedule
from pilot_upload_journal import PilotStopped
from sealed_git_ledger import SealedGitLedger

class ProtectedScheduleTest(unittest.TestCase):
    def setUp(self):
        self.f=fixture_cls.SealedGitTests("test_existing_cron_reads_reservations_but_only_key_holders_recover_private_id")
        self.f.setUp()
        self.addCleanup(self.f.doCleanups)
        f=self.f
        self.l=SealedGitLedger(f.repo,f.key)
        self.l.reserve(f.row,now=f.now)
        self.private={**f.row,"state":"private_verified","video_id":"abcdefghijk","never_published":True,
                      "disclosure_verified":True,"made_for_kids":False}
        self.l.transition(f.row,self.private)
        self.p=Mock(channel_id=self.private["channel_id"])
        self.guard=Mock()
        self.y={"id":self.private["video_id"],
                "snippet":{"channelId":self.private["channel_id"],
                           "description":f"Auto Shorts release: {self.private['slot']}/{self.private['content_key']}"},
                "status":{"privacyStatus":"private","uploadStatus":"processed"}}
        self.calls=[]
    def private_state(self):
        return self.l.snapshot(self.l.fetch())[self.l.path(self.private)]
    def put_get(self,resource,method,query,body=None):
        self.calls.append(method)
        if method=="PUT":
            self.assertEqual(self.private_state()["state"],"schedule_attempted")
            self.assertEqual(body["id"],self.private["video_id"])
            self.y["status"].update(body["status"])
            return {"id":self.y["id"],"status":deepcopy(self.y["status"])}
        return {"items":[deepcopy(self.y)]}
    def attempt(self):
        return protected_schedule(self.p,self.l,self.private,assert_approved=self.guard,clock=lambda:self.f.now)
    def test_one_write_state_readback_no_secret_public_output(self):
        self.p._proxy.side_effect=self.put_get
        r=self.attempt()
        self.assertEqual(self.calls,["GET","PUT","GET"])
        self.assertEqual(r["state"],"scheduled_verified")
        self.assertNotIn("video_id",r)
        self.assertNotIn(self.private["video_id"],json.dumps(self.l.public_snapshot(self.l.fetch())))
    def test_lost_response_never_repeats_then_same_id_goes_public(self):
        def lose(*args):
            x=self.put_get(*args)
            if args[1]=="PUT":
                raise RuntimeError("Leaky provider error "+self.y["id"])
            return x
        self.p._proxy.side_effect=lose
        with self.assertRaisesRegex(PilotStopped,"inspect the protected receipt") as err:
            self.attempt()
        self.assertNotIn(self.private["video_id"],str(err.exception))
        held=self.private_state()
        self.assertEqual(held["state"],"schedule_attempted")
        with self.assertRaisesRegex(ValueError,"reservation"):
            self.attempt()
        self.assertEqual(self.calls,["GET","PUT"])
        self.y["status"]["privacyStatus"]="public"
        p=protected_observe_due(self.p,self.l,held,zero_cost_confirmed=True,
             clock=lambda:datetime(2026,12,10,14,1,tzinfo=timezone.utc))
        self.assertEqual(p["video_id"],self.private["video_id"])
        self.assertEqual(self.calls,["GET","PUT","GET"])
    def test_revoked_approval_before_write_never_sends_put(self):
        self.p._proxy.side_effect=self.put_get
        self.guard.side_effect=[None,None,ValueError("Protected approval revoked")]
        with self.assertRaisesRegex(ValueError,"revoked"):
            self.attempt()
        self.assertEqual(self.calls,["GET"])
        self.assertEqual(self.private_state()["state"],"schedule_attempted")
    def test_already_scheduled_no_extra_write(self):
        self.y["status"]["publishAt"]=self.private["publish_at"]
        self.p._proxy.side_effect=self.put_get
        with self.assertRaisesRegex(PilotStopped,"already has a schedule"):
            self.attempt()
        self.assertEqual(self.calls,["GET"])
if __name__=="__main__":unittest.main()
