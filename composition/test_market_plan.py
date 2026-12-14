"""Check the ordered, explicitly supported scene contract."""
import json
from pathlib import Path
import unittest
from market_plan import CUES,plan
class TestMarketPlan(unittest.TestCase):
    def setUp(self):
        self.story=json.loads(Path(__file__).with_name('market_unreviewed.json').read_text())
    def test_all_ten_ordered_with_matching_queen_and_cause(self):
        p=plan(self.story)['shots']
        self.assertEqual([x['effect'] for x in p],[seq[3] for seq in CUES])
        self.assertEqual(p[0]['chars'][0],p[9]['chars'][0])
        self.assertEqual(p[3]['time'],'night')
        self.assertEqual(p[2]['setting'],'park')
    def test_missing_visual_cue_fails_closed(self):
        self.story['scenes'][5]['cue']='idle'
        with self.assertRaisesRegex(ValueError,'scene 6'):
            plan(self.story)
    def test_wrong_wagon_state_fails_closed(self):
        self.story['scenes'][8]['wagon']='parade'
        with self.assertRaisesRegex(ValueError,'scene 9'):
            plan(self.story)
    def test_actor_swap_fails_closed(self):
        self.story['scenes'][-1]['cast'].reverse()
        with self.assertRaisesRegex(ValueError,'scene 10'):
            plan(self.story)
if __name__=='__main__': unittest.main()
