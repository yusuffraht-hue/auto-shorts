from datetime import datetime
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile
from pilot_intake import intake

h=lambda b:hashlib.sha256(b).hexdigest()
class TestIntake(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.d=Path(self.tmp.name);self.stage=self.d/'stage';self.stage.mkdir()
        self.archive=self.d/'proof.zip'
        self.row=dict(slot='2026-12-09:world',channel_id='UC'+'A'*22,title='The Park Where Shadows Stayed',
          description='A father’s shadow can replay only once.',media_sha256=h(b'video'),run_id=1,artifact_id=2)
        self.now=datetime.fromisoformat('2026-12-08T14:30:00+00:00')
        self.prepare()
    def prepare(self, extra=None, **changes):
        files={'final.mp4':b'video','story.txt':(self.row['title']+'\nbody').encode(),
               'quality-report.json':json.dumps({'passed':True}).encode()}
        files.update(changes)
        with ZipFile(self.archive,'w') as z:
            for n,b in files.items(): z.writestr(n,b)
            if extra: z.writestr(extra[0],extra[1])
        self.row['archive_sha256']=h(self.archive.read_bytes())
    def test_exact_review_returns_private_disclosed_preview(self):
        with patch('pilot_intake.local_candidate',return_value=True):
            plan=intake(self.archive,self.row,self.stage,self.now)
        self.assertEqual(plan['publish_at'],'2026-12-09T14:00:00Z')
        self.assertEqual(plan['candidate']['metadata']['status']['privacyStatus'],'private')
        self.assertEqual((self.stage/'final.mp4').read_bytes(),b'video')
    def test_matching_archive_does_not_override_video_digest(self):
        self.prepare(**{'final.mp4':b'other video'})
        with self.assertRaisesRegex(ValueError,'changed'):intake(self.archive,self.row,self.stage,self.now)
        self.assertEqual(list(self.stage.iterdir()),[])
    def test_rejects_unrelated_paths_before_writing_anything(self):
        self.prepare(extra=('../outside',b'other'))
        with self.assertRaisesRegex(ValueError,'unsafe'):intake(self.archive,self.row,self.stage,self.now)
        self.assertFalse((self.d/'outside').exists())
    def test_wrong_title_and_too_close_each_block(self):
        self.prepare(**{'story.txt':b'Unreviewed title\n'})
        with self.assertRaisesRegex(ValueError,'differs'):intake(self.archive,self.row,self.stage,self.now)
        with self.assertRaisesRegex(ValueError,'close'):intake(self.archive,self.row,self.stage,datetime.fromisoformat('2026-12-09T02:00:01+00:00'))
    def test_encoder_verification_failure_removes_staged_file(self):
        with patch('pilot_intake.local_candidate',return_value=False):
            with self.assertRaisesRegex(ValueError,'quality'):intake(self.archive,self.row,self.stage,self.now)
        self.assertEqual(list(self.stage.iterdir()),[])
if __name__=='__main__':unittest.main()
