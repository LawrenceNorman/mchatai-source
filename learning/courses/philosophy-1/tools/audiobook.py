#!/usr/bin/env python3
"""Learning Philosophy, Book 1, as an audiobook: the inputs for the Library's builder.

    python3 learning/courses/philosophy-1/tools/audiobook.py ~/mystuff/mchatai-library/learning-philosophy-1-en

Writes DIR/source/rows.json, DIR/source/book.json and DIR/source/script.txt (what the voice is given), and stops if
the voice would meet a symbol. Easton on local Ollama only: tts.envFile is /dev/null, so no paid voice can be reached.
Then, from mchatai_macOS/scripts/library (hold learning/tools/.cache/reader.lock while voicing):

    python3 build_dual_audiobook.py DIR/source/book.json --out DIR --jobs 1
    python3 make_cover.py DIR/source/book.json --out DIR
    ~/mystuff/mchatai-library/.bookmaker-venv/bin/python verify_audiobook.py DIR/source/book.json --out DIR --engine local
    python3 publish_library_item.py --out DIR                 # only on his word

A drawing or a table is said in the words of ../hear.json. A numbered premise keeps its number. Each exercise is read
with its answer after it, and "In your own words" with the points of a good explanation. The quiz, the day cards, the
source quotes and the links stay in the book, and each unit says so. Started from courses/people-1/tools/audiobook.py."""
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


TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def words(n):
    if n >= 1000:
        rest = n % 1000
        return words(n // 1000) + " thousand" + (f" {'and ' if rest < 100 else ''}{words(rest)}" if rest else "")
    if n >= 100:
        return words(n // 100) + " hundred" + (f" and {words(n % 100)}" if n % 100 else "")
    return WORDS[n] if n <= 20 else TENS[n // 10] + (f"-{WORDS[n % 10]}" if n % 10 else "")


# For the voice only; the reader keeps the text as written. Every whole number the book uses is spelled out.
SAY = [
    [r"\b2 crashes ÷ 10 years × 2 years = 0\.4 of a crash", "Two crashes, divided by ten years, times two years, makes zero point four of a crash"],
    [r"\b0\.4\b", "zero point four"], 
    [r"\b1913\b", "nineteen thirteen"], [r"\b1925\b", "nineteen twenty-five"], [r"\b1928\b", "nineteen twenty-eight"],
    [r"\b1979\b", "nineteen seventy-nine"], [r"\b2006\b", "two thousand and six"], [r"\b2015\b", "twenty fifteen"],
] + [[rf"\${n:,}(?!\d|,\d)", words(n) + " dollars"] for n in (5256, 5200, 56)] + [
    [rf"(?<![\d,.]){n:,}(?!\d|,\d)", words(n)] for n in (32850, 3650, 365)] + [
    # "read" in the past, which a voice cannot tell from the page; and words that lean on their quotation marks.
    [r"\b(members) read\b", r"\1 have read"], [r"\bDilys read the report\b", "Dilys has read the report"],
    [r"\bSo she read it\b", "So she has read it"], [r"\ball of them read it\b", "all of them have read it"],
    [r"\band no \"they think that\"", "and nothing like: they think that"],
    [r" \(Learning AI, unit 13\)", ", as Learning AI, unit 13, explains"],
    # Heard wrong in the finished tracks (2026-12-29): Enos, Dulles, "middle lamp", "emotion", "unsaved premises".
    [r"\bInes\b", "Inez"], [r"\bDilys\b", "Dillis"], [r"\bthe mill lamp\b", "the lamp by the mill"],
    [r"\bgood enough for a motion\b", "good enough for the motion"], [r": unsaid premises\b", ": premises that go unsaid"],
    [r"\bfrom one man are one man\b", "from one man count as one man"], [r"^Need: ", "By need: "],
    [r"^Nicomachean Ethics, book V\.", "The Nicomachean Ethics, book five."],
    [r"\bMrs\.", "Missus"], [r"\bDr\.", "Doctor"], [r"\btr\. ", "translated by "], [r"Nyâya", "Nyaya"], [r"\bUS\b", "U.S."],
    [r"\bJ Epidemiol Community Health\b", "Journal of Epidemiology and Community Health"], [r"\bNIST\b", "Nist"],
    [r"\bUNOS\b", "the United Network for Organ Sharing"], [r"\bbook IV\b", "book four"], [r"\bbook III\b", "book three"],
    [r"\bbook II\b", "book two"], [r"\bbook I\b", "book one"], [r"\bbook V\b", "book five"],
    [r"\(a\)\.? ?", "First: "], [r"\(b\)\.? ?", "Second: "], [r"\(c\)\.? ?", "Third: "],
    [r"^\W*\.\.\.\s*", ""],
    # A quotation inside a sentence is set off by a pause.
    [r"(?<=\w) \"(?=\S)", ", "], [r"(?<=\w)\"(?= [a-z])", ","], [r"(?<=[.])\"(?= [a-z])", ","], [r"\"", ""],
    [r"\s*\(([^)]*)\)", r", \1,"], [r"(?<!\.)\.,", ","], [r",(?=[.,;:!?])", ""],
    [r"\.{4,}", "..."], [r"^,\s*", ""], [r",$", "."], [r"(?<!\.)\.\.$", "."],
] + [[rf"^{n}\.(?= )", f"{WORDS[n].capitalize()}."] for n in range(1, 10)] + [
    [rf"(?<![\d,.-]){n}(?![\d-]|,\d|\.\d)", words(n)] for n in range(150, 0, -1)]
BAD = re.compile(r"[|<>*_`#\[\]~=→·/\\{}()÷×$\d]|https?:")


def plain(text):
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"\*([^*\n]+)\*", r"\1", text)
    return re.sub(r"\s+", " ", text).strip()


def sentences(paragraph):
    """One row a sentence. "Mrs." never ends one, and a very short sentence stays with its neighbour, because a voice
    given one word alone says it badly."""
    marked = re.sub(r"\b(Mrs|Dr|tr|[A-Z])\. (?=[A-Z])", "\\1.\x00", paragraph)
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
    return re.sub(r"^>\s?", "", line).strip()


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
                    para = [(num.group(0) if (num := re.match(r"\s*\d+\. ", l)) else "") + m.group(1)]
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
    unit = dict(unit, sections=s, answers=s.pop("answers"))
    for old, new in hear.get("swap", {}).items():
        hits = [k for k in s if isinstance(s[k], str) and old in s[k]]
        if not hits:
            sys.exit(f"unit {unit['order']}: hear.json swaps words the chapter does not have: {old}")
        for k in hits:
            s[k] = s[k].replace(old, new)
    task = next(i["x"]["task"] for i in unit["ideas"] if i.get("x", {}).get("task"))
    for k in s:                       # the drawing and its words belong where the chapter puts them
        if isinstance(s[k], str) and k != "picture":
            s[k] = s[k].replace("[[main]]", hear["picture"])
            s[k] = re.sub(r"\[\[truth:.*?\]\]", "|", s[k])
    drawn_in_picture = "[[main]]" in s["picture"]
    after = hear.get("after")
    if after is None:
        after = s["picture"].replace("[[main]]", "").strip()
    sources, seen = [], set()
    for r in s["from"]:
        src = course["sources"][r["source"]]
        if r["source"] not in seen:
            seen.add(r["source"])
            sources.append(sentences(f"{plain(src['title']).rstrip('.')}. {plain(src['by']).rstrip('.')}."))
    return [p for p in [
        ["After this unit you can:"] + [f"{plain(c)}." for c in unit["canDo"]],
        [f"What you need: {plain(unit['assumes']).rstrip('.')}."],
        ["The problem."], *blocks(s["problem"]),
        [f"The example: {plain(s['exampleTitle'])}."], *blocks(s["example"]),
        ["The idea."], *blocks(s["idea"]),
        ["A picture."], *(blocks(hear["picture"]) if drawn_in_picture else []), *(blocks(after) if after else []),
        ["Worked example."], *blocks(s["worked"], hear.get("tables", ())),
        ["Your turn. There are six. Stop the audio after each one, if you want time to think."], *exercises(unit),
        ["In your own words."], *blocks(s["tell"]),
        ["Stop the audio here and try it. A good explanation has these points, in any order and in your words."],
        *[[p] for p in map(plain, task["points"])],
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
        "_built": "Made by mchatai-source/learning/courses/philosophy-1/tools/audiobook.py; do not edit. tts.envFile is "
                  "/dev/null on purpose: Easton on local Ollama only, never a paid voice.",
        "source": {"dir": str(src), "translations": "rows.json", "clip": "audio/{lang}_{id}.mp3"},
        "skipBefore": 0, "skipSegments": [], "splits": {}, "revoice": {}, "chapters": chapters,
        "headings": {"en": "Unit {n}. {title}.", "enPart": "Unit {n}, part {part}. {title}.",
                     "es": "Unit {n}. {title}.", "esPart": "Unit {n}, part {part}. {title}.",
                     "numbers": {"en": NUMBERS, "es": NUMBERS}, "parts": {"en": PARTS, "es": PARTS}},
        "credits": {"openingTitle": "Opening Credits", "closingTitle": "Closing Credits",
                    "opening": {"en": f"{course['title']}. {course['subtitle']}. Narrated by a digital voice. The town, "
                                      "its people and its numbers are invented. The drawings and the tables are told in words. "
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
        "cover": {"background": "#2b2a4c", "backgroundLift": "#45437a", "ink": "#f7f3e8", "accent": "#e6c36a",
                  "ornament": "diamonds", "eyebrow": "REASON · BOOK 1", "title": ["Learning", "Philosophy"],
                  "subtitle": "Clear thinking",
                  "footer": ["THIRTEEN UNITS", "NARRATED BY A DIGITAL VOICE"],
                  "fonts": {k: str(FONTS / f"LibreBaskerville-{v}.ttf")
                            for k, v in (("regular", "Regular"), ("bold", "Bold"), ("italic", "Italic"))}},
        "say": {"en": SAY},
    }
    (src / "book.json").write_text(json.dumps(config, ensure_ascii=False, indent=1) + "\n")
    print(f"{len(rows)} rows, {sum(len(t.split()) for t in said):,} words, {len(chapters)} units -> {src}")


if __name__ == "__main__":
    main()
