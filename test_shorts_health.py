from datetime import date, datetime, timezone
import unittest

from shorts_health import daily_report, one_run_per_slot, publishing_report, run_lookup_window


class ShortsHealthTests(unittest.TestCase):
    def test_missing_run_fails_daily_check(self):
        report, ok = daily_report(date(2026, 11, 26), 6, 5, [])
        self.assertFalse(ok)
        self.assertIn("5 of 6", report)

    def test_failed_run_is_linked(self):
        report, ok = daily_report(date(2026, 11, 26), 1, 1, [{
            "id": 42, "html_url": "https://github.com/example/repo/actions/runs/42",
            "conclusion": "failure", "status": "completed",
        }])
        self.assertFalse(ok)
        self.assertIn("runs/42", report)

    def test_successful_run_passes(self):
        _, ok = daily_report(date(2026, 11, 26), 1, 1, [{"conclusion": "success"}])
        self.assertTrue(ok)

    def test_report_distinguishes_workflow_results_from_public_uploads(self):
        day = date(2026, 11, 30)
        slots = [
            {"format": "world", "time": "08:00"},
            {"format": "kingdom", "time": "10:00"},
            {"format": "showcase", "time": "20:00"},
            {"format": "trending", "time": "21:00"},
        ]
        run = {"conclusion": "success", "html_url": "https://github.com/example/repo/actions/runs/42"}
        runs = {f"{day}:kingdom": run, f"{day}:showcase": run}
        receipts = {
            f"{day}:world": {"state": "needs_reconciliation", "video_id": "pending-id"},
            f"{day}:kingdom": {"state": "published", "video_id": "public-id"},
        }

        report, reconciled = publishing_report(day, slots, runs, receipts)

        self.assertFalse(reconciled)
        self.assertIn("1 of 4 public uploads verified", report)
        self.assertIn("| 08:00 | world | No run found | Upload needs reconciliation |", report)
        self.assertIn("https://www.youtube.com/shorts/public-id", report)
        self.assertNotIn("pending-id", report)
        self.assertIn("| 20:00 | showcase | [success]", report)
        self.assertIn("| 21:00 | trending | No run found | No upload receipt |", report)

    def test_a_green_job_without_receipt_is_not_healthy(self):
        day = date(2026, 12, 6)
        slots = [{"format": "kingdom", "time": "10:00"}]
        runs = {f"{day}:kingdom": {"conclusion": "success", "html_url": "https://example.org/run"}}
        self.assertFalse(publishing_report(day, slots, runs, {})[1])
        receipt = {"state": "published", "video_id": "verified-id"}
        self.assertTrue(publishing_report(day, slots, runs, {f"{day}:kingdom": receipt})[1])

    def test_query_includes_late_evening_slots_after_utc_midnight(self):
        day = date(2026, 12, 6)
        start, end = run_lookup_window(day, [{"time": "21:00"}])
        self.assertEqual(start, datetime(2026, 12, 6, 6, tzinfo=timezone.utc))
        self.assertEqual(end, datetime(2026, 12, 7, 14, 59, 59, tzinfo=timezone.utc))

    def test_receipt_run_is_not_hidden_by_successful_backup(self):
        day = date(2026, 12, 6)
        primary = {"id": 42, "display_title": "Short 0 14 * * *",
                   "created_at": "2026-12-06T14:06:00Z", "conclusion": "failure"}
        backup = {"id": 43, "display_title": "Short 19 14 * * *",
                  "created_at": "2026-12-06T14:21:00Z", "conclusion": "success"}
        key = f"{day}:world"
        result = one_run_per_slot(day, [backup, primary], {key: {"run_id": "42"}})
        self.assertEqual(result, {key: primary})

    def test_primary_and_backup_count_as_one_slot(self):
        runs = [
            {"display_title": "Short 0 14 * * *", "created_at": "2026-11-26T14:06:00Z", "conclusion": "failure"},
            {"display_title": "Short 19 14 * * *", "created_at": "2026-11-26T14:21:00Z", "conclusion": "success"},
            {"display_title": "Short 19 0 * * *", "created_at": "2026-11-27T00:26:00Z", "conclusion": "success"},
        ]
        runs.extend([
            {"display_title": "Short 2026-11-26:showcase", "created_at": "2026-11-27T02:45:00Z",
             "event": "workflow_dispatch", "conclusion": "success"},
            {"display_title": "Short world", "created_at": "2026-11-26T14:40:00Z",
             "event": "workflow_dispatch", "conclusion": "success"},
        ])
        self.assertEqual(one_run_per_slot(date(2026, 11, 26), runs),
                         {"2026-11-26:world": runs[1], "2026-11-26:analysis": runs[2],
                          "2026-11-26:showcase": runs[3]})
