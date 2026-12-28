"""Book 1 as an audiobook: the inputs for the Library's builder (mchatai_macOS/scripts/library/build_dual_audiobook.py).

    python3 learning/courses/body-1/tools/audiobook.py ~/mystuff/mchatai-library/learning-body-1-en

Writes DIR/source/rows.json (a row per sentence or worked line) and DIR/source/book.json (the builder's config: one
chapter a unit, read by Easton on local Ollama, never a paid voice: tts.envFile is /dev/null). Then, from
mchatai_macOS/scripts/library, with PY=~/mystuff/mchatai-library/.bookmaker-venv/bin/python:

    $PY build_dual_audiobook.py DIR/source/book.json --out DIR --plan     # the track layout, voices nothing
    $PY build_dual_audiobook.py DIR/source/book.json --out DIR --jobs 1   # voices every row; hold reader.lock
    $PY make_cover.py DIR/source/book.json --out DIR
    $PY verify_audiobook.py DIR/source/book.json --out DIR --engine local

A track reads the chapter in order: can do, before you start, the example, the idea, each picture's words, the worked
lines, your turn, the habit, today, next. The sources, the quiz, the day cards and the answers stay on the page, and
the track says so. A row shows the book's notation; the voice gets words (spoken_math.py, then SAY below)."""
import json
import pathlib
import re
import sys

COURSE = pathlib.Path(__file__).resolve().parents[1]
FONTS = COURSE.parents[3] / "mchatai_macOS" / "scripts" / "library" / "fonts"
WORDS = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
         "seventeen eighteen nineteen twenty").split()
NUMBERS = [""] + [str(n) for n in range(1, 41)]
PARTS = [""] + WORDS[1:] + [f"twenty-{w}" for w in WORDS[1:10]]
HOURS = "|".join(WORDS[1:13])
COUNT = r"((?:" + "|".join(WORDS + "thirty forty fifty sixty seventy eighty ninety hundred thousand".split()) + r"))"

# Voice only, after spoken_math has turned numbers and symbols into words: clock times, units, initials.
SAY = [
    [rf"\b({HOURS}):zero\b", r"\1"],
    [rf"\b({HOURS}):(?=[a-z])", r"\1 "],
    [rf"\b({HOURS})( [a-z-]+)? am\b", r"\1\2 AM"],
    [rf"\b({HOURS})( [a-z-]+)? pm\b", r"\1\2 PM"],
    [rf"{COUNT} mg\b", r"\1 milligrams"], [rf"{COUNT} g\b", r"\1 grams"],
    [rf"{COUNT} min\b", r"\1 minutes"], [rf"{COUNT} h\b", r"\1 hours"],
    [r"(?<![-\w])(?<!point )one (minute|hour|gram|milligram)s\b", r"one \1"],
    [r"\bgrams serving\b", "gram serving"], [r"%DV\b", "percent D V"], *[[rf"\b{a} (?=\w+ thousand)", f"{b} "] for a, b in
     (("Mon", "Monday"), ("Tue", "Tuesday"), ("Wed", "Wednesday"), ("Thu", "Thursday"), ("Fri", "Friday"),
      ("Sat", "Saturday"), ("Sun", "Sunday"))],
    [r"\bCBT-I\b", "C B T I"], [r"\bWHO\b", "W H O"], [r"\bUSDA\b", "U S D A"], [r"\bUS\b", "U S"],
    [r"\bFDA\b", "F D A"], [r"\bCDC\b", "C D C"], [r"\bDV\b", "D V"],
    [r"\bnine hundred and eleven\b", "nine one one"],
    # Heard wrong in the finished tracks (2026-12-28): "isn't a joint", "Dulling", "Nor is this Sunday"
    [r"or it is in a joint", "or in a joint"], [r"\bDull and in the muscle", "If it is dull and in the muscle"],
    [r"\bNora's is Sunday", "Nora's day is Sunday"], [r"(?<=[\w)])$", "."],
    [r"\s*=\s*", " is "], [r"\s*\+\s*", " plus "], [r"\s+−\s*", " minus "], [r"[\"“”]", ""],
]


def plain(text):
    """Markdown to the words a reader sees beside the audio."""
    text = re.sub(r"\[([^\]]+)\]\((?:https?://|[\w./-]+)[^)]*\)", r"\1", text)      # links
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    text = re.sub(r"(?<!\w)\*([^*\n]+)\*(?!\w)", r"\1", text)
    text = text.replace("`", "")
    return re.sub(r"[ \t]+", " ", text).strip()


def sentences(paragraph):
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"“(])", paragraph)
    return [p.strip() for p in parts if p.strip()]


def table(lines):
    """A markdown table as one sentence a row: 'Two cookies: protein 2 g; fiber 1 g.'"""
    rows = [[c.strip() for c in line.strip().strip("|").split("|")] for line in lines]
    head, body = rows[0], [r for r in rows[2:] if any(r)]
    if len(body) == 1:                          # one row of days: every column is named
        return ["; ".join(f"{h} {plain(c)}" for h, c in zip(head, body[0])) + "."]
    out = []
    for r in body:
        rest = "; ".join(f"{h.lower()} {plain(c)}" for h, c in zip(head[1:], r[1:]) if c)
        out.append(f"{plain(r[0])}: {rest}." if rest else f"{plain(r[0])}.")
    return out


def blocks(markdown):
    """A section's markdown as paragraphs of rows. Worked lines (plain ``` blocks) are a row each."""
    paragraphs, para = [], []

    def close():
        if para:
            paragraphs.append(list(para))
            para.clear()

    lines = markdown.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]
        fence = re.match(r"^```(\w*)", line)
        if fence:
            close()
            body = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                body.append(lines[i])
                i += 1
            if fence.group(1) == "":
                rows = [re.sub(r"(?<=[A-Za-z0-9])_(?=[A-Za-z0-9])", " ", b.split("←")[0].strip()) for b in body if b.strip()]
                if rows:
                    paragraphs.append(rows)
            i += 1
            continue
        if line.startswith("|"):
            close()
            tbl = []
            while i < len(lines) and lines[i].startswith("|"):
                tbl.append(lines[i])
                i += 1
            paragraphs.append(table(tbl))
            continue
        if not line.strip():
            close()
        else:
            text = re.sub(r"^\s*[-*]\s+", "", line)
            if re.match(r"^\s*[-*]\s+|^\s*\d+\.\s", line):
                close()
            for s in sentences(plain(text)):
                para.append(s)
        i += 1
    close()
    return paragraphs


def section(unit, name):
    """A section's rows, with [[f1]] read as the picture's caption."""
    text = unit["sections"][name]
    for key, fig in unit["figures"].items():
        text = text.replace(f"[[{key}]]", f"There is a picture here in the book. {fig['caption']}")
    left = re.search(r"\[\[[^\]]*\]\]", text)
    if left:
        sys.exit(f"{unit['id']} {name}: {left.group(0)} has no figure")
    return blocks(text)


def unit_paragraphs(unit):
    out = [["After this unit you can:"] + [f"{c}." for c in unit["canDo"]],
           ["The problem."], *section(unit, "problem"),
           ["Before you start."], *section(unit, "safety"),
           [f"{plain(unit['sections']['exampleTitle'])}."], *section(unit, "example"),
           ["The idea."], *section(unit, "idea"),
           ["Worked example."], *section(unit, "worked"),
           ["Your turn. The answers are at the end of the chapter in the book."], *section(unit, "yourTurn"),
           ["The habit."], *[[f"{i['title']}.", i["quote"]] for i in unit["ideas"] if "habit" in i.get("x", {})],
           *section(unit, "habit"),
           ["Today."], *section(unit, "today"),
           ["Next."], *section(unit, "next"),
           ["In the book, the chapter also has its sources, the quiz, your week of day cards and the answers."]]
    return [p for p in out if p]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out = pathlib.Path(sys.argv[1]).expanduser().resolve()
    src = out / "source"
    src.mkdir(parents=True, exist_ok=True)
    course = json.loads((COURSE / "course.json").read_text())
    units = [u for u in course["units"] if u.get("status") == "written"]
    rows, chapters = [], []
    for unit in units:
        n = unit["order"]
        title = f"Unit {n}: {unit['title']}"
        chapters.append({"number": n, "start": len(rows) + 1, "en": title, "es": title,
                         "spoken": {"en": f"Unit {WORDS[n]}. {unit['title']}."}})
        for para in unit_paragraphs(unit):
            for k, line in enumerate(para):
                rows.append({"id": len(rows) + 1, "spanish": "", "english": line, "paragraphEnd": k == len(para) - 1})
    (src / "rows.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n")

    name = f"{course['title']}, Book 1"
    config = {
        "id": out.name, "title": {"en": course["title"], "es": course["title"]},
        "subtitle": "Book 1: a week that keeps you well", "author": "Seven Hills Studio",
        "languages": ["en"], "pattern": ["en"],
        "rights": {"audioCopyright": "2026 Seven Hills Studio", "status": "original-work",
                   "source": f"mchatai-source/learning/courses/{course['id']}", "sourceCopyright": "2026 Seven Hills Studio"},
        "narration": {"type": "digital-voice", "provider": "Ollama", "model": "phonon:latest", "voice": "Easton",
                      "disclosure": "This audiobook is narrated by a digital voice."},
        "_built": "Made by mchatai-source/learning/courses/body-1/tools/audiobook.py from course.json; do not edit "
                  "chapters or rows by hand. tts.envFile is /dev/null on purpose: Easton on local Ollama only, never "
                  "a paid voice.",
        "source": {"dir": str(src), "translations": "rows.json", "clip": "audio/{lang}_{id}.mp3"},
        "skipBefore": 0, "skipSegments": [], "splits": {}, "revoice": {}, "chapters": chapters,
        "headings": {"en": "Unit {n}. {title}.", "enPart": "Unit {n}, part {part}. {title}.",
                     "es": "Unit {n}. {title}.", "esPart": "Unit {n}, part {part}. {title}.",
                     "numbers": {"en": NUMBERS, "es": NUMBERS}, "parts": {"en": PARTS, "es": PARTS}},
        "credits": {"openingTitle": "Opening Credits", "closingTitle": "Closing Credits",
                    "opening": {"en": f"{course['title']}. {course['subtitle']}. Narrated by a digital voice. This "
                                      "audio reads the chapters aloud. The sources, the quizzes, the day cards and the "
                                      "answers are not read; you will find them in the book. This book can't examine "
                                      "you. Unit one says who should ask a doctor first.", "es": ""},
                    "closing": {"en": f"The End. This has been {name}, narrated by a digital voice. Produced by "
                                      "Seven Hills Studio with mChatAI. Production copyright 2026, Seven Hills Studio.",
                                "es": ""}},
        "tts": {"model": "gpt-4o-mini-tts", "voice": "alloy", "envFile": "/dev/null", "instructions": {"en": "", "es": ""},
                "voices": {"en": {"provider": "ollama", "model": "phonon:latest", "voice": "Easton"}}},
        "audio": {"headSeconds": 0.75, "headingGapSeconds": 0.6, "afterHeadingSeconds": 1.2, "tailSeconds": 2.5,
                  "targetRmsDb": -20.0, "limitDb": -3.5, "rmsRangeDb": [-24.0, -14.0], "maxTrackMinutes": 40,
                  "paragraphGapSeconds": 0.8},
        "gapSeconds": 0.3, "sample": {"maxSeconds": 285}, "qa": {"transcribeModel": "local"},
        "cover": {"background": "#12372f", "backgroundLift": "#1f5548", "ink": "#f1f5ee", "accent": "#e8a04c",
                  "ornament": "diamonds", "eyebrow": "BOOK 1", "title": ["Learning Health", "and Fitness"],
                  "subtitle": "A week that keeps you well",
                  "footer": ["MOVE · REST · SLEEP · EAT", "NARRATED BY A DIGITAL VOICE"],
                  "fonts": {k: str(FONTS / f"LibreBaskerville-{v}.ttf")
                            for k, v in (("regular", "Regular"), ("bold", "Bold"), ("italic", "Italic"))}},
        "say": {"en": SAY},
        "spokenMath": True,
    }
    (src / "book.json").write_text(json.dumps(config, ensure_ascii=False, indent=1) + "\n")
    words = sum(len(r["english"].split()) for r in rows)
    print(f"{len(rows)} rows, {words:,} words, {len(chapters)} chapters -> {src}")


if __name__ == "__main__":
    main()
