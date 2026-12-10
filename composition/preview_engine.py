"""Pipeline for one series (set SERIES=town or anime): story (LLM) -> voice with word timings
(edge-tts) -> images (Pollinations flux) -> vertical video with big word-by-word captions
(ffmpeg) -> YouTube upload -> episode history."""
import asyncio, json, os, pathlib, random, re, shutil, subprocess, textwrap, time, urllib.parse
from copy import deepcopy

import edge_tts
import requests
from llm import call_llm
import editorial
import series
import quality
import shots
import shorts_release
import town_story_gate
import reviewed_registry
import analysis_review_gate
import composition_audio

OUT = pathlib.Path(os.environ.get("SHORTS_OUTPUT", "out"))
OUT.mkdir(parents=True, exist_ok=True)
FONT = os.environ.get("FONT", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
PRIVACY = os.environ.get("PRIVACY", "private")
VOICE = os.environ.get("VOICE", "en-US-AndrewMultilingualNeural")
RATE = os.environ.get("RATE", "+0%")

SERIES = os.environ.get("SERIES", "town")

SHOT_COMPOSITIONS = (
    "wide establishing shot showing the full environment",
    "extreme close-up of the important object or clue",
    "low-angle dramatic shot with strong foreground depth",
    "overhead view showing the layout and surrounding details",
    "side-profile medium shot with a different background",
    "macro detail shot focused on a small visual clue",
    "dynamic diagonal action composition with motion",
    "distant figure framed by a large environment",
    "over-the-shoulder view revealing what the subject sees",
    "wide final reveal with clear foreground and background",
)


def accepted_script(meta, data, hist, report, *, composed_kind=None):
    data.pop("_composed_kind", None)
    data = series.finish(meta, data, hist)
    if composed_kind:
        data["_composed_kind"] = composed_kind
    data["quality_report"] = report
    data["style"], data["voice"] = meta["style"], meta["voice"]
    data["hero"] = data.get("hero") or meta["hero_default"]
    return data


def town_release_gate():
    return (os.environ.get("ORIGINAL_FORMAT") == "town"
            and os.environ.get("EDITORIAL_RESERVE_ONLY") == "1")


def editorial_preview():
    return os.environ.get("EDITORIAL_TEST_LATEST") == "1" and os.environ.get("RENDER_CHECK") == "1"


def composition_mode():
    if os.environ.get("DRAFT_COMPOSITION_ONLY") != "1":
        return False
    if (os.environ.get("DRY_RUN","").lower() != "true"
            or os.environ.get("LOCAL_MEDIA_ONLY")!="1"
            or os.environ.get("GITHUB_EVENT_NAME")=="schedule"):
        raise RuntimeError("Combined trial requires offline, non-scheduled dry-run")
    return True


class NoEditorialReserve(RuntimeError):
    """A production slot has no unused, eligible story."""


def reserve_script(hist, meta):
    """Select the first unused, eligible reviewed script."""
    entries = json.loads((pathlib.Path(__file__).resolve().parents[1] / "editorial_reserve.json").read_text())
    scripts = entries.get(meta["kind"], [])
    if isinstance(scripts, dict):
        scripts = [scripts]
    preview = editorial_preview()
    combined = composition_mode()
    kind=meta["kind"]
    overlay = None
    topics = editorial.load_topics() if combined and kind=="analysis" else ()
    animation_enabled=os.environ.get("SHORTS_ANIMATION")=="1"
    if combined and kind in reviewed_registry.RULES:
        overlay_set=json.loads(pathlib.Path(__file__).with_name("reviewed_fixtures.json").read_text())
        overlay=overlay_set[kind]
        scripts=reviewed_registry.ordered(kind,scripts,overlay,series=meta["series"],
            animation_enabled=animation_enabled,topics=topics,
            preview_title=os.environ.get("EDITORIAL_PREVIEW_TITLE",overlay["title"]) if preview else None)
    reserved_keys = set()
    if preview and not combined:
        title = os.environ.get("EDITORIAL_PREVIEW_TITLE")
        scripts = (item for item in reversed(scripts) if not title or
                   (isinstance(item, dict) and item.get("title") == title))
    elif os.environ.get("EDITORIAL_RESERVE_ONLY") == "1":
        reserved_keys = {record.get("content_key") for record in shorts_release.production_records()}
    used = {episode.get("reserve_id") for episode in hist["episodes"]}
    for data in scripts:
        if not isinstance(data, dict) or not isinstance(data.get("title"), str) or not data["title"].strip():
            print("Skipping malformed editorial reserve entry")
            continue
        reserve_id = data["title"]
        if reserve_id in used:
            continue
        composed_kind=(kind if overlay is not None and data==overlay and
            reviewed_registry.validate(kind,data,series=meta["series"],
                animation_enabled=animation_enabled,topics=topics) else None)
        if combined and preview and not composed_kind:
            continue  # No stand-in if the named reviewed fixture failed validation.
        if town_release_gate() and not preview and not town_story_gate.review_ready(data):
            print("Skipping Town story without matching visual review:", reserve_id)
            continue
        chosen_meta = meta
        if meta["series"] == "anime":
            topic_id = data.get("topic_id")
            avoid = {topic["id"] for topic in editorial.load_topics() if topic["id"] != topic_id}
            try:
                chosen_meta = series.build("anime", hist, avoid)
            except RuntimeError:
                continue
            if chosen_meta.get("topic_id") != topic_id:
                continue
        report = quality.check(data, hist)
        if not report["passed"]:
            print("Editorial reserve failed quality checks:", report["issues"])
            continue
        if not composed_kind and shots.has_visual_requirements(data):
            if chosen_meta["series"] != "town" or os.environ.get("SHORTS_ANIMATION") != "1":
                print("Skipping editorial script requiring the town animation renderer:", reserve_id)
                continue
            try:
                shots.verify_visual_requirements(data, shots.plan(data, animation=True)["shots"])
            except ValueError as error:
                print("Skipping editorial script with unsupported visual beat:", reserve_id, error)
                continue
        # A prepared upload can be reserved in the ledger without having entered episode history.
        candidate_history = deepcopy(hist) if reserved_keys else hist
        result = (accepted_script(chosen_meta,data,candidate_history,report,composed_kind=composed_kind) if composed_kind
                  else accepted_script(chosen_meta,data,candidate_history,report))
        if reserved_keys and shorts_release.identity({"metadata": _youtube_upload_body(result)}) in reserved_keys:
            print("Skipping reserved editorial script:", reserve_id)
            continue
        print("Using editorial reserve for", meta["kind"], reserve_id)
        hist.update(candidate_history)
        hist["episodes"][-1]["reserve_id"] = reserve_id
        return result
    return None


def write_script(hist):
    """Generate, quality-check and repair a story before recording it in history."""
    if os.environ.get("EDITORIAL_RESERVE_ONLY") == "1":
        try:
            meta = series.build(SERIES, hist)
        except RuntimeError as error:
            raise NoEditorialReserve(str(error)) from error
        if data := reserve_script(hist, meta):
            return data
        if town_release_gate():
            raise NoEditorialReserve("No unused Town story passed the story and visual review")
        raise NoEditorialReserve("No unused editorial reserve passed the quality gate")
    avoid = set()
    last_provider_error = None
    for _ in range(5):
        try:
            meta = series.build(SERIES, hist, avoid)
        except RuntimeError:
            break
        feedback = ""
        for _ in range(2):
            try:
                data = json.loads(call_llm(meta["prompt"] + feedback))
            except RuntimeError as error:
                last_provider_error = error
                print("Script provider failed for this draft:", error)
                break
            last_provider_error = None
            if data.get("skip"):
                print("LLM skipped", meta.get("work"), "- trying another")
                break
            report = quality.check(data, hist)
            if report["passed"]:
                return accepted_script(meta, data, hist, report)
            print("story quality gate rejected draft:", report["issues"])
            feedback = (
                "\n\nQUALITY REPAIR: Correct the specific issues below in the previous draft. "
                "Preserve the title, premise, source facts and scene order. "
                "Keep fields that already pass and return the full corrected JSON.\nIssues: "
                + "; ".join(report["issues"])
                + "\nPrevious draft JSON:\n"
                + json.dumps(data, ensure_ascii=True)
            )
        avoid.add(meta.get("topic_id") or meta.get("work"))
        if reserve := reserve_script(hist, meta):
            return reserve
    raise RuntimeError("could not generate a story that passed the quality gate") from last_provider_error


def get_image(prompt, path, seed):
    """Pollinations free tier allows 1 image per ~45s per IP, so wait out 402 limits."""
    import cloudflare_images
    if cloudflare_images.generate(prompt, path):
        print("image: Cloudflare FLUX")
        return
    base = "https://image.pollinations.ai/prompt/" + urllib.parse.quote(prompt)
    for attempt in range(12):
        model = "&model=flux" if attempt < 8 else ""
        url = f"{base}?width=1080&height=1920&nologo=true&seed={seed}{model}"
        wait = 10
        try:
            r = requests.get(url, timeout=240)
            ok = r.status_code == 200 and r.content[:3] in (b"\xff\xd8\xff", b"\x89PN")
            print("image:", r.status_code, len(r.content), "ok" if ok else r.text[:120])
            if ok:
                path.write_bytes(r.content)
                time.sleep(48)
                return
            m = re.search(r"Retry after (\d+)s", r.text)
            if m:
                wait = int(m.group(1)) + 3
            elif r.status_code == 402 or "FREE_LIMIT" in r.text:
                wait = 48
            else:
                wait = 20
        except requests.RequestException as e:
            print("image retry:", e)
        time.sleep(wait)
    raise RuntimeError("image generation failed")


def local_voice(text, path):
    speech = path.with_suffix(".txt")
    speech.write_text(text)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                    f"flite=textfile={speech}:voice=slt", str(path)],
                   check=True, capture_output=True)


async def tts_words(text, path):
    """Synthesize narration and return word timings when available."""
    if os.environ.get("LOCAL_MEDIA_ONLY") == "1":
        from offline_narration import synthesize

        try:
            if synthesize(text, path):
                return []
        except Exception as error:
            print(f"Kokoro synthesis failed ({type(error).__name__})")
        print("Narration: offline Flite fallback")
        local_voice(text, path)
        return []
    voices = [VOICE, "en-US-AndrewNeural", "en-US-GuyNeural", "en-US-AriaNeural"]
    for attempt, voice in enumerate(voices * 2):
        words = []
        try:
            try:
                com = edge_tts.Communicate(text, voice, rate=RATE, boundary="WordBoundary")
            except TypeError:
                com = edge_tts.Communicate(text, voice, rate=RATE)
            with open(path, "wb") as f:
                async for ch in com.stream():
                    if ch["type"] == "audio":
                        f.write(ch["data"])
                    elif ch["type"] == "WordBoundary":
                        s = ch["offset"] / 1e7
                        words.append((s, s + ch["duration"] / 1e7, ch["text"]))
            if pathlib.Path(path).stat().st_size > 1000:
                return words
        except Exception as e:
            print("tts retry:", voice, repr(e)[:120])
        await asyncio.sleep(2 + attempt)
    print("tts: falling back to local narration")
    local_voice(text, path)
    return []


def duration(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                   "-of", "csv=p=0", str(path)])
    return float(out.strip())


def even_words(text, dur):
    ws = text.split()
    step = dur / max(len(ws), 1)
    return [(i * step, (i + 1) * step, w) for i, w in enumerate(ws)]


def chunks(words, dur):
    """Group words into readable 2-3 word caption chunks with start/end times."""
    groups, cur = [], []
    for w in words:
        if cur and (len(cur) >= 3 or len(" ".join(x[2] for x in cur + [w])) > 24):
            groups.append(cur)
            cur = []
        cur.append(w)
    if cur:
        groups.append(cur)
    out = []
    for i, g in enumerate(groups):
        start = g[0][0]
        end = groups[i + 1][0][0] if i + 1 < len(groups) else dur
        out.append((start, end, " ".join(x[2] for x in g)))
    return out


def caption_font_size(text):
    """Shrink long uppercase captions so their text and box stay inside the 1080px frame."""
    length = max(len(str(text or "")), 1)
    estimated_width_per_character = 0.82
    available_width = 820  # leaves room for padding and the app's right-side controls
    return max(24, min(76, int(available_width / (estimated_width_per_character * length))))


def scene_audio(i, scene):
    path = OUT / f"s{i}.mp3"
    words = asyncio.run(tts_words(scene["line"], path))
    spoken = duration(path)
    padding = .35
    pace = scene.get("narration_pacing")
    if (isinstance(pace, str) and pace in {"tight", "action", "ending"} and not words
            and os.environ.get("LOCAL_MEDIA_ONLY") == "1"):
        from narration_pacing import trim_edges

        try:
            paced_path = trim_edges(path, spoken)
        except (OSError, subprocess.SubprocessError, ValueError):
            paced_path = path
        if paced_path != path:
            path = paced_path
            spoken = duration(path)
        padding = {"tight": .16, "action": .28, "ending": .41}[pace]
    if not words and os.environ.get("SHORTS_CAPTION_ALIGNMENT") == "1":
        from caption_timing import timings

        words = timings(path, scene["line"], spoken)
    if not words:
        words = even_words(scene["line"], spoken)
    return path, spoken + padding, words


def action_audio(shot, frames):
    """Mix a quiet, synthesized cue for an action the renderer actually shows."""
    voice_only = [], ["-af", "loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=0.82:level=0,apad"]
    if shot is None:
        return voice_only

    motion_duration = (frames - 1) / 25
    if shot.get("colorReveal") or (shot.get("effect") == "lift" and shot["prop"] not in {"bench", "door"}):
        reveal = shot.get("colorReveal")
        start = motion_duration * (.09 if reveal else .16)
        length = min(.36 if reveal else .24, frames / 25 - start)
        frequency, rise = (520, 640) if reveal else (300, 580)
        sound = (f"aevalsrc=sin(2*PI*({frequency}*t+{rise}*t*t))*exp(-7*t)"
                 f":s=44100:d={length:.6f}")
        envelope = f"volume=0.047,afade=d=0.025,afade=t=out:st={length / 2:.6f}:d={length / 2:.6f}"
    elif shot["pose"] == "run":
        # The first stride peak in the animation is at pi / (2 * 15) seconds.
        start = .105
        length = min(1.24, frames / 25 - start)
        if length <= .06:
            return voice_only
        sound = ("aevalsrc=sin(2*PI*95*t)*exp(-90*mod(t\\,0.20944))"
                 f":s=44100:d={length:.6f}")
        envelope = f"volume=0.021,afade=t=out:st={length - .06:.6f}:d=0.06"
    elif shot.get("effect") == "rain" and shot["prop"] == "bench":
        start = 0
        length = frames / 25
        fade = min(.16, length / 2)
        sound = f"anoisesrc=color=pink:seed=42:sample_rate=44100:duration={length:.6f}"
        envelope = ("highpass=f=600,lowpass=f=3300,volume=0.023,"
                    f"afade=d={fade:.6f},afade=t=out:st={length - fade:.6f}:d={fade:.6f}")
    else:
        return voice_only

    return ["-f", "lavfi", "-i", sound], [
        "-filter_complex",
        "[1:a]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100,apad[voice];"
        f"[2:a]{envelope},adelay={round(start * 1000)}:all=1[cue];"
        "[voice][cue]amix=inputs=2:duration=first:normalize=0,"
        "alimiter=limit=0.82:level=0:latency=1[audio]",
        "-map", "0:v", "-map", "[audio]",
    ]


def make_clip(i, scene, hero, seed, style, *, denoise=8, audio=None, animated_shot=None):
    img, clip = OUT / f"s{i}.jpg", OUT / f"s{i}.mp4"
    aud, dur, words = audio or scene_audio(i, scene)
    caps = chunks(words, dur)
    frames = max(2, round(dur * 25))
    if animated_shot is not None:
        img = OUT / f"motion_{i}.mp4"
        vf = "scale=1080:1920:flags=lanczos,setsar=1"
    else:
        prompt = (f"{scene['image_prompt']}. Composition: {SHOT_COMPOSITIONS[i % len(SHOT_COMPOSITIONS)]}. "
                  f"Visual anchor: {hero}. {style}")
        shot = OUT / f"shot_{i}.png"
        if shot.exists():
            img, pre = shot, f"nlmeans=s={denoise}:p=7:r=15,"
        else:
            if os.environ.get("LOCAL_MEDIA_ONLY") == "1":
                raise RuntimeError(f"Missing local illustration for scene {i + 1}")
            get_image(prompt, img, seed)
            pre = ""
        motion = f"(1-cos(PI*on/{frames - 1}))/2"
        zoom = f"1.01+0.09*{motion}" if i % 2 == 0 else f"1.10-0.09*{motion}"
        vf = (pre + "scale=1620:2880:force_original_aspect_ratio=increase,crop=1620:2880,"
              f"zoompan=z='{zoom}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={frames}:s=1080x1920:fps=25")
    for k, (s, e, txt) in enumerate(caps):
        cf = OUT / f"c{i}_{k}.txt"
        cf.write_text(txt.upper())
        vf += (f",drawtext=fontfile={FONT}:textfile={cf}:expansion=none:fontcolor=white:"
               f"fontsize={caption_font_size(txt)}:box=1:boxcolor=0x10141d@0.84:boxborderw=14:"
               f"x=(w-text_w)/2-36:y=h*0.71-text_h/2:"
               f"enable='gte(t,{s:.4f})*lt(t,{e:.4f})'")
    adjustment=composition_audio.adjustment(scene.get("_composed_kind"),animated_shot,frames)
    cue_input, audio_filter = adjustment if adjustment is not None else action_audio(animated_shot, frames)
    subprocess.run(
        ["ffmpeg", "-y", "-filter_threads", "2", "-filter_complex_threads", "2",
         "-i", str(img), "-i", str(aud), *cue_input, "-vf", vf, *audio_filter,
         "-t", f"{frames / 25:.2f}", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-threads", "2", "-pix_fmt", "yuv420p", "-c:a", "aac",
         "-ar", "44100", str(clip)],
        check=True, capture_output=True)
    return clip


def blender_stills(data):
    """Town series: render consistent 3D blocky-town stills with Blender (free, CPU).
    Any failure just falls back to AI images for the scenes without a still."""
    if os.environ.get("USE_BLENDER") != "1" or not shutil.which("blender"):
        return
    try:
        import shots
        spec = shots.plan(data)
        if os.environ.get("RENDER_CHECK") == "1":
            spec.update(width=288, height=512, samples=4)
        (OUT / "shots.json").write_text(json.dumps(spec))
        t0 = time.time()
        r = subprocess.run(["blender", "-b", "-t", "4", "-noaudio", "-P", "blender/render_shots.py", "--",
                            str(OUT / "shots.json"), str(OUT)],
                           capture_output=True, text=True, timeout=1800)
        print("blender:", r.returncode, "%.0fs" % (time.time() - t0),
              [l for l in r.stdout.splitlines() if l.startswith("SHOT")][-12:], r.stderr[-300:])
    except Exception as e:
        print("blender stills failed, using AI images:", repr(e)[:200])


def animate_town(data, audio, *, spec=None):
    if spec is None:
        spec = shots.plan(data, animation=True)
    preview = os.environ.get("RENDER_CHECK") == "1"
    spec.update(width=360 if preview else 540, height=640 if preview else 960)
    story = " ".join(scene["line"] for scene in data["scenes"]).casefold()
    spec["colorStory"] = ("clock" in story and "color" in story and "orb" in story
                          and spec["shots"][-1]["setting"] == "street")
    spec["shots"][-1]["colorReveal"] = spec["colorStory"]
    for shot, (_, duration, _) in zip(spec["shots"], audio, strict=True):
        shot["frames"] = max(2, round(duration * 25))
    if sum(shot["frames"] for shot in spec["shots"]) > 1800:
        raise ValueError("Animation exceeds the episode frame budget")
    path = OUT / "animation-spec.json"
    path.write_text(json.dumps(spec))
    subprocess.run(["node", str(pathlib.Path(__file__).parent / "animation/render.mjs"), str(path), str(OUT)],
                   check=True, timeout=900)
    if not all((OUT / f"motion_{i}.mp4").stat().st_size > 1024 for i in range(len(audio))):
        raise ValueError("Animation produced an incomplete clip")
    return spec["shots"]


def compose_named_experiment(animate, title="Grandma's Last Button"):
    keys = {
        "Grandma's Last Button": "TOWN_COAT_PREVIEW_TITLE",
        "The Queen Who Moved Market Day": "KINGDOM_MARKET_PREVIEW_TITLE",
        "The Park Where Shadows Stayed": "WORLD_SHADOW_PREVIEW_TITLE",
        "The Letters That Never Got Wet": "MYSTERY_LETTERS_PREVIEW_TITLE",
    }
    key = keys.get(title)
    return (key is not None and animate and composition_mode() and editorial_preview()
            and os.environ.get(key)==title
            and all(not os.environ.get(other) for other in keys.values() if other != key))


def build_video(data, *, denoise=8, animate=False, authored_plan=None):
    hero = data.get("hero") or "a friendly blocky toy character with a bright jacket"
    seed = random.randint(1, 10**6)  # one seed for the whole video keeps the look consistent
    composed_kind=data.get("_composed_kind") if composition_mode() else None
    visual_requirements = shots.has_visual_requirements(data)
    plan = None
    if authored_plan is not None:
        if not compose_named_experiment(animate,data.get("title")):
            raise ValueError("Override plans require a named offline animation experiment")
        plan=authored_plan
    elif composed_kind and composed_kind!="analysis":
        if not animate:
            raise ValueError("Composed scenes require their animation renderer")
        plan=reviewed_registry.plan_for_validated(composed_kind,data)
        for shot in plan["shots"]:
            shot["_composed_kind"]=composed_kind
    elif visual_requirements:
        if not animate:
            raise ValueError("Required visual beats need the town animation renderer")
        plan = shots.plan(data, seed=seed, animation=True)
        shots.verify_visual_requirements(data, plan["shots"])
    scenes=data["scenes"]
    if composed_kind:
        scenes=[{**scene,"_composed_kind":composed_kind} for scene in scenes]
        for scene in scenes:
            if composed_kind=="mystery":
                scene.setdefault("narration_pacing", "action" if scene.get("mystery_cue") in
                    ("bell_after_hours","pencil_rings_bell","quiet_cup") else "tight")
            if composed_kind=="kingdom":
                scene.setdefault("narration_pacing", "action" if scene.get("kingdom_cue") in
                    ("ferry_bell_lost","ferry_signal_raise","ferry_boards") else "tight")
    audio = [scene_audio(i, scene) for i, scene in enumerate(scenes)] if animate else None
    animated_shots = [None] * len(data["scenes"])
    if animate:
        try:
            animated_shots = animate_town(data, audio, spec=plan) if plan else animate_town(data, audio)
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            print(f"Animation failed ({type(error).__name__})")
            if plan or composed_kind or visual_requirements or os.environ.get("RENDER_CHECK") == "1" or town_release_gate():
                raise
            blender_stills(data)
    clips = [make_clip(i, scene, hero, seed, data["style"], denoise=denoise,
                       audio=audio[i] if audio else None, animated_shot=animated_shots[i])
             for i, scene in enumerate(scenes)]
    lst = OUT / "list.txt"
    lst.write_text("".join(f"file '{c.name}'\n" for c in clips))
    final = OUT / "final.mp4"
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-c", "copy", "-movflags", "+faststart", str(final)], check=True, capture_output=True)
    if composed_kind:
        composition_audio.finishing_check(final)
    return final


def _youtube_upload_body(data):
    return {
        "snippet": {
            "title": data["title"][:90] + " #Shorts",
            "description": data["description"] + "\n\nAI-generated visuals and voice. #Shorts",
            "tags": data.get("tags", [])[:15], "categoryId": "24"},
        "status": {"privacyStatus": PRIVACY, "selfDeclaredMadeForKids": False,
                   "containsSyntheticMedia": True},
    }


def analysis_images(data):
    scenes = data["scenes"]
    cues = [scene.get("analysis_visual_cue") for scene in scenes]
    authored = any("analysis_visual_cue" in scene for scene in scenes)
    if authored:
        from analysis_cards import CUES, draw_card

        if len(cues) != 10 or any(not isinstance(cue, str) or cue not in CUES for cue in cues):
            raise ValueError("Every authored Analysis beat needs a supported visual cue")
        for index, cue in enumerate(cues):
            draw_card(OUT / f"shot_{index}.png", cue)
        return
    from trend_video import illustrate
    for index, scene in enumerate(scenes):
        illustrate(OUT / f"shot_{index}.png", ("QUESTION" if index == 0 else
                   "TAKEAWAY" if index + 1 == len(scenes) else "ANIME & NOVEL STORIES"),
                   data["title"], scene["line"], index, visual="analysis")


def main():
    if not composition_mode():
        raise RuntimeError("Use explicit offline composition preview mode")
    preview=editorial_preview()
    hist={"episodes":[],"works":{},"log":{}} if preview else series.load(SERIES)
    data=write_script(hist)
    composed_kind=data.get("_composed_kind")
    if not composed_kind:
        raise RuntimeError("No reviewed composed story was selected; refusing an ordinary fallback")
    global VOICE
    if not os.environ.get("VOICE"):
        VOICE=data["voice"]
    (OUT/"quality-report.json").write_text(json.dumps(data["quality_report"],indent=2))
    (OUT/"story.txt").write_text(data["title"]+"\n\n"+data["full_story"]+"\n\n"+
                               " ".join("#"+t.replace(" ","") for t in data["tags"]))
    if composed_kind=="analysis":
        if SERIES!="anime" or not analysis_review_gate.authored(data):
            raise ValueError("Expected the exact reviewed Analysis diagrams")
        analysis_images(data)
        video=build_video(data)
    else:
        if SERIES!="town" or os.environ.get("SHORTS_ANIMATION")!="1":
            raise ValueError("Expected the exact reviewed animated story")
        video=build_video(data,denoise=24,animate=True)
    shorts_release.verify_media(video)
    if any((OUT/item).exists() for item in ("youtube-pending.json","youtube-receipt.json")):
        raise RuntimeError("The preview output directory contains an upload record")
    print("Offline composition preview rendered; no upload and no history changes.")


if __name__ == "__main__":
    main()
