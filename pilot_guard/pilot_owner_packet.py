"""Build an owner-facing approval proposal from a fresh exact artifact.

Read-only offline builder; the packet cannot authorize itself. No credentials,
HTTP, writes to Git, deployment action or YouTube client.
"""
from tempfile import TemporaryDirectory
from datetime import timedelta
from zoneinfo import ZoneInfo

from pilot_policy import release_scope
from pilot_provenance import verify_provenance,intake_pinned
from posting_schedule import planned_slot_time
from release_buffer import MINIMUM_LEAD,iso

ALBERTA=ZoneInfo("America/Edmonton")

def packet(reviewed,evidence,archive,now):
    with TemporaryDirectory(prefix="auto-shorts-owner-packet-") as stage:
        proof=verify_provenance(*(evidence[k] for k in
              ("pin","run","job","artifact","checkout","job_log")),now)
        proposal=intake_pinned(proof,reviewed,archive,stage,now)
    publish=planned_slot_time(proposal["slot"])
    from datetime import datetime
    expires=datetime.fromisoformat(proof["expires_at"])
    last=min(expires,publish-MINIMUM_LEAD)
    if now+timedelta(minutes=10)>=last:
        raise ValueError("Not enough time for an owner review before the cutoff")
    scope=release_scope(reviewed)
    return {
        "mode":"proposal_only",
        "requested_title":reviewed["title"],
        "target":publish.astimezone(ALBERTA).isoformat(),
        "last_start_before":last.astimezone(ALBERTA).isoformat(),
        "approval_comment":"Approve one $0 Shorts pilot "+scope,
        "scope_sha256":scope,
        "source_artifact_id":proof["artifact_id"],
        "source_run_id":proof["run_id"],
        "allowed_spend_usd":0,
        "initial_visibility":"private",
        "visibility_at_target":"public",
        "effect_on_cadence":"only this existing slot, no other schedule changes",
        "deployed":False,
        "provider_verified":False,
    }

def render_private_summary(p):
    return (
        f"One video: {p['requested_title']}\n"
        f"Target: {p['target']} (Alberta)\n"
        f"Start before: {p['last_start_before']} (Alberta)\n"
        "This would start private and go public at the target. $0 only. No other slot changes.\n"
        "Still a proposal. Nothing has been uploaded or scheduled."
    )
