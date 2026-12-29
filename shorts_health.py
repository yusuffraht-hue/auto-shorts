"""Report missed and failed production runs without triggering a retry."""
import json
import os
from datetime import datetime, time, timedelta, timezone
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from posting_schedule import CALGARY, SCHEDULED_WINDOW, recovery_slot, scheduled_slot


def daily_report(day, expected, total, runs):
    lines = [
        f"## Auto Shorts health — {day.isoformat()}",
        f"{total} of {expected} scheduled runs started.",
    ]
    if total != expected:
        lines.append("The number of runs differs from the scheduled slots.")
    unsuccessful = [run for run in runs if run["conclusion"] != "success"]
    for run in unsuccessful:
        result = run["conclusion"] or run["status"]
        lines.append(f"- [Run {run['id']}]({run['html_url']}) — {result}")
    if unsuccessful or total != expected:
        lines.append("Check the publishing receipt and YouTube Studio before any retry.")
    else:
        lines.append("Every scheduled slot had a successful workflow run.")
    return "\n".join(lines), total == expected and not unsuccessful


def publishing_report(day, slots, runs, receipts, expected_skips=()):
    rows = ["| Calgary time | Format | Workflow | YouTube |", "|---|---|---|---|"]
    published = skipped = 0
    for slot in slots:
        kind = slot["format"]
        key = f"{day}:{kind}"
        run = runs.get(key)
        receipt = receipts.get(key)
        workflow = "No run found"
        if run:
            workflow = f"[{run['conclusion'] or run['status']}]({run['html_url']})"
        if not receipt:
            if kind == "showcase" and key in expected_skips and run and run["conclusion"] == "success":
                youtube = "Expected skip: no new eligible release"
                skipped += 1
            else:
                youtube = "No upload receipt"
        elif receipt.get("state") == "published" and receipt.get("video_id"):
            youtube = f"[Public upload verified](https://www.youtube.com/shorts/{receipt['video_id']})"
            published += 1
        else:
            youtube = "Upload needs reconciliation"
        rows.append(f"| {slot['time']} | {kind} | {workflow} | {youtube} |")
    summary = f"{published} of {len(slots)} public uploads verified in the ledger."
    if skipped:
        summary += f" {skipped} expected Showcase skip."
    complete = published + skipped == len(slots)
    if not complete:
        rows.extend(["", "A successful run does not prove an upload. Check the receipt and YouTube Studio before any retry."])
    return "\n".join([summary, "", *rows]), complete


def one_run_per_slot(day, runs, receipts=None):
    receipts = receipts or {}
    per_slot = {}
    for run in runs:
        if not run["display_title"].startswith("Short "):
            continue
        trigger = run["display_title"].removeprefix("Short ")
        try:
            started = datetime.fromisoformat(run["created_at"])
            if run.get("event") == "workflow_dispatch":
                slot = recovery_slot(trigger, started)
            else:
                slot = scheduled_slot(trigger, started)
        except ValueError:
            continue
        if not slot["key"].startswith(day.isoformat() + ":"):
            continue
        key = slot["key"]
        old = per_slot.get(key)
        ledger_run = receipts.get(key, {}).get("run_id")

        def rank(candidate):
            return (ledger_run is not None and str(candidate.get("id")) == str(ledger_run),
                    candidate["conclusion"] == "success")

        if old is None or rank(run) > rank(old):
            per_slot[key] = run
    return per_slot


def run_lookup_window(day, slots):
    start = datetime.combine(day, time.min, CALGARY).astimezone(timezone.utc)
    last_slot = max(time.fromisoformat(slot["time"]) for slot in slots)
    end = datetime.combine(day, last_slot, CALGARY) + SCHEDULED_WINDOW - timedelta(seconds=1)
    return start, end.astimezone(timezone.utc)


SHOWCASE_SKIP_STEP = "Record no eligible Showcase release"


def has_expected_showcase_skip(jobs):
    """Only a successful explicit render outcome, never a failed publish."""
    if any(job.get("name") == "publish" and job.get("conclusion") not in ("skipped", None)
           for job in jobs):
        return False
    return any(
        job.get("name") == "render" and job.get("conclusion") == "success"
        and any(step.get("name") == SHOWCASE_SKIP_STEP and step.get("conclusion") == "success"
                for step in job.get("steps", []))
        for job in jobs
    )


def github_json(path):
    base = os.environ.get("GITHUB_API_URL", "https://api.github.com")
    request = Request(f"{base}{path}",
                      headers={"Authorization": f"Bearer {os.environ['GH_TOKEN']}",
                               "Accept": "application/vnd.github+json"})
    with urlopen(request, timeout=20) as response:
        return json.load(response)


def expected_showcase_skips(day, runs, receipts, repo):
    key = f"{day}:showcase"
    run = runs.get(key)
    if not run or run.get("conclusion") != "success" or key in receipts:
        return set()
    run_id = int(run["id"])
    try:
        data = github_json(f"/repos/{repo}/actions/runs/{run_id}/jobs")
    except (URLError, TimeoutError, ValueError) as error:
        print(f"Unable to verify expected Showcase skip: {type(error).__name__}")
        return set()
    return {key} if has_expected_showcase_skip(data.get("jobs", [])) else set()


def main():
    now = datetime.now(CALGARY)
    day = now.date() - timedelta(days=1)
    slots = json.loads(Path("posting_schedule.json").read_text())["slots"]
    start, end = run_lookup_window(day, slots)
    filters = urlencode({
        "branch": "main",
        "created": f"{start:%Y-%m-%dT%H:%M:%SZ}..{end:%Y-%m-%dT%H:%M:%SZ}",
        "per_page": 100,
    })
    repo = os.environ["GITHUB_REPOSITORY"]
    path = f"/repos/{repo}/actions/workflows/six-format-production.yml/runs"
    data = github_json(f"{path}?{filters}")
    receipts = {
        receipt["slot"]: receipt
        for path in Path("history/production").glob(f"{day}-*.json")
        if (receipt := json.loads(path.read_text())).get("slot")
    }
    runs = one_run_per_slot(day, data["workflow_runs"], receipts)
    report, workflow_healthy = daily_report(day, len(slots), len(runs), list(runs.values()))
    skips = expected_showcase_skips(day, runs, receipts, repo)
    upload_report, all_accounted = publishing_report(day, slots, runs, receipts, skips)
    report += f"\n\n{upload_report}"
    healthy = workflow_healthy and all_accounted
    quota_path = Path("history/youtube-quota.json")
    if quota_path.exists():
        quota = json.loads(quota_path.read_text())
        detected = datetime.fromisoformat(quota["detected_at"]).astimezone(CALGARY)
        resume = datetime.fromisoformat(quota["resume_at"]).astimezone(CALGARY)
        if detected.date() == day or detected.date() < day <= resume.date():
            state = "are paused" if now < resume else "were paused"
            report += f"\nYouTube reported a quota error. Uploads {state} until {resume:%Y-%m-%d %H:%M} Calgary time."
            if detected.date() == day:
                healthy = False
    print(report)
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        Path(summary).write_text(report + "\n")
    return 0 if healthy else 1


if __name__ == "__main__":
    raise SystemExit(main())
