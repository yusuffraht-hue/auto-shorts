"""Turn story scenes into Blender shot specs using simple keyword rules (no extra LLM calls)."""
import hashlib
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


def _authored_look(identity, description):
    material = f"{identity}\0{description}".encode()
    seed = int.from_bytes(hashlib.blake2b(material, digest_size=8).digest(), "big")
    return {**look(description, seed), "identity": identity}


def _authored_cast(data, scene, number):
    if "visual_cast" not in scene:
        return None
    identities = scene["visual_cast"]
    cast = data.get("story_cast", {})
    if not isinstance(cast, dict) or not isinstance(identities, list) or not 1 <= len(identities) <= 2:
        raise ValueError(f"Scene {number}: invalid visual_cast")
    result = []
    for identity in identities:
        if not isinstance(identity, str) or not re.fullmatch(r"[a-z][a-z0-9_]{0,31}", identity):
            raise ValueError(f"Scene {number}: invalid character identity")
        description = data.get("hero") if identity == "hero" else cast.get(identity)
        if not isinstance(description, str) or not description.strip():
            raise ValueError(f"Scene {number}: missing look for {identity}")
        result.append(_authored_look(identity, description))
    if len({actor["identity"] for actor in result}) != len(result):
        raise ValueError(f"Scene {number}: duplicate visual_cast identity")
    return result


def plan(data, seed=1, *, animation=False):
    rnd = random.Random(seed)
    hero = look(data.get("hero", ""), seed)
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
            "street", "park", "classroom", "house", "market", "underground", "library", "dock"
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
            shot = shots[-1]
            if "visual_time" in sc:
                if sc["visual_time"] not in ("day", "dusk", "night"):
                    raise ValueError(f"Scene {i+1}: invalid visual_time")
                shot["time"] = sc["visual_time"]
            shot.update(animation_cue(setting, line, i, len(data["scenes"]), visual_prompt=prompt))
            authored = _authored_cast(data, sc, i+1)
            if shot.get("effect") in {"key_handoff", "key_handoff_red", "key_through_gate"} and len(authored or ()) != 2:
                shot.pop("effect")
            if shot.get("effect") in {"tagged_key_open","gate_rattle","empty_key_hook","gold_key_palm","home_locked_out"} and len(authored or ()) != 1:
                shot.pop("effect")
            if shot.get("effect") in {"return_door_dawn", "return_door_release"} and len(authored or ()) != 2:
                shot.pop("effect")
            if shot.get("effect") == "dream_return_ending" and len(authored or ()) != 1:
                shot.pop("effect")
            if authored:
                shot["chars"] = authored
                shot["lead"] = authored[0]["identity"]
                if len(authored) == 2:
                    shot["partner"] = authored[1]["identity"]
    return {"width": 720, "height": 1280, "samples": 32, "shots": shots}


SCENE_PROPS = (
    ("bench", r"\bbench(?:es)?\b"),
    ("bell", r"\bbell(?:s)?\b"),
    ("pencil", r"\bpencil(?:s)?\b"),
    ("cart", r"\b(?:cart|carts|wagons?)\b"),
    ("map", r"\b(?:bridge|crossing|river|both banks|shared market)\b"),
    ("door", r"\b(?:bolt|lock|door)\b"),
)


def animation_cue(setting, line, index, total, *, visual_prompt=""):
    # Use the authored shot direction, not a broad topic match: a mention of
    # lunch or books in narration is not evidence that this action belongs here.
    if setting == "library" and re.search(
        r"\bpasses?\b.*\bred-tagged key\b.*\bthrough\b.*\bgate bars\b",
        visual_prompt,
    ):
        return {"prop": "key", "effect": "key_through_gate", "camera": "medium"}
    if setting == "library" and re.search(r"\bgold key\b.*\bopen palm\b", visual_prompt):
        return {"prop": "key", "effect": "gold_key_palm", "camera": "medium"}
    if setting == "house" and re.search(
        r"\bsits?\b.*\blocked front door\b.*\bempty palm\b", visual_prompt,
    ):
        return {"prop": "door", "effect": "home_locked_out", "camera": "medium"}
    if (
        setting in {"library", "classroom", "house", "market"}
        and re.search(r"\b(?:hands?|passes?|gives?)\b.*\bkey\b.*\bto\b", visual_prompt)
    ):
        effect = "key_handoff_red" if re.search(r"\bred-tagged key\b", visual_prompt) else "key_handoff"
        return {"prop": "key", "effect": effect, "camera": "medium"}
    if setting == "library":
        gate = (
            ("gate_rattle", r"\bshakes?\b.*\bclosed gate bars\b"),
            ("empty_key_hook", r"\bpoints?\b.*\bempty red hook\b.*\block\b"),
        )
        for effect, pattern in gate:
            if re.search(pattern, visual_prompt):
                return {"prop": "locked_gate", "effect": effect, "camera": "medium"}
    if setting == "library" and re.search(
        r"\bred-tagged key\b.*\bturns?\b.*\block\b.*\bgate\b.*\bopens?\b",
        visual_prompt,
    ):
        return {"prop": "locked_gate", "effect": "tagged_key_open", "camera": "medium"}
    if setting == "library":
        cabinet = (
            ("key_paid", r"\bred-tagged key\b.*\brests\b.*\b(?:bottom|lower) tray\b"),
            ("trade_wait", r"\btop slot\b.*\bglows? gold\b.*\bbottom\b.*\bdark\b"),
            ("tomorrow_label", r"\bmachin(?:e|ery)\b.*\btomorrow\b.*\bl(?:ower|ow)\b.*\bslot\b"),
        )
        for effect, pattern in cabinet:
            if re.search(pattern, visual_prompt):
                return {"prop": "key_exchange", "effect": effect, "camera": "closeup"}
    if setting == "library" and re.search(
        r"\bgold key\b.*\binto\b.*\bslot\b.*\bred(?:-tagged)? key\b.*\bout\b",
        visual_prompt,
    ):
        return {"prop": "key_exchange", "effect": "key_swap", "camera": "closeup"}
    if setting == "library" and re.search(r"\b(?:lunch\s?box|sandwich box)\b", visual_prompt):
        if re.search(r"\b(?:slides?|emerges?)\s+(?:out\s+)?from\b.*\breturn slot\b", visual_prompt):
            return {"prop": "lunchbox", "effect": "return_slide", "camera": "medium"}
        if re.search(r"\blibrary card\b.*\binside\b", visual_prompt):
            return {"prop": "lunchbox", "effect": "card_reveal", "camera": "closeup"}
        if re.search(r"\bopens\b.*\b(?:lunch\s?box|sandwich box)\b", visual_prompt):
            return {"prop": "lunchbox", "effect": "open_lid", "camera": "medium"}
    if setting == "library" and re.search(r"\bcart\b", visual_prompt):
        if re.search(r"\b(?:follows?|following)\b.*\barrows?\b", visual_prompt):
            return {"prop": "cart", "effect": "cart_route", "camera": "medium"}
        if re.search(r"\bbooks?\b.*\bride\b", visual_prompt):
            return {"prop": "cart", "effect": "cart_books", "camera": "medium"}
    if setting == "library":
        if re.search(r"\bwheel\b.*\b(?:catches?|snags?)\b.*\btape\b", visual_prompt):
            return {"prop": "cart", "effect": "cart_tape", "camera": "closeup"}
        if re.search(r"\bcrooked arrow\b.*\blunch\s?boxes\b", visual_prompt):
            return {"prop": "route_arrow", "effect": "arrow_wrong", "camera": "closeup"}
        if re.search(r"\bpress(?:es)?\b.*\barrow\b.*\breturns?\b", visual_prompt):
            return {"prop": "route_arrow", "effect": "arrow_correct", "camera": "closeup"}
    if setting == "dock":
        if re.search(r"\bblue return door\b.*\blights? up\b.*\bsunrise\b", visual_prompt):
            return {"prop": "door", "effect": "return_door_dawn", "camera": "medium"}
        if re.search(r"\bholds?\b.*\bblue return door\b.*\bcrosses?\b", visual_prompt):
            return {"prop": "door", "effect": "return_door_release", "camera": "medium"}
    if setting == "dock":
        if re.search(r"\b(?:finger|hand)\b.*\blips\b", visual_prompt):
            return {"prop": "none", "effect": "sibling_hush", "camera": "medium"}
        if re.search(r"\bpoints?\b.*\bbell\b", visual_prompt):
            return {"prop": "bell", "effect": "dock_bell_warning", "pose": "point", "camera": "medium"}
    if setting == "dock" and re.search(r"\bhands?\b.*\bgrab\b.*\bscarf\b", visual_prompt):
        return {"prop": "scarf", "effect": "shared_scarf", "camera": "medium"}
    if setting == "dock" and re.search(r"\bscarf\b", visual_prompt) and re.search(
        r"\b(?:tied|knots?|knotted)\b.*\bpost\b", visual_prompt
    ):
        return {"prop": "scarf", "effect": "dock_scarf", "camera": "medium"}
    if setting == "house" and re.search(
        r"\bsits? up\b.*\bred scarf\b.*\bblue bedroom doorway\b.*\bshuts?\b", visual_prompt
    ):
        return {"prop": "door", "effect": "dream_return_ending", "camera": "medium"}
    if setting == "house" and re.search(r"\bbirthday candle\b.*\bdoors\b", visual_prompt):
        return {"prop": "door_pair", "effect": "door_birthday", "camera": "medium"}
    if setting == "house" and re.search(r"\bempty\b.*\bbed\b", visual_prompt) and re.search(
        r"\bscarf\b", visual_prompt
    ):
        return {"prop": "empty_bed", "effect": "sleep_absence", "camera": "medium"}
    if setting == "house" and re.search(r"\bdoor\b", visual_prompt):
        if re.search(r"\b(?:touches|chooses)\b.*\bblue door\b", visual_prompt):
            return {"prop": "door_pair", "effect": "choose_blue_door", "camera": "medium"}
        if re.search(r"\bholds\b.*\bgold door open\b", visual_prompt):
            return {"prop": "door_pair", "effect": "offer_gold_door", "camera": "medium"}
    if setting == "house" and re.search(r"\btwo doors\b", visual_prompt) and re.search(
        r"\bgold\b.*\bblue\b", visual_prompt
    ):
        return {"prop": "door_pair", "effect": "door_choice", "camera": "wide"}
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


VISUAL_REQUIREMENT_FIELDS = frozenset({"setting", "prop", "effect", "pose", "camera", "lead", "partner", "time"})


def has_visual_requirements(story):
    return any("visual_requirements" in scene for scene in story["scenes"])


def verify_visual_requirements(story, storyboard):
    """Check declared beats against a shot plan, not the rendered pixels."""
    for number, (scene, shot) in enumerate(zip(story["scenes"], storyboard, strict=True), 1):
        if "visual_requirements" not in scene:
            continue
        required = scene["visual_requirements"]
        if not isinstance(required, dict) or not required or not all(
            key in VISUAL_REQUIREMENT_FIELDS and isinstance(value, str) and value.strip()
            for key, value in required.items()
        ):
            raise ValueError(f"Scene {number}: invalid visual_requirements")
        for key, value in sorted(required.items()):
            if shot.get(key) != value:
                raise ValueError(f"Scene {number}: expected {key}={value}, planned {shot.get(key)}")
