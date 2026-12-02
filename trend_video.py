"""Use the current Hacker News ranking to choose a sourced tech explainer."""
from hashlib import sha256
import json
import os
import re
from xml.etree import ElementTree
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

import requests

GOOGLE_TRENDS = "https://trends.google.com/trending/rss?geo=CA"
API = "https://hacker-news.firebaseio.com/v0/"
CARDS = (
    ("browser", r"\b(browser|firefox|chromium|chrome|safari|web platform)\b",
     "What happens when a browser opens a page?",
     "https://developer.mozilla.org/en-US/docs/Learn_web_development/Getting_started/Web_standards/How_the_web_works",
     ("Type a web address. Where does your browser go first?",
      "Type a website address, and your browser first needs to find the server.",
      "It requests the page, then reads its HTML to understand the document.",
      "Styles control the layout. Scripts can add behavior. Together they turn a response into a page.")),
    ("database", r"\b(sql|sqlite|postgres|postgresql|database|databases)\b",
     "Why do databases use indexes?",
     "https://www.postgresql.org/docs/current/indexes-intro.html",
     ("A database topic made Hacker News's top stories.",
      "Imagine looking for one name on a list with a million lines.",
      "A database index can find a row without reading the whole table.",
      "The tradeoff? An index uses space and needs updating when the underlying data changes.")),
    ("software", r"\b(open source|open-source|linux|git|github|compiler|compilers)\b",
     "What does version control track?",
     "https://git-scm.com/book/en/v2/Getting-Started-About-Version-Control",
     ("A software development topic made Hacker News's top stories.",
      "Think about changing the same project from two different laptops.",
      "Deleted the wrong line? Version control remembers it.",
      "With Git, a clone usually includes the repository history. That means you can inspect earlier changes locally.")),
    ("space", r"\b(nasa|telescope|telescopes|exoplanet|exoplanets|astronomy)\b",
     "How can a telescope spot an unseen planet?",
     "https://science.nasa.gov/exoplanets/how-we-find-and-characterize/",
     ("An astronomy topic made Hacker News's top stories.",
      "A planet outside our solar system is often too faint to see directly.",
      "If it passes between us and its star, the star can look slightly dimmer.",
      "Repeated dips can help astronomers identify a possible planet. This is called the transit method.")),
)
SENSITIVE = re.compile(r"\b(kill\w*|shoot\w*|war|abuse|exploit\w*|malware|attack\w*|death|crime\w*|fraud|porn\w*)\b", re.I)


def fetch(path):
    response = requests.get(API + path, timeout=8)
    response.raise_for_status()
    return response.json()


def select_topic(now, used, get=fetch):
    ranked = get("topstories.json")[:25]
    with ThreadPoolExecutor(max_workers=5) as workers:
        articles = list(workers.map(lambda item: get(f"item/{item}.json"), ranked))
    for rank, (item_id, item) in enumerate(zip(ranked, articles), 1):
        if not item or item.get("id") != item_id or item.get("type") != "story":
            continue
        if item.get("dead") or item.get("deleted") or f"hn:{item_id}" in used:
            continue
        title = item.get("title", "")
        age = now.timestamp() - item.get("time", 0)
        if not 0 <= age <= 48 * 3600 or item.get("score", 0) < 25 or SENSITIVE.search(title):
            continue
        for key, pattern, headline, source, lines in CARDS:
            if f"topic:{key}" not in used and re.search(pattern, title, re.I):
                return {"id": item_id, "key": key, "rank": rank, "headline": headline,
                        "signal": "Hacker News", "content_key": f"hn:{item_id}",
                        "source": source, "discussion": f"https://news.ycombinator.com/item?id={item_id}",
                        "lines": lines}
    return None


def google_topic(used, get=requests.get):
    response = get(GOOGLE_TRENDS, timeout=8)
    response.raise_for_status()
    if len(response.content) > 500_000:
        return None
    root = ElementTree.fromstring(response.content)
    for index, item in enumerate(root.findall("./channel/item")[:30], 1):
        title = item.findtext("title", "").strip()
        if not title or SENSITIVE.search(title):
            continue
        content_key = "trends-ca:" + sha256(title.casefold().encode()).hexdigest()[:16]
        for key, pattern, headline, source, lines in CARDS:
            if content_key in used or f"topic:{key}" in used or not re.search(pattern, title, re.I):
                continue
            return {"id": None, "key": key, "rank": index, "headline": headline,
                    "signal": "Google Trends Canada", "content_key": content_key,
                    "source": source, "discussion": GOOGLE_TRENDS,
                    "lines": lines}
    return None


DIAGRAMS = {
    "browser": ("ADDRESS", "REQUEST", "PAGE"),
    "database": ("QUERY", "INDEX", "RECORD"),
    "software": ("EDIT", "COMMIT", "HISTORY"),
    "space": ("STAR", "TRANSIT", "DIP"),
}


def illustrate(path, label, headline, detail, index, *, visual="browser"):
    from PIL import Image, ImageDraw, ImageFont
    import textwrap

    image = Image.new("RGB", (540, 960), "#101726")
    draw = ImageDraw.Draw(image)
    font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    accent = ("#91edca", "#f9cb82", "#bccaff", "#f0b2d2")[index % 4]
    ink, muted = "#edf4fd", "#aebbd5"
    for y in range(960):
        draw.line((0, y, 540, y), fill=(16+y//85, 22+y//62, 38+y//45))
    draw.rounded_rectangle((40, 92, 500, 640), radius=32, fill="#202d45", outline="#344564", width=2)
    title_font = ImageFont.truetype(font_path, 31)
    small = ImageFont.truetype(font_path, 18)
    draw.text((70, 124), label, font=small, fill=accent)
    wrapped = textwrap.fill(headline, 20, max_lines=3, placeholder="…")
    draw.multiline_text((70, 165), wrapped, spacing=7, font=title_font, fill=ink)
    if visual == "analysis":
        for radius in (87, 64, 39):
            draw.ellipse((270-radius, 419-radius, 270+radius, 419+radius), outline="#5c7092", width=3)
        for x, y in ((180, 419), (360, 419), (269, 331), (268, 506)):
            draw.ellipse((x-7, y-7, x+7, y+7), fill=accent)
        mark = "?" if index == 0 else str(index + 1)
        draw.text((270, 419), mark, font=title_font, fill=accent, anchor="mm")
    else:
        steps = DIAGRAMS.get(visual, DIAGRAMS["browser"])
        for i, step in enumerate(steps):
            x = 118 + i*152
            color = accent if i == min(index, 2) else muted
            draw.rounded_rectangle((x-59, 385, x+59, 455), radius=17,
                                   fill="#142139", outline=color, width=3)
            draw.text((x, 420), step, font=small, fill=color, anchor="mm")
            if i < len(steps)-1:
                draw.line((x+65, 420, x+86, 420), fill=muted, width=2)
                draw.polygon([(x+86,415),(x+93,420),(x+86,425)], fill=muted)
    body = textwrap.fill(detail, 33, max_lines=4, placeholder="…")
    draw.multiline_text((70, 537), body, spacing=5, font=small, fill=muted)
    image.save(path)


def main():
    from generate import OUT, _youtube_upload_body, build_video
    from series import social_caption

    used = set()
    for path in (OUT.parent / "history" / "production").glob("*.json"):
        record = json.loads(path.read_text())
        if record.get("format") == "trending":
            used.add(record.get("content_key"))
            if record.get("topic") and (datetime.now(timezone.utc).date()
                                        - datetime.fromisoformat(record["day"]).date()).days < 30:
                used.add("topic:" + record["topic"])
    report_path = OUT / "quality-report.json"
    preview = os.environ.get("RENDER_CHECK") == "1" and os.environ.get("EDITORIAL_TEST_LATEST") == "1"
    if preview:
        key, _, headline, source, lines = CARDS[0]
        topic = {"id": 0, "key": key, "rank": None, "headline": headline,
                 "source": source, "discussion": None, "lines": lines,
                 "signal": "Render preview"}
    else:
        try:
            topic = select_topic(datetime.now(timezone.utc), used)
        except requests.RequestException as error:
            print(f"Hacker News unavailable ({type(error).__name__})")
            topic = None
        if not topic:
            try:
                topic = google_topic(used)
            except (requests.RequestException, ElementTree.ParseError) as error:
                print(f"Google Trends unavailable ({type(error).__name__})")
    if not topic:
        report_path.write_text(json.dumps({"passed": False, "state": "skipped",
                                           "reason": "No fresh reviewed trend matched"}))
        return
    labels = ("THE QUESTION", "THE FIRST STEP", "HOW IT WORKS", "THE ANSWER")
    signal = topic["signal"] if preview else f"{topic['signal']} • item {topic['rank']} at selection"
    scenes = []
    for index, line in enumerate(topic["lines"]):
        illustrate(OUT / f"shot_{index}.png", labels[index], topic["headline"],
                   line, index, visual=topic["key"])
        scenes.append({"line": line, "image_prompt": ""})
    data = {"title": topic["headline"], "description":
            f"Tech explainer. Trend signal: {signal}.\n"
            f"Discussion: {topic['discussion']}\nReference: {topic['source']}",
            "scenes": scenes, "style": "", "tags": ["technology", "explainer"]}
    build_video(data)
    caption = social_caption(topic["headline"], f"AI-generated narration. Reference: {topic['source']}", data["tags"])
    (OUT / "social-caption.txt").write_text(caption + "\n")
    report_path.write_text(json.dumps({"passed": True, **topic}, indent=2))
    if preview:
        return
    (OUT / "youtube-pending.json").write_text(json.dumps({
        "metadata": _youtube_upload_body(data), "quality_passed": True,
        "content_key": topic["content_key"], "topic": topic["key"]}))


if __name__ == "__main__":
    main()
