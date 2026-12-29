"""Learning Cooking, Book 1, as an audiobook: the inputs for the Library's builder
(mchatai_macOS/scripts/library/build_dual_audiobook.py).

    python3 learning/courses/cooking-1/tools/audiobook.py ~/mystuff/mchatai-library/learning-cooking-1-en

Writes DIR/source/rows.json (a row per sentence or worked line), DIR/source/book.json (the builder's config) and
DIR/source/script.txt (the words the voice is given), and stops if the voice would meet a symbol. Easton on local
Ollama only: tts.envFile is /dev/null, so no paid voice can be reached. Then, from mchatai_macOS/scripts/library, with
PY=~/mystuff/mchatai-library/.bookmaker-venv/bin/python:

    $PY build_dual_audiobook.py DIR/source/book.json --out DIR --plan     # the track layout, voices nothing
    $PY build_dual_audiobook.py DIR/source/book.json --out DIR --jobs 1   # voices every row; hold reader.lock
    $PY make_cover.py DIR/source/book.json --out DIR
    $PY verify_audiobook.py DIR/source/book.json --out DIR --engine local # hears only each track's start and end

A track is the built chapter.md read in order, down to "Next", with each picture's words and the recipe. The sources,
the quiz, the day cards and the answers stay in the book, and the track says so. A row shows the book's text; the voice
leaves out the gram weights in brackets. Started from courses/body-1/tools/audiobook.py."""
import json
import pathlib
import re
import sys

COURSE = pathlib.Path(__file__).resolve().parents[1]
LIBRARY = COURSE.parents[3] / "mchatai_macOS" / "scripts" / "library"
FONTS = LIBRARY / "fonts"
WORDS = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
         "seventeen eighteen nineteen twenty").split()
NUMBERS = [""] + [str(n) for n in range(1, 41)]
PARTS = [""] + WORDS[1:] + [f"twenty-{w}" for w in WORDS[1:10]]
HOURS = "|".join(WORDS[1:13])
COUNT = r"((?:" + "|".join(WORDS + "thirty forty fifty sixty seventy eighty ninety hundred thousand".split()) + r"))"
UNIT = r"(cup|teaspoon|tablespoon|pound|inch|ounce)"
END = "In the book, the chapter also has its sources, the quiz, your week of day cards and the answers."

# Voice only, after spoken_math has turned numbers and symbols into words.
SAY = [
    [r"\s*\([^()]*\bg\)", ""],                                           # (185 g) after a cup or a spoon
    [rf"\b({HOURS}):zero\b", r"\1"],
    [rf"\b({HOURS}):(?=[a-z])", r"\1 "],
    [rf"\b({HOURS})( [a-z-]+)? am\b", r"\1\2 AM"],
    [rf"\b({HOURS})( [a-z-]+)? pm\b", r"\1\2 PM"],
    [r"\s*°\s*F\b", " degrees"], [r"\s*°\s*C\b", " degrees Celsius"],
    [rf"{COUNT} mg\b", r"\1 milligrams"], [rf"{COUNT} g\b", r"\1 grams"], [rf"{COUNT} oz\b", r"\1 ounces"],
    [rf"{COUNT} min\b", r"\1 minutes"], [rf"{COUNT} h\b", r"\1 hours"], [rf"{COUNT} tsp\b", r"\1 teaspoons"],
    [rf"{COUNT} tbsp\b", r"\1 tablespoons"], [rf"{COUNT} lb\b", r"\1 pounds"],
    [r"(?<![-\w])(?<!point )(?<!and )one (minute|hour|gram|milligram|teaspoon|tablespoon|pound|ounce)s\b", r"one \1"],
    [r"⅝", "five eighths"], [r"\bB12\b", "B twelve"], [r"\b1500s\b", "fifteen hundreds"],
    [r"\b1900s\b", "nineteen hundreds"], [r"\b1950s\b", "nineteen fifties"], [r"\b15th\b", "fifteenth"], [r"–", " to "],
    [rf"\b(quarters|thirds|third|eighths|eighth) {UNIT}\b", r"\1 of a \2"],
    [rf"^({'|'.join(WORDS[1:])})\. ", r"\1: "],                           # a numbered point
    [r"^a half (?=[a-z])", "half a "], [r"^Serves ([\w-]+)\s*·\s*", r"Serves \1. "], [r"\bHenry IV\b", "Henry the Fourth"],
    [r"\bLDL\b", "L D L"], [r"\bUSDA\b", "U S D A"], [r"\bUS\b", "U S"], [r"\bFDA\b", "F D A"], [r"\bDV\b", "daily value"],
    [r"\s*·\s*", ", "],
    # Heard wrong in the finished tracks (2026-12-28): "128-ounce can", "that's a row", "Unit 12, duff", "Hotto"
    [r"\bone (?=[\w-]+-ounce can\b)", "a "], [r"\broux\b", "roo"], [r"\bDough, yogurt\b", "Doe, yogurt"],
    [r"^Spinach with sesame dressing", "Spinach, with a sesame dressing"], [r"\bin spiced tomato\.?$", "in spiced tomatoes"],
    [r"\bsesame\b", "sessa-me"], [r"\bvitamin A\.$", "vitamin Ay."],
    [r"^(Hot|Dry)\. ", r"\1: "],
    [r"^half a (cup|pound|teaspoon|tablespoon) (?!of\b)", r"half a \1 of "],
    [r"\s*=\s*", " is "], [r"\s*\+\s*", " plus "], [r"\s+−\s*", " minus "], [r"[\"“”]", ""], [r"(?<=[\w)])$", "."],
]
SYMBOL = re.compile(r"[^A-Za-zÀ-ÿ .,;:?!'’()\-]|\b(?:mg|oz|tsp|tbsp|lb|min|g|h)\b")


def plain(text):
    """Markdown to the words a reader sees beside the audio. '1⅔' gets a space, or it would be read as 12/3."""
    text = re.sub(r"(?<=\d)(?=[½⅓⅔¼¾⅛])", " ", text)
    text = re.sub(r"\[([^\]]+)\]\((?:https?://|[\w./-]+)[^)]*\)", r"\1", text)      # links
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    text = re.sub(r"(?<!\w)\*([^*\n]+)\*(?!\w)", r"\1", text)
    return re.sub(r"[ \t]+", " ", text.replace("`", "")).strip()


def sentences(paragraph):
    """A list number, or a sentence of one or two words, stays with the words after it."""
    out = []
    for part in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9½⅓⅔¼¾\"“(])", paragraph):
        if out and len(out[-1].split()) < 3:
            out[-1] += " " + part.strip()
        elif part.strip():
            out.append(part.strip())
    return out


def table(lines):
    """A markdown table as one sentence a row: 'Carrot: vitamin A 93%; vitamin C 7%.'"""
    rows = [[plain(c) for c in line.strip().strip("|").split("|")] for line in lines]
    head, body = rows[0], rows[2:]
    return [f"{r[0]}: " + "; ".join(f"{h[0].lower() + h[1:]} {c}" for h, c in zip(head[1:], r[1:]) if c) + "."
            for r in body]


def script(markdown):
    """The chapter's markdown, title to "Next", as paragraphs of rows. A worked line is a row of its own."""
    markdown = re.sub(r"<!--.*?-->|^# .*$|^\*\*What this unit uses:\*\*.*$", "", markdown, flags=re.M)
    read, rest = markdown.split("## Where this comes from")
    lines = (read + "\n## Next" + rest.split("\n## Next")[1].split("\n## ")[0]).split("\n")
    out, para, item, i = [], [], "", 0

    def close():
        if para:
            out.append(list(para))
            para.clear()

    while i < len(lines):
        line = lines[i]
        i += 1
        if line.startswith("```"):
            close()
            body = []
            while not lines[i].startswith("```"):
                body.append(plain(lines[i].split("←")[0]))
                i += 1
            i += 1
            out.append([b for b in body if b])
        elif line.startswith("|"):
            close()
            grid = [line]
            while i < len(lines) and lines[i].startswith("|"):
                grid.append(lines[i])
                i += 1
            out.append(table(grid))
        elif not line.strip():
            close()
        elif line.startswith("#"):
            close()
            title = plain(line.lstrip("# "))
            item = "Problem " if title == "Your turn" else ""
            out.append([title + ("" if title[-1] in ".?!" else ".")])
            if item:
                out.append(["The answers are at the end of the chapter in the book."])
        elif line.startswith("!["):
            close()
            caption = plain(re.match(r"!\[(.*?)\]\(", line).group(1))
            out.append(["There is a picture here in the book.", *sentences(caption)])
        else:
            if re.match(r"\s*[-*]\s|\s*\d+\.\s", line):
                close()
            if line.strip() == "**Method**":
                item = "Step "
            text = plain(re.sub(r"^\s*[-*]\s+", "", line))
            para.extend(sentences(item + text if re.match(r"\d+\.\s", text) else text))
    close()
    return out + [[END]]


def chapter(unit):
    return (COURSE / "units" / unit["id"] / "chapter.md").read_text()


def voice(text):
    """What the builder gives Easton: spoken_math, then SAY."""
    if str(LIBRARY) not in sys.path:
        sys.path.append(str(LIBRARY))
    from spoken_math import speak
    text = speak(text)
    for a, b in SAY:
        text = re.sub(a, b, text)
    return text.strip()


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out = pathlib.Path(sys.argv[1]).expanduser().resolve()
    src = out / "source"
    src.mkdir(parents=True, exist_ok=True)
    course = json.loads((COURSE / "course.json").read_text())
    rows, chapters = [], []
    for unit in course["units"]:
        n = unit["order"]
        title = f"Unit {n}: {unit['title']}"
        chapters.append({"number": n, "start": len(rows) + 1, "en": title, "es": title,
                         "spoken": {"en": f"Unit {WORDS[n]}. {unit['title']}."}})
        for para in script(chapter(unit)):
            for k, line in enumerate(para):
                rows.append({"id": len(rows) + 1, "spanish": "", "english": line, "paragraphEnd": k == len(para) - 1})
    said = [(r["id"], voice(r["english"])) for r in rows]
    (src / "script.txt").write_text("".join(f"{i}\t{t}\n" for i, t in said))
    left = [f"row {i}: {SYMBOL.findall(t)} in {t}" for i, t in said if SYMBOL.search(t) or not t]
    if left:
        sys.exit("the voice would meet a symbol:\n" + "\n".join(left))
    (src / "rows.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n")

    config = {
        "id": out.name, "title": {"en": course["title"], "es": course["title"]},
        "subtitle": course["subtitle"], "author": "Seven Hills Studio",
        "languages": ["en"], "pattern": ["en"],
        "rights": {"audioCopyright": "2026 Seven Hills Studio", "status": "original-work",
                   "source": f"mchatai-source/learning/courses/{course['id']}", "sourceCopyright": "2026 Seven Hills Studio"},
        "narration": {"type": "digital-voice", "provider": "Ollama", "model": "phonon:latest", "voice": "Easton",
                      "disclosure": "This audiobook is narrated by a digital voice."},
        "_built": "Made by mchatai-source/learning/courses/cooking-1/tools/audiobook.py from the built chapters; do not "
                  "edit chapters or rows by hand. tts.envFile is /dev/null on purpose: Easton on local Ollama only, "
                  "never a paid voice.",
        "source": {"dir": str(src), "translations": "rows.json", "clip": "audio/{lang}_{id}.mp3"},
        "skipBefore": 0, "skipSegments": [], "splits": {}, "revoice": {}, "chapters": chapters,
        "headings": {"en": "Unit {n}. {title}.", "enPart": "Unit {n}, part {part}. {title}.",
                     "es": "Unit {n}. {title}.", "esPart": "Unit {n}, part {part}. {title}.",
                     "numbers": {"en": NUMBERS, "es": NUMBERS}, "parts": {"en": PARTS, "es": PARTS}},
        "credits": {"openingTitle": "Opening Credits", "closingTitle": "Closing Credits",
                    "opening": {"en": f"{course['title']}. Book one: twelve techniques and a table. Narrated by a digital "
                                      "voice. This audio reads the chapters and each unit's recipe aloud. The gram "
                                      "weights, the sources, the quizzes, the day cards and the answers are not read; "
                                      "you will find them in the book. The recipes have been checked on paper, and "
                                      "nobody has cooked them as written yet, so watch and taste as you go.", "es": ""},
                    "closing": {"en": f"The End. This has been {course['title']}, Book One, narrated by a digital voice. "
                                      "Produced by Seven Hills Studio with mChatAI. Production copyright 2026, Seven "
                                      "Hills Studio.", "es": ""}},
        "tts": {"model": "gpt-4o-mini-tts", "voice": "alloy", "envFile": "/dev/null", "instructions": {"en": "", "es": ""},
                "voices": {"en": {"provider": "ollama", "model": "phonon:latest", "voice": "Easton"}}},
        "audio": {"headSeconds": 0.75, "headingGapSeconds": 0.6, "afterHeadingSeconds": 1.2, "tailSeconds": 2.5,
                  "targetRmsDb": -20.0, "limitDb": -3.5, "rmsRangeDb": [-24.0, -14.0], "maxTrackMinutes": 40,
                  "paragraphGapSeconds": 0.8},
        "gapSeconds": 0.3, "sample": {"maxSeconds": 285}, "qa": {"transcribeModel": "local"},
        "cover": {"background": "#5a2417", "backgroundLift": "#8a3b22", "ink": "#fbf3e6", "accent": "#f0b44c",
                  "ornament": "diamonds", "eyebrow": "BOOK 1", "title": ["Learning", "Cooking"],
                  "subtitle": "Twelve techniques and a table",
                  "footer": ["KNIFE · SALT · HEAT · TABLE", "NARRATED BY A DIGITAL VOICE"],
                  "fonts": {k: str(FONTS / f"LibreBaskerville-{v}.ttf")
                            for k, v in (("regular", "Regular"), ("bold", "Bold"), ("italic", "Italic"))}},
        "say": {"en": SAY},
        "spokenMath": True,
    }
    (src / "book.json").write_text(json.dumps(config, ensure_ascii=False, indent=1) + "\n")
    words = sum(len(t.split()) for _, t in said)
    print(f"{len(rows)} rows, {words:,} spoken words, {len(chapters)} chapters -> {src}")


if __name__ == "__main__":
    main()
