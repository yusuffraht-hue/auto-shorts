import json
import unittest
from public_pilot_ledger import expose_verified_public,public_hold,seal_video
from shorts_release import already_reserved
class PublicHoldTests(unittest.TestCase):
    def setUp(self):
        self.key=b"A"*32
        self.r=dict(slot="2026-12-10:world",day="2026-12-10",format="world",
                content_key="title:"+"a"*64,media_sha256="b"*64,publish_at="2026-12-10T14:00:00Z",
                state="scheduled_verified",video_id="abcdefghijk",channel_id="UC"+"B"*22,
                title="Pre-release description",url="https://www.youtube.com/watch?v=abcdefghijk")
        self.read={"id":self.r["video_id"],"snippet":{"channelId":self.r["channel_id"],
          "description":f"Auto Shorts release: {self.r['slot']}/{self.r['content_key']}"},
          "status":{"privacyStatus":"public","uploadStatus":"processed"}}
    def test_all_prepublication_projections_hide_private_fields(self):
        for state in ("reserved","private_verified","schedule_attempted","scheduled_verified"):
            p=public_hold({**self.r,"state":state},self.key)
            for k in ("video_id","channel_id","url","title"):
                self.assertNotIn(k,p)
                self.assertNotIn(self.r[k],json.dumps(p))
            self.assertTrue(already_reserved("world",self.r["slot"],self.r["content_key"],{},[p]))
    def test_ledger_does_not_publish_before_exact_readback(self):
        p=public_hold(self.r,self.key)
        for z in [{"id":"otherVideo1"},{"status":{"privacyStatus":"private","uploadStatus":"processed"}},
                  {"snippet":{"channelId":"UC"+"C"*22,"description":self.read["snippet"]["description"]}}]:
            with self.assertRaisesRegex(ValueError,"not verified public"):
                expose_verified_public(p,self.r,self.key,{**self.read,**z})
        res=expose_verified_public(p,self.r,self.key,self.read)
        self.assertEqual((res["state"],res["video_id"]),("published","abcdefghijk"))
    def test_receipt_for_wrong_video_or_other_key_bad(self):
        p=public_hold(self.r,self.key)
        with self.assertRaisesRegex(ValueError,"does not match"):
            expose_verified_public(p,{**self.r,"video_id":"bbbbbbbbbbb"},self.key,self.read)
        self.assertNotEqual(seal_video(self.r,self.key),seal_video(self.r,b"B"*32))
        with self.assertRaisesRegex(ValueError,"dedicated"):
            public_hold(self.r,b"")
if __name__=="__main__":unittest.main()
