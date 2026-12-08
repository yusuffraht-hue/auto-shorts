from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest
from unittest.mock import patch

from buffer_git_ledger import GitBufferLedger, LedgerConflict


class GitBufferLedgerTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.repo = root / "repo"
        self.other = root / "other"
        self.remote = root / "remote.git"
        self.git(root, "init", "--bare", "--initial-branch=main", str(self.remote))
        self.git(root, "clone", str(self.remote), str(self.repo))
        self.author(self.repo)
        (self.repo / "sentinel.txt").write_text("existing checkout\n")
        self.git(self.repo, "add", ".")
        self.git(self.repo, "commit", "-m", "initial")
        self.git(self.repo, "push", "origin", "main")
        self.git(root, "clone", str(self.remote), str(self.other))
        self.author(self.other)
        self.record = {"slot": "2026-12-10:world", "day": "2026-12-10", "format": "world",
                       "content_key": "title:"+"a"*64, "channel_id": "channel",
                       "media_sha256": "b"*64, "publish_at": "2026-12-10T14:00:00Z", "state": "reserved"}

    @staticmethod
    def git(cwd, *parts):
        return subprocess.check_output(["git", *parts], cwd=cwd, stderr=subprocess.STDOUT, text=True).strip()

    def author(self, cwd):
        self.git(cwd, "config", "user.email", "local-test@example.invalid")
        self.git(cwd, "config", "user.name", "Local Test")

    def test_two_clones_same_base_only_one_cas_can_win(self):
        b = Barrier(2, timeout=10)
        push = GitBufferLedger.push

        def race(ledger, commit):
            b.wait()
            push(ledger, commit)

        def reserve(repo):
            try:
                GitBufferLedger(repo).reserve(self.record)
                return "won"
            except LedgerConflict:
                return "held"

        branch_heads = [self.git(p, "rev-parse", "HEAD") for p in (self.repo, self.other)]
        with patch.object(GitBufferLedger, "push", race), ThreadPoolExecutor(max_workers=2) as executor:
            result = list(executor.map(reserve, (self.repo, self.other)))
        self.assertCountEqual(result, ["won", "held"])
        for i, repo in enumerate((self.repo, self.other)):
            self.assertEqual(self.git(repo, "rev-parse", "HEAD"), branch_heads[i])
            self.assertEqual(self.git(repo, "status", "--porcelain"), "")
        ledger = GitBufferLedger(self.repo)
        self.assertEqual(list(ledger.snapshot(ledger.fetch()).values()), [self.record])

    def test_stale_transition_and_cross_slot_duplicate_are_blocked(self):
        a, b = GitBufferLedger(self.repo), GitBufferLedger(self.other)
        a.reserve(self.record)
        second = {**self.record, "slot": "2026-12-11:world", "day": "2026-12-11"}
        with self.assertRaises(LedgerConflict):
            b.reserve(second)
        private = {**self.record, "state": "private_verified", "video_id": "abcdefghijk"}
        a.transition(self.record, private)
        with self.assertRaises(LedgerConflict):
            b.transition(self.record, private)
        with self.assertRaises(ValueError):
            b.transition(private, {**private, "state": "published"})
        with self.assertRaises(ValueError):
            b.transition(private, {**private,"video_id":"abcdefghijl","state":"schedule_attempted"})
        self.assertEqual(a.snapshot(a.fetch())[a.path(private)], private)


if __name__ == "__main__":
    unittest.main()
