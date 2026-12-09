#!/usr/bin/env python3
"""daily.py — a bound book's daily items: "on this day" and "concept of the day".

  daily.py <stories-dir> <campaign-id> <narration.json> <out.json> [--url https://mchatai.com/…]

The author, 2026-12-04, on a book in the Library: an "on this day" blurb pulled out, "ideally with some
pictures … so that this isn't quite so stale", and "a concept of the day in short form". Every line here
is a sentence of the bound book as it is narrated (campaign_book.py narration reads each season back
from StoryMaker), never a new one, so nothing reaches a reader that the author has not accepted.
  * onThisDay: a sentence that names a day and a month ("born on 10 December 1815") with its
    `monthDay` ("12-10") for a picker that matches the date. A sentence that opens on a pronoun
    ("She had been born…") takes the sentence before it, or is left out.
  * concepts: a lesson chapter's "The idea" box, as many of its sentences as fit in 200 characters.
Each item carries the season's portrait when its licence is public domain or own (images/index.json),
and the link a reader follows (the book's page). The mchatai.com feed reads this as a pick collection
(mchataiweb functions/src/lib/feed-rules.js `pickPost`: title, line ≤ 200, url, picture). No model call.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MONTHS = "january february march april may june july august september october november december".split()
DATE = re.compile(r"\b(?:the )?(\d{1,2})(?:st|nd|rd|th)?(?: of)? (%s)\b|\b(%s) (\d{1,2})(?:st|nd|rd|th)?\b"
                  % ("|".join(MONTHS), "|".join(MONTHS)), re.I)
YEAR = re.compile(r"\b(1\d{3}|[5-9]\d{2})\b")
PRONOUN = re.compile(r"^(?:She|He|It|They|His|Her|Its|Their|This|That|These|Those)\b")
HEADINGS = {"the idea", "as it was written", "how it works", "worked example", "try it", "answers", "today",
            "where it stopped"}
LINE_MAX = 200
FREE = ("public domain", "own", "cc0", "pd")


def load(path, default=None):
    try:
        return json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        return default


def portrait(stories, slug):
    """The season's portrait as an https URL, when its licence lets anyone show it."""
    meta = load(os.path.join(stories, slug, "project.json"), {}) or {}
    index = load(os.path.join(stories, slug, "images", "index.json"), {}) or {}
    recs = index.values() if isinstance(index, dict) else index
    want = meta.get("portrait")
    for rec in recs:
        if not isinstance(rec, dict) or (want and rec.get("id") != want):
            continue
        lic = str(rec.get("license") or "").lower()
        url = str(rec.get("url") or "")
        if url.startswith("https://") and any(f in lic for f in FREE):
            return url
        if want:
            return None
    return None


def short_title(season):
    subject, when = season.get("subject") or "", season.get("when") or ""
    rest = subject.split(": ", 1)[1] if ": " in subject else subject
    return f"{when}: {rest[:1].upper()}{rest[1:]}" if when else rest


def clip(text):
    return text if len(text) <= LINE_MAX else text[:LINE_MAX - 1].rsplit(" ", 1)[0] + "…"


def build(stories, campaign_id, narration, url):
    camp = load(os.path.join(HERE, "..", "domains", "pivotal-history", "campaigns", f"{campaign_id}.json"), {})
    seasons = {s["slug"]: s for s in camp.get("seasons", []) if s.get("slug")}
    book = load(narration, {})
    pics = {slug: portrait(stories, slug) for slug in seasons}
    on_day, concepts, seen = [], [], set()
    for track in book.get("tracks", []):
        slug = track.get("season")
        season = seasons.get(slug, {})
        lines = [l.get("text", "").strip() for l in track.get("lines", [])]
        heading = None
        for i, text in enumerate(lines):
            low = text.rstrip(".").lower()
            if low in HEADINGS:
                heading = low
                continue
            if track.get("lesson") and heading == "the idea":
                if concepts and concepts[-1]["season"] == slug and "open" in concepts[-1]:
                    joined = f"{concepts[-1]['line']} {text}"
                    if concepts[-1]["open"] and len(joined) <= LINE_MAX:   # the box's sentences, as many as fit
                        concepts[-1]["line"] = joined
                    else:
                        concepts[-1]["open"] = False
                else:
                    concepts.append({"kind": "concept", "season": slug, "open": True,
                                     "title": f"Concept of the day · {short_title(season)}",
                                     "line": clip(text), "url": url, "picture": pics.get(slug)})
            m = DATE.search(text)
            if not m or track.get("lesson"):
                continue
            line = text
            if PRONOUN.match(text):
                prev = lines[i - 1] if i else ""
                if not prev or PRONOUN.match(prev) or len(prev) + 1 + len(text) > LINE_MAX:
                    continue
                line = f"{prev} {text}"
            day, mon = (m.group(1), m.group(2)) if m.group(1) else (m.group(4), m.group(3))
            day, month = int(day), MONTHS.index(mon.lower()) + 1
            if not 1 <= day <= 31 or (slug, line) in seen:
                continue
            seen.add((slug, line))
            year = YEAR.search(text)
            title = f"On this day in {year.group(1)} · {short_title(season)}" if year else f"On this day · {short_title(season)}"
            on_day.append({"kind": "onThisDay", "monthDay": f"{month:02d}-{day:02d}", "season": slug, "title": title,
                           "line": clip(line), "url": url, "picture": pics.get(slug)})
    for c in concepts:
        c.pop("open", None)
    # The campaign's `pivotal` lines are the outline's own notes ("(the outline, 2026-11-22)"), not the
    # book, so they are never a concept: a book gains concepts as its lesson chapters land.
    on_day.sort(key=lambda x: x["monthDay"])
    return {"schema": "mchatai.daily/1", "book": camp.get("title"), "campaign": campaign_id,
            "label": camp.get("title"), "days": len({x["monthDay"] for x in on_day}),
            "onThisDay": on_day, "concepts": concepts}


def main(argv):
    if len(argv) < 4:
        print(__doc__)
        return 2
    url = argv[argv.index("--url") + 1] if "--url" in argv else "https://mchatai.com/downloads"
    out = build(argv[0], argv[1], argv[2], url)
    with open(argv[3], "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    pictured = sum(1 for x in out["onThisDay"] + out["concepts"] if x["picture"])
    print(f"{out['book']}: {len(out['onThisDay'])} on-this-day items on {out['days']} days, "
          f"{len(out['concepts'])} concepts, {pictured} with a picture → {argv[3]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
