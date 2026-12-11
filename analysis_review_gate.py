"""Verified editorial review for new illustrated Analysis episodes.

Binds the episode and its reviewed source pack to an exact CI visual artifact.
This validates the review record; it cannot independently establish canon.
"""
import hashlib
import json
import re
from urllib.parse import urlparse


CRITERIA = ("source_facts", "interpretation", "hook", "visual_match", "payoff")
HEADERS = ("id", "work", "topic", "facts", "source", "reviewed", "visual_complexity")
STORY = ("title", "description", "full_story", "scenes", "topic_id")
RUN = re.compile(r"/yusuffraht-hue/auto-shorts/actions/runs/[0-9]+")
SHA = re.compile(r"[a-f0-9]{64}")


def _fingerprint(row, keys):
    return hashlib.sha256(json.dumps({key:row.get(key) for key in keys},sort_keys=True,
                                     ensure_ascii=False,separators=(",",":")).encode()).hexdigest()


def source_fingerprint(topic):
    return _fingerprint(topic, HEADERS)


def story_fingerprint(draft):
    return _fingerprint(draft, STORY)


def authored(draft):
    return any(isinstance(scene,dict) and "analysis_visual_cue" in scene
               for scene in draft.get("scenes",[]))


def review_ready(draft, topics):
    if not authored(draft):
        return False
    review = draft.get("analysis_review")
    if not isinstance(review,dict):
        return False
    chosen = [topic for topic in topics if isinstance(topic,dict) and topic.get("id")==draft.get("topic_id")]
    if len(chosen)!=1 or chosen[0].get("reviewed") is not True:
        return False
    topic = chosen[0]
    url = topic.get("source")
    if not isinstance(url,str) or not isinstance(review.get("render_run"),str):
        return False
    try:
        source=urlparse(url)
        render=urlparse(review["render_run"])
    except ValueError:
        return False
    if source.scheme!="https" or not source.hostname or render.scheme!="https" or render.netloc!="github.com" or not RUN.fullmatch(render.path):
        return False
    if (review.get("source_url")!=url or review.get("source_sha256")!=source_fingerprint(topic)
            or review.get("story_sha256")!=story_fingerprint(draft)
            or not SHA.fullmatch(str(review.get("render_sha256","")))):
        return False
    review_notes=review.get("evidence",{})
    return isinstance(review_notes,dict) and all(
        isinstance(review_notes.get(k),str) and len(review_notes[k].strip())>=16 for k in CRITERIA
    )
