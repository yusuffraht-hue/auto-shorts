"""Turn story scenes into Blender shot specs using simple keyword rules (no extra LLM calls)."""
import random
import re

COLORS = {"red": (0.85, 0.12, 0.12), "blue": (0.15, 0.35, 0.85), "green": (0.15, 0.6, 0.25),
          "yellow": (0.95, 0.8, 0.15), "orange": (0.95, 0.5, 0.1), "purple": (0.55, 0.25, 0.75),
          "pink": (0.95, 0.5, 0.7), "black": (0.07, 0.07, 0.08), "white": (0.92, 0.92, 0.92),
          "gray": (0.5, 0.5, 0.52), "grey": (0.5, 0.5, 0.52), "brown": (0.4, 0.25, 0.12),
          "teal": (0.1, 0.6, 0.6), "blonde": (0.9, 0.75, 0.3), "golden": (0.9, 0.75, 0.3)}
BRIGHT = [COLORS[k] for k in ("red", "blue", "green", "yellow", "orange", "purple", "pink", "teal")]
SKINS = [(0.95, 0.8, 0.6), (0.85, 0.65, 0.45), (0.65, 0.45, 0.3), (0.45, 0.3, 0.2), (0.98, 0.85, 0.7)]
HAIRS = [COLORS[k] for k in ("black", "brown", "orange", "blonde", "red")]
CAMS = ["wide", "medium", "closeup", "low", "medium", "over", "closeup", "wide", "low", "closeup"]


def _has(t, words):
    return any(w in t for w in words)


def look(hero_text, seed):
    rnd = random.Random(seed)
    words = (hero_text or "").lower().replace(",", " ").replace(".", " ").split()
    shirt = pants = hair = None
    for i, w in enumerate(words):
        if w in COLORS and i + 1 < len(words):
            nxt = words[i + 1]
            if nxt.startswith("hair") and hair is None:
                hair = COLORS[w]
            elif nxt in ("pants", "jeans", "shorts", "trousers", "overalls", "skirt") and pants is None:
                pants = COLORS[w]
            elif shirt is None and nxt not in ("hair", "haired", "eyes"):
                shirt = COLORS[w]
    shirt = shirt or rnd.choice(BRIGHT)
    pants = pants or rnd.choice([(0.15, 0.2, 0.5), (0.2, 0.2, 0.25), (0.35, 0.3, 0.25)])
    return {"role": "hero", "shirt": shirt, "pants": pants, "skin": rnd.choice(SKINS),
            "hair": hair or rnd.choice(HAIRS)}


STORYBOARD_ACTIONS = {
    "book", "rewind", "finish", "debt", "birthday", "saved-seat", "hurry",
    "return", "gift", "ribbon", "swatches", "blue", "yellow", "lost",
    "number", "awnings", "crates", "turn-crates", "trail", "arrive",
    "wet-trail", "dry-tile", "window", "wind-rack", "muddy-wheels",
    "umbrella", "wheel-test", "tile-crossing", "drip", "wheel-reveal",
}
STORYBOARD_LOCATIONS = {"street", "park", "classroom", "house", "market", "underground", "library"}


def authored_shots(storyboard, hero, seed, scene_count):
    frames = storyboard["shots"]
    if len(frames) != scene_count:
        raise ValueError("An authored storyboard must cover every narrated scene")
    cast = {"hero": hero}
    for index, (name, appearance) in enumerate(storyboard["cast"].items(), 1):
        if name == "hero":
            raise ValueError("Use the story's existing hero description")
        cast[name] = look(appearance, seed + index)
    shots = []
    for index, (location, action, *actors) in enumerate(frames):
        if location not in STORYBOARD_LOCATIONS or action not in STORYBOARD_ACTIONS:
            raise ValueError(f"Unknown storyboard location or action in scene {index + 1}")
        if any(name not in cast for name in actors):
            raise ValueError(f"Unknown storyboard actor in scene {index + 1}")
        shots.append({
            "id": index, "setting": location, "time": "day", "beat": action,
            "pose": "idle", "camera": "medium", "prop": "none",
            "chars": [{**cast[name], "role": name} for name in actors],
        })
    return shots


def plan(data, seed=1, *, animation=False):
    rnd = random.Random(seed)
    hero = look(data.get("hero", ""), seed)
    if "storyboard" in data:
        if not animation:
            raise ValueError("Authored actions require the animated renderer")
        shots = authored_shots(data["storyboard"], hero, seed, len(data["scenes"]))
        return {"width": 720, "height": 1280, "samples": 32, "shots": shots}
    shots = []
    inside_underground = False
    for i, sc in enumerate(data["scenes"]):
        line = sc.get("line", "").lower()
        prompt = sc.get("image_prompt", "").strip().lower()
        t = line + " " + prompt
        first = prompt.replace(",", " ").split()[:1]
        if _has(t, ("outside", "emerges", "emerge", "escapes the tunnel", "back above ground",
                    "returns to street", "the next morning", "back at school")):
            inside_underground = False
        if _has(t, ("cavern", "cave", "tunnel", "basement", "hollow", "chamber", "sewer",
                    "crypt", "subterranean", "underground")):
            setting = "underground"
            inside_underground = True
        elif _has(t, ("library", "archive", "bookshelf", "book stacks")):
            setting = "library"
            inside_underground = False
        elif _has(t, ("market", "marketplace", "bazaar", "market stalls", "town square", "plaza")):
            setting = "market"
            inside_underground = False
        elif inside_underground:
            setting = "underground"
        elif first and first[0] in ("street", "park", "classroom", "house", "market", "underground", "library"):
            setting = first[0]
        elif _has(t, ("classroom", "school", "teacher", "blackboard", "lesson", "student", "homework")):
            setting = "classroom"
        elif _has(t, ("park", "garden", "forest", "pond", "bench", "meadow", "playground", "field")):
            setting = "park"
        elif _has(t, ("house", "home", "bedroom", "kitchen", "living room", "attic", "indoors", "inside")):
            setting = "house"
        else:
            setting = "street"
        if animation and first and first[0] in (
            "street", "park", "classroom", "house", "market", "underground", "library"
        ):
            setting = first[0]
            inside_underground = setting == "underground"
        if _has(t, ("night", "midnight", "moon", "dark", "shadow")):
            tm = "night"
        elif _has(t, ("sunset", "dusk", "evening", "sunrise", "dawn", "golden")):
            tm = "dusk"
        else:
            tm = "day"
        if _has(t, ("run", "chase", "flee", "rush", "sprint", "race")):
            pose = "run"
        elif _has(t, ("point", "gesture", "accuse", "show")):
            pose = "point"
        elif _has(t, ("gasp", "shock", "surpris", "stunned", "startled", "amaz", "astonish")):
            pose = "surprised"
        else:
            pose = "idle"
        if _has(t, ("gasp", "shock", "surpris", "stunned", "startled", "scream", "afraid", "fear")):
            emo = "shock"
        elif _has(t, ("angry", "furious", "glare", "scowl", "rage", "villain")):
            emo = "angry"
        elif _has(t, ("smile", "happy", "laugh", "grin", "cheer", "joy", "friend")):
            emo = "smile"
        else:
            emo = "neutral"
        if _has(t, ("key",)):
            prop = "key"
        elif _has(t, ("orb", "crystal", "glowing sphere", "magic ball")):
            prop = "orb"
        elif _has(t, ("book", "diary", "journal", "manual")):
            prop = "book"
        elif _has(t, ("letter", "note", "message", "envelope", "invitation")):
            prop = "letter"
        elif _has(t, ("door", "gate", "portal", "hatch")):
            prop = "door"
        else:
            prop = "none"
        chars = [dict(hero)]
        if _has(t, ("friend", "everyone", "crowd", "people", "neighbor", "villager", "townsfolk", "kids", "classmate")):
            chars.append({"role": "other", "shirt": rnd.choice(BRIGHT), "pants": (0.2, 0.2, 0.28),
                          "skin": rnd.choice(SKINS), "hair": rnd.choice(HAIRS), "emotion": "smile"})
        if _has(t, ("villain", "stranger", "mayor", "teacher", "figure", "enemy", "rival", "thief")):
            chars.append({"role": "villain", "shirt": (0.1, 0.1, 0.13), "pants": (0.08, 0.08, 0.1),
                          "skin": rnd.choice(SKINS), "hair": COLORS["black"], "emotion": "angry"})
        shots.append({"id": i, "setting": setting, "time": tm, "camera": CAMS[i % len(CAMS)],
                      "pose": pose, "emotion": emo, "prop": prop, "chars": chars})
        if animation:
            shots[-1].update(animation_cue(setting, line, i, len(data["scenes"])))
        if i == 0 and re.search(r"\b(?:close[- ]up|close view|macro)\b", prompt):
            shots[-1]["camera"] = "closeup"
            if shots[-1]["prop"] in {"book", "letter", "orb", "key"}:
                shots[-1]["focusProp"] = True
    return {"width": 720, "height": 1280, "samples": 32, "shots": shots}


SCENE_PROPS = (
    ("bench", r"\bbench(?:es)?\b"),
    ("bell", r"\bbell(?:s)?\b"),
    ("pencil", r"\bpencil(?:s)?\b"),
    ("cart", r"\b(?:cart|carts|wagons?)\b"),
    ("map", r"\b(?:bridge|crossing|river|both banks|shared market)\b"),
    ("door", r"\b(?:bolt|lock|door)\b"),
)


def animation_cue(setting, line, index, total):
    cue = {}
    for prop, pattern in SCENE_PROPS:
        if re.search(pattern, line):
            cue["prop"] = prop
            if prop in {"bell", "pencil", "door", "map"}:
                cue["camera"] = "medium"
            break
    if re.search(r"\b(?:rain|rained|storm|watered)\b", line) and setting == "park":
        cue.update(effect="rain", prop="bench")
    elif re.search(r"\b(?:float\w*|drift\w*|lifted|weight|upward)\b", line):
        cue["effect"] = "lift"
    elif re.search(r"\b(?:shine|shone|glow\w*|lit|light up)\b", line) and setting in {"park", "market", "street"}:
        cue["effect"] = "glow"
    if index == 0 or index == total-1:
        cue.setdefault("camera", "wide")
    return cue
