"""Read-only planner for a two-day YouTube buffer. Never calls any publisher."""
import argparse
import hashlib
import json
import re
import subprocess
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from posting_schedule import planned_slot_time
from shorts_release import identity, verify_media


BASE_FORMATS = ("world", "kingdom", "town", "mystery")
MINIMUM_LEAD = timedelta(hours=12)
_ID = re.compile(r"[A-Za-z0-9_-]{11}")
_SHA = re.compile(r"[a-f0-9]{64}")


def iso(value):
    return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def same_instant(text, target):
    try:
        value = datetime.fromisoformat(text.replace("Z", "+00:00"))
        return value.tzinfo is not None and value == target
    except (AttributeError, ValueError, OverflowError):
        return False


def media_hash(path):
    with Path(path).open("rb") as video:
        return hashlib.file_digest(video, "sha256").hexdigest()


def local_candidate(row):
    """Require an exact rendered file and a separate positive editorial review.

    This preflight does not prove YouTube processing or authorize uploads.
    """
    if (
        row.get("format") not in BASE_FORMATS
        or row.get("quality_passed") is not True
        or row.get("editorial_approved") is not True
        or not _SHA.fullmatch(str(row.get("sha256", "")))
    ):
        return False
    metadata = row.get("metadata")
    try:
        snippet = metadata["snippet"]
        status = metadata["status"]
        if not isinstance(snippet["title"], str) or not snippet["title"].strip():
            return False
        if status["privacyStatus"] != "private" or status.get("publishAt") is not None:
            return False
        if status.get("containsSyntheticMedia") is not True or type(status.get("selfDeclaredMadeForKids")) is not bool:
            return False
        if row.get("content_key") != identity({"metadata": metadata}):
            return False
        if media_hash(row["media_path"]) != row["sha256"]:
            return False
        verify_media(Path(row["media_path"]), write_report=False)
        return True
    except (KeyError, TypeError, OSError, ValueError, subprocess.SubprocessError):
        return False


def host_confirmed(record, when, expected_channel):
    """Count only the expected, processed private video with confirmed schedule."""
    return bool(
        expected_channel
        and record.get("state") == "scheduled_verified"
        and _ID.fullmatch(str(record.get("video_id", "")))
        and record.get("channel_id") == expected_channel
        and record.get("privacy_status") == "private"
        and record.get("processed") is True
        and same_instant(record.get("publish_at"), when)
    )


def build(start, now, records, candidates, *, channel_id=None):
    if not isinstance(start, date) or isinstance(start, datetime):
        raise ValueError("A calendar start date is required")
    if now.tzinfo is None:
        raise ValueError("A timezone-aware clock is required")
    all_keys = {r.get("content_key") for r in records if r.get("content_key")}
    keys = Counter(r.get("content_key") for r in candidates if r.get("content_key"))
    video_ids = Counter(r.get("video_id") for r in records if r.get("video_id"))
    hashes = Counter(r.get("sha256") for r in candidates if r.get("sha256"))
    used_hashes = {r.get("media_sha256") for r in records if r.get("media_sha256")}
    available = {
        row["content_key"]: row for row in candidates
        if local_candidate(row) and keys[row["content_key"]] == 1
        and hashes[row["sha256"]] == 1 and row["sha256"] not in used_hashes
        and row["content_key"] not in all_keys
    }
    results = []
    for offset in range(2):
        day = start + timedelta(days=offset)
        for kind in BASE_FORMATS:
            key = f"{day}:{kind}"
            when = planned_slot_time(key)
            found = [r for r in records if r.get("slot") == key]
            state, detail = "missing_reviewed_media", {}
            if found:
                row = found[0]
                video_id = row.get("video_id", "")
                if len(found) != 1 or video_ids[video_id] > 1:
                    state = "needs_reconciliation"
                elif row.get("state") == "published" and _ID.fullmatch(str(video_id)):
                    state, detail = "published_receipt", {"video_id": video_id}
                elif host_confirmed(row, when, channel_id) and when > now:
                    state, detail = "scheduled_verified", {"video_id": video_id}
                else:
                    state = "needs_reconciliation"
            elif when <= now:
                state = "expired_no_action"
            elif when - now < MINIMUM_LEAD:
                state = "too_close_for_ahead_schedule"
            else:
                title = next((k for k, row in available.items() if row["format"] == kind), None)
                if title:
                    row = available.pop(title)
                    state = "local_ready_not_scheduled"
                    detail = {"content_key": title, "title": row["metadata"]["snippet"]["title"]}
            results.append({"slot": key, "publish_at": iso(when), "state": state, **detail})
    return {"mode": "read_only", "slots": results, "counts": dict(Counter(r["state"] for r in results))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", required=True, type=date.fromisoformat, help="first Alberta posting day")
    parser.add_argument("--now", type=datetime.fromisoformat)
    parser.add_argument("--channel-id")
    parser.add_argument("--candidates", type=Path, help="JSON list of approved and rendered local videos")
    parser.add_argument("--ledger", type=Path, default=Path("history/production"))
    args = parser.parse_args()
    rows = [json.loads(path.read_text()) for path in sorted(args.ledger.glob("*.json"))]
    candidates = json.loads(args.candidates.read_text()) if args.candidates else []
    print(json.dumps(build(args.start, args.now or datetime.now(timezone.utc), rows, candidates,
                           channel_id=args.channel_id), indent=2))


if __name__ == "__main__":
    main()
