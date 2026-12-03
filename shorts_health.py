"""Report missed and failed production runs without triggering a retry."""
import json
import os
from datetime import datetime, time, timedelta, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.error import URLError
from urllib.request import Request, urlopen

from posting_schedule import CALGARY, recovery_slot, scheduled_slot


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


def media_result(steps):
    if steps.get("Record verified render and quality pass") == "success":
        return "Verified", "Passed"
    render = steps.get("Render and verify media")
    if render in {"failure", "cancelled"}:
        return render.capitalize(), "Unconfirmed"
    if render == "skipped":
        return "Skipped", "—"
    return "Unconfirmed", "Unconfirmed"


def publishing_report(day, slots, runs, receipts, steps_by_run=None):
    steps_by_run = steps_by_run or {}
    rows = ["| Calgary time | Format | Workflow | Render | Quality | YouTube |",
            "|---|---|---|---|---|---|"]
    published = 0
    unresolved = False
    for slot in slots:
        kind = slot["format"]
        key = f"{day}:{kind}"
        run = runs.get(key)
        receipt = receipts.get(key)
        workflow = "No run found"
        if run:
            workflow = f"[{run['conclusion'] or run['status']}]({run['html_url']})"
        media, quality = media_result(steps_by_run.get(run.get("id"), {})) if run else ("—", "—")
        if not receipt:
            youtube = "No upload receipt"
        elif receipt.get("state") == "published" and receipt.get("video_id"):
            youtube = f"[Public upload verified](https://www.youtube.com/shorts/{receipt['video_id']})"
            published += 1
        else:
            youtube = "Upload needs reconciliation"
            unresolved = True
        rows.append(f"| {slot['time']} | {kind} | {workflow} | {media} | {quality} | {youtube} |")
    summary = f"{published} of {len(slots)} public uploads verified in the ledger."
    return "\n".join([summary, "", *rows]), not unresolved


def one_run_per_slot(day, runs):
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
        old = per_slot.get(slot["key"])
        if old is None or (old["conclusion"] != "success" and run["conclusion"] == "success"):
            per_slot[slot["key"]] = run
    return per_slot


def github_data(path):
    url = os.environ.get("GITHUB_API_URL", "https://api.github.com")
    request = Request(url + path, headers={"Authorization": f"Bearer {os.environ['GH_TOKEN']}",
                                          "Accept": "application/vnd.github+json"})
    with urlopen(request, timeout=15) as response:
        return json.load(response)


def render_steps(repo, run_id):
    try:
        data = github_data(f"/repos/{repo}/actions/runs/{run_id}/jobs")
    except (URLError, TimeoutError):
        return {}
    return {step["name"]: step["conclusion"]
            for job in data["jobs"] if job["name"] == "render" for step in job.get("steps", [])}


def main():
    day = datetime.now(CALGARY).date() - timedelta(days=1)
    start = datetime.combine(day, time.min, CALGARY).astimezone(timezone.utc)
    end = start + timedelta(days=1, hours=2) - timedelta(seconds=1)
    filters = urlencode({
        "branch": "main",
        "created": f"{start:%Y-%m-%dT%H:%M:%SZ}..{end:%Y-%m-%dT%H:%M:%SZ}",
        "per_page": 100,
    })
    repo = os.environ["GITHUB_REPOSITORY"]
    path = f"/repos/{repo}/actions/workflows/six-format-production.yml/runs"
    data = github_data(f"{path}?{filters}")
    slots = json.loads(Path("posting_schedule.json").read_text())["slots"]
    runs = one_run_per_slot(day, data["workflow_runs"])
    report, healthy = daily_report(day, len(slots), len(runs), list(runs.values()))
    receipts = {
        receipt["slot"]: receipt
        for path in Path("history/production").glob(f"{day}-*.json")
        if (receipt := json.loads(path.read_text())).get("slot")
    }
    by_id = {run["id"]: run for run in data["workflow_runs"]}
    for slot, receipt in receipts.items():
        if str(receipt.get("run_id", "")).isdigit():
            recorded_run = by_id.get(int(receipt["run_id"]))
            if recorded_run:
                runs[slot] = recorded_run
    steps = {run["id"]: render_steps(repo, run["id"]) for run in runs.values()}
    upload_report, reconciled = publishing_report(day, slots, runs, receipts, steps)
    report += f"\n\n{upload_report}"
    healthy = healthy and reconciled
    quota_path = Path("history/youtube-quota.json")
    if quota_path.exists():
        quota = json.loads(quota_path.read_text())
        detected = datetime.fromisoformat(quota["detected_at"]).astimezone(CALGARY)
        if detected.date() == day:
            resume = datetime.fromisoformat(quota["resume_at"]).astimezone(CALGARY)
            report += f"\nYouTube reported a quota error. Uploads paused until {resume:%Y-%m-%d %H:%M} Calgary time."
            healthy = False
    print(report)
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        Path(summary).write_text(report + "\n")
    return 0 if healthy else 1


if __name__ == "__main__":
    raise SystemExit(main())
