"""Learning Biology, Book 1, as an audiobook: the inputs for the Library's builder
(mchatai_macOS/scripts/library/build_dual_audiobook.py).

    python3 learning/courses/bio-1/tools/audiobook.py ~/mystuff/mchatai-library/learning-bio-1-en

Writes DIR/source/rows.json (a row per sentence or worked line), DIR/source/book.json (the builder's config) and
DIR/source/script.txt (the words the voice is given), and stops if the voice would meet a symbol. Easton on local
Ollama only: tts.envFile is /dev/null, so no paid voice can be reached. Then, from mchatai_macOS/scripts/library, with
PY=~/mystuff/mchatai-library/.bookmaker-venv/bin/python:

    $PY build_dual_audiobook.py DIR/source/book.json --out DIR --plan     # the track layout, voices nothing
    $PY build_dual_audiobook.py DIR/source/book.json --out DIR --jobs 1   # voices every row; hold reader.lock
    $PY make_cover.py DIR/source/book.json --out DIR
    $PY verify_audiobook.py DIR/source/book.json --out DIR --engine local # hears only each track's start and end

A track is the built chapter.md read in order, down to "Next", with each picture's words. The sources, the quiz, the
day cards and the answers stay in the book, and the track says so. The voice gets words for what the page shows as
units, codons and blood types. Started from courses/cooking-1/tools/audiobook.py."""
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
END = "In the book, the chapter also has its sources, the quiz, your week of day cards and the answers."

AMINO = {"Met": "me-thigh-a-neen", "Cys": "sis-teen", "Ser": "serine", "Lys": "lye-seen", "Phe": "phenylalanine",
         "Gly": "glycine", "Val": "valine", "Glu": "glutamic acid"}
UNITS = {"µm": "micrometer", "mm": "millimeter", "cm": "centimeter", "m": "meter", "kg": "kilogram", "mg": "milligram",
         "g": "gram", "mL": "milliliter", "L": "liter", "dL": "deciliter", "s": "second", "min": "minute", "h": "hour"}
NOUN = r"(?=[ -](?:cells?|cubes|parcel|bottle|weight|load|bag)\b)"               # a 4 kg parcel: no plural

# Voice only, after spoken_math has turned numbers and symbols into words.
SAY = [
    # "volume = 5 × 5 = 25" is "volume: five times five is twenty-five", not "volume is five times five is ..."
    [r"^((?:[a-z]|A positive|O negative|ATP used).*?)(?: is |\s*=\s*)(?=.*(?:times|divided by|plus|minus|to the power|\^).*(?: is |=))", r"\1: "],
    [r"\s*°\s*F\b", " degrees Fahrenheit"],
    [rf"\b({HOURS}):zero\b", r"\1"],
    [rf"\b({HOURS}):(?=[a-z])", r"\1 "],
    [rf"\b({HOURS})( [a-z-]+)? am\b", r"\1\2 AM"],
    [rf"\b({HOURS})( [a-z-]+)? pm\b", r"\1\2 PM"],
    [r"written µm", "written with the Greek letter mew and an M"],
    [r"\bmg over dL\b", "milligrams per deciliter"],
    *[x for u, w in UNITS.items() for x in (
        [rf"(\bpoint(?: (?:{'|'.join(WORDS[:10])}))+) {u}\b", rf"\1 {w}s"],
        [rf"(?<![-\w])(?<!point )(?<!and )one {u}\b", f"one {w}"], [rf"{COUNT} {u}\b{NOUN}", rf"\1 {w}"],
        [rf"{COUNT} {u}\b", rf"\1 {w}s"])],
    [r"\beach cubic µm\b", "each cubic micrometer"], [r"\b(square|cubic) µm\b", r"\1 micrometers"],
    [r"\bkcal\b", "kilocalories"],
    [r"\^", " to the power "], [r"\s*→\s*", " gives "],
    # Letters: codons, blood types, Rh. "Ay", or the voice reads the A of "A C G" as the article.
    [r"\b([ACGTU]{3}) (?=[ACGTU]{3}\b)", r"\1; "], [r"\b([ACGTU])([ACGTU])([ACGTU])\b", r"\1~\2~\3"],
    [r"\b([ABO])([ABO])\b", r"\1~\2"], [r"\bA(?=~)|(?<=~)A\b", "Ay"], [r"~", " "],
    [r"\bDd\b", "big D little D"], [r"\bdd\b", "two little Ds"],
    [r"\bthe minus d\b", "the minus little D"], [r"\bCall it D\b", "Call it big D"], [r"^A(?=\. | shows)", "Ay"],
    [r"\b([Tt]ype|[Oo]pposite) A\b", r"\1 Ay"], [r"\bwrite A\b", "write Ay"], [r"^A always sits", "Ay always sits"],
    [r"\bA(?=(?:, C,|, B| and B| and O| is dominant| marker| positive|, O))", "Ay"], [r"\ban A\b", "an Ay"], [r"\bno A\b", "no Ay"],
    [r"^Change (Ay C Ay) to (Ay C \w)", r"Take the letters \1. Make them \2"], [r"\bwrite U\b", "write you"],
    *[[rf"\b{a}\b", w] for a, w in AMINO.items()], [r"(?<=neen|teen|seen)-(?=\w)", ", "], [r"(?<=ine|cid)-(?=\w)", ", "],
    [r"\bmRNA\b", "M R N A"], [r"\bATP\b", "Ay T P"], [r"\bWHO\b", "W H O"], [r"\bE\.? coli\b", "ee coal-eye"],
    # Heard wrong in the finished tracks (2026-12-29): said twice, "18 pay", "predominant", "digitizing", "and never"
    [r"have a child with type O\.", "have a type O child."], [r"thirty-two Ay T P", "thirty-two molecules of Ay T P"],
    [r"^It is arithmetic\.", "It is a matter of arithmetic."],
    [r"^The boxes are Ay O, O O, Ay O, O O", "The boxes are Ay O, then O O, then Ay O again, then O O again"],
    [r"\bcodominant\b", "co-dominant"], [r"\bthe gene for digesting it\b", "the gene that digests it"],
    [r"\ba breath in never\b", "an inward breath never"],
    [r"\s*=\s*", " is "], [r"\s*\+\s*", " plus "], [r"\s+−\s*", " minus "], [r"[\"“”]", ""], [r"(?<=[\w)])$", "."],
]
SYMBOL = re.compile(r"[^A-Za-zÀ-ÿ .,;:?!'’()\-]|\b(?:mg|kg|mm|cm|mL|dL|kcal|min|m|g|h|L|Dd|dd|[ACGTU]{3}|Met|Cys|Ser|Lys|Phe|Gly|Val|Glu)\b")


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
    if head == head[:2] * 2:                    # the codon table: two columns printed side by side
        return [f"{a} {head[1].lower()} {b}." for r in body for a, b in (r[:2], r[2:]) if a]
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
        "_built": "Made by mchatai-source/learning/courses/bio-1/tools/audiobook.py from the built chapters; do not "
                  "edit chapters or rows by hand. tts.envFile is /dev/null on purpose: Easton on local Ollama only, "
                  "never a paid voice.",
        "source": {"dir": str(src), "translations": "rows.json", "clip": "audio/{lang}_{id}.mp3"},
        "skipBefore": 0, "skipSegments": [], "splits": {}, "revoice": {}, "chapters": chapters,
        "headings": {"en": "Unit {n}. {title}.", "enPart": "Unit {n}, part {part}. {title}.",
                     "es": "Unit {n}. {title}.", "esPart": "Unit {n}, part {part}. {title}.",
                     "numbers": {"en": NUMBERS, "es": NUMBERS}, "parts": {"en": PARTS, "es": PARTS}},
        "credits": {"openingTitle": "Opening Credits", "closingTitle": "Closing Credits",
                    "opening": {"en": f"{course['title']}. Book one: one ordinary day. Narrated by a digital "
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
        "cover": {"background": "#4a1530", "backgroundLift": "#7a2850", "ink": "#fbf1f3", "accent": "#f2a07b",
                  "ornament": "diamonds", "eyebrow": "BOOK 1", "title": ["Learning", "Biology"],
                  "subtitle": "One ordinary day",
                  "footer": ["CELL · BLOOD · NERVE · GENE", "NARRATED BY A DIGITAL VOICE"],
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
