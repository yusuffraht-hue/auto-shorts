import json
from pathlib import Path
import unittest
from copy import deepcopy
from letters_plan import audit, known

root = Path(__file__).parent

class TestPreviewContract(unittest.TestCase):
    def setUp(self): self.recipe=json.loads((root/"letters_unreviewed.json").read_text())
    def test_unmapped_effect_cannot_promote(self):
        self.assertEqual(audit(self.recipe,partial=True),[])
        saved=known.pop("own_redelivery")
        try:
            with self.assertRaisesRegex(ValueError,"own_redelivery"): audit(self.recipe)
        finally:
            known["own_redelivery"]=saved
    def test_order_and_actor_changes_fail(self):
        changed=deepcopy(self.recipe)
        changed["scenes"][0],changed["scenes"][-1]=changed["scenes"][-1],changed["scenes"][0]
        with self.assertRaisesRegex(ValueError,"continuity"): audit(changed,partial=True)
        self.recipe["scenes"][7]["cast"].reverse()
        with self.assertRaisesRegex(ValueError,"continuity"): audit(self.recipe,partial=True)
    def test_do_not_mark_after_ink_pad_is_cleared(self):
        self.recipe["scenes"][4]["rack"]="swung_clear"
        with self.assertRaisesRegex(ValueError,"continuity"): audit(self.recipe,partial=True)
if __name__=="__main__": unittest.main()
