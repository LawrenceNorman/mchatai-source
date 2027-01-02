"""A learning book as an audiobook: the inputs for the Library's builder
(mchatai_macOS/scripts/library/build_dual_audiobook.py). The same tool sits in each of the nine books of 2026-12-30.

    python3 learning/courses/<course id>/tools/audiobook.py ~/mystuff/mchatai-library/<x.audiobook of course/book.json>

Writes DIR/source/rows.json (a row per sentence or worked line), DIR/source/book.json (the builder's config) and
DIR/source/script.txt (the words the voice is given), and stops if the voice would meet a symbol. Easton on local
Ollama only: tts.envFile is /dev/null, so no paid voice can be reached. Then, from mchatai_macOS/scripts/library, with
PY=~/mystuff/mchatai-library/.bookmaker-venv/bin/python:

    $PY build_dual_audiobook.py DIR/source/book.json --out DIR --plan     # the track layout, voices nothing
    $PY build_dual_audiobook.py DIR/source/book.json --out DIR --jobs 1   # voices every row; hold reader.lock
    $PY make_cover.py DIR/source/book.json --out DIR
    $PY verify_audiobook.py DIR/source/book.json --out DIR --engine local # hears only each track's start and end

A track is the built chapter.md read in order, down to "Next", with each picture's words. The sources, the quiz, the day
cards and the answers stay in the book, and the track says so. A row shows the book's text; `voice` makes the words
Easton is given for it, and book.json carries them as one exact `say` rule a row. A book's own respellings are
x.say in course/book.json: [[regex, words], ...], applied last. Started from courses/econ-1/tools/audiobook.py.

A number a person dials is said digit by digit, never as a quantity: 911 is "nine one one" and 1-800-222-1222 is
"one, eight hundred, two two two, one two two two". 911 and 988 are always read that way unless they are part of a
larger figure; a book in which one of them is a quantity turns it back with x.say."""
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
ADJECTIVE = re.compile(AMOUNT + r"(?= (?:bill|budget|car|cushion|deductible|deposit|fee|fine|gift|house|limit|loan|minimum|note|"
                       r"payment|premium|raise|refund|rent|repair|tax|ticket|tool)\b)")
UNITS = {"min": "minutes", "h": "hours", "hr": "hours", "g": "grams", "kg": "kilograms", "mg": "milligrams", "lb": "pounds",
         "oz": "ounces", "ft": "feet", "cm": "centimetres", "mm": "millimetres", "km": "kilometres",
         "mph": "miles an hour", "W": "watts", "kW": "kilowatts", "kWh": "kilowatt hours", "V": "volts", "A": "amps",
         "GB": "gigabytes", "MB": "megabytes", "px": "pixels", "fps": "frames a second", "gal": "gallons", "qt": "quarts",
         "tbsp": "tablespoons", "tsp": "teaspoons", "sq ft": "square feet", "bpm": "beats a minute", "Mbps": "megabits a second",
         "L": "litres", "ml": "millilitres", "mL": "millilitres"}
# What a person dials. Left to the number rules, 911 was "nine hundred and eleven" and a toll-free number a run of ranges.
DIGITS = "zero one two three four five six seven eight nine".split()
TOLL_FREE = re.compile(r"\b1[-.](8(?:00|33|44|55|66|77|88))[-.](\d{3})[-.](\d{4}|[A-Z]{4})(?: \((\d{4})\))?")
DIALED = re.compile(r"(?<![\d$.,])(?:9-1-1|911|988)(?![\d%]|[.,]\d)")
TEXTED = re.compile(r"(\b[Tt]ext(?:s|ed|ing)?\b[^.?!]*?\bto )(\d{5,6})\b")          # text START to 88788
UNIT = re.compile(r"(?<=\d) ?(" + "|".join(sorted(map(re.escape, UNITS), key=len, reverse=True)) + r")(?![A-Za-z])")
SAY = [
    *[[rf"\b{a}\b", " ".join(a)] for a in ("US", "UK", "UN", "AI", "TV", "DIY", "LED", "GFCI", "CO", "IRS", "FDIC", "CFPB", "SEC",
                                              "APR", "APY", "HSA", "IRA", "ETF", "USDA", "EPA", "CPSC", "OSHA", "HD", "USB")],
    [r"\bU\.S\.", "U S"], [r"\be\.g\.", "for example"], [r"\bi\.e\.", "that is"], [r"\betc\.", "and so on"], [r"\bvs\.?(?= )", "against"],
    [r"\bBCE\b", "B C E"], [r"\bCE\b", "C E"], [r"\bpH\b", "P H"],
    [r"\s*=\s*", " is "], [r"\s*\+\s*", " plus "], [r"\s*−\s*", " minus "], [r"\s*÷\s*", " divided by "], [r"\s*×\s*", " times "],
    [r"\s*≈\s*", " is about "], [r"\s*→\s*", ", then "], [r"\s*&\s*", " and "], [r"\s*/\s*", " or "],
    [r"\s*·\s*", ", "], [r"\s*[–—]\s*", ", "], [r"[\"“”()\[\]*_#]", ""], [r"…", "."], [r"(?<=[\w)])$", "."],
]
SYMBOL = re.compile(r"[^A-Za-zÀ-ÿ .,;:?!'’\-]")


def book():
    return json.loads((COURSE / "course" / "book.json").read_text())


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
    """A markdown table as one sentence a row: the first cell, then each heading with its cell."""
    rows = [[plain(c) for c in line.strip().strip("|").split("|")] for line in lines]
    head, body = rows[0], rows[2:]
    if len(head) == 2:
        return [*([f"{head[0]}: {head[1]}."] if head[0] and head[1] else []), *(f"{r[0]}: {r[1]}." for r in body)]
    return [f"{r[0]}: " + "; ".join(f"{h[0].lower() + h[1:] if h else ''}, {c}".lstrip(", ") for h, c in zip(head[1:], r[1:]) if c) + "."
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
        elif line.startswith(">"):
            close()
            para.extend(sentences(plain(line.lstrip("> "))))
        else:
            if re.match(r"\s*[-*]\s|\s*\d+\.\s", line):
                close()
            text = plain(re.sub(r"^\s*[-*]\s+", "", line))
            if text:
                para.extend(sentences(item + text if re.match(r"\d+\.\s", text) else text))
    close()
    return [p for p in out if p] + [[END]]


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
    text = re.sub(r"([\d,.]+)\^0\.5\b", r"the square root of \1", text)
    text = re.sub(r"\^(\d+)", r", to the power of \1,", text)
    text = re.sub(r"^\(([^()]*)\) ÷ \(([^()]*)\)|(?<== )\(([^()]*)\) ÷ \(([^()]*)\)",
                  lambda m: "{}, all divided by, {},".format(*[g for g in m.groups() if g]), text)
    text = re.sub(r"÷ \(([^()+]*) \+ ([^()+]*)\)", r"÷ the sum of \1 and \2", text)
    text = re.sub(r"(?<!\w)\(([^()]*[+−×÷][^()]*)\)", r"\1,", text)
    if " = " in text or " ≈ " in text:
        label, sign, rest = re.match(r"(.*?) ([=≈]) (.*)", text).groups()
        if not re.search(r"[+−×÷]", label) and re.match(r"[A-Za-z]", label):
            text = f"{label[0].upper() + label[1:]}: {'about ' if sign == '≈' else ''}{rest}"
    return re.sub(r",\s*,", ",", text)


def digits(number):
    return " ".join(DIGITS[int(c)] for c in number if c.isdigit())


def toll_free(m):
    """1-800-222-1222 in its groups. A number spelled with a word, 1.800.799.SAFE (7233), gives the word and then its digits."""
    area = "eight hundred" if m[1] == "800" else digits(m[1])
    last = digits(m[3]) if m[3].isdigit() else m[3].lower()
    return f"one, {area}, {digits(m[2])}, {last}" + (f", or {digits(m[4])}" if m[4] else "")


def dialed(text):
    text = TOLL_FREE.sub(toll_free, text)
    text = TEXTED.sub(lambda m: m[1] + digits(m[2]), text)
    return DIALED.sub(lambda m: digits(m[0]), text)


def clock(m):
    hour, minute, half = int(m.group(1)), m.group(2), (m.group(3) or "").replace(".", "").lower()
    said = f"{hour}" if minute == "00" else f"{hour} oh {int(minute)}" if minute[0] == "0" else f"{hour} {minute}"
    return said + (f" {' '.join(half)}" if half else "")


def decade(m):
    century = "ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()[int(m[1]) - 10]
    if m[1] == "20" and m[2] == "0":
        return "two thousands"
    return century + " " + "hundreds tens twenties thirties forties fifties sixties seventies eighties nineties".split()[int(m[2])]


def voice(text, extra=()):
    """The words Easton is given for a row."""
    if str(LIBRARY) not in sys.path:
        sys.path.append(str(LIBRARY))
    from spoken_math import ordinal, speak
    text = worked(dialed(text)).replace("−$", "minus $")
    text = re.sub(r"\b401\(k\)", "four oh one k", text)
    text = re.sub(r"\b(\d{1,2}):(\d\d) ?([ap]\.?m\.?)", clock, text, flags=re.I)
    text = re.sub(r"\b(\d{1,2}):(\d{1,2})\b", r"\1 to \2", text)                       # a ratio, 16:9
    text = re.sub(r"(?<=\d)\s?[–-]\s?(?=\d)", " to ", text)                           # a range, 6–8
    text = re.sub(r"(\d) ?° ?F\b", r"\1 degrees Fahrenheit", text)
    text = re.sub(r"(\d) ?° ?C\b", r"\1 degrees Celsius", text)
    text = re.sub(r"(\d) ?°", r"\1 degrees", text)
    text = re.sub(r"\b(\d+) ?x ?(\d+)\b", r"\1 by \2", text)                          # a 2x4
    text = re.sub(r"\b(\d+)([A-Z])\b", r"\1 \2", text)                              # apartment 2B
    text = re.sub(r"\b(\d{1,2})([ab])\b", lambda m: f"{m[1]} {'ay' if m[2] == 'a' else 'bee'}", text)   # zone 5b
    text = re.sub(r"\b(1\d|20)(\d)0s\b", decade, text)                              # the 1800s, the 1990s
    text = re.sub(r"\b([2-9])0s\b", lambda m: "twenties thirties forties fifties sixties seventies eighties nineties".split()[int(m[1]) - 2],
                  text)                                                               # in her 30s
    text = re.sub(r"(?<![\w.,])\.(\d{1,3})\b", lambda m: "point " + digits(m[1]), text)  # a link of .31
    text = re.sub(r"\b([1-9])00s\b", lambda m: "one two three four five six seven eight nine".split()[int(m[1]) - 1] + " hundreds", text)  # the 400s
    text = UNIT.sub(lambda m: " " + UNITS[m.group(1)], text)
    text = re.sub(r"\$([\d.]+) to \$([\d.]+ [mbtr]+illion)", r"\1 to \2 dollars", text)
    text = re.sub(r"(?<![$\d.,])(\d+)\.(\d)(\d)(?!\d)", lambda m: m[1] + (f".{m[2]}" if m[3] == "0" and m[2] != "0"
                  else "" if m[2] + m[3] == "00" else f".{m[2]}{m[3]}"), text)
    text = re.sub(r"\b(January|February|March|April|May|June|July|August|September|October|November|December) (\d{1,2})\b(?!\d)",
                  lambda m: f"{m[1]} {ordinal(int(m[2]))}", text)
    def nth(n):                                                                       # the 20th, the 117th
        if n < 100:
            return ordinal(n)
        h, r = divmod(n, 100)
        if h > 9:
            return str(n)
        return "one two three four five six seven eight nine".split()[h - 1] + " hundred" + (f" {ordinal(r)}" if r else "th")
    text = re.sub(r"\b(\d+)(?:st|nd|rd|th)\b", lambda m: nth(int(m[1])), text)
    text = ADJECTIVE.sub(lambda m: re.sub(r"dollars$", "dollar", dollars(m)), text)
    text = speak(MONEY.sub(dollars, text))
    text = re.sub(r"\s*\(([^()]*)\)", r", \1,", text)
    for a, b in [*SAY, *extra]:
        text = re.sub(a, b, text)
    text = re.sub(r"^,\s*|,(?=[.,;:?!])", "", text)
    text = re.sub(r"(?<=[.,])[.,]+$", "", text).rstrip(",")
    text = text if text and text[-1] in ".?!:;" else text + "."
    return re.sub(r"\s{2,}", " ", text).strip()


def say_rules(rows, chapters, extra):
    """One exact rule for each row or title whose spoken words differ from what spoken_math alone would give."""
    from spoken_math import speak
    pairs = {speak(r["english"]): voice(r["english"], extra) for r in rows}
    pairs |= {speak(c["spoken"]["en"]): voice(c["spoken"]["en"], extra) for c in chapters}
    return [[f"^{re.escape(a)}$", b] for a, b in pairs.items() if a != b]


def rows_of(course):
    rows, chapters = [], []
    for unit in course["units"]:
        n = unit["order"]
        title = f"Unit {n}: {unit['title']}"
        chapters.append({"number": n, "start": len(rows) + 1, "en": title, "es": title,
                         "spoken": {"en": f"Unit {WORDS[n]}. {unit['title']}."}})
        for para in script(chapter(unit)):
            for k, line in enumerate(para):
                rows.append({"id": len(rows) + 1, "spanish": "", "english": line, "paragraphEnd": k == len(para) - 1})
    return rows, chapters


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out = pathlib.Path(sys.argv[1]).expanduser().resolve()
    course = json.loads((COURSE / "course.json").read_text())
    x = course["x"]
    if out.name != x["audiobook"]:
        sys.exit(f"this book's Library item is {x['audiobook']}; the folder must have that name")
    src = out / "source"
    src.mkdir(parents=True, exist_ok=True)
    extra = x.get("say", [])
    rows, chapters = rows_of(course)
    said = [(r["id"], voice(r["english"], extra)) for r in rows]
    (src / "script.txt").write_text("".join(f"{i}\t{t}\n" for i, t in said))
    left = [f"row {i}: {SYMBOL.findall(t)} in {t}" for i, t in said if SYMBOL.search(t) or not t]
    if left:
        sys.exit("the voice would meet a symbol:\n" + "\n".join(left))
    (src / "rows.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n")
    cover = x["cover"]
    config = {
        "id": out.name, "title": {"en": course["title"], "es": course["title"]},
        "subtitle": course["subtitle"], "author": "Seven Hills Studio",
        "languages": ["en"], "pattern": ["en"],
        "rights": {"audioCopyright": "2026 Seven Hills Studio", "status": "original-work",
                   "source": f"mchatai-source/learning/courses/{course['id']}", "sourceCopyright": "2026 Seven Hills Studio"},
        "narration": {"type": "digital-voice", "provider": "Ollama", "model": "phonon:latest", "voice": "Easton",
                      "disclosure": "This audiobook is narrated by a digital voice."},
        "_built": f"Made by mchatai-source/learning/courses/{course['id']}/tools/audiobook.py from the built chapters; do not "
                  "edit chapters or rows by hand. tts.envFile is /dev/null on purpose: Easton on local Ollama only, "
                  "never a paid voice.",
        "source": {"dir": str(src), "translations": "rows.json", "clip": "audio/{lang}_{id}.mp3"},
        "skipBefore": 0, "skipSegments": [], "splits": {}, "revoice": {}, "chapters": chapters,
        "headings": {"en": "Unit {n}. {title}.", "enPart": "Unit {n}, part {part}. {title}.",
                     "es": "Unit {n}. {title}.", "esPart": "Unit {n}, part {part}. {title}.",
                     "numbers": {"en": NUMBERS, "es": NUMBERS}, "parts": {"en": PARTS, "es": PARTS}},
        "credits": {"openingTitle": "Opening Credits", "closingTitle": "Closing Credits",
                    "opening": {"en": f"{course['title']}. Book one: {course['subtitle']}. Narrated by a digital voice. This "
                                      "audio reads the chapters aloud. The sources, the quizzes, the day cards and the "
                                      f"answers are not read; you will find them in the book. {x.get('opening', '')}".strip(), "es": ""},
                    "closing": {"en": f"The End. This has been {course['title']}, Book One, narrated by a digital voice. "
                                      "Produced by Seven Hills Studio with mChatAI. Production copyright 2026, Seven "
                                      "Hills Studio.", "es": ""}},
        "tts": {"model": "gpt-4o-mini-tts", "voice": "alloy", "envFile": "/dev/null", "instructions": {"en": "", "es": ""},
                "voices": {"en": {"provider": "ollama", "model": "phonon:latest", "voice": "Easton"}}},
        "audio": {"headSeconds": 0.75, "headingGapSeconds": 0.6, "afterHeadingSeconds": 1.2, "tailSeconds": 2.5,
                  "targetRmsDb": -20.0, "limitDb": -3.5, "rmsRangeDb": [-24.0, -14.0], "maxTrackMinutes": 40,
                  "paragraphGapSeconds": 0.8},
        "gapSeconds": 0.3, "sample": {"maxSeconds": 285}, "qa": {"transcribeModel": "local"},
        "cover": {"background": cover["background"], "backgroundLift": cover["backgroundLift"], "ink": cover.get("ink", "#f6f1e7"),
                  "accent": cover["accent"], "ornament": cover.get("ornament", "diamonds"), "eyebrow": "BOOK 1",
                  "title": cover["title"], "subtitle": course["subtitle"],
                  "footer": [cover["footer"], "NARRATED BY A DIGITAL VOICE"],
                  "fonts": {k: str(FONTS / f"LibreBaskerville-{v}.ttf")
                            for k, v in (("regular", "Regular"), ("bold", "Bold"), ("italic", "Italic"))}},
        "say": {"en": say_rules(rows, chapters, extra)},
        "spokenMath": True,
    }
    (src / "book.json").write_text(json.dumps(config, ensure_ascii=False, indent=1) + "\n")
    words = sum(len(t.split()) for _, t in said)
    print(f"{len(rows)} rows, {words:,} spoken words, {len(chapters)} chapters -> {src}")


if __name__ == "__main__":
    main()
