import json
import copy
import os
from subprocess import CompletedProcess
from pathlib import Path
import unittest
from unittest.mock import patch

import generate
import mystery_bell_plan
import series


class BellCompleteTests(unittest.TestCase):
    def setUp(self):
        self.story=json.loads(Path("mystery_preview.json").read_text())

    def test_entire_story_plan_and_safe_failure(self):
        self.assertEqual(len(mystery_bell_plan.plan(self.story)["shots"]),10)
        self.story["scenes"][8]["image_prompt"]="Library a bell rests silently on the floor"
        with patch("generate.scene_audio") as audio:
            with self.assertRaisesRegex(ValueError,"Scene 9"):
                generate.build_video(self.story,animate=True)
            audio.assert_not_called()

    def test_reviewed_candidate_replaces_only_same_identity_when_animation_on(self):
        with patch.dict(os.environ,{"ORIGINAL_FORMAT":"mystery","SHORTS_ANIMATION":"1"},clear=True):
            h={"episodes":[],"works":{},"log":{}}
            meta=series.build("town",h)
            self.assertTrue(mystery_bell_plan.review_ready(self.story))
            reserve=json.loads(Path("editorial_reserve.json").read_text())["mystery"]
            h["episodes"]=[{"reserve_id":reserve[0]["title"]}]
            rendered=generate.reserve_script(copy.deepcopy(h),meta)
            self.assertEqual(rendered["title"],self.story["title"])
            self.assertEqual(rendered["mystery_animation"],"library_bell_v1")
            with patch.dict(os.environ,{"SHORTS_ANIMATION":"0"}):
                self.assertNotIn("mystery_animation",generate.reserve_script(copy.deepcopy(h),meta))
            h["episodes"].append({"reserve_id":self.story["title"]})
            self.assertNotEqual(generate.reserve_script(copy.deepcopy(h),meta)["title"],self.story["title"])
            altered=copy.deepcopy(self.story)
            altered["scenes"][8]["line"]="This narration was never reviewed."
            self.assertFalse(mystery_bell_plan.review_ready(altered))

    def test_final_audio_requires_decoded_headroom(self):
        for peak in ("0.6","-inf","-70.0","-1.2"):
            with self.subTest(peak=peak),patch("mystery_bell_plan.subprocess.run",
                    return_value=CompletedProcess([],0,"",f"True peak:\n Peak: {peak} dBFS")):
                if peak=="-1.2":
                    self.assertEqual(mystery_bell_plan.verify_decoded_audio("final.mp4"),-1.2)
                else:
                    with self.assertRaises(ValueError):
                        mystery_bell_plan.verify_decoded_audio("final.mp4")

    def test_synthesized_bell_only_where_pressed(self):
        spec=mystery_bell_plan.plan(self.story)["shots"]
        starts={}
        for i,item in enumerate(spec):
            inputs,filters=generate.action_audio(item,65)
            if inputs:
                starts[i]=mystery_bell_plan.chime_timing(item,65)[0]
                self.assertIn(f"adelay={round(starts[i]*1000)}:all=1",filters[1])
        self.assertEqual(set(starts),{0,8})
        self.assertAlmostEqual(starts[8],1.4848)


if __name__=="__main__":
    unittest.main()
