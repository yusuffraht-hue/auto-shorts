import copy
import json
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


if __name__ == "__main__":
    unittest.main()
