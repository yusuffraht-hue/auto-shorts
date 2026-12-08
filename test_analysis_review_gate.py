from copy import deepcopy
import json
from pathlib import Path
import unittest

import analysis_review_gate as gate


class AnalysisReviewTests(unittest.TestCase):
    def setUp(self):
        self.draft=next(s for s in json.loads(Path("editorial_reserve.json").read_text())["analysis"]
                        if s["topic_id"]=="painter-frame-world")
        self.topic=next(t for t in json.loads(Path("editorial_topics.json").read_text())
                        if t["id"]=="painter-frame-world")

    def approved_fixture(self):
        s=deepcopy(self.draft)
        s["analysis_review"]={
          "story_sha256":gate.story_fingerprint(s),
          "source_sha256":gate.source_fingerprint(self.topic),
          "source_url":self.topic["source"],
          "render_run":"https://github.com/yusuffraht-hue/auto-shorts/actions/runs/1234",
          "render_sha256":"a"*64,
          "evidence":{k:"Explicit editorial evidence for the test fixture." for k in gate.CRITERIA},
        }
        return s

    def test_exact_committed_review_and_missing_receipt(self):
        self.assertTrue(gate.authored(self.draft))
        self.assertTrue(gate.review_ready(self.draft,[self.topic]))
        pending=deepcopy(self.draft)
        pending.pop("analysis_review")
        self.assertFalse(gate.review_ready(pending,[self.topic]))

    def test_changes_to_source_facts_or_rendered_scene_invalidate_review(self):
        s=self.approved_fixture()
        self.assertTrue(gate.review_ready(s,[self.topic]))
        changed={**self.topic,"facts":"Outdated or changed source notes."}
        self.assertFalse(gate.review_ready(s,[changed]))
        s["scenes"][0]["analysis_visual_cue"]="art_class"
        self.assertFalse(gate.review_ready(s,[self.topic]))

    def test_missing_digest_wrong_repo_missing_evidence_fail_closed(self):
        for changes in ({"render_sha256":"impossible"},
                        {"render_run":"https://github.com/other/project/actions/runs/1"},
                        {"evidence":{}},{"source_url":"https://example.invalid"}):
            draft=self.approved_fixture()
            draft["analysis_review"].update(changes)
            self.assertFalse(gate.review_ready(draft,[self.topic]))

    def test_reserved_review_survives_normalization_but_generated_flag_is_removed(self):
        import generate
        import series

        hist = {"episodes": [], "works": {}, "log": {}}
        meta = series.build_anime(hist, avoid=["stone-science","witch-learning","spy-comedy"])
        story=self.approved_fixture()
        story["_verified_analysis_reserve"]=True
        untrusted=generate.accepted_script(meta,deepcopy(story),deepcopy(hist),{"passed":True})
        self.assertNotIn("_verified_analysis_reserve",untrusted)
        approved=generate.accepted_script(meta,deepcopy(story),deepcopy(hist),{"passed":True},
                                           reviewed_analysis=gate.review_ready(story,[self.topic]))
        self.assertTrue(approved["_verified_analysis_reserve"])
        self.assertNotEqual(approved["title"],story["title"])
        self.assertFalse(gate.review_ready(approved,[self.topic]))
