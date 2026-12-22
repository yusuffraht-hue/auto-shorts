import base64
import json
import unittest
from sealed_receipts import pack,unpack
from shorts_release import already_reserved

class SealedReceiptTest(unittest.TestCase):
    def setUp(self):
        self.key=b'x'*32
        self.doc={"slot":"2026-12-10:world","day":"2026-12-10","format":"world","content_key":"title:"+64*"a",
                  "media_sha256":64*"b","state":"schedule_attempted","publish_at":"2026-12-10T14:00:00Z",
                  "video_id":"abcdefghijk","channel_id":"UC"+"Y"*22,"never_published":True,
                  "made_for_kids":False,"disclosure_verified":True}
    def test_persist_reload_and_legacy_deduplication(self):
        row=pack(self.doc,self.key)
        disk=json.dumps(row)
        self.assertNotIn(self.doc["video_id"],disk)
        self.assertNotIn(self.doc["channel_id"],disk)
        self.assertNotIn(self.doc["video_id"].encode(),base64.urlsafe_b64decode(row["sealed_receipt"]))
        self.assertEqual(unpack(json.loads(disk),self.key),self.doc)
        self.assertTrue(already_reserved("world",self.doc["slot"],self.doc["content_key"],{},[row]))
    def test_encrypt_twice_produces_unique_seals_with_same_dedupe_commitment(self):
        a,b=pack(self.doc,self.key),pack(self.doc,self.key)
        self.assertNotEqual(a["sealed_receipt"],b["sealed_receipt"])
        self.assertEqual(a["private_receipt_commitment"],b["private_receipt_commitment"])
    def test_modified_state_slot_cipher_or_wrong_key_cannot_be_recovered(self):
        row=pack(self.doc,self.key)
        bad_slot={**row,"slot":"2026-12-11:world","day":"2026-12-11","publish_at":"2026-12-11T14:00:00Z"}
        blob=bytearray(base64.urlsafe_b64decode(row["sealed_receipt"]))
        blob[-3]^=1
        altered={**row,"sealed_receipt":base64.urlsafe_b64encode(blob).decode()}
        for invalid,key in [(bad_slot,self.key),({**row,"state":"scheduled_verified"},self.key),
                            (altered,self.key),(row,b'z'*32)]:
            with self.assertRaisesRegex(ValueError,"failed authentication"):
                unpack(invalid,key)
    def test_initial_hold_seals_channel_but_cannot_name_a_video(self):
        early={k:v for k,v in self.doc.items() if k!="video_id"}|{"state":"reserved"}
        p=pack(early|{"undertested_field":"did not authorize disclosure"},self.key)
        self.assertIn("sealed_receipt",p)
        self.assertNotIn("channel_id",p)
        decoded=unpack(p,self.key)
        self.assertNotIn("video_id",decoded)
        self.assertNotIn("undertested_field",decoded)
        self.assertEqual(decoded["channel_id"],early["channel_id"])
        with self.assertRaisesRegex(ValueError,"already name"):
            pack(self.doc|{"state":"reserved"},self.key)
if __name__=="__main__":unittest.main()
