import copy
import json
import unittest
from pathlib import Path
from unittest.mock import patch

import generate
import quality
import shots
import town_story_gate


class TownDreamEndingTest(unittest.TestCase):
    def setUp(self):
        self.title = "The World My Sister Picked"
        reserve = json.loads(Path(generate.__file__).with_name("editorial_reserve.json").read_text())
        same_title = [s for s in reserve["town"] if s["title"] == self.title]
        self.assertEqual(len(same_title), 1)
        self.story = same_title[0]
        self.history = {"episodes": [], "works": {}, "log": {}}
        self.environment = {"SHORTS_ANIMATION": "1", "EDITORIAL_RESERVE_ONLY": "1", "ORIGINAL_FORMAT": "town"}

    def test_exact_revised_script_has_a_paid_off_choice_and_a_fresh_review(self):
        self.assertTrue(quality.check(self.story)["passed"])
        self.assertTrue(town_story_gate.review_ready(self.story))
        self.assertEqual(self.story["town_review"]["render_run"],
                         "https://github.com/yusuffraht-hue/auto-shorts/actions/runs/47996298436")
        for seed in (1, 50):
            plan = shots.plan(self.story, seed, animation=True)["shots"]
            shots.verify_visual_requirements(self.story, plan)
            self.assertEqual([s["effect"] for s in plan[-3:]],
                             ["return_door_dawn", "return_door_release", "dream_return_ending"])
            self.assertEqual(plan[-2]["partner"], plan[-1]["lead"])
            self.assertEqual(plan[-1]["lead"], "sister")

    def test_unsupported_action_or_missing_character_is_rejected(self):
        for index, fields in [(7, {"image_prompt": "Dock people stand beside the water"}),
                               (8, {"visual_cast": ["hero"]}), (9, {"visual_cast": ["hero","sister"]})]:
            with self.subTest(index=index):
                story = copy.deepcopy(self.story)
                story["scenes"][index].update(fields)
                with self.assertRaises(ValueError):
                    shots.verify_visual_requirements(story, shots.plan(story, animation=True)["shots"])

    def test_named_preview_selects_exact_revision_and_cannot_force_live_selection(self):
        with patch.dict("os.environ", {**self.environment, "RENDER_CHECK": "1",
                                       "EDITORIAL_TEST_LATEST": "1", "EDITORIAL_PREVIEW_TITLE": self.title}):
            draft = generate.write_script(copy.deepcopy(self.history))
            self.assertEqual(draft["title"], self.title)
            self.assertEqual(draft["scenes"][-1]["line"], "She woke up. The door locked.")
        with patch.dict("os.environ", {**self.environment, "RENDER_CHECK": "0",
                                       "EDITORIAL_TEST_LATEST": "1", "EDITORIAL_PREVIEW_TITLE": "I Traded My Way Home"}), \
             patch("shorts_release.production_records", return_value=[]):
            self.assertEqual(generate.write_script(copy.deepcopy(self.history))["title"], self.title)

    def test_unknown_named_preview_does_not_render_another_story(self):
        with patch.dict("os.environ", {**self.environment, "RENDER_CHECK": "1",
                                       "EDITORIAL_TEST_LATEST": "1", "EDITORIAL_PREVIEW_TITLE": "Missing"}):
            with self.assertRaises(generate.NoEditorialReserve):
                generate.write_script(copy.deepcopy(self.history))
