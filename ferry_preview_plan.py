"""Ten named actions for a scene-matched Ferry Kingdom episode."""
import re
import subprocess
from shots import look

CUES = (
    (r"\bcaptain rows\b.*\bempty wooden ferry\b.*\bpier\b", "ferry_empty_trip", ("captain",),"day"),
    (r"\bfloodwater pulls\b.*\bpier bell into the river\b", "ferry_bell_lost", (),"day"),
    (r"\bexhausted captain lowers an oar\b.*\bmoored ferry\b", "ferry_tired", ("captain",),"dusk"),
    (r"\bfarmer waves on far pier\b.*\bcaptain squints\b", "ferry_far_wave", ("farmer","captain"),"day"),
    (r"\bnessa points\b.*\bboat lamp\b", "ferry_lamp", ("nessa","captain"),"day"),
    (r"\bnessa and captain raise a pole\b.*\bfar pier\b", "ferry_pole_install", ("nessa","captain"),"day"),
    (r"\bfar pier\b.*\bfarmer pulls a rope\b.*\bbright orange cloth\b", "ferry_signal_raise", ("farmer",),"day"),
    (r"\brows toward the raised orange flag\b", "ferry_answer_signal", ("captain",),"day"),
    (r"\bfarmer lowers the flag as the ferry docks\b", "ferry_signal_lower", ("farmer","captain"),"day"),
    (r"\bfarmer steps onto the ferry\b.*\bwicker pear basket\b", "ferry_boards", ("farmer","captain"),"day"),
)
CAST = {
    "captain":look("green jacket gray pants brown hair",22),
    "farmer":look("golden jacket blue pants black hair",36),
    "nessa":look("teal jacket brown pants black hair",53),
}

def prove(scene,index):
    prompt=scene.get("image_prompt","").strip().lower()
    if not prompt.startswith("ferry "):
        raise ValueError("The ferry proof requires the river landing set")
    matches=[(effect,people,time) for pattern,effect,people,time in CUES if re.search(pattern,prompt)]
    if len(matches)!=1:
        raise ValueError("Missing distinct ferry action")
    effect,people,time=matches[0]
    return {"id":index,"effect":effect,"prop":"none","setting":"ferry","camera":"wide",
            "time":time,"pose":"idle","emotion":"neutral","chars":[CAST[i] for i in people]}

def plan(episode):
    scenes=episode.get("scenes",[])
    if episode.get("kingdom_animation")!="ferry_return_signal_v1" or len(scenes)!=len(CUES):
        raise ValueError("Expected ten ordered ferry scenes")
    shots=[prove(scene,i) for i,scene in enumerate(scenes)]
    if [shot["effect"] for shot in shots]!=[cue[1] for cue in CUES]:
        raise ValueError("Ferry actions are missing, duplicated or out of order")
    return {"width":540,"height":960,"samples":32,"shots":shots}

def verify_decoded_audio(path):
    """Only accept the final encoded AAC when its decoded true peak is safe."""
    summary=subprocess.run(["ffmpeg","-nostats","-hide_banner","-i",str(path),"-vn",
        "-af","ebur128=peak=true","-f","null","-"],check=True,capture_output=True,text=True,timeout=40
    ).stderr.rsplit("True peak:",1)
    reading = re.search(r"\bPeak:\s*(-?\d+(?:\.\d+)?) dBFS", summary[1]) if len(summary)==2 else None
    if not reading or not -36.0<=float(reading[1])<=-.2:
        raise ValueError("Kingdom ferry has missing or out-of-range decoded AAC peaks")
    return float(reading[1])
