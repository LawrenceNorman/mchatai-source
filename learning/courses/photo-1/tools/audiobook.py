"""Learning Photography, Book 1, as an audiobook: the inputs for the Library's builder
(mchatai_macOS/scripts/library/build_dual_audiobook.py).

    python3 learning/courses/photo-1/tools/audiobook.py ~/mystuff/mchatai-library/learning-photography-1-en

Writes DIR/source/rows.json (a row per sentence or worked line), DIR/source/book.json (the builder's config) and
DIR/source/script.txt (the words the voice is given), and stops if the voice would meet a symbol. Easton on local
Ollama only: tts.envFile is /dev/null, so no paid voice can be reached. Then, from mchatai_macOS/scripts/library, with
PY=~/mystuff/mchatai-library/.bookmaker-venv/bin/python:

    $PY build_dual_audiobook.py DIR/source/book.json --out DIR --plan     # the track layout, voices nothing
    $PY build_dual_audiobook.py DIR/source/book.json --out DIR --jobs 1   # voices every row; hold reader.lock
    $PY make_cover.py DIR/source/book.json --out DIR
    $PY verify_audiobook.py DIR/source/book.json --out DIR --engine local # hears only each track's start and end

A track is the built chapter.md read in order, down to "Next", with each picture's words. The sources, the quiz, the
day cards and the answers stay in the book, and the track says so. A row shows the book's text; `voice` makes the words
for shutter times, f-numbers and ISO, and book.json carries them as one exact `say` rule a row. Started from
courses/bio-1/tools/audiobook.py, with the rule-a-row idea from econ-1."""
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
END = "In the book, the chapter also has its sources, the credit and link for each photograph, the quiz, your week of day cards and the answers."

UNITS = {"mm": "millimeter", "cm": "centimeter", "m": "meter", "km": "kilometer", "s": "second", "K": "kelvin"}

# Before spoken_math: what a camera shows.
BEFORE = [
    [r"\bISO\b", "I S O"], [r"\b(\d+)x\b", r"\1 times"],
    [r"\b(\d{1,2}):00\b", r"\1"], [r"\b(\d{1,2}):(\d\d)\b", r"\1 \2"], [r"\ba\.m\.(?=[;,]?\s|$)", "AM"], [r"\bp\.m\.", "PM"],
    [r"^View in a departure yard.*twilight, Chicago, Ill\.", "A railroad yard at twilight, Chicago"], [r" \(AS[^)]*\)", ""], [r"\bR\.R\. yard", "railroad yard"],
    # Heard wrong in the finished tracks (2026-12-29): "worse than the dark parts", "threads are missed", "Holle", "incorrect"
    [r"like sand, worst in the dark parts", "like sand. The dark parts have the most of it"], [r"\bthreads or mist\b", "threads, or a mist"],
    [r"^Sun Rays—Paula, Berlin, Alfred", "Sun Rays, with Paula, in Berlin. By Alfred"], [r"\bInes\b", "Inez"], [r"\b[Ff]-number", "F number"], [r"a face and correct for it", "a face, and they correct for it"],
    [r"picture of\s*…\.?", "picture of, dot dot dot."], [r"\b240, 200 and 120\b", "240, then 200, then 120"],
    [r"\bf/(\d+(?:\.\d+)?)", r"f \1"], [r"\bMP\b", "megapixels"],
]
# Voice only, after spoken_math has turned numbers and symbols into words.
SAY = [
    [r"\^", " to the power "], [r"\s*→\s*", " gives "],
    [r"\s*=\s*", " is "], [r"\s*\+\s*", " plus "], [r"\s+−\s*", " minus "], [r"\s*÷\s*", " divided by "],
    [r"\s*…", "."], [r"\s*·\s*", ", "], [r"\s*[–—]\s*", ", "], [r"[\"“”]", ""], [r"(?<=[\w)])$", "."],
]
SYMBOL = re.compile(r"[^A-Za-zÀ-ÿ .,;:?!'’()\-]|(?<!['’])\b(?:mm|cm|km|m|s|K|ISO)\b")


def plain(text):
    """Markdown to the words a reader sees beside the audio. '1⅔' gets a space, or it would be read as 12/3."""
    text = re.sub(r"(?<=\d)(?=[½⅓⅔¼¾⅛])", " ", text)
    text = re.sub(r"\[((?:[^\[\]]|\[[^\]]*\])+)\]\((?:https?://|[\w./-]+)[^)]*\)", r"\1", text)      # links
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    text = re.sub(r"(?<!\w)\*([^*\n]+)\*(?!\w)", r"\1", text)
    return re.sub(r"[ \t]+", " ", text.replace("`", "")).strip()


def sentences(paragraph):
    """A list number, or a sentence of one or two words, stays with the words after it."""
    out = []
    for part in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9½⅓⅔¼¾\"“(])", paragraph):
        if out and (len(out[-1].split()) < 3 or out[-1].endswith(("Mrs.", "Mr."))):
            out[-1] += " " + part.strip()
        elif part.strip():
            out.append(part.strip())
    return out


def table(lines):
    """A markdown table as one sentence a row: 'Carrot: vitamin A 93%; vitamin C 7%.'"""
    rows = [[plain(c) for c in line.strip().strip("|").split("|")] for line in lines]
    head, body = rows[0], rows[2:]
    if head[0] != "Time":                       # words, not settings: the headings would only get in the way
        return [f"{r[0]}: {r[1]}. {r[2]}." for r in body]
    return [f"{r[0]}: " + "; ".join(f"{h if h.isupper() else h[0].lower() + h[1:]} {c}" for h, c in zip(head[1:], r[1:]) if c) + "."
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
            if re.match(r"(?:[-*]\s+)?\*\*\[", line):         # a linked photograph: its title, maker and year
                close()
                shown = re.match(r".*?, 1[89]\d\d\.", plain(line)).group(0)     # the credit line stays in the book
                out.append([re.sub(r"^[-*]\s+", "", shown)])
                continue
            text = plain(re.sub(r"^\s*[-*]\s+", "", line))
            para.extend(sentences(item + text if re.match(r"\d+\.\s", text) else text))
    close()
    return out + [[END]]


def chapter(unit):
    return (COURSE / "units" / unit["id"] / "chapter.md").read_text()


def part(m):
    """1/500 s is 'a five-hundredth of a second', 1/60 alone 'a sixtieth', 1/125 'a hundred and twenty-fifth'."""
    from spoken_math import cardinal, ordinal
    n = int(m[1])
    if n < 100:
        word = "half" if n == 2 else "quarter" if n == 4 else ordinal(n)
    elif n < 1000:
        h, r = divmod(n, 100)
        word = ("hundred" if h == 1 else f"{cardinal(h)}-hundred") + (f" and {ordinal(r)}" if r else "th")
    else:
        word = f"{cardinal(n // 1000)}-thousandth" if n > 1000 else "thousandth"
        assert n % 1000 == 0, n
    return ("an " if word[0] in "aeiou" else "a ") + word + (" of a second" if m[2] else "")


def voice(text):
    """The words Easton is given for a row."""
    if str(LIBRARY) not in sys.path:
        sys.path.append(str(LIBRARY))
    from spoken_math import speak
    for a, b in BEFORE:
        text = re.sub(a, b, text)
    text = re.sub(r"(?<![\d/])1/(\d+)( s\b)?(?![/\d])", part, text)
    m = re.match(r"([^=≈]*[A-Za-z][^=≈]*?) ([=≈]) (.*)", text)          # "less light = 500 ÷ 60 = 8.3 times"
    if m and re.search(r"[×÷+−^=]", m[3]) and not re.search(r"[×÷+−]", m[1]):
        text = f"{m[1]}: {'about ' if m[2] == '≈' else ''}" + re.sub(r"(?<==)(.*?) = ", r"\1, which is ", m[3])
    text = re.sub(r"(?<=\d) \+ ", ", plus ", text)
    text = re.sub(r"\^2\b", " squared", text)
    text = re.sub(r"\^(\d+)", r" to the power \1", text)
    text = re.sub(r"\(([^()]*[+−×÷][^()]*)\)", r"\1,", text)
    text = speak(text)
    for u, w in UNITS.items():
        many = w if u == "K" else w + "s"
        text = re.sub(rf"(?<=[a-z\d]) {u}(?= (?:lens|tree|sign|shadow)\b)", f" {w}", text)
        text = re.sub(rf"(?<!\w)(one) {u}\b(?![’'])", rf"\1 {w}", text)
        text = re.sub(rf"(?<=[a-z\d]) {u}\b(?![’'])", f" {many}", text)
    for a, b in SAY:
        text = re.sub(a, b, text)
    text = re.sub(r"\s{2,}", " ", text).strip()
    return text[0].upper() + text[1:]


def say_rules(rows, chapters):
    """One exact rule for each row or title whose spoken words differ from what spoken_math alone would give."""
    from spoken_math import speak
    pairs = {speak(r["english"]): voice(r["english"]) for r in rows}
    pairs |= {speak(c["spoken"]["en"]): voice(c["spoken"]["en"]) for c in chapters}
    return [[f"^{re.escape(a)}$", b] for a, b in pairs.items() if a != b]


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
        "_built": "Made by mchatai-source/learning/courses/photo-1/tools/audiobook.py from the built chapters; do not "
                  "edit chapters or rows by hand. tts.envFile is /dev/null on purpose: Easton on local Ollama only, "
                  "never a paid voice.",
        "source": {"dir": str(src), "translations": "rows.json", "clip": "audio/{lang}_{id}.mp3"},
        "skipBefore": 0, "skipSegments": [], "splits": {}, "revoice": {}, "chapters": chapters,
        "headings": {"en": "Unit {n}. {title}.", "enPart": "Unit {n}, part {part}. {title}.",
                     "es": "Unit {n}. {title}.", "esPart": "Unit {n}, part {part}. {title}.",
                     "numbers": {"en": NUMBERS, "es": NUMBERS}, "parts": {"en": PARTS, "es": PARTS}},
        "credits": {"openingTitle": "Opening Credits", "closingTitle": "Closing Credits",
                    "opening": {"en": f"{course['title']}. Book one: one week of light. Narrated by a digital "
                                      "voice. This audio reads the chapters aloud. The sources, the quizzes, the day cards and "
                                      "the answers are not read; you will find them in the book.", "es": ""},
                    "closing": {"en": f"The End. This has been {course['title']}, Book One, narrated by a digital voice. "
                                      "Produced by Seven Hills Studio with mChatAI. Production copyright 2026, Seven "
                                      "Hills Studio.", "es": ""}},
        "tts": {"model": "gpt-4o-mini-tts", "voice": "alloy", "envFile": "/dev/null", "instructions": {"en": "", "es": ""},
                "voices": {"en": {"provider": "ollama", "model": "phonon:latest", "voice": "Easton"}}},
        "audio": {"headSeconds": 0.75, "headingGapSeconds": 0.6, "afterHeadingSeconds": 1.2, "tailSeconds": 2.5,
                  "targetRmsDb": -20.0, "limitDb": -3.5, "rmsRangeDb": [-24.0, -14.0], "maxTrackMinutes": 40,
                  "paragraphGapSeconds": 0.8},
        "gapSeconds": 0.3, "sample": {"maxSeconds": 285}, "qa": {"transcribeModel": "local"},
        "cover": {"background": "#2b2a26", "backgroundLift": "#55503f", "ink": "#faf5e8", "accent": "#f0b84a",
                  "ornament": "diamonds", "eyebrow": "BOOK 1", "title": ["Learning", "Photography"],
                  "subtitle": "One week of light",
                  "footer": ["LIGHT · TIME · FRAME · STORY", "NARRATED BY A DIGITAL VOICE"],
                  "fonts": {k: str(FONTS / f"LibreBaskerville-{v}.ttf")
                            for k, v in (("regular", "Regular"), ("bold", "Bold"), ("italic", "Italic"))}},
        "say": {"en": say_rules(rows, chapters)},
        "spokenMath": True,
    }
    (src / "book.json").write_text(json.dumps(config, ensure_ascii=False, indent=1) + "\n")
    words = sum(len(t.split()) for _, t in said)
    print(f"{len(rows)} rows, {words:,} spoken words, {len(chapters)} chapters -> {src}")


if __name__ == "__main__":
    main()
