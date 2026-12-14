import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from town_story_gate import BEATS, CRITERIA, fingerprint, review_ready


class TownStoryGateTest(unittest.TestCase):
    def setUp(self):
        self.story = {
            "title": "A Colony In Every Pocket", "description": "A pocket holds tiny strangers.",
            "hero": "orange jacket", "full_story": "An original draft.",
            "scenes": [{"line": "The last boat left", "image_prompt": "street a ship sails"}],
        }

    def approve(self):
        self.story["town_review"] = {
            "story_sha256": fingerprint(self.story),
            "scores": {k: 4 for k in CRITERIA},
            "beats": {k: f"This is evidence for {k}" for k in BEATS},
            "render_run": "https://github.com/yusuffraht-hue/auto-shorts/actions/runs/123",
            "visual_evidence": {
                "hook": {"second": .2, "observed": "The boat is visibly leaving."},
                "action": {"second": 12, "observed": "The character waves a flag."},
                "ending": {"second": 21, "observed": "The boat comes back."},
            },
        }

    def test_requires_review_and_all_scores(self):
        self.assertFalse(review_ready(self.story))
        self.approve()
        self.assertTrue(review_ready(self.story))
        self.story["town_review"]["scores"]["payoff"] = 3
        self.assertFalse(review_ready(self.story))

    def test_any_change_to_source_invalidates_review(self):
        self.approve()
        revised = copy.deepcopy(self.story)
        revised["scenes"][0]["line"] += " already"
        self.assertFalse(review_ready(revised))

    def test_review_requires_our_run_and_ordered_visual_checks(self):
        self.approve()
        self.story["town_review"]["render_run"] = "https://github.com/another/repo/actions/runs/123"
        self.assertFalse(review_ready(self.story))
        self.approve()
        self.story["town_review"]["visual_evidence"]["hook"]["second"] = 1.1
        self.assertFalse(review_ready(self.story))
        self.approve()
        self.story["town_review"]["visual_evidence"]["ending"]["second"] = 9
        self.assertFalse(review_ready(self.story))

    def test_malformed_review_url_does_not_block_next_reserve_story(self):
        import generate

        self.approve()
        self.story["town_review"]["render_sha256"] = generate.town_prepared_fingerprint(self.story)
        bad = copy.deepcopy(self.story)
        bad["title"] = "A Weather Balloon in Every Pocket"
        bad["town_review"]["story_sha256"] = fingerprint(bad)
        self.assertTrue(review_ready(bad))
        bad["town_review"]["render_run"] = (
            "https://[github.com/yusuffraht-hue/auto-shorts/actions/runs/123"
        )
        hist = {"episodes": []}
        meta = {"kind": "town", "series": "town"}

        def accept(meta, story, history, report):
            history["episodes"].append({"title": story["title"]})
            return story

        with (patch.dict("os.environ", {"ORIGINAL_FORMAT": "town",
                                        "EDITORIAL_RESERVE_ONLY": "1"}, clear=True),
              patch.object(Path, "read_text", return_value=json.dumps({"town": [bad, self.story]})),
              patch.object(generate.shorts_release, "production_records", return_value=[]),
              patch.object(generate.quality, "check", return_value={"passed": True}) as quality_check,
              patch.object(generate, "accepted_script", side_effect=accept)):
            result = generate.reserve_script(hist, meta)

        self.assertEqual(result, self.story)
        quality_check.assert_called_once()
        self.assertEqual(quality_check.call_args.args[0]["title"], self.story["title"])
        self.assertEqual(hist["episodes"], [
            {"title": self.story["title"], "reserve_id": self.story["title"]},
        ])

    def test_stale_prepared_digest_skips_without_consuming_history(self):
        import generate

        self.story["scenes"][0]["line"] = "The bell rang — then it stopped."
        self.approve()
        hist = {"episodes": []}
        meta = generate.series.build("town", hist)
        stale = copy.deepcopy(self.story)
        stale["title"] = "The Stale Bell"
        stale["town_review"]["story_sha256"] = fingerprint(stale)
        stale["town_review"]["render_sha256"] = generate.town_prepared_fingerprint(
            {**stale, "voice": meta["voice"], "style": meta["style"]})
        prepared = generate.accepted_script(meta, copy.deepcopy(self.story), copy.deepcopy(hist), {"passed": True})
        self.assertNotEqual(prepared["scenes"][0]["line"], self.story["scenes"][0]["line"])
        expected = generate.town_prepared_fingerprint(prepared)
        self.assertEqual(expected, generate.town_prepared_fingerprint({**prepared, "description": "Upload only"}))
        with patch("shots.plan", return_value={"shots": [{"action": "different"}]}):
            self.assertNotEqual(expected, generate.town_prepared_fingerprint(prepared))
        self.story["town_review"]["render_sha256"] = expected

        with (patch.dict("os.environ", {"ORIGINAL_FORMAT": "town",
                                        "EDITORIAL_RESERVE_ONLY": "1"}, clear=True),
              patch.object(Path, "read_text", return_value=json.dumps({"town": [stale, self.story]})),
              patch.object(generate.shorts_release, "production_records", return_value=[]),
              patch.object(generate.quality, "check", return_value={"passed": True})):
            result = generate.reserve_script(hist, meta)

        self.assertEqual(result["title"], self.story["title"])
        self.assertEqual([e["reserve_id"] for e in hist["episodes"]], [self.story["title"]])
        self.assertEqual(hist["recent_stories"], [result["full_story"]])

    def test_unreviewed_town_preview_never_writes_upload_manifest_or_history(self):
        import generate

        self.story.update(tags=[], voice="test", quality_report={"passed": True})
        for queue in ("true", "false"):
            with self.subTest(queue=queue), tempfile.TemporaryDirectory() as tmp:
                out = Path(tmp)
                env = {"SERIES": "town", "ORIGINAL_FORMAT": "town", "EDITORIAL_RESERVE_ONLY": "1",
                       "EDITORIAL_TEST_LATEST": "1", "RENDER_CHECK": "1", "GITHUB_EVENT_NAME": "pull_request",
                       "DRY_RUN": "false", "YOUTUBE_QUEUE_ONLY": queue, "YOUTUBE_PROVIDER": "composio",
                       "SHORTS_ANIMATION": "1", "VOICE": "test"}
                def render(*args, **kwargs):
                    (out / "final.mp4").write_bytes(b"mock-render")
                    return out / "final.mp4"
                with (patch.dict("os.environ", env, clear=True),
                      patch.object(generate, "OUT", out),
                      patch.object(generate, "write_script", return_value=copy.deepcopy(self.story)),
                      patch.object(generate, "build_video", side_effect=render),
                      patch.object(generate, "upload_youtube") as upload,
                      patch("post_youtube.publisher_from_env") as publisher,
                      patch.object(generate.series, "save") as save):
                    generate.main()

                upload.assert_not_called()
                publisher.assert_not_called()
                save.assert_not_called()
                self.assertTrue((out / "final.mp4").exists())
                self.assertFalse((out / "youtube-pending.json").exists())
                report = json.loads((out / "quality-report.json").read_text())
                self.assertRegex(report["town_render_sha256"], r"^[0-9a-f]{64}$")


if __name__ == "__main__":
    unittest.main()
