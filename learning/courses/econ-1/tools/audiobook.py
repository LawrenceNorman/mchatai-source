"""Learning Economics, Book 1, as an audiobook: the inputs for the Library's builder
(mchatai_macOS/scripts/library/build_dual_audiobook.py).

    python3 learning/courses/econ-1/tools/audiobook.py ~/mystuff/mchatai-library/learning-economics-1-en

Writes DIR/source/rows.json (a row per sentence or worked line), DIR/source/book.json (the builder's config) and
DIR/source/script.txt (the words the voice is given), and stops if the voice would meet a symbol. Easton on local
Ollama only: tts.envFile is /dev/null, so no paid voice can be reached. Then, from mchatai_macOS/scripts/library, with
PY=~/mystuff/mchatai-library/.bookmaker-venv/bin/python:

    $PY build_dual_audiobook.py DIR/source/book.json --out DIR --plan     # the track layout, voices nothing
    $PY build_dual_audiobook.py DIR/source/book.json --out DIR --jobs 1   # voices every row; hold reader.lock
    $PY make_cover.py DIR/source/book.json --out DIR
    $PY verify_audiobook.py DIR/source/book.json --out DIR --engine local # hears only each track's start and end

A track is the built chapter.md read in order, down to "Next", with each picture's words. The sources, the quiz, the day
cards and the answers stay in the book, and the track says so. A row shows the book's text. spoken_math.py has no rule
for money, so `voice` here makes the words for each row, and book.json carries them as one exact `say` rule a row.
Started from courses/cooking-1/tools/audiobook.py."""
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
END = "In the book, the chapter also has its sources, the quiz, your week of day cards and the answers."

AMOUNT = r"\$((?:\d{1,3}(?:,\d{3})+|\d+))(?:\.(\d+))?(?: (thousand|million|billion|trillion)\b)?"
MONEY = re.compile(AMOUNT)
# "a $24,000 loan" is a twenty-four thousand dollar loan; "$5 a loaf" is five dollars a loaf.
ADJECTIVE = re.compile(AMOUNT + r"(?= (?:bill|bicycle|cap|car|federal|floor|grant|house|loaf|loan|machine|minimum|note|oven|program|raise|"
                       r"rent|sandwich|sports|tax|ticket|wage|washing)\b)")
SAY = [
    *[[rf"\b{a}\b", " ".join(a)] for a in ("GDP", "CPI", "PCE", "US", "UK", "FDIC", "BLS", "AI", "TV")],
    [r"\bM2\b", "M two"], [r"\b1980s\b", "nineteen eighties"], [r"\b1990s\b", "nineteen nineties"],
    [r"\s*=\s*", " is "], [r"\s*\+\s*", " plus "], [r"\s*−\s*", " minus "], [r"\s*÷\s*", " divided by "],
    # Heard wrong in the finished tracks (2026-12-29): "suit", "said to someone are written down", "a dollar fifty a
    # flower", "the loss sets", "less than the guest can see", "Roots rate", "the Loudwey". The book keeps its words.
    [r"\bsoot\b", "sutt"], [r"\bSoot\b", "Sutt"], [r"\bsaid to someone or written down", "said to someone, or written down"],
    [r"\ba dollar fifty of flour", "a dollar fifty in flour"], [r"so the law sets a minimum for it", "so a legal minimum is set for it"],
    [r"less than the guess can see", "less than the guess itself can see"], [r"It doesn't set Ruth's rate", "It does not set the rate for Ruth"],
    [r"isn't looking and a father at home are outside it", "isn't looking, and a father at home: they are outside it"],
    [r"^The flour in Ruth's loaf crossed", "The flour, in Ruth's loaf, crossed"], [r"said the loud way", "said in the loud way"],
    [r"the promised help seldom", "the help that was promised seldom"],
    [r"\s*·\s*", ", "], [r"\s*–\s*", " to "], [r"[\"“”()]", ""], [r"(?<=[\w)])$", "."],
]
SYMBOL = re.compile(r"[^A-Za-zÀ-ÿ .,;:?!'’\-]")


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
    """A markdown table as one sentence a row, in the words its headings call for."""
    rows = [[plain(c) for c in line.strip().strip("|").split("|")] for line in lines]
    head, body = rows[0], rows[2:]
    if head[0] == "Price":
        return [f"At {r[0]}, buyers want {r[1]} and bakers offer {r[2]}." for r in body]
    if head[0] == "It has":                     # a balance sheet: one side, then the other
        return [f"{head[k]}: " + "; ".join(f"{r[k][0].lower() + r[k][1:]}, {r[k + 1]}" for r in body) + "." for k in (0, 2)]
    if head[1:] == ["Loaves", "or jars of jam"]:
        return [f"{r[0]}: {r[1]} loaves, or {r[2]} jars of jam." for r in body]
    if head[1:] == ["Loaves a day"]:
        return [f"{r[0]}: {r[1]} loaves a day." for r in body]
    if len(head) == 2:
        return [*([f"{head[0]}."] if head[0] else []), *(f"{r[0]}: {r[1]}." for r in body)]
    return [f"{r[0]}: " + "; ".join(f"{h[0].lower() + h[1:]}, {c}" for h, c in zip(head[1:], r[1:]) if c) + "."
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


def dollars(m):
    whole, part, size = m.groups()
    if size:
        return f"{whole}{'.' + part if part else ''} {size} dollars"
    if part and len(part) != 2:                 # $2.138, as an average price is printed
        return f"{whole}.{part} dollars"
    cents = int(part or 0)
    said = [f"{whole} dollar{'' if whole == '1' else 's'}"] if whole != "0" or not cents else []
    return " and ".join(said + ([f"{cents} cent{'' if cents == 1 else 's'}"] if cents else []))


def worked(text):
    """'left = $87.50 − $144.00 = −$56.50' as 'left: ... minus ... is minus ...'. A bracket becomes a pause."""
    text = re.sub(r"\^(\d+)", r", to the power of \1,", text)
    text = re.sub(r"^\(([^()]*)\) ÷ \(([^()]*)\)|(?<== )\(([^()]*)\) ÷ \(([^()]*)\)",
                  lambda m: "{}, all divided by, {},".format(*[g for g in m.groups() if g]), text)
    text = re.sub(r"÷ \(([^()+]*) \+ ([^()+]*)\)", r"÷ the sum of \1 and \2", text)
    text = re.sub(r"(?<!\w)\(([^()]*[+−×÷][^()]*)\)", r"\1,", text)
    if " = " in text or " ≈ " in text:
        label, sign, rest = re.match(r"(.*?) ([=≈]) (.*)", text).groups()
        if not re.search(r"[+−×÷]", label):
            text = f"{label[0].upper() + label[1:]}: {'about ' if sign == '≈' else ''}{rest}"
    return re.sub(r",\s*,", ",", text)


def voice(text):
    """The words Easton is given for a row."""
    if str(LIBRARY) not in sys.path:
        sys.path.append(str(LIBRARY))
    from spoken_math import ordinal, speak
    text = worked(text).replace("$5.50 and 90.", "$5.50 and 90 loaves.").replace("−$", "minus $")
    text = re.sub(r"\$([\d.]+) to \$([\d.]+ [mbtr]+illion)", r"\1 to \2 dollars", text)
    text = re.sub(r"(?<![$\d.,])(\d+)\.(\d)(\d)(?!\d)", lambda m: m[1] + (f".{m[2]}" if m[3] == "0" and m[2] != "0"
                  else "" if m[2] + m[3] == "00" else f".{m[2]}{m[3]}"), text)
    text = re.sub(r"\b(January|February|March|April|May|June|July|August|September|October|November|December) (\d{1,2})\b(?!\d)",
                  lambda m: f"{m[1]} {ordinal(int(m[2]))}", text)
    text = ADJECTIVE.sub(lambda m: re.sub(r"dollars$", "dollar", dollars(m)), text)
    text = speak(MONEY.sub(dollars, text))
    text = re.sub(r"\s*\(([^()]*)\)", r", \1,", text)
    for a, b in SAY:
        text = re.sub(a, b, text)
    text = re.sub(r"^,\s*|,(?=[.,;:?!])", "", text)
    text = re.sub(r"(?<=[.,])[.,]+$", "", text).rstrip(",")
    text = text if text[-1] in ".?!:;" else text + "."
    return re.sub(r"\s{2,}", " ", text).strip()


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
        "_built": "Made by mchatai-source/learning/courses/econ-1/tools/audiobook.py from the built chapters; do not "
                  "edit chapters or rows by hand. tts.envFile is /dev/null on purpose: Easton on local Ollama only, "
                  "never a paid voice.",
        "source": {"dir": str(src), "translations": "rows.json", "clip": "audio/{lang}_{id}.mp3"},
        "skipBefore": 0, "skipSegments": [], "splits": {}, "revoice": {}, "chapters": chapters,
        "headings": {"en": "Unit {n}. {title}.", "enPart": "Unit {n}, part {part}. {title}.",
                     "es": "Unit {n}. {title}.", "esPart": "Unit {n}, part {part}. {title}.",
                     "numbers": {"en": NUMBERS, "es": NUMBERS}, "parts": {"en": PARTS, "es": PARTS}},
        "credits": {"openingTitle": "Opening Credits", "closingTitle": "Closing Credits",
                    "opening": {"en": f"{course['title']}. Book one: the price of a loaf. Narrated by a digital voice. This "
                                      "audio reads the chapters aloud. The sources, the quizzes, the day cards and the "
                                      "answers are not read; you will find them in the book. The bakery and its town "
                                      "are invented. The figures from the news are real, and most are from late "
                                      "2026.", "es": ""},
                    "closing": {"en": f"The End. This has been {course['title']}, Book One, narrated by a digital voice. "
                                      "Produced by Seven Hills Studio with mChatAI. Production copyright 2026, Seven "
                                      "Hills Studio.", "es": ""}},
        "tts": {"model": "gpt-4o-mini-tts", "voice": "alloy", "envFile": "/dev/null", "instructions": {"en": "", "es": ""},
                "voices": {"en": {"provider": "ollama", "model": "phonon:latest", "voice": "Easton"}}},
        "audio": {"headSeconds": 0.75, "headingGapSeconds": 0.6, "afterHeadingSeconds": 1.2, "tailSeconds": 2.5,
                  "targetRmsDb": -20.0, "limitDb": -3.5, "rmsRangeDb": [-24.0, -14.0], "maxTrackMinutes": 40,
                  "paragraphGapSeconds": 0.8},
        "gapSeconds": 0.3, "sample": {"maxSeconds": 285}, "qa": {"transcribeModel": "local"},
        "cover": {"background": "#1d2f4a", "backgroundLift": "#31507a", "ink": "#f6f1e7", "accent": "#e2a94f",
                  "ornament": "diamonds", "eyebrow": "BOOK 1", "title": ["Learning", "Economics"],
                  "subtitle": "The price of a loaf",
                  "footer": ["PRICES · WAGES · MONEY · TRADE", "NARRATED BY A DIGITAL VOICE"],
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
