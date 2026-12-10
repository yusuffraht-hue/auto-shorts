import json
import os
import unittest
from pathlib import Path
from unittest.mock import patch

import composition_audio
import preview_engine as generate
import series


class FullCompositionTests(unittest.TestCase):
    def test_explicit_guard_rejects_non_dry_or_scheduled_execution(self):
        for removed in ("DRY_RUN","LOCAL_MEDIA_ONLY","event"):
            env={"DRAFT_COMPOSITION_ONLY":"1","DRY_RUN":"true","LOCAL_MEDIA_ONLY":"1"}
            if removed=="event":
                env["GITHUB_EVENT_NAME"]="schedule"
            else:
                del env[removed]
            with patch.dict(os.environ,env,clear=True),self.assertRaisesRegex(RuntimeError,"offline"):
                generate.composition_mode()

    def test_all_five_named_previews_use_derived_runtime_marker(self):
        entries=json.loads(Path(__file__).with_name("reviewed_fixtures.json").read_text())
        for k,record in entries.items():
            with self.subTest(kind=k),patch.dict(os.environ,{"DRAFT_COMPOSITION_ONLY":"1",
                "LOCAL_MEDIA_ONLY":"1","DRY_RUN":"true","SHORTS_ANIMATION":"1",
                "EDITORIAL_TEST_LATEST":"1","RENDER_CHECK":"1","ORIGINAL_FORMAT":k},clear=True):
                h={"episodes":[],"works":{},"log":{}}
                meta=series.build("anime" if k=="analysis" else "town",h)
                result=generate.reserve_script(h,meta)
                self.assertEqual(h["episodes"][-1]["reserve_id"],record["title"])
                self.assertEqual(result["_composed_kind"],k)

    def test_runtime_marker_cannot_arrive_from_a_model_or_existing_recipe(self):
        f=json.loads((Path(__file__).resolve().parents[1]/"editorial_reserve.json").read_text())["world"][0]
        f["_composed_kind"]="analysis"
        h={"episodes":[],"works":{},"log":{}}
        with patch.dict(os.environ,{"ORIGINAL_FORMAT":"world"},clear=True):
            meta=series.build("town",h)
            result=generate.accepted_script(meta,f,h,{"passed":True})
            self.assertNotIn("_composed_kind",result)

    def test_mystery_keeps_action_sound_and_quiet_ending(self):
        f={"effect":"pencil_rings_bell"}
        inputs,filters=composition_audio.adjustment("mystery",f,60)
        self.assertIn("aevalsrc",inputs[3])
        self.assertIn("adelay=1369",filters[1])
        inputs,filters=composition_audio.adjustment("mystery",{"effect":"quiet_cup"},60)
        self.assertEqual(inputs,[])
        self.assertIsNone(composition_audio.adjustment("town",f,60))


if __name__=="__main__":
    unittest.main()
