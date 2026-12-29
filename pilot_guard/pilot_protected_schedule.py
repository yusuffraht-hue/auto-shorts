"""Draft protected scheduler. No credentials, provider construction, CLI or live wiring."""
from datetime import datetime,timezone

from pilot_upload_journal import PilotStopped, quiet_provider
from posting_schedule import planned_slot_time
from release_buffer import MINIMUM_LEAD,same_instant
from schedule_pilot import observe_due_public,read_private
from sealed_git_ledger import SealedGitLedger

def scoped_status(provider,ledger,record):
    if (not isinstance(ledger,SealedGitLedger) or provider.channel_id!=record.get("channel_id") or
        ledger.snapshot(ledger.fetch()).get(ledger.path(record))!=record):
        raise ValueError("The scoped protected reservation has not been verified")

def protected_schedule(provider,ledger,private,*,assert_approved,clock=None):
    """One tightly scoped scheduling write with encrypted pre-write checkpoint.

    assert_approved must re-check independently authenticated approval, scope
    and hard $0 entitlement before *each* possible write. It is not inferred
    from local state or this API. Do not export any raw returned private receipt.
    """
    clock=clock or (lambda:datetime.now(timezone.utc))
    when=planned_slot_time(private["slot"])
    def guard(row):
        instant=clock()
        if instant.tzinfo is None or when-instant<MINIMUM_LEAD:
            raise ValueError("Approved schedule slot is too close or past")
        assert_approved(row,instant)

    if (private.get("state")!="private_verified" or private.get("never_published") is not True
        or private.get("disclosure_verified") is not True or type(private.get("made_for_kids")) is not bool
        or not same_instant(private.get("publish_at"),when)):
        raise ValueError("A matching, never-published processed private receipt is required")
    guard(private)
    scoped_status(provider,ledger,private)
    marker=f"Auto Shorts release: {private['slot']}/{private['content_key']}"
    current=quiet_provider(read_private,provider,private["video_id"],marker)
    if current.get("publishAt") is not None:
        raise PilotStopped("This video already has a schedule; reconcile it instead")
    expected={"selfDeclaredMadeForKids":private["made_for_kids"],"containsSyntheticMedia":True}
    if any(k in current and current[k] is not v for k,v in expected.items()):
        raise PilotStopped("Private audience or disclosure was changed")
    guard(private)
    attempted={**private,"state":"schedule_attempted","privacy_status":"private","processed":True}
    ledger.transition(private,attempted)
    # Even if this write's response is lost, the distinct shared state blocks repeats.
    guard(attempted)
    status={k:current[k] for k in ("license","embeddable","publicStatsViewable") if k in current}
    status.update(privacyStatus="private",publishAt=attempted["publish_at"],**expected)
    written=quiet_provider(provider._proxy,"videos","PUT",{"part":"status"},
                           {"id":private["video_id"],"status":status})
    updated=written.get("status") or {}
    if (written.get("id")!=private["video_id"] or updated.get("privacyStatus")!="private"
        or not same_instant(updated.get("publishAt"),when)
        or any(updated.get(k) is not v for k,v in expected.items())):
        raise PilotStopped("YouTube did not verify the exact schedule; reconcile without retrying")
    observed=quiet_provider(read_private,provider,private["video_id"],marker)
    if not same_instant(observed.get("publishAt"),when):
        raise PilotStopped("Could not read back the exact scheduled time")
    if any(k in observed and observed[k] is not v for k,v in expected.items()):
        raise PilotStopped("Could not confirm the saved audience or disclosure")
    scheduled={**attempted,"state":"scheduled_verified"}
    ledger.transition(attempted,scheduled)
    return {"slot":scheduled["slot"],"publish_at":scheduled["publish_at"],"state":scheduled["state"]}

def protected_observe_due(provider,ledger,record,*,zero_cost_confirmed=False,clock=None):
    """Read back one sealed slot; never schedule or upload; reveal ID only when public."""
    if zero_cost_confirmed is not True:
        raise ValueError("No independently confirmed $0 provider access")
    scoped_status(provider,ledger,record)
    public=quiet_provider(observe_due_public,provider,record,zero_cost_confirmed=True,clock=clock)
    if public!=record:
        ledger.transition(record,public)
        return {"slot":public["slot"],"state":public["state"],"video_id":public["video_id"]}
    return {"slot":record["slot"],"state":record["state"]}
