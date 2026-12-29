from contextlib import redirect_stderr,redirect_stdout
from io import StringIO
from pathlib import Path
import hashlib
import json
import unittest
from unittest.mock import patch

from buffer_git_ledger import GitBufferLedger
from pilot_upload_journal import PilotStopped,upload_reserved_private
from post_youtube import YouTubePublisher
from sealed_git_ledger import SealedGitLedger
import test_sealed_git_ledger as ledger_fixture
from shorts_release import identity

class Fixture:
    pass

class UploadJournalTests(unittest.TestCase):
    def setUp(self):
        self.fixture=ledger_fixture.SealedGitTests("test_existing_cron_reads_reservations_but_only_key_holders_recover_private_id")
        self.fixture.setUp();self.addCleanup(self.fixture.doCleanups)
        x=self.fixture
        self.ledger=SealedGitLedger(x.repo,x.key)
        self.ordinary=GitBufferLedger(x.repo)
        self.row=x.row
        self.path=Path(x.d)/"dummy.mp4";self.path.write_bytes(b"not a real upload")
        self.provider=YouTubePublisher("dummy","dummy",self.row["channel_id"])
        self.metadata={"status":{"containsSyntheticMedia":True,"privacyStatus":"private","selfDeclaredMadeForKids":False},
                       "snippet":{"description":"Test only","title":"A reviewed title"}}
        self.row["media_sha256"]=hashlib.sha256(self.path.read_bytes()).hexdigest()
        self.row["content_key"]=identity({"metadata":self.metadata})
        self.ledger.reserve(self.row,now=x.now)
        self.id="abcdefghijk"
    def current(self,private=True):
        a=self.ledger if private else self.ordinary
        return a.snapshot(a.fetch())[a.path(self.row)]
    def simulate(self,succeed):
        def verify(video,*_):
            self.assertEqual(self.current()["state"],"upload_identified")
            self.assertEqual(self.current()["video_id"],self.id)
            self.assertNotIn(self.id,json.dumps(self.current(False)))
            if not succeed:
                raise RuntimeError("Do not expose the url https://www.youtube.com/watch?v="+self.id)
        logs=StringIO()
        with patch.object(self.provider,"_stage",return_value={}) as stage, patch.object(self.provider,"_execute",return_value={"id":self.id}) as execute, patch.object(self.provider,"_set_status",side_effect=verify),redirect_stdout(logs),redirect_stderr(logs):
            if succeed:
                self.assertEqual(upload_reserved_private(self.provider,self.ledger,self.row,self.path,self.metadata)["state"],"private_verified")
            else:
                with self.assertRaisesRegex(PilotStopped,"inspect the protected receipt") as err:
                    upload_reserved_private(self.provider,self.ledger,self.row,self.path,self.metadata)
                self.assertNotIn(self.id,str(err.exception))
                self.assertIsNone(err.exception.__context__)
            execute.assert_called_once()
            stage.assert_called_once()
        self.assertEqual(logs.getvalue(),"")
    def test_private_id_durably_sealed_before_provider_processing_then_verified(self):
        self.simulate(True)
        self.assertEqual(self.current()["state"],"private_verified")
        self.assertNotIn(self.id,json.dumps(self.current(False)))
    def test_processing_failure_keeps_sealed_id_and_cannot_upload_again(self):
        self.simulate(False)
        self.assertEqual(self.current()["state"],"upload_identified")
        self.assertEqual(self.current()["video_id"],self.id)
        with patch.object(self.provider,"publish") as publish:
            with self.assertRaisesRegex(ValueError,"reservation"):
                upload_reserved_private(self.provider,self.ledger,self.row,self.path,self.metadata)
            publish.assert_not_called()

    def test_wrong_exact_file_and_title_stop_before_provider(self):
        self.path.write_bytes(b"not the exact approved bytes")
        with patch.object(self.provider,"publish") as publish:
            with self.assertRaisesRegex(ValueError,"changed"):
                upload_reserved_private(self.provider,self.ledger,self.row,self.path,self.metadata)
            self.path.write_bytes(b"not a real upload")
            changed={**self.metadata,"snippet":{**self.metadata["snippet"],"title":"Unexpected replacement"}}
            with self.assertRaisesRegex(ValueError,"metadata"):
                upload_reserved_private(self.provider,self.ledger,self.row,self.path,changed)
            publish.assert_not_called()

if __name__=="__main__":unittest.main()
