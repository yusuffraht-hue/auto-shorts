"""Require a reviewed story and matching visual evidence for scheduled Town releases.

This validates the review record, not the artistic merits of a Short. Producers
must inspect the actual candidate render before writing a review record.
"""
import hashlib
import json
from urllib.parse import urlparse

CRITERIA = ("premise", "hook", "stakes", "agency", "payoff", "renderability")
BEATS = ("setup", "problem", "choice", "consequence", "ending")
VISUALS = ("hook", "action", "ending")


def _digest(payload):
    return hashlib.sha256(json.dumps(
        payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
    ).encode()).hexdigest()


def fingerprint(story):
    attrs = ("title", "description", "full_story", "hero", "scenes")
    return _digest({key: story.get(key) for key in attrs})


def render_fingerprint(prepared, *, voice, rate):
    from shots import plan

    return _digest({
        "schema": 1,
        "story": {key: prepared.get(key) for key in ("title", "full_story", "hero", "scenes", "style")},
        "shots": plan(prepared, animation=True)["shots"],
        "voice": voice,
        "rate": rate,
    })


def text(value):
    return isinstance(value, str) and len(value.strip()) >= 8


def review_ready(story):
    review = story.get("town_review")
    if not isinstance(review, dict) or review.get("story_sha256") != fingerprint(story):
        return False
    score = review.get("scores")
    if not isinstance(score, dict) or any(
        type(score.get(k)) is not int or not 4 <= score[k] <= 5 for k in CRITERIA
    ):
        return False
    beats = review.get("beats")
    if not isinstance(beats, dict) or not all(text(beats.get(k)) for k in BEATS):
        return False
    url = review.get("render_run")
    if not isinstance(url, str):
        return False
    try:
        parsed = urlparse(url)
    except ValueError:
        return False
    root = "/yusuffraht-hue/auto-shorts/actions/runs/"
    run = parsed.path.removeprefix(root)
    if (parsed.scheme != "https" or parsed.netloc != "github.com"
            or not parsed.path.startswith(root) or not run.isascii() or not run.isdecimal()):
        return False
    visual = review.get("visual_evidence")
    if not isinstance(visual, dict):
        return False
    seconds = []
    for k in VISUALS:
        proof = visual.get(k)
        if not isinstance(proof, dict) or not text(proof.get("observed")):
            return False
        timestamp = proof.get("second")
        if type(timestamp) not in (int, float) or not 0 <= timestamp <= 180:
            return False
        seconds.append(timestamp)
    return seconds[0] <= 1 and seconds[0] < seconds[1] < seconds[2]
