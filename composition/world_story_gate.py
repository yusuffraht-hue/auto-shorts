"""Require a reviewed story and matching visual evidence for scheduled animated World releases.

This validates the review record, not the artistic merits of a Short. Producers
must inspect the actual candidate render before writing a review record.
"""
import hashlib
import json
import re
from urllib.parse import urlparse

CRITERIA = ("premise", "hook", "stakes", "agency", "payoff", "renderability")
BEATS = ("setup", "problem", "choice", "consequence", "ending")
VISUALS = ("hook", "action", "ending")


def fingerprint(story):
    attrs = ("title", "description", "full_story", "hero", "scenes", "story_cast", "world_animation")
    source = {key: story.get(key) for key in attrs}
    return hashlib.sha256(json.dumps(
        source, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
    ).encode()).hexdigest()


def text(value):
    return isinstance(value, str) and len(value.strip()) >= 8


def review_ready(story):
    if not isinstance(story, dict):
        return False
    review = story.get("world_review")
    if not isinstance(review, dict) or review.get("story_sha256") != fingerprint(story):
        return False
    score = review.get("scores")
    if not isinstance(score, dict) or any(
        type(score.get(k)) is not int or score[k] != 5 for k in CRITERIA
    ):
        return False
    media = review.get("render_sha256")
    if not isinstance(media, str) or not re.fullmatch(r"[a-f0-9]{64}", media):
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
