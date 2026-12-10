from pathlib import Path
import json
import os

if (os.environ.get("LOCAL_MEDIA_ONLY")!="1" or os.environ.get("DRY_RUN")!="true"
    or os.environ.get("GITHUB_EVENT_NAME")=="schedule"
    or os.environ.get("WORLD_SHADOW_PREVIEW_TITLE")!="The Park Where Shadows Stayed"):
    raise SystemExit("Only the named local-only draft preview is allowed")

import shadow_plan
import composition_audio
import preview_engine as engine
import quality
import shorts_release

recipe=json.loads(Path(__file__).with_name("shadow_unreviewed.json").read_text())
if not engine.compose_named_experiment(True, recipe["title"]):
    raise SystemExit("Preview flags or experiment isolation failed")
if recipe["title"]!=os.environ["WORLD_SHADOW_PREVIEW_TITLE"]:
    raise SystemExit("Invalid draft title")
report=quality.check(recipe)
if not report["passed"]:
    raise SystemExit(str(report))
for i,s in enumerate(recipe["scenes"]):
    s["narration_pacing"] = "ending" if i==9 else "action" if i in {0,3,4,8} else "tight"
recipe["style"]="original animated fantasy world tale"
video=engine.build_video(recipe,animate=True,authored_plan=shadow_plan.plan(recipe))
composition_audio.finishing_check(video)
shorts_release.verify_media(video)
if any(engine.OUT.glob("youtube-*")):
    raise SystemExit("Unexpected release artifact")
(engine.OUT/"story.txt").write_text(recipe["title"]+"\n\n"+recipe["full_story"]+"\n")
(engine.OUT/"quality-report.json").write_text(json.dumps(report,indent=2)+"\n")
print("Rendered named draft only:",video)
