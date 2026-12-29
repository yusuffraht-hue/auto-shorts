"""Draft admission policy for future protected one-shot wiring.

This does not read external state or authorize anything. A future runner must
obtain these contexts from the authenticated Actions event, trusted deployment
approval and verified provider configuration; never from form inputs or the
render archive. No publishing client, command-line interface or network calls.
"""
from datetime import datetime
import hashlib
import json
import re

from posting_schedule import planned_slot_time
from release_buffer import BASE_FORMATS, MINIMUM_LEAD

SHA256=re.compile(r"[0-9a-f]{64}\Z")
SHA1=re.compile(r"[0-9a-f]{40}\Z")
CHANNEL=re.compile(r"UC[A-Za-z0-9_-]{22}\Z")

def need(cond,error):
    if not cond:
        raise ValueError(error)

def release_scope(reviewed):
    """Stable key for the specific reviewed operation the human would approve."""
    need(isinstance(reviewed,dict) and set(reviewed)=={
        "slot","channel_id","title","description","media_sha256","archive_sha256","run_id","artifact_id"},
        "The decision must name exactly one reviewed video")
    slot=reviewed["slot"]
    need(type(slot) is str and re.fullmatch(r"\d{4}-\d{2}-\d{2}:[a-z]+",slot)
         and slot.partition(":")[2] in BASE_FORMATS,"The decision needs one core slot")
    need(CHANNEL.fullmatch(str(reviewed["channel_id"])),"The decision needs one exact channel")
    need(all(SHA256.fullmatch(str(reviewed[k])) for k in ("archive_sha256","media_sha256")),
         "The decision must bind both exact file hashes")
    need(all(type(reviewed[k]) is int and reviewed[k]>0 for k in ("run_id","artifact_id")),
         "The decision must bind the reviewed artifact and run IDs")
    need(type(reviewed["title"]) is str and bool(reviewed["title"].strip()) and
         type(reviewed["description"]) is str and bool(reviewed["description"].strip()),
         "The decision must include reviewed upload text")
    body={"kind":"one_private_then_schedule","cost_usd":0,"initially_private":True,
          "visibility_when_due":"public","publish_at":planned_slot_time(slot).isoformat(),**reviewed}
    blob=json.dumps(body,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()

def admit_manual_request(reviewed,event,approval,provider,now,*,expected):
    """Return only a matched scope receipt; never upload.

    expected is a pinned operator-reviewed contract. event and approval
    are separately fetched trusted platform evidence, not user text/dry runs.
    """
    scope=release_scope(reviewed)
    need(now.tzinfo is not None,"An aware clock is required")
    need(planned_slot_time(reviewed["slot"])-now>=MINIMUM_LEAD,"The approved slot is too close or past")
    need(event.get("name")=="workflow_dispatch" and event.get("ref")=="refs/heads/main"
         and event.get("run_attempt")==1 and type(event.get("run_attempt")) is int,
         "Only the first owner-run manual dispatch on main may be admitted")
    need(event.get("repository_id")==expected.get("repository_id")
         and type(expected.get("repository_id")) is int and expected["repository_id"]>0
         and event.get("workflow_id")==expected.get("workflow_id")
         and type(expected.get("workflow_id")) is int and expected["workflow_id"]>0,
         "Wrong repository or manual pilot workflow")
    need(event.get("actor_id")==expected.get("owner_id")==approval.get("reviewer_id")
         and type(expected.get("owner_id")) is int and expected["owner_id"]>0,
         "Owner dispatch and protected approval are both required")
    need(approval.get("run_id")==event.get("run_id") and type(event.get("run_id")) is int and event["run_id"]>0
         and approval.get("state")=="approved" and approval.get("environment")==expected.get("environment")
         and type(expected.get("environment")) is str and bool(expected["environment"].strip()),
         "The specific pilot run lacks protected approval")
    need(SHA1.fullmatch(str(event.get("sha",""))) and approval.get("sha")==event["sha"]
         and approval.get("scope_sha256")==scope,"Approved code or release scope does not match")
    try:
        deadline=datetime.fromisoformat(approval["expires_at"])
    except (TypeError,KeyError,ValueError) as exc:
        raise ValueError("Protected approval has no deadline") from exc
    need(deadline.tzinfo is not None and now<deadline,"Protected approval expired")
    need(provider.get("hard_zero_cost_confirmed") is True
         and provider.get("channel_id")==reviewed["channel_id"]
         and provider.get("active_quota_hold") is False,
         "Verified $0 access, no active hold and the same channel are required")
    return {"mode":"scope_verified_only","scope_sha256":scope,"run_id":event["run_id"],
            "slot":reviewed["slot"],"channel_id":reviewed["channel_id"]}
