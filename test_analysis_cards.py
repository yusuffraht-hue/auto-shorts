from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

from analysis_cards import CUES, SIZE, draw_card


class AnalysisCardsTest(unittest.TestCase):
    def test_all_known_effects_have_distinct_original_images(self):
        with TemporaryDirectory() as tmp:
            data=set()
            for cue in CUES:
                path=Path(tmp)/f"{cue}.png"
                draw_card(path,cue)
                with Image.open(path) as image:
                    self.assertEqual(image.size,SIZE)
                    self.assertEqual(image.format,"PNG")
                    data.add(image.crop((55,160,484,597)).tobytes())
            self.assertEqual(len(data),len(CUES))

    def test_unknown_or_missing_cue_is_never_silently_replaced(self):
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/"bad.png"
            for cue in (None,"/tmp/image", "ghibli-frame", {}):
                with self.assertRaises(ValueError):
                    draw_card(path,cue)
                self.assertFalse(path.exists())


if __name__=="__main__":
    unittest.main()
