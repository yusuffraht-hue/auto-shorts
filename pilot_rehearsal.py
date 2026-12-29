"""An offline-only end-to-end rehearsal for exactly one reviewed render.

Creates a private local test repository and simulated video service. It has no
code path to a publishing service, credentials, the live repository, or a
production workflow. A separate approved deployment would still be required.
"""
from datetime import timedelta
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from buffer_flow import seed_one, verify_due
from buffer_git_ledger import GitBufferLedger, LedgerConflict
from pilot_provenance import intake_pinned, verify_provenance
from posting_schedule import planned_slot_time
from shorts_release import already_reserved


class SimulatedPublisher:
    def __init__(self, channel, *, lose_schedule_response=False):
        self.channel_id=channel
        self.events=[]
        self.item=None
        self.lose_schedule_response=lose_schedule_response

    def preflight(self):
        self.events.append("read_preflight")

    def publish(self,path,meta,receipt):
        if self.item is not None or not Path(path).stat().st_size:
            raise ValueError("Unexpected second simulated upload")
        self.events.append("upload_private")
        status=meta["status"]
        if status["privacyStatus"]!="private":
            raise RuntimeError("Expected private-only initial upload")
        self.item={"id":"demoVideo01","snippet":{"channelId":self.channel_id,
                   "description":meta["snippet"]["description"]},
                   "status":{**status,"uploadStatus":"processed"}}
        receipt.write_text(json.dumps({"state":"verified","video_id":self.item["id"],**status}))

    def _proxy(self,resource,method,query,body=None):
        if resource!="videos" or not self.item:
            raise RuntimeError("Unknown simulated operation")
        if method=="GET" and query.get("id")==self.item["id"]:
            self.events.append("read_same_id")
            return {"items":[self.item]}
        if method=="PUT" and body.get("id")==self.item["id"] and "publishAt" in body.get("status",{}):
            if self.item["status"].get("publishAt") is not None:
                raise RuntimeError("Unexpected repeat simulated scheduling write")
            self.events.append("schedule_same_id")
            self.item["status"].update(body["status"])
            if self.lose_schedule_response:
                raise RuntimeError("Simulated lost schedule response")
            return {"id":self.item["id"],"status":self.item["status"].copy()}
        raise RuntimeError("Unexpected simulated API write")


def local_git(root,*args):
    return subprocess.run(["git",*args],cwd=root,check=True,capture_output=True,text=True,timeout=15).stdout


def rehearse(evidence,reviewed,archive,now,*,lose_schedule_response=False):
    proof=verify_provenance(*(evidence[k] for k in ("pin","run","job","artifact","checkout","job_log")),now)
    if reviewed.get("channel_id")!="UC"+"B"*22:
        raise ValueError("The rehearsal accepts only the dummy channel, never a real account")
    with TemporaryDirectory(prefix="shorts-private-rehearsal-") as d:
        root=Path(d)
        stage=root/"stage";stage.mkdir()
        plan=intake_pinned(proof,reviewed,archive,stage,now)
        slot=plan["slot"]
        local_git(root,"init","--bare","--initial-branch=main","test.git")
        local_git(root,"clone",str(root/"test.git"),"runner")
        runner=root/"runner"
        local_git(runner,"config","user.name","Offline Shorts Rehearsal")
        local_git(runner,"config","user.email","offline@example.invalid")
        local_git(runner,"commit","--allow-empty","-m","Empty dummy scheduler ledger")
        local_git(runner,"push","origin","main")
        ledger=GitBufferLedger(runner)
        provider=SimulatedPublisher(plan["channel_id"],lose_schedule_response=lose_schedule_response)
        run=root/"run";run.mkdir()
        try:
            record=seed_one(provider,ledger,slot,plan["candidate"],run,zero_cost_confirmed=True,clock=lambda:now)
        except RuntimeError as error:
            if not lose_schedule_response or str(error)!="Simulated lost schedule response":
                raise
            record=next(iter(ledger.snapshot(ledger.fetch()).values()))
        expected="schedule_attempted" if lose_schedule_response else "scheduled_verified"
        if record["state"]!=expected or not already_reserved(record["format"],slot,record["content_key"],{},[record]):
            raise RuntimeError("The normal scheduler did not hold the rehearsed slot")
        second=root/"second";second.mkdir()
        calls=provider.events.copy()
        try:
            seed_one(provider,ledger,slot,plan["candidate"],second,zero_cost_confirmed=True,clock=lambda:now)
        except LedgerConflict:
            pass
        else:
            raise RuntimeError("Rehearsal accepted a duplicate")
        if provider.events!=calls:
            raise RuntimeError("Duplicate reached the simulated provider")
        when=planned_slot_time(slot)
        if verify_due(ledger,provider,record,zero_cost_confirmed=True,clock=lambda:when-timedelta(seconds=1))!=record:
            raise RuntimeError("Rehearsal claimed public too early")
        provider.item["status"]["privacyStatus"]="public"
        verified=verify_due(ledger,provider,record,zero_cost_confirmed=True,clock=lambda:when+timedelta(seconds=1))
        if verified["state"]!="published" or verified["video_id"]!=record["video_id"]:
            raise RuntimeError("Public readback changed the scheduled identity")
        return {"mode":"mock_only","slot":slot,"content_key":record["content_key"],
                "media_sha256":plan["candidate"]["sha256"],"simulated_before_due":expected,
                "simulated_after_due":verified["state"],"duplicate_blocked":True,"events":provider.events}
