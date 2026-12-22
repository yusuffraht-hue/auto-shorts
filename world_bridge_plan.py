"""Exact cues for one original World storyline, not general text-to-animation."""
import re
import subprocess

from shots import look

SCHEMA = "bridge_exchange_v1"
CUES = (
    (r"\bpencil draws\b.*\bbridge\b.*\bminiature bends upward\b", "map", "bridge_rule_reveal", ("jun",)),
    (r"\boldest bridge line\b.*\bdisappears?\b.*\banother line\b.*\bdrawn\b", "map", "bridge_exchange_diagram", ()),
    (r"\bpoints?\b.*\bcrooked bridge\b.*\blit window\b", "bridge", "old_bridge_home", ("jun",)),
    (r"\bfloodwater surrounds\b.*\bisolated island\b.*\bnowhere to cross\b", "bridge", "flood_island", ("neighbor", "islander")),
    (r"\bretreats?\b.*\bwater covers\b.*\bstone step\b", "bridge", "rising_steps", ("neighbor",)),
    (r"\bpauses?\b.*\bpencil over map\b.*\bdrying inkwell\b", "map", "bridge_choice_pause", ("jun",)),
    (r"\bdraws? pencil line\b.*\bfrom safe shore\b.*\bflooded island\b", "map", "draw_island_bridge", ("jun",)),
    (r"\bcrooked home bridge\b.*\bfolds?\b.*\bsinks?\b", "bridge", "old_bridge_folds", ()),
    (r"\bnew planks unroll\b.*\bruns?\b.*\bacross\b", "bridge", "new_bridge_crossing", ("neighbor", "islander")),
    (r"\bwatches?\b.*\bwarm house window\b.*\bcrooked bridge once stood\b", "bridge", "home_isolated", ("jun",)),
)


def plan(data):
    if data.get("world_animation") != SCHEMA:
        raise ValueError("Unknown World animation plan")
    scenes = data.get("scenes")
    if not isinstance(scenes, list) or len(scenes) != len(CUES):
        raise ValueError("Bridge animation requires ten scenes")
    cast = data.get("story_cast")
    if not isinstance(cast, dict) or any(not isinstance(cast.get(name), str) or not cast[name].strip()
                                        for name in ("jun", "neighbor", "islander")):
        raise ValueError("Bridge animation requires all three character designs")
    looks = {name: look(cast[name], i+31) for i,name in enumerate(("jun","neighbor","islander"))}
    shots = []
    for i, (scene, (pattern, prop, effect, identities)) in enumerate(zip(scenes,CUES,strict=True)):
        time = "dusk" if effect=="home_isolated" else "day"
        expected = {"setting":"dock","prop":prop,"effect":effect,"time":time}
        if identities:
            expected["lead"]=identities[0]
        if len(identities)==2:
            expected["partner"]=identities[1]
        prompt = scene.get("image_prompt","").strip().lower()
        if (not prompt.startswith("dock ") or not re.search(pattern,prompt)
                or scene.get("visual_requirements")!=expected
                or scene.get("visual_time")!=time
                or scene.get("visual_cast",[])!=list(identities)):
            raise ValueError(f"Scene {i+1}: missing or mismatched bridge action")
        shots.append({"id":i,"setting":"dock","time":time,"camera":"wide","prop":prop,"effect":effect,
                      "pose":"idle","emotion":"neutral","audio_profile":"world_bridge","chars":[looks[name] for name in identities]})
    return {"width":540,"height":960,"samples":32,"shots":shots}

def verify_decoded_audio(path):
    """Check the encoded AAC, not the safer intermediate narration."""
    report = subprocess.run(
        ["ffmpeg", "-nostats", "-hide_banner", "-i", str(path), "-vn",
         "-af", "ebur128=peak=true", "-f", "null", "-"],
        check=True, capture_output=True, text=True, timeout=40,
    ).stderr
    summary = report.rsplit("True peak:", 1)
    reading = re.search(r"\bPeak:\s*(-?\d+(?:\.\d+)?) dBFS", summary[1]) if len(summary) == 2 else None
    if reading is None or not -36.0 <= float(reading[1]) <= -.2:
        value = f"{reading[1]} dBFS" if reading else "unavailable"
        raise ValueError(f"Expected audible narration with AAC peak headroom, got {value}")
    return float(reading[1])
