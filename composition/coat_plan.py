"""Exact Town insert cues tied to one authored draft; never selects or publishes."""
import re
from shots import look

CUE_MAP={
    "coat_unpick":(r"\bghost grandma unpicks a brass button\b.*\bblue coat\b",()),
    "coat_rule":(r"\bghost hand passes through a cup\b.*\bblue coat\b",()),
    "coat_touch_rule":(r"\bghost finger stops just short\b.*\bliving finger\b",()),
    "coat_unpick_close":(r"\bghost hand pulls last stitch out\b.*\bloose button\b",()),
    "coat_name":(r"\bnarrator turns coat lining\b.*\bstitched name tag\b",()),
    "coat_father":(r"\bfather opens door and recognizes\b.*\bunfinished blue coat\b",("father",)),
    "coat_return":(r"\bfather leans over unfinished blue coat\b.*\bsewing table\b",("father","narrator")),
    "coat_last_knot":(r"\bghost grandma ties a brass button\b.*\bblue coat\b",()),
    "coat_last_touch":(r"\bghost fingers squeeze father.s hand\b.*\bbrass button\b",()),
    "coat_winter":(r"\bfather wears buttoned blue coat\b.*\bfrosted window\b",("father_coat",)),
}

CAST={
    "father":look("brown sweater gray pants black hair",42),
    "father_coat":look("blue jacket gray pants black hair",42),
    "narrator":look("green jacket gray pants brown hair",56),
}


def planned_insert(scene,index):
    effect=scene.get("coat_cue")
    text=scene.get("image_prompt","").strip().casefold()
    if effect not in CUE_MAP or not text.startswith("house ") or not re.search(CUE_MAP[effect][0],text):
        raise ValueError("No matching authored coat insert")
    return {"id":index,"setting":"house","effect":effect,"prop":"none","time":"dusk","camera":"medium",
            "pose":"idle","emotion":"neutral","chars":[CAST[actor] for actor in CUE_MAP[effect][1]]}


def plan(story):
    if len(story.get("scenes",[]))!=len(CUE_MAP):
        raise ValueError("The coat story requires ten ordered visuals")
    shots=[planned_insert(s,i) for i,s in enumerate(story["scenes"])]
    if [s["effect"] for s in shots]!=list(CUE_MAP):
        raise ValueError("Coat beats are missing, repeated or out of order")
    return {"width":540,"height":960,"samples":32,"shots":shots}
