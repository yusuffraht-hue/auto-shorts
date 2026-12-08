"""Ten named actions for a scene-matched Ferry Kingdom episode."""
import re
import hashlib
import json
import subprocess
from pathlib import Path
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

def decoded_peak(path):
    """Measure reconstructed AAC true peaks, not pre-encode audio."""
    summary=subprocess.run(["ffmpeg","-nostats","-hide_banner","-i",str(path),"-vn",
        "-af","ebur128=peak=true","-f","null","-"],check=True,capture_output=True,text=True,timeout=40
    ).stderr.rsplit("True peak:",1)
    reading = re.search(r"\bPeak:\s*(-?\d+(?:\.\d+)?) dBFS", summary[1]) if len(summary)==2 else None
    if not reading:
        raise ValueError("Kingdom ferry has no measurable decoded AAC peak")
    return float(reading[1])


def verify_decoded_audio(path):
    peak=decoded_peak(path)
    if not -36.0<=peak<=-.2:
        raise ValueError(f"Kingdom ferry decoded AAC peak is {peak:.1f} dBFS")
    return peak


def ensure_audio_headroom(path):
    """Attenuate only if needed, then verify the final MP4 before replacing it."""
    path=Path(path)
    peak=decoded_peak(path)
    if -36.0<=peak<=-.2:
        return peak
    if not -.2<peak<=6:
        raise ValueError(f"Kingdom ferry decoded AAC peak is {peak:.1f} dBFS")
    candidate=path.with_name(path.stem+".audio-check.mp4")
    gain=-3.1-peak
    try:
        subprocess.run(["ffmpeg","-v","error","-y","-i",str(path),"-map","0:v:0","-map","0:a:0",
            "-c:v","copy","-af",f"volume={gain:.2f}dB:precision=double","-c:a","aac","-b:a","160k",
            "-movflags","+faststart",str(candidate)],check=True,capture_output=True,timeout=90)
        corrected=verify_decoded_audio(candidate)
        candidate.replace(path)
        return corrected
    finally:
        candidate.unlink(missing_ok=True)

def recipe_digest(data):
    recipe={k:data.get(k) for k in ("title","description","full_story","hero","scenes","kingdom_animation")}
    return hashlib.sha256(json.dumps(recipe,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()


def review_ready(data):
    if not isinstance(data,dict) or data.get("kingdom_animation")!="ferry_return_signal_v1":
        return False
    r=data.get("kingdom_review")
    if not isinstance(r,dict) or r.get("story_sha256")!=recipe_digest(data):
        return False
    if not re.fullmatch(r"[a-f0-9]{64}",str(r.get("render_sha256",""))):
        return False
    if not re.fullmatch(r"https://github\.com/yusuffraht-hue/auto-shorts/actions/runs/[0-9]+",str(r.get("run_url",""))):
        return False
    scores=r.get("scores")
    if not isinstance(scores,dict) or any(type(scores.get(c)) is not int or scores[c]!=5
         for c in ("premise","hook","stakes","agency","payoff","renderability")):
        return False
    evidence=r.get("visual_evidence")
    if not isinstance(evidence,list) or len(evidence)!=3:
        return False
    if any(not isinstance(e,dict) or type(e.get("second")) not in (int,float)
         or not isinstance(e.get("observation"),str) or len(e["observation"])<8 for e in evidence):
        return False
    a,b,c=[e["second"] for e in evidence]
    return 0<=a<=1 and a<b<c<=180
