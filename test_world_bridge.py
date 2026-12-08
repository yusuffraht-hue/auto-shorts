import copy
import json
import os
from pathlib import Path
import unittest
from subprocess import CompletedProcess
from unittest.mock import patch

import generate
import series
import world_bridge_plan
import world_story_gate


class BridgeTests(unittest.TestCase):
    def setUp(self):
        self.reviewed=json.loads(Path(__file__).with_name("world_bridge_preview.json").read_text())
        self.story=copy.deepcopy(self.reviewed)
        self.story.pop("world_review", None)
        self.history={"episodes":[],"works":{},"log":{}}

    def test_cast_and_order_preserved(self):
        s=world_bridge_plan.plan(self.story)["shots"]
        self.assertEqual(len(s),10)
        self.assertEqual(s[3]["chars"],s[8]["chars"])
        self.assertEqual(s[2]["chars"],s[-1]["chars"])
        self.assertEqual(s[-1]["time"],"dusk")

    def test_other_location_and_static_map_fail(self):
        for i,prompt in [(1,"Library the oldest bridge line disappears when another line is drawn"),
                         (6,"Dock Jun holds a pencil above a map")]:
            s=copy.deepcopy(self.story)
            s["scenes"][i]["image_prompt"]=prompt
            with self.assertRaisesRegex(ValueError,f"Scene {i+1}"):
                world_bridge_plan.plan(s)

    def test_reviewed_world_is_selected_when_older_scripts_are_used(self):
        settings={"ORIGINAL_FORMAT":"world","EDITORIAL_RESERVE_ONLY":"1","SHORTS_ANIMATION":"1"}
        with patch.dict(os.environ,settings,clear=True):
            meta=series.build("town",self.history)
            self.assertNotEqual(generate.reserve_script(copy.deepcopy(self.history),meta)["title"],self.story["title"])
            with patch.dict(os.environ,{"EDITORIAL_TEST_LATEST":"1","RENDER_CHECK":"1"}):
                result=generate.reserve_script(copy.deepcopy(self.history),meta)
                self.assertEqual(result["title"],self.story["title"])
                self.assertEqual(len(world_bridge_plan.plan(result)["shots"]),10)
            reserve=json.loads(Path(__file__).with_name("editorial_reserve.json").read_text())
            history={**self.history, "episodes":[{"reserve_id":s["title"]} for s in reserve["world"]]}
            selected=generate.reserve_script(copy.deepcopy(history),meta)
            self.assertEqual(selected["title"],self.story["title"])
            with patch.dict(os.environ,{"SHORTS_ANIMATION":"0"}):
                self.assertIsNone(generate.reserve_script(copy.deepcopy(history),meta))

    def test_world_candidate_without_review_or_disabled_animation_fails_closed(self):
        settings={"ORIGINAL_FORMAT":"world","SHORTS_ANIMATION":"1"}
        with patch.dict(os.environ,settings,clear=True), patch(
            "pathlib.Path.read_text",return_value=json.dumps({"world":[self.story]}),
        ):
            meta=series.build("town",self.history)
            self.assertIsNone(generate.reserve_script(copy.deepcopy(self.history),meta))
        with patch("generate.scene_audio") as audio:
            with self.assertRaisesRegex(ValueError,"cannot fall back"):
                generate.build_video(self.story,animate=False)
            audio.assert_not_called()

    def test_only_bridge_profile_limits_after_resampling(self):
        shot=world_bridge_plan.plan(self.story)["shots"][0]
        self.assertIn("aresample=44100,alimiter=limit=0.65",generate.action_audio(shot,65)[1][1])
        self.assertNotIn("limit=0.65",generate.action_audio(None,65)[1][1])

    def test_decoded_audio_rejects_clipping_and_missing_summary(self):
        for report, expected in [("True peak:\n   Peak: -0.8 dBFS",-.8),
                                 ("True peak:\n   Peak: 0.6 dBFS",None),
                                 ("True peak:\n   Peak: -inf dBFS",None),
                                 ("no summary",None)]:
            with self.subTest(report=report), patch("world_bridge_plan.subprocess.run",
                    return_value=CompletedProcess([],0,"",report)):
                if expected is None:
                    with self.assertRaisesRegex(ValueError,"AAC peak headroom"):
                        world_bridge_plan.verify_decoded_audio("preview.mp4")
                else:
                    self.assertEqual(world_bridge_plan.verify_decoded_audio("preview.mp4"),expected)

    def test_review_fingerprint_covers_paced_script_and_cues(self):
        story=copy.deepcopy(self.story)
        story["world_review"]={
            # Synthetic metadata for the validator, never candidate release evidence.
            "story_sha256":world_story_gate.fingerprint(story),"render_sha256":"a"*64,
            "render_run":"https://github.com/yusuffraht-hue/auto-shorts/actions/runs/123",
            "scores":dict.fromkeys(world_story_gate.CRITERIA,5),
            "beats":dict.fromkeys(world_story_gate.BEATS,"Some story beat"),
            "visual_evidence":{k:{"second":s,"observed":"A depicted action"} for k,s in zip(
                world_story_gate.VISUALS,(.5,10,20),strict=True)},
        }
        self.assertTrue(world_story_gate.review_ready(story))
        story["scenes"][0]["line"]="I changed the narration after review."
        self.assertFalse(world_story_gate.review_ready(story))


if __name__=="__main__":
    unittest.main()
