from datetime import datetime,timezone
import json,subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from buffer_git_ledger import GitBufferLedger,LedgerConflict
from sealed_git_ledger import SealedGitLedger
from shorts_release import already_reserved

def git(cwd,*args):
    return subprocess.run(["git",*args],cwd=cwd,text=True,capture_output=True,check=True,timeout=15).stdout.strip()

class SealedGitTests(unittest.TestCase):
    def setUp(self):
        t=TemporaryDirectory();self.addCleanup(t.cleanup);self.d=Path(t.name)
        git(self.d,"init","--bare","--initial-branch=main","remote")
        git(self.d,"clone",str(self.d/"remote"),"local")
        self.repo=self.d/"local"
        git(self.repo,"config","user.name","Receipt fixture")
        git(self.repo,"config","user.email","local@example.invalid")
        git(self.repo,"commit","--allow-empty","-m","No real release data")
        git(self.repo,"push","origin","main")
        self.row=dict(slot="2026-12-10:world",day="2026-12-10",format="world",publish_at="2026-12-10T14:00:00Z",
                      content_key="title:"+"a"*64,media_sha256="b"*64,channel_id="UC"+"C"*22,state="reserved")
        self.key=b"a"*32
        self.now=datetime(2026,12,8,15,tzinfo=timezone.utc)

    def test_existing_cron_reads_reservations_but_only_key_holders_recover_private_id(self):
        ledger=SealedGitLedger(self.repo,self.key)
        ordinary=GitBufferLedger(self.repo)
        ledger.reserve(self.row,now=self.now)
        self.assertEqual(ledger.snapshot(ledger.fetch())[ledger.path(self.row)],self.row)
        before={**self.row,"state":"private_verified","video_id":"abcdefghijk","never_published":True,
                "made_for_kids":False,"disclosure_verified":True}
        ledger.transition(self.row,before)
        renamed={**before,"state":"schedule_attempted"}
        ledger.transition(before,renamed)
        public=ordinary.snapshot(ordinary.fetch())
        self.assertTrue(already_reserved("world",self.row["slot"],self.row["content_key"],{},public.values()))
        observable=json.dumps(public)
        self.assertNotIn(before["video_id"],observable)
        self.assertNotIn(before["channel_id"],observable)
        restarted=SealedGitLedger(self.repo,self.key)
        self.assertEqual(restarted.snapshot(restarted.fetch())[ledger.path(self.row)],renamed)
        with self.assertRaisesRegex(LedgerConflict,"cannot be reconciled"):
            wrong=SealedGitLedger(self.repo,b"p"*32);wrong.snapshot(wrong.fetch())
        # Simulated already-verified public transition only after scheduler readback.
        restarted.transition(renamed,{**renamed,"state":"published"})
        result=ordinary.snapshot(ordinary.fetch())[ledger.path(self.row)]
        self.assertEqual(result["video_id"],before["video_id"])
        self.assertNotIn("channel_id",result)
        self.assertNotIn("sealed_receipt",result)

if __name__=="__main__":unittest.main()
