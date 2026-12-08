import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch

import generate
import shots


def library_story():
    return json.loads(Path(__file__).with_name("editorial_reserve.json").read_text())["town"][0]


class VisualRequirementTests(unittest.TestCase):
    def test_library_declares_and_plans_the_opening_middle_and_payoff(self):
        story = library_story()
        plan = shots.plan(story, animation=True)["shots"]
        shots.verify_visual_requirements(story, plan)
        self.assertEqual([plan[i]["effect"] for i in (0, 4, 6, 9)],
                         ["return_slide", "cart_tape", "arrow_correct", "card_reveal"])

    def test_generic_final_shot_is_rejected_before_narration_or_render(self):
        story = library_story()
        story["scenes"][-1]["image_prompt"] = "library a quiet child standing beside tall shelves"
        with (patch.object(generate, "scene_audio") as narration,
              patch.object(generate, "animate_town") as renderer):
            with self.assertRaisesRegex(ValueError, r"Scene 10: expected effect=card_reveal"):
                generate.build_video(story, animate=True)
            narration.assert_not_called()
            renderer.assert_not_called()

    def test_required_animation_failure_never_falls_back_to_blender_stills(self):
        story = library_story()
        with (patch.object(generate, "scene_audio", return_value=(Path("test.wav"), 2.0, [])),
              patch.object(generate, "animate_town", side_effect=OSError("missing renderer")),
              patch.object(generate, "blender_stills") as fallback,
              patch.dict(os.environ, {"RENDER_CHECK": "0"})):
            with self.assertRaisesRegex(OSError, "missing renderer"):
                generate.build_video(story, animate=True)
            fallback.assert_not_called()

    def test_reserve_selects_an_alternative_when_required_renderer_is_off(self):
        with (patch.object(generate, "SERIES", "town"),
              patch.dict(os.environ, {"EDITORIAL_RESERVE_ONLY": "1", "ORIGINAL_FORMAT": "town",
                                      "SHORTS_ANIMATION": "0", "EDITORIAL_TEST_LATEST": "0"}),
              patch.object(generate.town_story_gate, "review_ready", return_value=True),
              patch.object(generate.shorts_release, "production_records", return_value=[])):
            selected = generate.write_script({"episodes": [], "works": {}, "log": {}})
        self.assertNotEqual(selected["title"], library_story()["title"])

    def test_malformed_requirements_do_not_count_as_passed(self):
        story = library_story()
        story["scenes"][0]["visual_requirements"] = {}
        with self.assertRaisesRegex(ValueError, "invalid visual_requirements"):
            shots.verify_visual_requirements(story, shots.plan(story, animation=True)["shots"])


if __name__ == "__main__":
    unittest.main()
