#!/usr/bin/env python3
"""Staying Close, Book 1, as an audiobook: the inputs for the Library's builder.

    python3 learning/courses/people-1/tools/audiobook.py ~/mystuff/mchatai-library/staying-close-1-en

Writes DIR/source/rows.json, DIR/source/book.json and DIR/source/script.txt (what the voice is given), and stops if
the voice would meet a symbol. Easton on local Ollama only: tts.envFile is /dev/null, so no paid voice can be reached.
Then, from mchatai_macOS/scripts/library (hold learning/tools/.cache/reader.lock while voicing):

    python3 build_dual_audiobook.py DIR/source/book.json --out DIR --jobs 1
    python3 make_cover.py DIR/source/book.json --out DIR
    ~/mystuff/mchatai-library/.bookmaker-venv/bin/python verify_audiobook.py DIR/source/book.json --out DIR --engine local
    python3 publish_library_item.py --out DIR                 # only on his word

A drawing or a table is said in the words of ../hear.json. In a dialogue each line names its speaker. Each exercise is
read with its answer after it. The quiz, the day cards, the source quotes and the links stay in the book, and each
unit says so. Started from courses/ai-1/tools/audiobook.py."""
import json
import pathlib
import re
import sys

COURSE = pathlib.Path(__file__).resolve().parents[1]
FONTS = COURSE.parents[3] / "mchatai_macOS" / "scripts" / "library" / "fonts"
WORDS = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
         "seventeen eighteen nineteen twenty").split()
NUMBERS = [""] + [str(n) for n in range(1, 41)]
PARTS = [""] + WORDS[1:]


def digits(number):
    return ", ".join(" ".join(WORDS[int(d)] for d in group) for group in number.split("-"))


# For the voice only; the reader keeps the text as written.
SAY = [
    [r"\b1-800-799-7233\b", digits("1") + ", eight hundred, " + digits("799-7233")],
    [r"\b1-800-677-1116\b", digits("1") + ", eight hundred, " + digits("677-1116")],
    [r"\b988\b", "nine eight eight"], [r"\b911\b", "nine one one"],
    [r"\b88788\b", "eight eight seven eight eight"], [r"\bthehotline\.org\b", "the hotline dot org"], [r"\bSTART\b", "start"],
    [r"\b4B\b", "four B"], [r"\b2023\b", "twenty twenty-three"], [r"\b2017\b", "twenty seventeen"],
    [r"\b2024\b", "twenty twenty-four"], [r"\b2018\b", "twenty eighteen"], [r"\b2016\b", "twenty sixteen"],
    [r"\b2019\b", "twenty nineteen"], [r"\b1950s\b", "nineteen fifties"],
    [r"\bMr\.", "Mister"], [r"\bUS\b", "U.S."], [r"\bNPR\b", "N.P.R."],
    [r"\bHAVE\b", "have"], [r"\bAND\b", "and"], [r"\bWAS\b", "was"], [r"\bSO\b", "so"], [r"\bnooo\b", "no"],
    [r"^\(([a-d])\) ", "\\1: "], [r"\(([a-d])\)", "\\1"],
    [r"^\W*\.\.\.\s*", ""], [r"!!+", "!"], [r"\?\?+", "?"],
    # A quotation inside a sentence is set off by a pause, or "Hope the week is kind to you is a whole message".
    [r"(?<=\w) \"(?=\S)", ", "], [r"(?<=\w)\"(?= [a-z])", ","], [r"(?<=[.])\"(?= [a-z])", ","], [r"\"", ""],
    [r"\s*\(([^)]*)\)", r", \1,"], [r"(?<!\.)\.,", ","], [r",(?=[.,;:!?])", ""],
    [r"\.{4,}", "..."], [r": \.\.\.(?=\w)", ": "], [r"^,\s*", ""], [r",$", "."], [r"(?<!\.)\.\.$", "."], [r" & ", " and "],
] + [[rf"^{n}\.(?= )", f"{WORDS[n].capitalize()}."] for n in range(1, 10)]
BAD = re.compile(r"[|<>*_`#\[\]~=→·/\\{}]|\d-\d|https?:")


def plain(text):
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"\*([^*\n]+)\*", r"\1", text)
    return re.sub(r"\s+", " ", text).strip()


def sentences(paragraph):
    """One row a sentence. "Mr." never ends one, and a very short sentence stays with its neighbour, because a voice
    given one word alone says it badly."""
    marked = paragraph.replace("Mr. ", "Mr.\x00")
    parts = re.split(r"(?:(?<=[.!?])|(?<=[.!?][\"”)]))\s+(?=[A-Z0-9\"“(])", marked)
    out = []
    for p in (p.replace("\x00", " ").strip() for p in parts):
        if out and len(out[-1]) < 28 and len(out[-1]) + len(p) < 200:
            out[-1] += " " + p
        elif p:
            out.append(p)
    if len(out) > 1 and len(out[-1]) < 12:
        out[-2:] = [out[-2] + " " + out[-1]]
    return out


def spoken_line(line):
    """One quoted line: a speaker's name in plain words, a stage direction as a sentence."""
    line = re.sub(r"^>\s?", "", line).strip()
    if m := re.fullmatch(r"\*\((.+)\)\*", line):
        return m.group(1)
    line = re.sub(r"^\*\*(\w[\w. ]*):\*\* \*\(laughing\)\* ", r"\1, laughing: ", line)
    line = line.replace("*(a breath)*", "She takes a breath.").replace("*(a pause)*", "A pause.")
    return line


def blocks(markdown, tables=()):
    tables, out = list(tables), []
    for block in re.split(r"\n\s*\n", markdown.strip()):
        lines = block.split("\n")
        if lines[0].startswith("|"):
            out += blocks(tables.pop(0))
        elif lines[0].startswith(">"):
            out += [sentences(plain(spoken_line(l))) for l in lines]
        else:
            para = []
            for l in lines:
                if (m := re.match(r"\s*(?:[-*]|\d+\.)\s+(.*)", l)):
                    if para:
                        out.append(sentences(plain(" ".join(para))))
                    para = [m.group(1)]
                else:
                    para.append(l)
            out.append(sentences(plain(" ".join(para))))
    if tables:
        sys.exit("hear.json has more tables than the chapter: " + tables[0][:60])
    return [p for p in out if p]


def exercises(unit):
    intro, *items = re.split(r"(?m)^\d+\.\s+", unit["sections"]["yourTurn"])
    if len(items) != len(unit["answers"]):
        sys.exit(f"unit {unit['order']}: {len(items)} exercises, {len(unit['answers'])} answers")
    out = blocks(intro) if intro.strip() else []
    for n, (item, answer) in enumerate(zip(items, unit["answers"]), 1):
        first, *rest = blocks(item)
        out += [[f"Number {WORDS[n]}."], first, *rest, ["The answer."], *blocks(answer["text"])]
    return out


def unit_paragraphs(course, unit, hear):
    s = dict(unit["sections"], answers=[dict(a) for a in unit["answers"]])
    for a in s["answers"]:
        a["text"] = hear.get("answers", {}).get(str(a["n"]), a["text"])
    unit = dict(unit, answers=s.pop("answers"))
    for old, new in hear.get("swap", {}).items():
        hits = [k for k in s if isinstance(s[k], str) and old in s[k]]
        if not hits:
            sys.exit(f"unit {unit['order']}: hear.json swaps words the chapter does not have: {old}")
        for k in hits:
            s[k] = s[k].replace(old, new)
    after = hear.get("after")
    if after is None:
        after = s["picture"].split("```")[-1].strip()
    sources, seen = [], set()
    for r in s["from"]:
        src = course["sources"][r["source"]]
        if r["source"] not in seen:
            seen.add(r["source"])
            sources.append(sentences(f"{plain(src['title']).rstrip('.')}. {plain(src['by']).rstrip('.')}."))
    return [p for p in [
        ["After this unit you can:"] + [f"{c}." for c in unit["canDo"]],
        [f"What you need: {plain(unit['assumes']).rstrip('.')}."],
        ["The problem."], *blocks(s["problem"]),
        [f"The example: {plain(s['exampleTitle'])}."], *blocks(s["example"]),
        ["The idea."], *blocks(s["idea"]),
        ["A picture."], *blocks(hear["picture"]), *(blocks(after) if after else []),
        ["Worked example."], *blocks(s["worked"], hear["tables"]),
        ["Your turn. There are six. Stop the audio after each one, if you want time to think."], *exercises(unit),
        ["With a real person."], *blocks(s["realPerson"]),
        ["Today."], *blocks(s["today"]),
        ["Where this comes from."], *(blocks(s["sourcesNote"]) if s.get("sourcesNote") else []), *sources,
        ["Next."], *blocks(s["next"]),
        ["The book has more for this unit: a short quiz, a week of day cards, and the links to the sources."],
    ] if p]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out = pathlib.Path(sys.argv[1]).expanduser().resolve()
    src = out / "source"
    src.mkdir(parents=True, exist_ok=True)
    course = json.loads((COURSE / "course.json").read_text())
    hear = json.loads((COURSE / "hear.json").read_text())["units"]
    rows, chapters = [], []
    for unit in course["units"]:
        n, title = unit["order"], f"Unit {unit['order']}: {unit['title']}"
        chapters.append({"number": n, "start": len(rows) + 1, "en": title, "es": title,
                         "spoken": {"en": f"Unit {WORDS[n]}. {unit['title']}."}})
        for para in unit_paragraphs(course, unit, hear[str(n)]):
            for k, line in enumerate(para):
                rows.append({"id": len(rows) + 1, "spanish": "", "english": line, "paragraphEnd": k == len(para) - 1})

    rules, said, bad = [(re.compile(a), b) for a, b in SAY], [], []
    for r in rows:
        text = r["english"]
        for rx, rep in rules:
            text = rx.sub(rep, text)
        said.append(text)
        if BAD.search(text) or re.search(r"\b(below|see above|table shows)\b", text) or not text.strip():
            bad.append(f"  row {r['id']}: {text}")
    (src / "script.txt").write_text("\n".join(said) + "\n")
    if bad:
        sys.exit("the voice would meet a symbol, or words that point at the page:\n" + "\n".join(bad))
    (src / "rows.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n")

    config = {
        "id": out.name, "title": {"en": course["title"], "es": course["title"]},
        "subtitle": course["subtitle"], "author": "Seven Hills Studio", "languages": ["en"], "pattern": ["en"],
        "rights": {"audioCopyright": "2026 Seven Hills Studio", "status": "original-work",
                   "source": f"mchatai-source/learning/courses/{course['id']}", "sourceCopyright": "2026 Seven Hills Studio"},
        "narration": {"type": "digital-voice", "provider": "Ollama", "model": "phonon:latest", "voice": "Easton",
                      "disclosure": "This audiobook is narrated by a digital voice."},
        "_built": "Made by mchatai-source/learning/courses/people-1/tools/audiobook.py; do not edit. tts.envFile is "
                  "/dev/null on purpose: Easton on local Ollama only, never a paid voice.",
        "source": {"dir": str(src), "translations": "rows.json", "clip": "audio/{lang}_{id}.mp3"},
        "skipBefore": 0, "skipSegments": [], "splits": {}, "revoice": {}, "chapters": chapters,
        "headings": {"en": "Unit {n}. {title}.", "enPart": "Unit {n}, part {part}. {title}.",
                     "es": "Unit {n}. {title}.", "esPart": "Unit {n}, part {part}. {title}.",
                     "numbers": {"en": NUMBERS, "es": NUMBERS}, "parts": {"en": PARTS, "es": PARTS}},
        "credits": {"openingTitle": "Opening Credits", "closingTitle": "Closing Credits",
                    "opening": {"en": f"{course['title']}. {course['subtitle']}. Narrated by a digital voice. Every "
                                      "person in the story is invented. The drawings and the tables are told in words. "
                                      "The quizzes, the day cards and the links are in the book.", "es": ""},
                    "closing": {"en": f"The End. This has been {course['title']}, Book 1, narrated by a digital voice. "
                                      "Produced by Seven Hills Studio with mChatAI. Production copyright 2026, Seven "
                                      "Hills Studio.", "es": ""}},
        "tts": {"model": "gpt-4o-mini-tts", "voice": "alloy", "envFile": "/dev/null", "instructions": {"en": "", "es": ""},
                "voices": {"en": {"provider": "ollama", "model": "phonon:latest", "voice": "Easton"}}},
        "audio": {"headSeconds": 0.75, "headingGapSeconds": 0.6, "afterHeadingSeconds": 1.2, "tailSeconds": 2.5,
                  "targetRmsDb": -20.0, "limitDb": -3.5, "rmsRangeDb": [-24.0, -14.0], "maxTrackMinutes": 40,
                  "paragraphGapSeconds": 0.8},
        "gapSeconds": 0.3, "sample": {"maxSeconds": 285}, "qa": {"transcribeModel": "local"},
        "cover": {"background": "#4a2433", "backgroundLift": "#6b3547", "ink": "#fbf3ea", "accent": "#e8a87c",
                  "ornament": "diamonds", "eyebrow": "PEOPLE · BOOK 1", "title": ["Staying Close"],
                  "subtitle": "Keeping in touch, listening, and a hard conversation",
                  "footer": ["THIRTEEN UNITS", "NARRATED BY A DIGITAL VOICE"],
                  "fonts": {k: str(FONTS / f"LibreBaskerville-{v}.ttf")
                            for k, v in (("regular", "Regular"), ("bold", "Bold"), ("italic", "Italic"))}},
        "say": {"en": SAY},
    }
    (src / "book.json").write_text(json.dumps(config, ensure_ascii=False, indent=1) + "\n")
    print(f"{len(rows)} rows, {sum(len(t.split()) for t in said):,} words, {len(chapters)} units -> {src}")


if __name__ == "__main__":
    main()
