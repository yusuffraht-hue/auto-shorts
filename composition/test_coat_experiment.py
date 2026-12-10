import copy
import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch

import coat_plan
import preview_engine


class CoatExperimentTests(unittest.TestCase):
    recipe=json.loads(Path(__file__).with_name("coat_unreviewed.json").read_text())

    def test_same_cast_but_just_one_coat(self):
        shots=coat_plan.plan(self.recipe)["shots"]
        self.assertEqual(len({s["effect"] for s in shots}),10)
        self.assertEqual(shots[5]["chars"][0],shots[6]["chars"][0])
        self.assertEqual(shots[6]["chars"][0]["hair"],shots[9]["chars"][0]["hair"])
        self.assertNotEqual(shots[6]["chars"][0]["shirt"],shots[9]["chars"][0]["shirt"])

    def test_wrong_visual_fails_without_fallback(self):
        changed=copy.deepcopy(self.recipe)
        changed["scenes"][8]["image_prompt"]="House two people stand by a door"
        with self.assertRaises(ValueError):
            coat_plan.plan(changed)

    def test_requires_exact_opt_in_and_video_render_mode(self):
        settings={"DRAFT_COMPOSITION_ONLY":"1","DRY_RUN":"true","LOCAL_MEDIA_ONLY":"1",
                  "EDITORIAL_TEST_LATEST":"1","RENDER_CHECK":"1"}
        with patch.dict(os.environ,settings,clear=True):
            self.assertFalse(preview_engine.compose_named_experiment(True))
            with patch.dict(os.environ,{"TOWN_COAT_PREVIEW_TITLE":"Grandma's Last Button"}):
                self.assertFalse(preview_engine.compose_named_experiment(False))
                self.assertTrue(preview_engine.compose_named_experiment(True))
            self.assertFalse(preview_engine.compose_named_experiment(True))

    def test_not_a_new_default_or_reserve_recipe(self):
        base=Path(__file__).resolve().parents[1]
        for p in [base/"editorial_reserve.json",base/"composition/reviewed_fixtures.json"]:
            self.assertNotIn(self.recipe["title"],p.read_text())


if __name__=="__main__":
    unittest.main()
