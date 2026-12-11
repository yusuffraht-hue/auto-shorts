from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import generate


class AnalysisImagePathTest(unittest.TestCase):
    def test_unillustrated_existing_scripts_use_default(self):
        data = {"title":"Existing", "scenes":[{"line":"Existing line"}]}
        with patch("trend_video.illustrate") as old:
            generate.analysis_images(data)
            old.assert_called_once()
            self.assertEqual(old.call_args.kwargs["visual"],"analysis")

    def test_incomplete_authored_scene_does_not_place_fallback_cards(self):
        rows = [{"line":"A line","analysis_visual_cue":"frame_world"} for _ in range(10)]
        rows[-1].pop("analysis_visual_cue")
        with TemporaryDirectory() as tmp, patch.object(generate,"OUT",Path(tmp)), \
             patch("trend_video.illustrate") as old:
            with self.assertRaises(ValueError):
                generate.analysis_images({"scenes":rows})
            old.assert_not_called()
            self.assertEqual(list(Path(tmp).iterdir()),[])
