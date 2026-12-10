from pathlib import Path
import json
import os

if (os.environ.get("LOCAL_MEDIA_ONLY")!="1" or os.environ.get("DRY_RUN")!="true"
    or os.environ.get("GITHUB_EVENT_NAME")=="schedule"
    or os.environ.get("MYSTERY_LETTERS_PREVIEW_TITLE")!="The Letters That Never Got Wet"):
    raise SystemExit("Only the named local-only draft preview is allowed")

import letters_plan
import composition_audio
import preview_engine as engine
import quality
import shorts_release
from shots import look

recipe=json.loads(Path(__file__).with_name("letters_unreviewed.json").read_text())
if not engine.compose_named_experiment(True, recipe["title"]):
    raise SystemExit("Preview flags or experiment isolation failed")
if recipe["title"]!=os.environ["MYSTERY_LETTERS_PREVIEW_TITLE"]:
    raise SystemExit("Invalid draft title")
letters_plan.audit(recipe)
report=quality.check(recipe)
if not report["passed"]:
    raise SystemExit(str(report))
cast={n:look(h,i+53) for i,(n,h) in enumerate(recipe["story_cast"].items())}
shots=[dict(id=i,setting="library",effect=letters_plan.known[s["cue"]],prop="none",time="day",camera="medium",pose="idle",emotion="neutral",chars=[cast[n] for n in s["cast"]]) for i,s in enumerate(recipe["scenes"])]
for i,s in enumerate(recipe["scenes"]):
    s["narration_pacing"] = "ending" if i==9 else "action" if i in {0,3,4,8} else "tight"
recipe["style"]="original animated grounded post-office mystery"
video=engine.build_video(recipe,animate=True,authored_plan=dict(width=540,height=960,samples=32,shots=shots))
composition_audio.finishing_check(video)
shorts_release.verify_media(video)
if any(engine.OUT.glob("youtube-*")):
    raise SystemExit("Unexpected release artifact")
(engine.OUT/"story.txt").write_text(recipe["title"]+"\n\n"+recipe["full_story"]+"\n")
(engine.OUT/"quality-report.json").write_text(json.dumps(report,indent=2)+"\n")
print("Rendered named draft only:",video)
