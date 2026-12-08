"""Allowlisted public reservations. Raw private video IDs belong elsewhere.

No remote storage, logging, decryption or provider calls. A future caller
must persist raw reconciliation data somewhere owner-restricted separately.
"""
import hashlib
import hmac
import re

from posting_schedule import planned_slot_time
from release_buffer import BASE_FORMATS, same_instant

HASH=re.compile(r"[0-9a-f]{64}\Z")
ID=re.compile(r"[A-Za-z0-9_-]{11}\Z")
KEY=re.compile(r"title:[0-9a-f]{64}\Z")
PRIVATE_STATES={"reserved","upload_identified","private_verified","schedule_attempted","scheduled_verified"}

def _valid(record):
    slot=record.get("slot","")
    if (not isinstance(slot,str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}:[a-z]+",slot)
        or slot.partition(":")[2] not in BASE_FORMATS
        or record.get("day")!=slot.partition(":")[0]
        or record.get("format")!=slot.partition(":")[2]
        or not KEY.fullmatch(str(record.get("content_key","")))
        or not HASH.fullmatch(str(record.get("media_sha256","")))
        or not same_instant(record.get("publish_at"),planned_slot_time(slot))):
        raise ValueError("Invalid release ledger identity")

def seal_video(record,secret):
    """Bind the exact private video ID to this slot and file without storing it publicly."""
    _valid(record)
    if type(secret) is not bytes or len(secret)!=32:
        raise ValueError("A dedicated 32-byte receipt key must be provisioned")
    video=record.get("video_id")
    channel=record.get("channel_id")
    if type(video) is not str or not ID.fullmatch(video) or not re.fullmatch(r"UC[A-Za-z0-9_-]{22}",str(channel)):
        raise ValueError("Invalid private video identity")
    msg="\n".join(["auto-shorts-schedule-v1",record["slot"],record["content_key"],
                  record["media_sha256"],record["publish_at"],channel,video])
    return hmac.new(secret,msg.encode(),hashlib.sha256).hexdigest()

def public_hold(record,secret=None):
    """Project the minimum fields the old cron needs to avoid duplication."""
    _valid(record)
    state=record.get("state")
    if state not in PRIVATE_STATES:
        raise ValueError("Only prepublication states are allowed in the public hold")
    allowed=("slot","day","format","content_key","media_sha256","publish_at","state")
    row={k:record[k] for k in allowed}
    if state!="reserved":
        row["private_receipt_commitment"]=seal_video(record,secret)
    return row

def expose_verified_public(hold,record,secret,provider_readback):
    """Promote only the matched, processed, public upload; never trust an ID alone."""
    if hold.get("state") not in {"schedule_attempted","scheduled_verified"}:
        raise ValueError("Missing schedule hold")
    if public_hold({**record,"state":hold["state"]},secret)!=hold:
        raise ValueError("Private receipt does not match the public hold")
    status=provider_readback.get("status") or {}
    snippet=provider_readback.get("snippet") or {}
    marker=f"Auto Shorts release: {record['slot']}/{record['content_key']}"
    if (provider_readback.get("id")!=record.get("video_id") or snippet.get("channelId")!=record.get("channel_id")
        or marker not in str(snippet.get("description","")).splitlines()
        or status.get("privacyStatus")!="public"
        or not(status.get("uploadStatus")=="processed"
               or (provider_readback.get("processingDetails") or {}).get("processingStatus")=="succeeded")):
        raise ValueError("The same upload is not verified public on the expected channel")
    return {**hold,"state":"published","video_id":record["video_id"]}
