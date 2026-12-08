"""Compare-and-swap adapter for the existing production reservation ledger.

Use a temporary index and a normal fast-forward push; never change the caller's
worktree or retry after a rejected/uncertain push. No live workflow imports this.
"""
from datetime import date, datetime, timezone
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from release_buffer import BASE_FORMATS


class LedgerConflict(RuntimeError):
    """Fresh shared state must be inspected; do not retry network publishing."""


class GitBufferLedger:
    allowed = {
        "reserved": {"private_verified"},
        "private_verified": {"schedule_attempted"},
        "schedule_attempted": {"scheduled_verified", "published"},
        "scheduled_verified": {"published"},
    }

    def __init__(self, repo, *, remote="origin", ref="refs/heads/main"):
        self.repo = Path(repo)
        if not re.fullmatch(r"[A-Za-z0-9_.]+", remote) or remote.startswith("-"):
            raise ValueError("Invalid Git remote")
        if ref != "refs/heads/main":
            raise ValueError("Release reservations belong in the main ledger")
        self.remote = remote
        self.ref = ref

    def run(self, *args, data=None, env=None):
        return subprocess.run(["git", *args], cwd=self.repo, env=env, input=data,
                              text=True, capture_output=True, timeout=60, check=True).stdout.strip()

    @staticmethod
    def path(row):
        day, sep, kind = row.get("slot", "").partition(":")
        if (not sep or kind not in BASE_FORMATS or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day)
                or date.fromisoformat(day).isoformat() != day
                or row.get("format") != kind or row.get("day") != day
                or not re.fullmatch(r"title:[a-f0-9]{64}", str(row.get("content_key", "")))):
            raise ValueError("Malformed release reservation")
        return f"history/production/{day}-{kind}.json"

    def fetch(self):
        self.run("fetch", "--no-tags", self.remote, self.ref)
        return self.run("rev-parse", "FETCH_HEAD")

    def snapshot(self, base):
        paths = self.run("ls-tree", "-r", "--name-only", base, "--", "history/production").splitlines()
        return {path: json.loads(self.run("show", f"{base}:{path}")) for path in paths if path.endswith(".json")}

    def push(self, commit):
        try:
            self.run("push", self.remote, f"{commit}:{self.ref}")
        except (OSError, subprocess.SubprocessError) as error:
            raise LedgerConflict("Shared ledger changed or write was uncertain; reconcile before continuing") from error

    def record(self, base, path, row):
        with TemporaryDirectory(prefix="shorts-ledger-index-") as tmp:
            env = {**os.environ, "GIT_INDEX_FILE": str(Path(tmp) / "index")}
            self.run("read-tree", base, env=env)
            blob = self.run("hash-object", "-w", "--stdin", data=json.dumps(row, sort_keys=True, indent=2)+"\n")
            self.run("update-index", "--add", "--cacheinfo", f"100644,{blob},{path}", env=env)
            tree = self.run("write-tree", env=env)
        commit = self.run("commit-tree", tree, "-p", base, "-m",
                          f"Shorts buffer ledger: {row['state']} {row['slot']}")
        self.push(commit)

    def check_admission(self, base, row, now):
        path = self.path(row)
        if row.get("state") != "reserved" or now.tzinfo is None:
            raise ValueError("A new reservation must start reserved with an aware clock")
        quota_path = "history/youtube-quota.json"
        if self.run("ls-tree", "--name-only", base, "--", quota_path):
            try:
                quota = json.loads(self.run("show", f"{base}:{quota_path}"))
                resume = datetime.fromisoformat(quota["resume_at"])
                if quota.get("state") != "quota_exhausted" or resume.tzinfo is None:
                    raise ValueError("Malformed quota hold")
            except (AttributeError, KeyError, TypeError, ValueError) as error:
                raise LedgerConflict("Cannot interpret the current YouTube quota hold") from error
            if now < resume:
                raise LedgerConflict("YouTube quota hold is still active")
        snapshot = self.snapshot(base)
        hashes = {r.get("media_sha256") for r in snapshot.values() if r.get("media_sha256")}
        if (path in snapshot or any(r.get("slot") == row["slot"] or r.get("content_key") == row["content_key"]
                                  for r in snapshot.values()) or row.get("media_sha256") in hashes):
            raise LedgerConflict("Duplicate slot, story or media; reconcile before retrying")
        return path

    def admit(self, row, now):
        """Read shared state before calling the provider. Reserve still repeats both checks."""
        self.check_admission(self.fetch(), row, now)

    def reserve(self, row, *, now=None):
        base = self.fetch()
        path = self.check_admission(base, row, now or datetime.now(timezone.utc))
        self.record(base, path, row)

    def transition(self, before, after):
        path = self.path(before)
        if (self.path(after) != path or before.get("content_key") != after.get("content_key")
                or before.get("media_sha256") != after.get("media_sha256")
                or before.get("channel_id") != after.get("channel_id")
                or before.get("publish_at") != after.get("publish_at")
                or (before.get("video_id") and before.get("video_id") != after.get("video_id"))
                or after.get("state") not in self.allowed.get(before.get("state"), set())):
            raise ValueError("Unsafe reservation transition")
        base = self.fetch()
        snapshot = self.snapshot(base)
        if snapshot.get(path) != before:
            raise LedgerConflict("The reservation has changed; reconcile before continuing")
        if after.get("video_id") and any(r.get("video_id") == after["video_id"]
                                        for name, r in snapshot.items() if name != path):
            raise LedgerConflict("A different slot already names the same video")
        self.record(base, path, after)
