"""Draft receipt sink compatible with the existing uploader. No workflow/CLI.

A private upload ID is committed to the keyed ledger on receipt, before checking
processing. A protected caller can reconcile it, but the public Git history
never sees the ID before public-read verified state. No raw receipt is exported.
"""
from contextlib import redirect_stderr,redirect_stdout
from copy import deepcopy
import io
import hashlib
from pathlib import Path
import json
import re

from post_youtube import YouTubeQuotaExceeded
from shorts_release import identity
from sealed_git_ledger import SealedGitLedger

class PilotStopped(RuntimeError):
    """Public-safe explanation; do not print raw provider responses."""

class ReceiptSink:
    """The uploader's existing exists()/write_text() interface, no plaintext path."""
    def __init__(self,ledger,reservation,audience):
        if not isinstance(ledger,SealedGitLedger) or reservation.get("state")!="reserved" or type(audience) is not bool:
            raise ValueError("A protected reservation and reviewed audience are required")
        self._ledger=ledger
        self._record=deepcopy(reservation)
        self._audience=audience
        self._stage=None

    def exists(self):
        return self._stage is not None

    @property
    def state(self):
        return deepcopy(self._record)

    def write_text(self,msg):
        evidence=json.loads(msg)
        new=evidence.get("state")
        if new=="upload_attempted" and self._stage is None:
            self._stage=new
            return len(msg)
        video=evidence.get("video_id")
        if not isinstance(video,str) or not re.fullmatch(r"[A-Za-z0-9_-]{11}",video):
            raise ValueError("No usable private upload identity")
        if new=="uploaded_private" and self._stage=="upload_attempted":
            updated={**self._record,"state":"upload_identified","video_id":video}
        elif new=="verified" and self._stage=="uploaded_private" and video==self._record.get("video_id"):
            if (evidence.get("privacyStatus")!="private" or evidence.get("publishAt") is not None
                or evidence.get("containsSyntheticMedia") is not True
                or evidence.get("selfDeclaredMadeForKids") is not self._audience):
                raise ValueError("The private disclosure receipt did not match")
            updated={**self._record,"state":"private_verified","never_published":True,
                     "disclosure_verified":True,"made_for_kids":self._audience}
        else:
            raise ValueError("An upload receipt changed unexpectedly")
        self._ledger.transition(self._record,updated)
        self._record=updated
        self._stage=new
        return len(msg)

class _Void(io.TextIOBase):
    def write(self,string):
        return len(string)

def quiet_provider(call,*args,**kwargs):
    """Discard provider stdout, stderr and provider exception details for public CI."""
    failure=None
    with redirect_stdout(_Void()), redirect_stderr(_Void()):
        try:
            return call(*args,**kwargs)
        except YouTubeQuotaExceeded:
            failure="Provider quota blocked this test; no automatic retry"
        except Exception:
            failure="Provider did not verify the action; inspect the protected receipt before any retry"
    # Raise outside the exception handler so no unsanitized exception is chained.
    raise PilotStopped(failure)

def upload_reserved_private(provider,ledger,reservation,file,metadata):
    """Caller must already have authenticated approval, $0 proof and ledger reservation."""
    file=Path(file)
    if file.is_symlink() or not file.is_file():
        raise ValueError("A reviewed staged file is required")
    with file.open("rb") as private_video:
        if hashlib.file_digest(private_video,"sha256").hexdigest()!=reservation.get("media_sha256"):
            raise ValueError("Staged media changed after reservation")
    audited=deepcopy(metadata)
    if identity({"metadata":audited})!=reservation.get("content_key"):
        raise ValueError("Upload metadata does not match the reviewed reservation")
    status=audited.get("status") or {}
    if (status.get("privacyStatus")!="private" or status.get("publishAt") is not None
        or type(status.get("selfDeclaredMadeForKids")) is not bool
        or status.get("containsSyntheticMedia") is not True
        or provider.channel_id != reservation.get("channel_id")
        or ledger.snapshot(ledger.fetch()).get(ledger.path(reservation))!=reservation):
        raise ValueError("An exact matching private reservation and disclosure are required")
    if "Auto Shorts release: " in audited["snippet"].get("description",""):
        raise ValueError("Unexpected preexisting release marker")
    audited["snippet"]["description"] += f"\n\nAuto Shorts release: {reservation['slot']}/{reservation['content_key']}"
    sink=ReceiptSink(ledger,reservation,status["selfDeclaredMadeForKids"])
    quiet_provider(provider.publish,file,audited,sink)
    result=sink.state
    if result.get("state")!="private_verified":
        raise PilotStopped("The upload outcome was not verified; do not retry automatically")
    return result
