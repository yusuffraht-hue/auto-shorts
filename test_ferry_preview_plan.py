import unittest
import copy
import os
from subprocess import CompletedProcess
from unittest.mock import patch
import generate
import series
import ferry_preview_plan as p


class CueTests(unittest.TestCase):
    def test_exact_cues_give_three_actions(self):
        prompts=[
            "Ferry captain rows an empty wooden ferry past the pier",
            "Ferry far pier farmer pulls a rope to raise bright orange cloth",
            "Ferry farmer steps onto the ferry holding a wicker pear basket",
        ]
        shots=[p.prove({"image_prompt":q},i) for i,q in enumerate(prompts)]
        self.assertEqual([s["effect"] for s in shots],
            ["ferry_empty_trip","ferry_signal_raise","ferry_boards"])
        self.assertEqual(shots[1]["chars"][0],shots[2]["chars"][0])
        self.assertEqual(shots[0]["chars"][0],shots[2]["chars"][1])

    def test_static_flag_or_wrong_set_fails(self):
        for prompt in ("Park far pier farmer pulls a rope to raise bright orange cloth",
                       "Ferry a flag flies quietly over a pier",
                       "Ferry captain stops to greet passengers on a crowded ferry"):
            with self.assertRaises(ValueError):
                p.prove({"image_prompt":prompt},0)


class SequenceTests(unittest.TestCase):
    def setUp(self):
        import json
        from pathlib import Path
        self.story=json.loads(Path("ferry_revision_unreviewed.json").read_text())

    def test_all_ten_unique_visual_events(self):
        s=p.plan(self.story)["shots"]
        self.assertEqual(len({x["effect"] for x in s}),10)
        self.assertEqual(s[6]["chars"][0],s[9]["chars"][0])
        self.assertEqual(s[0]["chars"][0],s[9]["chars"][1])

    def test_reordered_valid_cues_fail(self):
        self.story["scenes"][6],self.story["scenes"][7]=self.story["scenes"][7],self.story["scenes"][6]
        with self.assertRaises(ValueError):
            p.plan(self.story)

    def test_preview_does_not_change_ordinary_selector(self):
        with patch.dict(os.environ,{"ORIGINAL_FORMAT":"kingdom","SHORTS_ANIMATION":"1"},clear=True):
            h={"episodes":[],"works":{},"log":{}}
            meta=series.build("town",h)
            self.assertNotIn("kingdom_animation",generate.reserve_script(copy.deepcopy(h),meta))
            with patch.dict(os.environ,{"EDITORIAL_TEST_LATEST":"1","RENDER_CHECK":"1"}):
                chosen=generate.reserve_script(copy.deepcopy(h),meta)
                self.assertEqual(chosen["title"],self.story["title"])
                self.assertEqual(len(p.plan(chosen)["shots"]),10)

    def test_reviewed_ferry_keeps_existing_identity_and_precedence(self):
        import json
        from pathlib import Path
        reserve=json.loads(Path("editorial_reserve.json").read_text())["kingdom"]
        pos=next(i for i,entry in enumerate(reserve) if entry["title"]==self.story["title"])
        h={"episodes":[{"reserve_id":x["title"],"title":x["title"]} for x in reserve[:pos]],"works":{},"log":{}}
        with patch.dict(os.environ,{"ORIGINAL_FORMAT":"kingdom","SHORTS_ANIMATION":"1"},clear=True):
            meta=series.build("town",h)
            recent=generate.reserve_script(copy.deepcopy(h),meta)
            self.assertEqual(recent["title"],self.story["title"])
            self.assertEqual(recent["kingdom_animation"],"ferry_return_signal_v1")
            with patch.dict(os.environ,{"SHORTS_ANIMATION":"0"}):
                self.assertNotIn("kingdom_animation",generate.reserve_script(copy.deepcopy(h),meta))
            h["episodes"].append({"reserve_id":self.story["title"]})
            self.assertNotEqual(generate.reserve_script(copy.deepcopy(h),meta)["title"],self.story["title"])
        changed=copy.deepcopy(self.story)
        changed["scenes"][7]["line"]="This wasn't the reviewed narration."
        self.assertFalse(p.review_ready(changed))

    def test_headroom_leaves_valid_file_and_refuses_bad_repair(self):
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as tmp:
            f=Path(tmp)/"clip.mp4"
            f.write_bytes(b"original")
            with patch("ferry_preview_plan.decoded_peak",return_value=-3.0),patch("ferry_preview_plan.subprocess.run") as run:
                self.assertEqual(p.ensure_audio_headroom(f),-3.0)
                run.assert_not_called()
            def simulate_encode(cmd,**kwargs):
                self.assertIn("copy",cmd)
                self.assertIn("volume=-5.10dB:precision=double",cmd)
                Path(cmd[-1]).write_bytes(b"audio revision")
            with patch("ferry_preview_plan.decoded_peak",side_effect=[2.0,-2.8]),patch("ferry_preview_plan.subprocess.run",side_effect=simulate_encode):
                self.assertEqual(p.ensure_audio_headroom(f),-2.8)
                self.assertEqual(f.read_bytes(),b"audio revision")
            with patch("ferry_preview_plan.decoded_peak",side_effect=[2.0,.6]),patch("ferry_preview_plan.subprocess.run",side_effect=simulate_encode):
                with self.assertRaises(ValueError):
                    p.ensure_audio_headroom(f)
                self.assertEqual(f.read_bytes(),b"audio revision")
                self.assertFalse(f.with_name("clip.audio-check.mp4").exists())

    def test_clipped_final_audio_is_rejected(self):
        with patch("ferry_preview_plan.subprocess.run",return_value=CompletedProcess([],0,"","True peak:\n Peak: 0.6 dBFS")):
            with self.assertRaises(ValueError):
                p.verify_decoded_audio("invalid.mp4")


if __name__=="__main__":
    unittest.main()
