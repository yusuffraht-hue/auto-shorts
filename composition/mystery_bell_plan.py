"""Scene-matched plan for The Bell That Rang After Closing."""
import re
import subprocess

CUES = (
    (r'\bcounter bell rings after closing\b',"bell_after_hours","night"),
    (r'\bpaper loop\b.*\bagainst the shelf\b',"paper_loop_evidence","day"),
    (r'\bpaper edge\b.*\brises in warm air\b',"paper_rises","day"),
    (r'\bopens the heater vent\b.*\bunder the counter\b',"open_heater_vent","day"),
    (r'\bsmall scrap\b.*\blifts over the vent\b',"scrap_lifts","day"),
    (r'\bpresses paper\b.*\bbell button stays up\b',"pressure_test","day"),
    (r'\bpencil balances\b.*\bshelf above the bell\b',"pencil_balanced","day"),
    (r'\bcurling paper ring nudges\b.*\bpencil above the bell\b',"paper_tips_pencil","day"),
    (r'\bwooden pencil presses the bell button\b',"pencil_rings_bell","day"),
    (r'\bpencil rests inside a cup\b.*\bbell stays still\b',"quiet_cup","night"),
)


def plan(data):
    if data.get("mystery_animation") != "library_bell_v1":
        raise ValueError("Unknown Mystery animation")
    scenes = data.get("scenes")
    if not isinstance(scenes,list) or len(scenes)!=len(CUES):
        raise ValueError("Mystery bell needs ten ordered scenes")
    shots=[]
    for i,(scene,(pattern,effect,time)) in enumerate(zip(scenes,CUES,strict=True)):
        prompt=scene["image_prompt"].strip().casefold()
        if not prompt.startswith("library ") or not re.search(pattern,prompt) or scene.get("mystery_cue")!=effect:
            raise ValueError(f"Scene {i+1}: unmatched bell mystery action")
        shots.append({"id":i,"setting":"library","time":time,"camera":"closeup","prop":"bell",
                      "effect":effect,"pose":"idle","emotion":"neutral","chars":[]})
    return {"width":540,"height":960,"samples":32,"shots":shots}


def chime_timing(shot,frames):
    fractions={"bell_after_hours":.39,"pencil_rings_bell":.58}
    if shot["effect"] not in fractions:
        return None
    start=fractions[shot["effect"]]*(frames-1)/25
    return (start,min(.42,frames/25-start))

def verify_decoded_audio(path):
    summary = subprocess.run(
        ["ffmpeg", "-nostats", "-hide_banner", "-i", str(path), "-vn", "-af",
         "ebur128=peak=true", "-f", "null", "-"],
        check=True, capture_output=True, text=True, timeout=40,
    ).stderr.rsplit("True peak:",1)
    reading = re.search(r"\bPeak:\s*(-?\d+(?:\.\d+)?) dBFS", summary[1]) if len(summary)==2 else None
    if not reading or not -36 <= float(reading[1]) <= -.2:
        raise ValueError("Mystery preview has missing or out-of-range decoded AAC peaks")
    return float(reading[1])


def recipe_digest(data):
    import hashlib
    import json

    keys=("title","description","full_story","scenes","mystery_animation")
    recipe={k:data.get(k) for k in keys}
    return hashlib.sha256(json.dumps(recipe,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()


def review_ready(data):
    if not isinstance(data,dict) or data.get("mystery_animation")!="library_bell_v1":
        return False
    r=data.get("mystery_review")
    if not isinstance(r,dict) or r.get("story_sha256")!=recipe_digest(data):
        return False
    if not re.fullmatch(r"[a-f0-9]{64}",str(r.get("render_sha256",""))):
        return False
    if not re.fullmatch(r"https://github\.com/yusuffraht-hue/auto-shorts/actions/runs/[0-9]+",str(r.get("run_url",""))):
        return False
    criteria=("premise","hook","clues","reveal","ending","renderability")
    scores=r.get("scores")
    if not isinstance(scores,dict) or any(type(scores.get(c)) is not int or scores[c]!=5 for c in criteria):
        return False
    evidence=r.get("visual_evidence")
    if not isinstance(evidence,list) or len(evidence)!=3:
        return False
    if any(not isinstance(e,dict) or type(e.get("second")) not in (int,float)
           or not isinstance(e.get("observation"),str) or len(e["observation"])<8 for e in evidence):
        return False
    a,b,c=[e["second"] for e in evidence]
    return 0<=a<=1 and a<b<c<=180
