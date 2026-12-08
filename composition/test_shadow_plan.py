import json
import unittest
from pathlib import Path
from shadow_plan import plan
class ShadowPlanTest(unittest.TestCase):
    def setUp(self):
        self.data=json.loads(Path(__file__).with_name('shadow_unreviewed.json').read_text())
    def test_same_brother_and_daylight_for_magic_and_reality(self):
        shots=plan(self.data)['shots']
        self.assertEqual(len(shots),10)
        self.assertEqual(shots[3]['chars'][0],shots[9]['chars'][0])
        self.assertEqual({s['time'] for s in shots},{'day'})
        self.assertTrue(shots[5]['effect'].endswith('choose_touch'))
    def test_press_after_fade_fails(self):
        a=self.data['scenes']
        a[5],a[8]=a[8],a[5]
        with self.assertRaisesRegex(ValueError,'action 6'):plan(self.data)
    def test_generic_keywords_do_not_substitute_visually(self):
        self.data['scenes'][0]['image_prompt']='street night shadow'
        with self.assertRaisesRegex(ValueError,'action 1'):plan(self.data)
if __name__=='__main__':unittest.main()
