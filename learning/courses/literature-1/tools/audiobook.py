#!/usr/bin/env python3
"""Learning Literature, Book 1, as an audiobook: the inputs for the Library's builder
(mchatai_macOS/scripts/library/build_dual_audiobook.py).

    python3 learning/courses/literature-1/tools/audiobook.py ~/mystuff/mchatai-library/learning-literature-1-en

Writes DIR/source/rows.json, DIR/source/book.json and DIR/source/script.txt (the words the voice is given), and stops if
the voice would meet a symbol. Free voices on this Mac only: Easton on local Ollama, and the Mac's own Japanese and Spanish
voices for the one Japanese poem and the one Spanish line. tts.envFile is /dev/null, so no paid voice can be reached.
Then, from mchatai_macOS/scripts/library, with PY=~/mystuff/mchatai-library/.bookmaker-venv/bin/python:

    $PY build_dual_audiobook.py DIR/source/book.json --out DIR --plan     # the track layout, voices nothing
    $PY build_dual_audiobook.py DIR/source/book.json --out DIR --jobs 1   # voices every row; hold reader.lock
    $PY make_cover.py DIR/source/book.json --out DIR
    $PY verify_audiobook.py DIR/source/book.json --out DIR --engine local # hears only each track's start and end

A track is the built chapter.md read in order, down to "Next". The sources, the quiz, the day cards and the answers stay in
the book, and the track says so. A row shows the page's text; ../hear.json has the words for the drawings and for what
cannot be read as printed (marked beats, stage directions). A verse is cut into rows only where a line ends on a stop, so a
sentence that runs over a line end is read as one. Started from courses/econ-1/tools/audiobook.py."""
import json
import pathlib
import re
import sys

COURSE = pathlib.Path(__file__).resolve().parents[1]
LIBRARY = COURSE.parents[3] / "mchatai_macOS" / "scripts" / "library"
FONTS = LIBRARY / "fonts"
HEAR = json.loads((COURSE / "hear.json").read_text())
WORDS = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
         "seventeen eighteen nineteen twenty").split()
NUMBERS = [""] + [str(n) for n in range(1, 41)]
PARTS = [""] + WORDS[1:]
END = "In the book, the chapter also has its sources, the quiz, your week of day cards and the answers."
# A row in another language: the text on the page -> (speaker, what that voice is given).
FOREIGN = {
    "Furu iké ya, / Kawazu tobikomu, / Midzu no oto.": ("ja", "ふるいけや、かわず とびこむ、みずのおと。"),
    "“En un lugar de la Mancha, de cuyo nombre no quiero acordarme”.":
        ("es", "En un lugar de la Mancha, de cuyo nombre no quiero acordarme."),
}
VOICES = {"en": {"provider": "ollama", "model": "phonon:latest", "voice": "Easton"},
          "en:ja": {"provider": "apple", "voice": "Kyoko"}, "en:es": {"provider": "apple", "voice": "Mónica"}}

SAY = [
    [r"[\u3400-\u9fff]+: ", ""], [r"\s*·\s*", ", "],
    [r"\b1980s\b", "nineteen eighties"], [r"\b1600s\b", "sixteen hundreds"], [r"\b1100s\b", "eleven hundreds"],
    [r"\b700s\b", "seven hundreds"],
    [r"\bMrs\.? ", "Missus "], [r"\bMr\. ", "Mister "],
    [r"(?<=[\w”]) (?=\([bc]\) )", ". "], [r"\(a\) ", "First: "], [r"\(b\) ", "Second: "], [r"\(c\) ", "Third: "],
    [r"\balthough$", "although..."],
    [r"^([A-D])\. ", r"\1: "],
    # Old spellings, and names the voice would spell its own way.
    [r"[‘’']TWAS\b", "Twas"], [r"\bth[’'] ", "the "], [r"\b(refin|ruin|nourish)[’']d\b", r"\1ed"], [r"\bConsum’d\b", "Consumed"],
    [r"\bsee’st\b", "seest"], [r"\bHAD he\b", "Had he"],
    [r"\baits\b", "eights"], [r"\bAits\b", "Eights"], [r"\bgunwales\b", "gunnels"], [r"\bGunwales\b", "Gunnels"],
    [r"\bragoust\b", "ragoo"], [r"\bRagoust is ragout\b", "Its last word, ragoo, is ragout"],
    [r"\bLi Bai\b", "Lee Bye"], [r"\bBashō\b", "Basho"], [r"\bKisā Gotamī\b", "Keesa Gotami"], [r"\bSakyamuni\b", "Shakyamuni"],
    [r"\bKhayyám\b", "Khayyam"], [r"é", "e"],
    # Heard wrong in the finished tracks (2026-12-29): "em", "yams", "for death", "Leah", "sweetly", "bishy", "simula"...
    [r"\biamb(s?)\b", r"eye-amb\1"], [r"\bfadeth\b", "fay-deth"], [r"\b(lea|Lea)\b", "lee"], [r"\bherd wind\b", "herd wined"],
    [r"\bWheatley\b", "Wheetley"], [r"\bBysshe\b", "Bish"], [r"\bOreads\b", "Oree-ads"], [r"\bsimile\b", "simmily"], [r"\bSimile\b", "Simmily"],
    [r"\bvestige\b", "vestidge"], [r"\bcoursing\b", "coarsing"], [r"\bploughboy", "plowboy"], [r"\bAyscough\b", "Ace-coff"], [r"\bposies\b", "pozies"],
    [r"\bquiero\b", "key-arrow"], [r"\bacordarme\b", "ah-cor-dar-may"],
    # Verse: a dash at a line end is a halt, any other dash a comma; a line end inside a sentence is only a space,
    # and the capital after it goes, because a voice stops before a capital.
    [r"(?<![.!?—] / )(?<![.!?][”’] / )(?<= / )(?!I\b)[A-Z]", lambda m: m[0].lower()], [r"(?<=— / )(?!I\b)[A-Z]", lambda m: m[0].lower()],
    [r"\.\.\.(?=\w)", "... "], [r"—\s*$|—(?=[”\"]?$)", "..."], [r"\s*[,;:]?—\s*/\s*", "... "], [r"\s*[,;:]?\s*—\s*", ", "], [r"\s+/\s+", " "],
    [r"[ \t]*\(([^()]*[.!?])\)", r" \1"], [r"\s*\(([^()]*)\)", r", \1,"],
    # Quotation marks go; a quotation of four words or more after a verb of saying is set off by a pause.
    [r"[”\"] and [“\"]", ", and "],
    [r"\b(say|says|said|ask|asks|asked|answered|written|has|with|Compare|So) [“\"](?=[A-Z])(?=(?:[^\s”\"]+ ){3,}[^”\"]*[”\"])", r"\1, "], [r"(?<=[A-Za-z])[”\"](?= [a-z])", ""],
    [r"[“”\"]", ""], [r"(?<!\w)[‘’'](?=\w)", ""], [r"(?<=[.,?!])[’']", ""],
    [r"([?!])\.{2,}", r"\1"], [r",\s*,", ","], [r"(?<!\.)\.,", ","], [r"([?!]),", r"\1"], [r",(?=[.;:!?])", ""], [r"(?<!\.)\.\.(?!\.)", "."], [r"([?!:;])\.", r"\1"],
]
SYMBOL = re.compile(r"[^A-Za-z .,;:?!'’\-]")


def plain(text):
    """Markdown to the words a reader sees beside the audio."""
    text = re.sub(r"\[([^\]]+)\]\((?:https?://|[\w./-]+)[^)]*\)", r"\1", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"\*([^*\n]+)\*", r"\1", text)
    return re.sub(r"\s+", " ", text.replace("`", "")).strip()


def sentences(paragraph):
    """One row a sentence. "Mrs." and an initial never end one; one or two words stay with the words after them."""
    marked = re.sub(r"\b(Mrs|Mr|Ch|[A-Z])\. (?=[A-Z0-9])", "\\1.\x00", paragraph)
    out = []
    for part in re.split(r"(?:(?<=[.!?:])|(?<=[.!?][\"”)’'])|(?<=[”\"]\.))\s+(?=[A-Z0-9\"“(])", marked):
        part = part.replace("\x00", " ").strip()
        foreign = any(t in (part, out[-1] if out else "") for t in FOREIGN)
        if out and not foreign and (len(out[-1].split()) < 3 or out[-1].endswith(":")) and len(out[-1] + part) < 260:
            out[-1] += " " + part
        elif part:
            out.append(part)
    # One sentence of a hundred words is more than the voice holds: cut it at a semicolon or where speech begins.
    return [bit for s in out for bit in (re.split(r"(?<=;) |(?<=,) (?=“)", s) if len(s) > 330 else [s])]


def verse(lines):
    """A stanza as rows: cut where a line ends on a stop, and at a comma or dash once a row is long."""
    out, row = [], []
    for line in lines:
        row.append(line)
        size = len(" / ".join(row))
        if re.search(r"[.!?;:][”’\"']?$", line) and size > 60 or re.search(r"[,—][”’\"']?$", line) and size > 135:
            out.append(" / ".join(row))
            row = []
    if row and out and len(row[0]) < 60 and len(row) == 1:
        out[-1] += " / " + row.pop()
    return out + ([" / ".join(row)] if row else [])


def quoted(lines):
    """A blockquote: verse if its lines end in two spaces, prose if not. An empty quoted line ends a stanza."""
    out, block = [], []
    for line in [*lines, ">"]:
        text = line[1:].lstrip()
        if text.strip():
            block.append(text)
        elif block:
            verses = any(t.endswith("  ") for t in block)
            texts = [plain(t) for t in block]
            joined = " / ".join(texts)
            out.append([joined] if joined in FOREIGN else verse(texts) if verses else sentences(" ".join(texts)))
            block = []
    return out


def script(unit, markdown):
    """The chapter, title to "Next", as paragraphs of rows."""
    markdown = re.sub(r"<!--.*?-->|^# .*$", "", markdown, flags=re.M)
    read, rest = markdown.split("## Where this comes from")
    after = re.search(r"\n## Next\n.*?(?=\n## |\Z)", rest, re.S)       # the last unit has none
    lines = (read + (after[0] if after else "")).split("\n")
    out, para, exercise, i = [], [], False, 0

    def close():
        if para:
            out.append(sentences(" ".join(para)))
            para.clear()

    while i < len(lines):
        line = lines[i]
        i += 1
        if line.startswith("```"):
            close()
            while not lines[i].startswith("```"):
                out.append([plain(lines[i])])
                i += 1
            i += 1
        elif line[:1] in "|>" and line:
            close()
            block = [line]
            while i < len(lines) and lines[i].startswith(line[0]):
                block.append(lines[i])
                i += 1
            if line[0] == ">":
                out += quoted(block)
            else:                               # the one table: each Chinese line, word for word
                rows = [[plain(c) for c in b.strip().strip("|").split("|")] for b in block]
                out.append([f"{rows[0][1]}.", *(f"{r[0]}: {r[1]}." for r in rows[2:])])
        elif not line.strip():
            close()
        elif line.startswith("#"):
            close()
            title = plain(line.lstrip("# "))
            exercise = title == "Your turn"
            out.append([title + ("" if title[-1] in ".?!" else ".")])
            if exercise:
                out.append(["The answers are at the end of the chapter in the book."])
        elif line.startswith("!["):
            close()
            out.append(["There is a picture here in the book.", *sentences(HEAR["pictures"][unit["id"]])])
        else:
            if (m := re.match(r"\s*(?:[-*]|(\d+)\.)\s+(.*)", line)):
                close()
                line = f"{'Problem ' if exercise else ''}{m[1]}. {m[2]}" if m[1] else m[2]
            para.append(plain(line))
    close()
    return out + [[END]]


def chapter(unit):
    return (COURSE / "units" / unit["id"] / "chapter.md").read_text()


def voice(text):
    """The words the voice is given for a row."""
    if text in FOREIGN:
        return FOREIGN[text][1]
    if str(LIBRARY) not in sys.path:
        sys.path.append(str(LIBRARY))
    from spoken_math import speak
    for page, said in HEAR["say"]:
        text = text.replace(page, said)
    text = re.sub(r"^(\d+)\. ", lambda m: f"{WORDS[int(m[1])].capitalize()}. ", text)
    for a, b in SAY:
        text = re.sub(a, b, text)
    text = re.sub(r"\s{2,}", " ", speak(text)).strip().lstrip(", ")
    text = text[0].upper() + text[1:]
    return text if text[-1] in ".?!:;," else text + "."


def say_rules(rows, chapters):
    """One exact rule for each row or title whose spoken words differ from what spoken_math alone would give."""
    from spoken_math import speak
    pairs = {speak(r["english"]): voice(r["english"]) for r in rows}
    pairs |= {speak(c["spoken"]["en"]): voice(c["spoken"]["en"]) for c in chapters}
    return [[f"^{re.escape(a)}$", b] for a, b in pairs.items() if a != b]


def book(course):
    """Every row and chapter of the book."""
    rows, chapters = [], []
    for unit in course["units"]:
        n, title = unit["order"], f"Unit {unit['order']}: {unit['title']}"
        stop = "" if title[-1] in "?!." else "."
        chapters.append({"number": n, "start": len(rows) + 1, "en": title, "es": title,
                         "spoken": {"en": f"Unit {WORDS[n]}. {unit['title']}{stop}"}})
        for para in script(unit, chapter(unit)):
            for k, line in enumerate(para):
                row = {"id": len(rows) + 1, "spanish": "", "english": line, "paragraphEnd": k == len(para) - 1}
                rows.append(row | ({"speaker": FOREIGN[line][0]} if line in FOREIGN else {}))
    return rows, chapters


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out = pathlib.Path(sys.argv[1]).expanduser().resolve()
    src = out / "source"
    src.mkdir(parents=True, exist_ok=True)
    course = json.loads((COURSE / "course.json").read_text())
    what = course["subtitle"].split(": ")[1]
    rows, chapters = book(course)
    page = "\n".join(r["english"] for r in rows)
    lost = [a for a, _ in HEAR["say"] if a not in page] + [t for t in FOREIGN if t not in page.split("\n")]
    if lost:
        sys.exit("hear.json or FOREIGN has words the book does not:\n" + "\n".join(lost))
    said = [(r["id"], voice(r["english"])) for r in rows]
    (src / "script.txt").write_text("".join(f"{i}\t{t}\n" for i, t in said))
    left = [f"row {i}: {SYMBOL.findall(t)} in {t}" for (i, t), r in zip(said, rows) if "speaker" not in r and SYMBOL.search(t)]
    if left:
        sys.exit("the voice would meet a symbol:\n" + "\n".join(left))
    (src / "rows.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n")

    config = {
        "id": out.name, "title": {"en": course["title"], "es": course["title"]},
        "subtitle": course["subtitle"], "author": "Seven Hills Studio", "languages": ["en"], "pattern": ["en"],
        "rights": {"audioCopyright": "2026 Seven Hills Studio", "status": "original-work",
                   "source": f"mchatai-source/learning/courses/{course['id']}", "sourceCopyright": "2026 Seven Hills Studio"},
        "narration": {"type": "digital-voice", "provider": "Ollama", "model": "phonon:latest", "voice": "Easton",
                      "disclosure": "This audiobook is narrated by a digital voice."},
        "_built": "Made by mchatai-source/learning/courses/literature-1/tools/audiobook.py from the built chapters; do not "
                  "edit. tts.envFile is /dev/null on purpose: free voices on this Mac only, never a paid voice.",
        "source": {"dir": str(src), "translations": "rows.json", "clip": "audio/{lang}_{id}.mp3"},
        "skipBefore": 0, "skipSegments": [], "splits": {}, "revoice": {}, "chapters": chapters,
        "headings": {"en": "Unit {n}. {title}.", "enPart": "Unit {n}, part {part}. {title}.",
                     "es": "Unit {n}. {title}.", "esPart": "Unit {n}, part {part}. {title}.",
                     "numbers": {"en": NUMBERS, "es": NUMBERS}, "parts": {"en": PARTS, "es": PARTS}},
        "credits": {"openingTitle": "Opening Credits", "closingTitle": "Closing Credits",
                    "opening": {"en": f"{course['title']}. Book one: {what}. "
                                      "Narrated by a digital voice. This audio reads the chapters aloud, with the poems and "
                                      "scenes they are about. The sources, the quizzes, the day cards and the answers are not "
                                      "read; you will find them in the book. The drawings are told in words.", "es": ""},
                    "closing": {"en": f"The End. This has been {course['title']}, Book One, narrated by a digital voice. "
                                      "Produced by Seven Hills Studio with mChatAI. Production copyright 2026, Seven "
                                      "Hills Studio.", "es": ""}},
        "tts": {"model": "gpt-4o-mini-tts", "voice": "alloy", "envFile": "/dev/null", "instructions": {"en": "", "es": ""},
                "voices": VOICES},
        "audio": {"headSeconds": 0.75, "headingGapSeconds": 0.6, "afterHeadingSeconds": 1.2, "tailSeconds": 2.5,
                  "targetRmsDb": -20.0, "limitDb": -3.5, "rmsRangeDb": [-24.0, -14.0], "maxTrackMinutes": 40,
                  "paragraphGapSeconds": 0.8},
        "gapSeconds": 0.3, "sample": {"maxSeconds": 285}, "qa": {"transcribeModel": "local"},
        "cover": {"background": "#4a1f2b", "backgroundLift": "#76364a", "ink": "#f8f2e6", "accent": "#e3b873",
                  "ornament": "diamonds", "eyebrow": "BOOK 1", "title": ["Learning", "Literature"],
                  "subtitle": what[0].upper() + what[1:],
                  "footer": ["POEMS · SCENES · STORIES · A LONG BOOK", "NARRATED BY A DIGITAL VOICE"],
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
