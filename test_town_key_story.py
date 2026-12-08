import copy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import generate
import quality
import shots
import town_story_gate


class TownKeyStoryTests(unittest.TestCase):
    def setUp(self):
        reserve = json.loads(Path(generate.__file__).with_name("editorial_reserve.json").read_text())
        self.story = next(s for s in reserve["town"] if s["title"] == "I Traded My Way Home")

    def test_candidate_checks_and_shot_order(self):
        self.assertTrue(quality.check(self.story)["passed"])
        self.assertFalse(town_story_gate.review_ready(self.story))
        for seed in (1, 27):
            plan = shots.plan(self.story, seed=seed, animation=True)["shots"]
            shots.verify_visual_requirements(self.story, plan)
            self.assertEqual([s["effect"] for s in plan], [
                "gate_rattle", "empty_key_hook", "tomorrow_label", "trade_wait", "gold_key_palm",
                "key_swap", "key_paid", "key_through_gate", "tagged_key_open", "home_locked_out",
            ])
            self.assertTrue(all(s["time"] == "day" for s in plan[:-1]))
            self.assertEqual(plan[-1]["time"], "night")
            self.assertEqual(plan[0]["lead"], plan[7]["partner"])
            self.assertEqual(plan[7]["partner"], plan[8]["lead"])

    def test_unmatched_action_or_cast_cannot_pass_the_storyboard(self):
        examples = (
            (0, "Library Imani looks at the closed gate bars from across the hall", None),
            (5, "Library red key slides in as the gold key rolls out", None),
            (7, "Library Salma passes the red-tagged key through closed gate bars to Imani", ["salma"]),
            (8, "Library Imani holds the red-tagged key next to gate", None),
            (9, "House Salma stands next to the bright window", None),
        )
        for index, prompt, cast in examples:
            with self.subTest(index=index):
                story = copy.deepcopy(self.story)
                story["scenes"][index]["image_prompt"] = prompt
                if cast is not None:
                    story["scenes"][index]["visual_cast"] = cast
                with self.assertRaises(ValueError):
                    shots.verify_visual_requirements(story, shots.plan(story, animation=True)["shots"])

    def test_candidate_selected_only_for_render_preview(self):
        hist = {"episodes": [], "works": {}, "log": {}}
        common = {"SHORTS_ANIMATION": "1", "EDITORIAL_RESERVE_ONLY": "1", "ORIGINAL_FORMAT": "town"}
        with patch.dict("os.environ", {**common, "RENDER_CHECK": "1", "EDITORIAL_TEST_LATEST": "1"}):
            self.assertEqual(generate.write_script(copy.deepcopy(hist))["title"], self.story["title"])
        with patch.dict("os.environ", {**common, "RENDER_CHECK": "0", "EDITORIAL_TEST_LATEST": "0"}), \
             patch("shorts_release.production_records", return_value=[]):
            with self.assertRaises(generate.NoEditorialReserve):
                generate.write_script(copy.deepcopy(hist))


if __name__ == "__main__":
    unittest.main()
