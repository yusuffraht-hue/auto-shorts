"""Compose tested draft scene packages without importing any publisher."""
from copy import deepcopy
from dataclasses import dataclass
import re
from typing import Callable

import analysis_review_gate
import ferry_preview_plan
import mystery_bell_plan
import shots
import town_story_gate
import world_bridge_plan
import world_story_gate


@dataclass(frozen=True)
class Rule:
    series: str
    mode: str
    review: Callable
    plan: Callable | None


def town_plan(story):
    spec=shots.plan(story,animation=True)
    shots.verify_visual_requirements(story,spec["shots"])
    return spec


RULES={
    "world":Rule("town","append",lambda d,_:world_story_gate.review_ready(d),world_bridge_plan.plan),
    "kingdom":Rule("town","replace",lambda d,_:ferry_preview_plan.review_ready(d),ferry_preview_plan.plan),
    "town":Rule("town","append",lambda d,_:town_story_gate.review_ready(d),town_plan),
    "mystery":Rule("town","replace",lambda d,_:mystery_bell_plan.review_ready(d),mystery_bell_plan.plan),
    "analysis":Rule("anime","append",analysis_review_gate.review_ready,None),
}


def title_key(value):
    return re.sub(r"[^a-z0-9]+"," ",value.casefold()).strip() if isinstance(value,str) else ""


def validate(kind,entry,*,series,animation_enabled,topics=(),preview=False):
    rule=RULES.get(kind)
    if not rule or rule.series!=series or not isinstance(entry,dict) or not title_key(entry.get("title")):
        return False
    if rule.plan is not None and animation_enabled is not True:
        return False
    try:
        if not preview and not rule.review(entry,topics):
            return False
        if rule.plan is not None:
            rule.plan(entry)
        elif not analysis_review_gate.authored(entry):
            return False
    except (ValueError, KeyError, AttributeError, TypeError):
        return False
    return True


def ordered(kind,base,overlay,*,series,animation_enabled,topics=(),preview_title=None):
    """A named draft preview never silently falls back to a different story.

    Normal paths preserve reserve ordering. Replacements require an exact old
    title, and appends cannot reuse an existing normalized title. This function
    does not bypass history or reservation dedupe in the outer selector.
    """
    base=deepcopy(list(base))
    rule=RULES.get(kind)
    if preview_title is not None:
        if (not isinstance(overlay,dict) or overlay.get("title")!=preview_title
                or not validate(kind,overlay,series=series,animation_enabled=animation_enabled,
                                topics=topics,preview=True)):
            return []
        return [deepcopy(overlay)]
    if not rule or not validate(kind,overlay,series=series,animation_enabled=animation_enabled,topics=topics):
        return base
    exact=overlay["title"]
    k=title_key(exact)
    matching=[i for i,entry in enumerate(base) if isinstance(entry,dict) and title_key(entry.get("title"))==k]
    if rule.mode=="append":
        return base+[deepcopy(overlay)] if not matching else base
    if len(matching)==1 and base[matching[0]]["title"]==exact:
        base[matching[0]]=deepcopy(overlay)
    return base


def plan_for_validated(kind,story):
    """Call only for a recipe validated before title/narration decoration."""
    rule=RULES[kind]
    return rule.plan(story) if rule.plan else None
