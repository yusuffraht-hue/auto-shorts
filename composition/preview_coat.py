"""Render one specifically named, not-yet-approved day-two experiment."""
from pathlib import Path
import json

import coat_plan
import composition_audio
import preview_engine as engine
import quality
import shorts_release

TITLE="Grandma's Last Button"


def main():
    if not engine.compose_named_experiment(True):
        raise RuntimeError("Coat episode requires the exact named offline preview")
    recipe=json.loads(Path(__file__).with_name("coat_unreviewed.json").read_text())
    if recipe.get("title")!=TITLE:
        raise ValueError("Wrong story in the named coat preview")
    report=quality.check(recipe)
    if not report["passed"]:
        raise ValueError("Named coat preview did not pass its structured script checks")
    plan=coat_plan.plan(recipe)
    recipe["style"]="original Town ancestor story"
    for i,scene in enumerate(recipe["scenes"]):
        scene["narration_pacing"]="ending" if i==9 else "action" if i in {0,1,4,8} else "tight"
    video=engine.build_video(recipe,animate=True,authored_plan=plan)
    composition_audio.finishing_check(video)
    shorts_release.verify_media(video)
    if any((engine.OUT/f).exists() for f in ("youtube-pending.json","youtube-receipt.json")):
        raise RuntimeError("Unexpected upload artifact in named preview")
    (engine.OUT/"story.txt").write_text(TITLE+"\n\n"+recipe["full_story"]+"\n")
    (engine.OUT/"quality-report.json").write_text(json.dumps(report,indent=2)+"\n")
    print("Named coat preview complete; no release or history change.")


if __name__=="__main__":
    main()
