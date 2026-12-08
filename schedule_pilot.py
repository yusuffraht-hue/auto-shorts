"""Draft adapter for an already-verified private upload; not a live entry point.

The caller must use an exclusive GitHub workflow and a durable reservation
before obtaining the private video. Retrying an ambiguous write is forbidden.
"""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re

from posting_schedule import planned_slot_time
from release_buffer import BASE_FORMATS, MINIMUM_LEAD, iso, same_instant


def read_private(publisher, video_id, marker):
    payload = publisher._proxy("videos", "GET", {
        "part": "snippet,status,processingDetails", "id": video_id,
    })
    items = payload.get("items", [])
    if len(items) != 1 or items[0].get("id") != video_id:
        raise RuntimeError("Wrong video or no YouTube read-back")
    row = items[0]
    snip, status = row.get("snippet", {}), row.get("status", {})
    processing = row.get("processingDetails", {}).get("processingStatus")
    upload = status.get("uploadStatus")
    if upload in {"failed", "rejected", "deleted"} or processing in {"failed", "terminated"}:
        raise RuntimeError("YouTube rejected or failed to process the video")
    processed = upload == "processed" or processing == "succeeded"
    if snip.get("channelId") != publisher.channel_id:
        raise RuntimeError("Unexpected YouTube channel")
    if marker not in str(snip.get("description", "")).splitlines():
        raise RuntimeError("The hosted video does not match the reserved slot and story")
    if status.get("privacyStatus") != "private" or not processed:
        raise RuntimeError("A processed, private upload is required")
    return status


def schedule_existing(publisher, reservation, attempt_path, *, zero_cost_confirmed=False, clock=None):
    """One status write with read-back; never performs an upload."""
    clock = clock or (lambda: datetime.now(timezone.utc))
    if zero_cost_confirmed is not True:
        raise RuntimeError("No verified zero-cost publishing route")
    if reservation.get("state") != "private_verified" or reservation.get("never_published") is not True:
        raise RuntimeError("This pilot needs a verified, never-published private upload receipt")
    slot, video_id, key = (reservation.get(name, "") for name in ("slot", "video_id", "content_key"))
    if not isinstance(slot, str) or slot.partition(":")[2] not in BASE_FORMATS:
        raise ValueError("Invalid buffer slot")
    when = planned_slot_time(slot)
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", str(video_id)) or not re.fullmatch(r"title:[a-f0-9]{64}", str(key)):
        raise ValueError("Invalid reservation identity")
    if reservation.get("channel_id") != publisher.channel_id:
        raise RuntimeError("The receipt belongs to a different channel")

    def require_lead():
        now = clock()
        if now.tzinfo is None or when - now < MINIMUM_LEAD:
            raise RuntimeError("The requested release time is too close or already past")

    marker = f"Auto Shorts release: {slot}/{key}"
    require_lead()
    attempt_path = Path(attempt_path)
    if attempt_path.exists():
        raise RuntimeError("An attempt already exists; reconcile rather than retry")
    current = read_private(publisher, video_id, marker)
    if current.get("publishAt") is not None:
        raise RuntimeError("Video is already scheduled; reconcile instead of editing")
    audience = reservation.get("made_for_kids")
    if type(audience) is not bool or reservation.get("disclosure_verified") is not True:
        raise RuntimeError("Audience and disclosure must be verified before scheduling")
    require_lead()

    record = {"slot": slot, "state": "schedule_attempted",
              "video_id": video_id, "content_key": key, "channel_id": publisher.channel_id,
              "privacy_status": "private", "processed": True, "publish_at": iso(when)}
    # Exclusive durable attempt marker; ambiguous or failed writes are never retried here.
    with attempt_path.open("x") as handle:
        json.dump(record, handle)
        handle.flush()
        os.fsync(handle.fileno())

    require_lead()
    desired = {k: current[k] for k in ("license", "embeddable", "publicStatsViewable") if k in current}
    desired.update(privacyStatus="private", publishAt=record["publish_at"],
                   selfDeclaredMadeForKids=audience, containsSyntheticMedia=True)
    result = publisher._proxy("videos", "PUT", {"part": "status"}, {"id": video_id, "status": desired})
    returned = result.get("status", {})
    if (result.get("id") != video_id or returned.get("privacyStatus") != "private"
            or not same_instant(returned.get("publishAt"), when) or returned.get("containsSyntheticMedia") is not True
            or returned.get("selfDeclaredMadeForKids") is not audience):
        raise RuntimeError("YouTube did not confirm the requested schedule and disclosures")
    observed = read_private(publisher, video_id, marker)
    if not same_instant(observed.get("publishAt"), when):
        raise RuntimeError("Scheduling lacks exact YouTube read-back; reconciliation required")
    record["state"] = "scheduled_verified"
    # Replace atomically; a crash leaves the attempted record in place.
    tmp = attempt_path.with_suffix(attempt_path.suffix + ".tmp")
    with tmp.open("x") as handle:
        json.dump(record, handle)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(tmp, attempt_path)
    return record


def observe_due_public(publisher, record, *, zero_cost_confirmed=False, clock=None):
    """Return the same record unless the exact due upload is confirmed public.

    This performs only a YouTube GET. Persisting the returned transition is
    the responsibility of the caller using the shared production ledger.
    """
    clock = clock or (lambda: datetime.now(timezone.utc))
    if zero_cost_confirmed is not True:
        raise RuntimeError("No verified zero-cost publishing route")
    if record.get("state") not in {"scheduled_verified", "schedule_attempted"}:
        raise RuntimeError("A schedule receipt is required")
    slot, video_id, key = (record.get(name, "") for name in ("slot", "video_id", "content_key"))
    when = planned_slot_time(slot)
    now = clock()
    if not same_instant(record.get("publish_at"), when) or now.tzinfo is None:
        raise RuntimeError("Invalid reconciliation clock or recorded slot time")
    if now < when:
        return record
    if (record.get("channel_id") != publisher.channel_id
            or not re.fullmatch(r"[A-Za-z0-9_-]{11}", str(video_id))
            or not re.fullmatch(r"title:[a-f0-9]{64}", str(key))):
        raise RuntimeError("Malformed or wrong-channel receipt")
    result = publisher._proxy("videos", "GET", {"part": "snippet,status,processingDetails", "id": video_id})
    rows = result.get("items", [])
    if len(rows) != 1 or rows[0].get("id") != video_id:
        raise RuntimeError("YouTube did not return the reserved video")
    item = rows[0]
    snip, status = item.get("snippet", {}), item.get("status", {})
    marker = f"Auto Shorts release: {slot}/{key}"
    if (snip.get("channelId") != publisher.channel_id
            or marker not in str(snip.get("description", "")).splitlines()):
        raise RuntimeError("Published record doesn't match reserved story or channel")
    if status.get("privacyStatus") != "public" or status.get("uploadStatus") != "processed":
        return record
    return {**record, "state": "published", "privacy_status": "public",
            "public_observed_at": iso(now)}
