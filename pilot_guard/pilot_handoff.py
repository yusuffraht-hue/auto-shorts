"""Unwired protected pilot handoff. Only the caller can bring real authorization."""
from datetime import datetime,timezone
from pilot_policy import release_scope
from pilot_provenance import verify_provenance,intake_pinned
from pilot_protected_schedule import protected_schedule
from pilot_upload_journal import quiet_provider,upload_reserved_private
from sealed_git_ledger import SealedGitLedger

def run_scoped_review(reviewed,evidence,archive,stage,provider,ledger,authorize,*,clock=None):
    """Bind reviewed asset and owner decision all the way through a one-shot pilot.

    authorize is a trusted platform integration, not text from a request. It
    must supply fresh context verified by the protected workflow. No Actions
    workflow is currently allowed to call this module.
    """
    clock=clock or (lambda:datetime.now(timezone.utc))
    if not isinstance(ledger,SealedGitLedger):
        raise ValueError("Only an encrypted Git ledger is permitted")
    expected=release_scope(reviewed)
    channel=reviewed["channel_id"]
    slot=reviewed["slot"]
    lock=(reviewed["media_sha256"],reviewed["archive_sha256"],reviewed["artifact_id"],reviewed["run_id"])

    def check(record=None,now=None):
        if release_scope(reviewed)!=expected or channel!=provider.channel_id:
            raise ValueError("The reviewed scope or channel changed")
        if record is not None and (record.get("slot")!=slot or record.get("channel_id")!=channel
                                   or record.get("media_sha256")!=lock[0]):
            raise ValueError("The protected slot does not match the approved file")
        receipt=authorize(reviewed,clock() if now is None else now)
        if not isinstance(receipt,dict) or receipt.get("mode")!="scope_verified_only" \
                or receipt.get("scope_sha256")!=expected or receipt.get("slot")!=slot \
                or receipt.get("channel_id")!=channel:
            raise ValueError("No trusted approval of this exact release")

    check()
    now=clock()
    proof=verify_provenance(*(evidence[k] for k in ("pin","run","job","artifact","checkout","job_log")),now)
    if (proof["archive_sha256"],proof["artifact_id"],proof["run_id"])!=lock[1:]:
        raise ValueError("The archive provenance doesn't match the approved scope")
    plan=intake_pinned(proof,reviewed,archive,stage,now)
    candidate=plan["candidate"]
    base={"slot":slot,"day":slot.split(":")[0],"format":candidate["format"],"publish_at":plan["publish_at"],
          "channel_id":channel,"content_key":candidate["content_key"],"media_sha256":candidate["sha256"],"state":"reserved"}
    ledger.admit(base,clock())
    check(base)
    quiet_provider(provider.preflight)
    check(base)
    ledger.reserve(base,now=clock())
    check(base)
    private=upload_reserved_private(provider,ledger,base,candidate["media_path"],candidate["metadata"])
    return protected_schedule(provider,ledger,private,assert_approved=check,clock=clock)
