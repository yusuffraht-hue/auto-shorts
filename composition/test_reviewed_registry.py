import copy
import json
import unittest
from pathlib import Path

import reviewed_registry as registry

HERE=Path(__file__).parent
BASE=json.loads((HERE.parent/"editorial_reserve.json").read_text())
FIXTURES=json.loads((HERE/"reviewed_fixtures.json").read_text())
TOPICS=json.loads((HERE/"editorial_topics.json").read_text())


def args(kind,**overrides):
    return {"series":"anime" if kind=="analysis" else "town","animation_enabled":True,"topics":TOPICS,**overrides}


def materialize(kind,entry=None,base=None,**overrides):
    return registry.ordered(kind,BASE[kind] if base is None else base,
        FIXTURES[kind] if entry is None else entry,**args(kind,**overrides))


class ReviewedRegistryTests(unittest.TestCase):
    def test_five_exact_recipes_validate_and_keep_existing_order(self):
        for kind,entry in FIXTURES.items():
            with self.subTest(kind=kind):
                self.assertTrue(registry.validate(kind,entry,**args(kind)))
                result=materialize(kind)
                old=[e["title"] for e in BASE[kind]]
                new=[e["title"] for e in result]
                if registry.RULES[kind].mode=="append":
                    self.assertEqual(new,old+[entry["title"]])
                    self.assertEqual(result[-1],entry)
                else:
                    self.assertEqual(new,old)
                    self.assertEqual(result[old.index(entry["title"])],entry)
                self.assertEqual(len(new),len(set(new)))

    def test_all_media_markers_kept_and_router_isolated(self):
        for kind,entry in FIXTURES.items():
            with self.subTest(kind=kind):
                spec=registry.plan_for_validated(kind,entry)
                if kind=="analysis":
                    self.assertIsNone(spec)
                    self.assertTrue(any(s.get("analysis_visual_cue") for s in entry["scenes"]))
                else:
                    self.assertEqual(len(spec["shots"]),10)

    def test_animation_disabled_or_wrong_series_does_not_leak_new_recipe(self):
        for kind in ("world","kingdom","town","mystery"):
            self.assertEqual(materialize(kind,animation_enabled=False),BASE[kind])
            self.assertEqual(materialize(kind,series="anime"),BASE[kind])
        self.assertEqual(materialize("analysis",series="town"),BASE["analysis"])

    def test_review_does_not_survive_line_edit(self):
        for k,s in FIXTURES.items():
            next_revision=copy.deepcopy(s)
            next_revision["scenes"][0]["line"]="A different line was never reviewed."
            self.assertEqual(materialize(k,entry=next_revision),BASE[k],k)

    def test_source_pack_mutation_or_absence_rejects_analysis(self):
        topics=copy.deepcopy(TOPICS)
        next(t for t in topics if t["id"]==FIXTURES["analysis"]["topic_id"])["facts"]+=" Changed."
        self.assertEqual(materialize("analysis",topics=topics),BASE["analysis"])
        self.assertEqual(materialize("analysis",topics=[]),BASE["analysis"])

    def test_preview_requires_exact_title_and_usable_plan(self):
        for k,s in FIXTURES.items():
            self.assertEqual(materialize(k,preview_title="wrong title"),[])
            retrieved=materialize(k,preview_title=s["title"])
            self.assertEqual(retrieved,[s])
            self.assertIsNot(retrieved[0],s)
        altered=copy.deepcopy(FIXTURES["mystery"])
        altered["scenes"][8]["image_prompt"]="Library a bell is still."
        self.assertEqual(materialize("mystery",entry=altered,preview_title=altered["title"]),[])

    def test_append_rejects_normalized_collision_replace_rejects_ambiguous_identity(self):
        world=BASE["world"]+[{"title":FIXTURES["world"]["title"]+"!"}]
        self.assertEqual(materialize("world",base=world),world)
        mystery=BASE["mystery"]+[{"title":FIXTURES["mystery"]["title"]+"!"}]
        self.assertEqual(materialize("mystery",base=mystery),mystery)


if __name__=="__main__":
    unittest.main()
