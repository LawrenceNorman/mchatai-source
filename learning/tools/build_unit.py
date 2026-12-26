#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["simplemma==2.0.0"]
# ///
"""Make every format of one written unit from the course file (Phase LE, plan §3), and check them.

    uv run learning/tools/build_unit.py spanish-1 u02-cafe                # chapter, quiz, persona
    uv run learning/tools/build_unit.py spanish-1 u02-cafe --blind        # also: the blind answer check
    uv run learning/tools/build_unit.py spanish-1 u02-cafe --audio ~/mystuff/mchatai-library/spanish-1-u02-es-en
    uv run learning/tools/build_unit.py spanish-1 book --audio ~/mystuff/mchatai-library/spanish-1-es-en   # all units

Writes into learning/courses/<course>/units/<unit>/ (made files: never edit them, edit the course file):
  chapter.md                 the chapter in its boxes, with the week's day cards at the end
  quiz.json                  a quiz set v2 for Quiznect, made from the unit's own words and lines
  touchlanguage-persona.json the speaking mission as a TouchLanguage tutor (until course mode ships, LE.5)
With --audio DIR: DIR/source/ gets the sentence list and the audiobook config, ready for
mchatai_macOS/scripts/library/build_dual_audiobook.py (dialogue speakers in their own voices).

The quiz check (exit 1 on a problem): four distinct options with exactly one key; no question points at "the
text"; every quote is the unit's own Spanish; every Spanish word a question or its key uses is taught by this
unit (checks 1 and 2 of check_spanish.py). --blind adds the second-model check: the blind reader answers each
question and must pick the key.
"""
import argparse
import datetime
import hashlib
import json
import pathlib
import re
import sys

import check_course
import check_spanish

ROOT = pathlib.Path(__file__).resolve().parents[2]
GENDER_NOTE = re.compile(r"\b(Feminine|Masculine|feminine|masculine)\b")
ARTICLE_IDEA = re.compile(r"\bun or una\b")      # the unit whose idea teaches un and una
QUIZ_CACHE = check_spanish.READER_CACHE.with_name("blind-quiz.json")


def first_meaning(text):
    return text.split(";")[0].strip()


def pick(pool, key, count, salt):
    """`count` items of `pool` other than `key`, chosen the same way on every run."""
    others = [item for item in dict.fromkeys(pool) if item != key]
    others.sort(key=lambda item: hashlib.sha1(f"{salt}|{item}".encode()).hexdigest())
    return others[:count]


def arrange(key, distractors, salt):
    options = [key] + distractors
    options.sort(key=lambda item: hashlib.sha1(f"{salt}|order|{item}".encode()).hexdigest())
    return options


# ── the chapter ───────────────────────────────────────────────────────────────

def speaker_name(course, speaker):
    names = {person["id"]: person["name"] for person in course["story"]["people"]}
    name = names.get(speaker, speaker)
    return name[0].upper() + name[1:]


def gloss_note(line):
    return "".join(f" (*{g['es']}*: {g['en']})" for g in line.get("gloss", []))


REVIEW_NAMES = {"due": "Cards due today", "missing": "What you keep missing", "unitCheck": "The unit check", None: "—"}
MISSION_NAMES = {"first": "Speak: first try", "noHints": "Speak again, no hints"}


def week_words(day):
    """One day card in words: what is new, what is reviewed, what is said. The chapter's "Your week" table and
    the daily program (make_guide.py) both print these, so a card says what the book says."""
    new = day.get("new") or {}
    what = {"listen": "Listen to the {part}", "read": "Read {part}", "quiz": "The unit quiz",
            "chat": "Free talk with the tutor"}.get(new.get("kind"), "—")
    what = what.format(part={"dialogue": "scene", "story": "story", "howItWorks": "How it works",
                             "inTheWild": "Where you'll hear this"}.get(new.get("part"), ""))
    note = new.get("note", "")
    if note.startswith(what):           # "Free talk with the tutor about your own day": the note says it all
        what = note
    elif note:
        what += f". {note}"
    say = " / ".join(day.get("say", []))
    if day.get("mission"):
        say = (say + " · " if say else "") + MISSION_NAMES[day["mission"]]
    if day.get("note"):
        say = (say + " · " if say else "") + day["note"]
    return what, REVIEW_NAMES.get(day.get("review"), day.get("review")), say or "—"


def chapter_markdown(course, unit):
    ch = unit["chapter"]
    out = [f"# Unit {unit['order']} · {unit['title']['es']}", f"*{unit['title']['en']}*", "", ch["opening"], "",
           "## Diálogo", ""]
    for line in unit["dialogue"]:
        out += [f"**{speaker_name(course, line['speaker'])}:** {line['es']}  ", f"*{line['en']}*{gloss_note(line)}", ""]
    out += ["## How it works", "", ch["howItWorks"], "", "| Spanish | English |", "|---|---|"]
    out += [f"| {line['es']} | {line['en']} |" for line in ch["examples"]]
    out += ["", "## Words", ""]
    if ch.get("wordsIntro"):
        out += [ch["wordsIntro"], ""]
    out += ["| Spanish | English | |", "|---|---|---|"]
    for word in unit["words"]:
        also = f" ({', '.join(word['also'])})" if word.get("also") else ""
        out.append(f"| **{word['es']}**{also} | {word['en']} | {word.get('note', '')} |")
    if unit.get("set"):
        group = unit["set"]
        out += ["", f"**{group['title']}:** " + " · ".join(f"{i['es']} ({i['en']})" for i in group["items"])]
    out += ["", "## Say it out loud", ""]
    out += [f"{n}. **{line['es']}** {line['en']}" for n, line in enumerate(unit["sayIt"], 1)]
    if ch.get("inTheWild"):
        out += ["", "## Where you'll hear this", "", ch["inTheWild"]]
    out += ["", "## Check yourself", ""]
    for n, item in enumerate(ch["checkYourself"], 1):
        out += [f"**{n}.** {item['question']}  ", f"Answer: {item['answer']}", ""]
    story = unit["story"]
    out += [f"## The story: {story['title']['es']}", f"*{story['title']['en']}*", ""]
    if ch.get("storyIntro"):
        out += [ch["storyIntro"], ""]
    for line in story["sentences"]:
        out += [f"{line['es']}  ", f"*{line['en']}*{gloss_note(line)}", ""]
    mission = unit["mission"]
    out += ["## Speak", "", f"Out loud, with a tutor. The tutor plays: {mission['role']}. {mission['setting']} "
            "Get all of these said:", ""]
    out += [f"- {line}" for line in mission.get("mustSay", [])]
    out += ["", "## Your week", "", "| Day | New | Review | Say |", "|---|---|---|---|"]
    for day in unit["days"]:
        what, review, say = week_words(day)
        out.append(f"| {day['day']} | {what} | {review} | {say} |")
    if ch.get("closing"):
        out += ["", ch["closing"]]
    return "\n".join(out) + "\n"


# ── the quiz ──────────────────────────────────────────────────────────────────

def quiz_set(course, unit):
    n, uid = unit["order"], unit["id"]
    words = unit["words"]
    by_kind = {}
    for word in words:
        by_kind.setdefault("phrase" if word["kind"] in ("phrase", "form") else word["kind"], []).append(word)
    questions = []

    def add(kind, question, key, distractors, quote, concept, level="remember", explanation=""):
        salt = f"{uid}|{kind}|{quote}"
        questions.append({
            "id": f"q{len(questions) + 1:02d}", "type": "mc", "question": question,
            "options": arrange(key, distractors, salt), "correctAnswer": key, "explanation": explanation,
            "tags": [course["id"], uid, kind], "topic": unit["title"]["en"], "difficulty": "easy",
            "concept": concept, "level": level, "source": {"chapter": n, "quote": quote}})

    # What a word or phrase means: nouns, then phrases.
    for kind, count in (("noun", 6), ("phrase", 4)):
        pool = by_kind.get(kind, [])
        for word in pool[:count] if kind == "phrase" else pool[::max(1, len(pool) // count)][:count]:
            key = first_meaning(word["en"])
            meanings = [first_meaning(w["en"]) for w in pool]
            if len(set(meanings)) < 4:      # a unit with one or two of this kind: wrong answers from the same
                meanings += [first_meaning(w["en"]) for u in course["units"] if u["order"] < n   # kind in earlier
                             for w in u["words"] if w["kind"] == word["kind"]]                   # units,
            if len(set(meanings)) < 4:
                meanings += [first_meaning(w["en"]) for w in words]                              # then any word
            add(f"meaning-{kind}", f"What does *{word['es']}* mean?", key, pick(meanings, key, 3, word["es"]),
                word["es"], word["es"], explanation=f"*{word['es']}*: {word['en']}.")
    # How to say it: English to Spanish, the say-it lines.
    lines = unit["sayIt"]
    for line in lines[:3]:
        add("say", f"How do you say \"{line['en']}\"?", line["es"], pick([l["es"] for l in lines], line["es"], 3, line["en"]),
            line["es"], line["es"], level="understand")
    # The idea: un or una, el or la. Asked from the unit that teaches it on, never before: a quiz does not
    # test what a later unit teaches (units 0 and 1 did until 2026-12-26). Only nouns that follow the
    # -o / -a pattern, carry no gender note, and are counted in the sense the unit teaches ("count": false
    # keeps a noun out: "a music", "a Spanish").
    teaches = [u["order"] for u in course["units"] if ARTICLE_IDEA.search(u.get("idea", ""))]
    regular = [w for w in by_kind.get("noun", []) if not GENDER_NOTE.search(w.get("note", "")) and w.get("count", True)
               and check_course.printed(w["es"]).split()[0] in ("el", "la") and len(w["es"].split()) == 2]
    if not teaches or n < min(teaches):
        regular = []
    for word in regular[1::max(1, len(regular) // 3)][:3]:
        article, noun = word["es"].split()
        key = f"{'un' if article == 'el' else 'una'} {noun}"
        wrong = [f"{'una' if article == 'el' else 'un'} {noun}", f"el {noun}", f"la {noun}"]
        meaning = first_meaning(word["en"])
        a = "an" if meaning[:1].lower() in "aeiou" else "a"
        add("article", f"Which one means \"{a} {meaning}\"?", key, wrong, word["es"],
            "un / una, el / la", level="apply",
            explanation=f"It is *{word['es']}*, so \"{a} {meaning}\" is *{key}*.")
    # The scene: what a line of the dialogue means.
    asked = [line for line in unit["dialogue"] if "?" in line["es"]]
    for line in asked[:3]:
        others = [l["en"] for l in unit["dialogue"]]
        who = speaker_name(course, line["speaker"])
        add("dialogue", f"{who} says *{line['es']}* What does that mean?", line["en"], pick(others, line["en"], 3, line["es"]),
            line["es"], line["es"], level="understand")
    digest = hashlib.sha1(json.dumps(unit, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]
    return {"schema": "quiz-set.v2", "id": f"{course['id']}-{uid}", "title": f"{course['title']} · {unit['title']['es']}",
            "work": course["id"], "chapter": n, "unlocksAfter": n, "grounding": "source",
            "createdAt": datetime.date.today().isoformat(), "contentHash": digest, "questions": questions}


ITALIC = re.compile(r"\*([^*]+)\*")
POINTS_AT_TEXT = re.compile(r"\b(the (text|passage|chapter|story|dialogue)|above|below)\b", re.I)


def blind_answer(q):
    """The blind reader's pick for one question. Kept by what was asked (model, thinking, question, options),
    so a unit that is built again asks only the questions that changed. A silent reader is not kept."""
    reader = check_spanish.CONFIG["blindReader"]
    prompt = ("A beginner's quiz question about Spanish. Pick the one correct option, copied exactly.\n\n"
              f"Question: {q['question']}\nOptions:\n" + "\n".join(f"- {o}" for o in q["options"])
              + '\n\nAnswer with JSON only: {"answer": "<the option>"}')
    key = hashlib.sha1(json.dumps([reader["model"], reader.get("think"), prompt], ensure_ascii=False).encode()).hexdigest()
    kept = json.loads(QUIZ_CACHE.read_text()) if QUIZ_CACHE.exists() else {}
    if key not in kept:
        answer = check_spanish._ask(prompt, {"type": "object", "required": ["answer"],
                                             "properties": {"answer": {"type": "string", "enum": q["options"]}}})
        kept = {**(json.loads(QUIZ_CACHE.read_text()) if QUIZ_CACHE.exists() else {}), key: answer}
        QUIZ_CACHE.parent.mkdir(exist_ok=True)
        scratch = QUIZ_CACHE.with_suffix(".tmp")
        scratch.write_text(json.dumps(kept, ensure_ascii=False, indent=1))
        scratch.replace(QUIZ_CACHE)
    return kept[key]


def quiz_problems(course, unit, qset, knowledge, reader=None):
    problems = []
    unit_text = json.dumps(unit, ensure_ascii=False)
    for q in qset["questions"]:
        qid = q["id"]
        opts = q["options"]
        if len(opts) != 4 or len(set(opts)) != 4 or opts.count(q["correctAnswer"]) != 1:
            problems.append(f"{qid}: needs four distinct options with exactly one key")
        if POINTS_AT_TEXT.search(q["question"]):
            problems.append(f"{qid}: it points at the text; a learner answers with the chapter closed")
        if json.dumps(q["source"]["quote"], ensure_ascii=False)[1:-1] not in unit_text:
            problems.append(f"{qid}: its quote is not the unit's own text")
        spanish = ITALIC.findall(q["question"])
        if q["correctAnswer"] in [l["es"] for l in unit["sayIt"] + unit["dialogue"]] or q["tags"][-1] == "article":
            spanish.append(q["correctAnswer"])
        for text in spanish:
            for number, message in knowledge.problems(text, unit["order"]):
                problems.append(f"{qid}: check {number}: {message}")
        if reader:
            try:
                answer = blind_answer(q)
            except check_spanish.ReaderSilent:
                # One silent question must not stop the unit (u00, 2026-12-25): report it and go on.
                problems.append(f"{qid}: the blind reader gave no answer in three tries; run --blind again")
                continue
            if answer["answer"] != q["correctAnswer"]:
                problems.append(f"{qid}: the blind reader chose '{answer['answer']}', not the key '{q['correctAnswer']}'")
            else:
                q.setdefault("validation", {"checks": [], "writer": "learning/tools/build_unit.py"})
                q["validation"]["checks"].append("blind_open_book")
                q["validation"]["checker"] = check_spanish.CONFIG["blindReader"]["model"]
                q["validation"]["date"] = datetime.date.today().isoformat()
    for q in qset["questions"]:
        q.setdefault("validation", {"checks": [], "writer": "learning/tools/build_unit.py"})
        q["validation"]["checks"] = ["derived_from_course", "spanish_checks"] + [
            c for c in q["validation"]["checks"] if c not in ("derived_from_course", "spanish_checks")]
    return problems


# ── the speaking mission, as a TouchLanguage tutor ────────────────────────────

def persona(course, unit):
    mission = unit["mission"]
    tutor = mission["tutor"]
    places = course["story"].get("places", [])
    return {"id": tutor["id"], "name": tutor["name"], "language": course["teaches"], "locale": course["variety"],
            "region": "Coyoacán, Mexico City" if "Coyoacán" in places else course["variety"],
            "gender": tutor["gender"], "voiceName": tutor.get("voiceName", ""), "symbol": tutor.get("symbol", "person.fill"),
            "description": tutor.get("description", mission["role"]), "details": mission["tutorBrief"],
            "opening": mission["opening"]}


# ── the audio: inputs for the Library's audiobook builder ─────────────────────

_ES = ("uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis diecisiete "
       "dieciocho diecinueve veinte veintiuno veintidós veintitrés veinticuatro veinticinco veintiséis veintisiete "
       "veintiocho veintinueve treinta").split()
_EN = ("one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen "
       "eighteen nineteen twenty twenty-one twenty-two twenty-three twenty-four twenty-five twenty-six twenty-seven "
       "twenty-eight twenty-nine thirty").split()
# How a part's number is spoken, to thirty-nine: a unit's audio has two parts, the whole book three a unit.
NUMBERS = {"es": [""] + _ES + [f"treinta y {word}" for word in _ES[:9]],
           "en": [""] + _EN + [f"thirty-{word}" for word in _EN[:9]]}

# The Library's cover maker (mchatai_macOS/scripts/library/make_cover.py) and its openly licensed fonts,
# found beside this repo. The palette is the course's: terracotta and marigold.
FONTS = pathlib.Path(__file__).resolve().parents[3] / "mchatai_macOS" / "scripts" / "library" / "fonts"
COVER = {"background": "#7a2e1f", "backgroundLift": "#9c4a2f", "ink": "#f6ecd9", "accent": "#e9b949",
         "ornament": "sunburst"}


def audio_source(course, units, out):
    """The audiobook builder's inputs. One unit: its dialogue and its story. Several: the book, three parts a unit."""
    src = out / "source"
    src.mkdir(parents=True, exist_ok=True)
    book = len(units) > 1
    unit = units[0]
    rows, chapters = [], []

    def part(es, en, lines, spoken=False):
        chapters.append({"number": len(chapters) + 1, "es": es, "en": en, "start": len(rows) + 1})
        for line in lines:
            row = {"id": len(rows) + 1, "spanish": line["es"].lstrip("—"), "english": line["en"].strip("“”")}
            if spoken:
                row = {"id": len(rows) + 1, "spanish": line["es"], "english": line["en"], "speaker": line["speaker"]}
            rows.append({**row, "paragraphEnd": True})

    for u in units:
        n, story = u["order"], u["story"]
        if book:
            part(f"Unidad {n}, {u['title']['es']}: diálogo", f"Unit {n}, {u['title']['en']}: dialogue", u["dialogue"], True)
            part(f"Unidad {n}: para decir en voz alta", f"Unit {n}: say it out loud", u["sayIt"])
            part(f"Unidad {n}, cuento: {story['title']['es']}", f"Unit {n}, story: {story['title']['en']}", story["sentences"])
        else:
            part(f"Diálogo. {u['title']['es']}", f"Dialogue. {u['title']['en']}", u["dialogue"], True)
            part(story["title"]["es"], story["title"]["en"], story["sentences"])
    (src / "translations.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n")
    title = {"es": f"{course['title']}, unidad {unit['order']}: {unit['title']['es']}",
             "en": f"{course['title']}, unit {unit['order']}: {unit['title']['en']}"}
    if book:
        title = {"es": f"{course['title']}, libro 1", "en": f"{course['title']}. {course['subtitle']}"}
    item_id = out.name
    voices = {"es": {"provider": "apple", "voice": "Paulina"},
              "en": {"provider": "ollama", "model": "phonon:latest", "voice": "Easton"}}
    # A voice for any speaker of the dialogue: the cast, and a passer-by or a waiter who has no name.
    for u in units:
        for who, voice in (u.get("audio") or {}).items():
            voices[f"es:{who}"] = voice
    config = {
        "id": item_id, "title": title, "subtitle": "Spanish–English course audio", "author": "Seven Hills Studio",
        "languages": ["es", "en"], "pattern": ["es", "en", "es"], "gapSeconds": 0.6,
        "rights": {"audioCopyright": "2026 Seven Hills Studio", "status": "original", "source": f"mchatai-source/learning/courses/{course['id']}",
                   "sourceCopyright": "2026 Seven Hills Studio", "translation": "Written in both languages"},
        "narration": {"type": "digital-voice", "provider": "Apple (Spanish) and Ollama (English)",
                      "model": "macOS say; phonon:latest", "voice": "per speaker, see tts.voices",
                      "disclosure": "This course audio is voiced by digital voices."},
        "source": {"dir": str(src), "translations": "translations.json", "clip": "audio/{lang}_{id}.mp3", "language": "es"},
        "skipBefore": 0, "chapters": chapters, "splits": {}, "revoice": {},
        "headings": {"es": "Parte {n}. {title}.", "esPart": "Parte {n}. {title}.", "en": "Part {n}. {title}.",
                     "enPart": "Part {n}. {title}.", "numbers": NUMBERS, "parts": NUMBERS},
        "credits": {"openingTitle": "Opening", "closingTitle": "Closing",
                    "opening": {"es": f"{title['es']}. Voces digitales.", "en": f"{title['en']}. Digital voices."},
                    # Credit tracks name the book (verify_audiobook.py listens for it).
                    "closing": {"es": f"Fin de {title['es']}.",
                                "en": f"End of {title['en']}. Production copyright 2026, Seven Hills Studio."}},
        "audio": {"headSeconds": 0.75, "headingGapSeconds": 0.6, "afterHeadingSeconds": 1.2, "tailSeconds": 2.5,
                  "targetRmsDb": -20.0, "limitDb": -3.5, "rmsRangeDb": [-24.0, -14.0], "maxTrackMinutes": 30},
        "sample": {"maxSeconds": 120}, "qa": {"transcribeModel": "local"},
        "cover": {**COVER, "eyebrow": f"{course['title'].upper()} · " + ("BOOK 1" if book else f"UNIT {unit['order']}"),
                  "title": ["Un mes en", "México"] if book else [unit["title"]["es"]],
                  "subtitle": "A first month in Mexico City" if book else unit["title"]["en"],
                  "footer": ["SPANISH · ENGLISH", f"COURSE AUDIO · LEVEL {course.get('level', 'A1')}"],
                  "fonts": {k: str(FONTS / f"LibreBaskerville-{v}.ttf")
                            for k, v in (("regular", "Regular"), ("bold", "Bold"), ("italic", "Italic"))}},
        "tts": {"model": "gpt-4o-mini-tts", "voice": "alloy", "envFile": "~/mystuff/src/7hillsai/.env",
                "instructions": {"en": "", "es": ""}, "voices": voices},
    }
    (src / "book.json").write_text(json.dumps(config, ensure_ascii=False, indent=1) + "\n")
    return src / "book.json"


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("course")
    parser.add_argument("unit")
    parser.add_argument("--blind", action="store_true", help="the blind reader answers every quiz question")
    parser.add_argument("--audio", help="a Library build folder: write the audiobook builder's inputs into it")
    args = parser.parse_args()
    course = check_course.load(args.course)
    shape = check_course.check(course)
    if shape:
        sys.exit("Fix the course file first:\n  " + "\n  ".join(shape))
    if args.unit == "book":             # the whole book's audio inputs: every written unit, three parts each
        if not args.audio:
            sys.exit("book: give --audio DIR")
        written = [u for u in course["units"] if u["status"] != "outline"]
        print(f"audio inputs: {audio_source(course, written, pathlib.Path(args.audio).expanduser())} ({len(written)} units)")
        return
    unit = next((u for u in course["units"] if u["id"] == args.unit), None)
    if unit is None or unit["status"] == "outline":
        sys.exit(f"{args.unit}: no such unit, or it is still an outline")
    out = ROOT / "learning/courses" / course["id"] / "units" / unit["id"]
    out.mkdir(parents=True, exist_ok=True)
    banner = f"<!-- Made from learning/courses/{course['id']}/course.json by learning/tools/build_unit.py. Do not edit. -->\n"
    (out / "chapter.md").write_text(banner + chapter_markdown(course, unit))
    qset = quiz_set(course, unit)
    problems = quiz_problems(course, unit, qset, check_spanish.Knowledge(course),
                             check_spanish.BlindReader() if args.blind else None)
    (out / "quiz.json").write_text(json.dumps(qset, ensure_ascii=False, indent=1) + "\n")
    (out / "touchlanguage-persona.json").write_text(json.dumps(persona(course, unit), ensure_ascii=False, indent=1) + "\n")
    print(f"{out.relative_to(ROOT)}: chapter.md ({len((out / 'chapter.md').read_text().split())} words), "
          f"quiz.json ({len(qset['questions'])} questions), touchlanguage-persona.json")
    if args.audio:
        config = audio_source(course, [unit], pathlib.Path(args.audio).expanduser())
        print(f"audio inputs: {config}")
    for problem in problems:
        print("PROBLEM  " + problem)
    print(f"quiz: {len(problems)} problems" + (" (blind answer check included)" if args.blind else ""))
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
