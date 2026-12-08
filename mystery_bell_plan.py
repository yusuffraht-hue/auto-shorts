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
