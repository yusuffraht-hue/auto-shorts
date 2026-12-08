"""Draft orchestration for one release. No CLI and no live workflow wiring."""
from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
import re

from posting_schedule import planned_slot_time
from release_buffer import BASE_FORMATS, MINIMUM_LEAD, iso, local_candidate
from schedule_pilot import observe_due_public, schedule_existing


def seed_one(publisher, ledger, slot, candidate, workdir, *, zero_cost_confirmed=False, clock=None):
    """Use a durable CAS reservation before private upload; hold on uncertainty.

    ledger.reserve rejects any existing slot or content key, atomically.
    ledger.transition compares the prior record and writes to the same shared ledger.
    An upload-stage failure leaves a blocking record and the local network receipt.
    """
    if zero_cost_confirmed is not True:
        raise RuntimeError("The $0 publisher has not been verified")
    if not isinstance(slot, str) or slot.partition(":")[2] not in BASE_FORMATS:
        raise ValueError("A normal buffer slot is required")
    day, _, kind = slot.partition(":")
    clock = clock or (lambda: datetime.now(timezone.utc))
    when = planned_slot_time(slot)
    if candidate.get("format") != kind or not local_candidate(candidate):
        raise ValueError("No reviewed media matches this release slot")
    if not publisher.channel_id:
        raise ValueError("An expected YouTube channel is required")

    def lead():
        now = clock()
        if now.tzinfo is None or when - now < MINIMUM_LEAD:
            raise RuntimeError("Too close to schedule ahead")
        return now

    now = lead()
    workdir = Path(workdir)
    if not workdir.is_dir():
        raise ValueError("An isolated run artifact directory is required")
    upload_receipt, attempt = workdir / "buffer-upload.json", workdir / "buffer-schedule.json"
    if upload_receipt.exists() or attempt.exists():
        raise RuntimeError("Prior attempt found: reconcile rather than reuse artifacts")
    base = {"slot": slot, "day": day, "format": kind, "content_key": candidate["content_key"],
            "media_sha256": candidate["sha256"], "channel_id": publisher.channel_id, "publish_at": iso(when),
            "state": "reserved"}
    ledger.admit(base, now)
    publisher.preflight()
    ledger.reserve(base, now=lead())
    lead()
    metadata = deepcopy(candidate["metadata"])
    metadata["snippet"]["description"] = (metadata["snippet"].get("description", "")
        + f"\n\nAuto Shorts release: {slot}/{base['content_key']}")
    if not local_candidate(candidate):
        raise ValueError("Media changed after preflight")
    publisher.publish(Path(candidate["media_path"]), metadata, upload_receipt)
    r = json.loads(upload_receipt.read_text())
    video_id = r.get("video_id", "")
    audience = metadata["status"]["selfDeclaredMadeForKids"]
    if (r.get("state") != "verified" or r.get("privacyStatus") != "private"
            or r.get("containsSyntheticMedia") is not True or r.get("selfDeclaredMadeForKids") is not audience
            or not re.fullmatch(r"[A-Za-z0-9_-]{11}", str(video_id)) or r.get("publishAt") is not None):
        raise RuntimeError("No verified first private upload receipt")
    private = {**base, "state": "private_verified", "video_id": video_id, "never_published": True,
               "made_for_kids": audience, "disclosure_verified": True}
    ledger.transition(base, private)
    # Persist the intent before the schedule PUT. If a network write succeeds
    # but the final CAS fails, this state still blocks cron and can be read back.
    held = {**private, "state": "schedule_attempted"}
    ledger.transition(private, held)
    confirmed = schedule_existing(publisher, private, attempt, zero_cost_confirmed=True, clock=clock)
    scheduled = {**held, **confirmed}
    ledger.transition(held, scheduled)
    return scheduled


def verify_due(ledger, publisher, record, *, zero_cost_confirmed=False, clock=None):
    """Reconcile the existing ID only. No write to YouTube and no new upload."""
    observed = observe_due_public(publisher, record, zero_cost_confirmed=zero_cost_confirmed, clock=clock)
    if observed != record:
        ledger.transition(record, observed)
    return observed
