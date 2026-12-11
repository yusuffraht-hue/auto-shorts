import copy
import unittest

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
            "scores": {k: 5 for k in CRITERIA},
            "render_sha256": "a"*64,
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
        self.story["town_review"]["scores"]["payoff"] = 4
        self.assertFalse(review_ready(self.story))

    def test_any_change_to_source_invalidates_review(self):
        self.approve()
        revised = copy.deepcopy(self.story)
        revised["scenes"][0]["line"] += " already"
        self.assertFalse(review_ready(revised))

    def test_cast_changes_invalidate_review(self):
        self.story["story_cast"] = {"friend": "yellow jacket and blue pants"}
        self.approve()
        self.assertTrue(review_ready(self.story))
        self.story["story_cast"]["friend"] = "green shirt and orange pants"
        self.assertFalse(review_ready(self.story))

    def test_exact_render_digest_is_required(self):
        self.approve()
        self.story["town_review"]["render_sha256"] = "incorrect"
        self.assertFalse(review_ready(self.story))

    def test_invalid_render_url_fails_closed_instead_of_throwing(self):
        self.approve()
        self.story["town_review"]["render_run"] = "https://[invalid"
        self.assertFalse(review_ready(self.story))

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


if __name__ == "__main__":
    unittest.main()
