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
    uv run learning/tools/build_unit.py french-1 u02-cafe --blind         # any language in learning/languages/

Writes into learning/courses/<course>/units/<unit>/ (made files: never edit them, edit the course file):
  chapter.md                 the chapter in its boxes, with the week's day cards at the end
  quiz.json                  a quiz set v2 for Quiznect, made from the unit's own words and lines
  touchlanguage-persona.json the speaking mission as a TouchLanguage tutor (until course mode ships, LE.5)
A question that has not changed keeps the stamps and the date it already has, and is not asked again.
With --out DIR the three files go into DIR/<unit>/ instead (for trying a course out).
With --audio DIR: DIR/source/ gets the sentence list and the audiobook config, ready for
mchatai_macOS/scripts/library/build_dual_audiobook.py (dialogue speakers in their own voices).

The quiz check (exit 1 on a problem): four distinct options with exactly one key; no question points at "the
text"; every quote is the unit's own words; every word of the language taught
that a question or its key uses is taught by this unit (checks 1 and 2 of check_language.py). --blind adds the second-model check: the blind reader answers each
question and must pick the key.
"""
import argparse
import datetime
import hashlib
import json
import os
import pathlib
import re
import sys

import check_course
import check_language
import language

ROOT = pathlib.Path(__file__).resolve().parents[2]
GENDER_NOTE = re.compile(r"\b(Feminine|Masculine|feminine|masculine)\b")


def article_units(course):
    """The units whose idea teaches the words for "a" (un or una, un / une, um / uma)."""
    pattern = re.compile(language.get(course["teaches"]).data["articleIdea"])
    return [u["order"] for u in course["units"] if pattern.search(u.get("idea", ""))]


def quiz_cache(code):
    return check_language.READER_CACHE.with_name("blind-quiz.json" if code == "es" else f"blind-quiz-{code}.json")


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


def gloss_note(line, code):
    return "".join(f" (*{g[code]}*: {g['en']})" for g in line.get("gloss", []))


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
    code = course["teaches"]
    lang = language.get(code)
    out = [f"# Unit {unit['order']} · {unit['title'][code]}", f"*{unit['title']['en']}*", "", ch["opening"], "",
           f"## {lang.data['words']['dialogueHeading']}", ""]
    for line in unit["dialogue"]:
        out += [f"**{speaker_name(course, line['speaker'])}:** {line[code]}  ", f"*{line['en']}*{gloss_note(line, code)}", ""]
    out += ["## How it works", "", ch["howItWorks"], "", f"| {lang.name} | English |", "|---|---|"]
    out += [f"| {line[code]} | {line['en']} |" for line in ch["examples"]]
    out += ["", "## Words", ""]
    if ch.get("wordsIntro"):
        out += [ch["wordsIntro"], ""]
    out += [f"| {lang.name} | English | |", "|---|---|---|"]
    for word in unit["words"]:
        also = f" ({', '.join(word['also'])})" if word.get("also") else ""
        out.append(f"| **{word[code]}**{also} | {word['en']} | {word.get('note', '')} |")
    if unit.get("set"):
        group = unit["set"]
        out += ["", f"**{group['title']}:** " + " · ".join(f"{i[code]} ({i['en']})" for i in group["items"])]
    out += ["", "## Say it out loud", ""]
    out += [f"{n}. **{line[code]}** {line['en']}" for n, line in enumerate(unit["sayIt"], 1)]
    if ch.get("inTheWild"):
        out += ["", "## Where you'll hear this", "", ch["inTheWild"]]
    out += ["", "## Check yourself", ""]
    for n, item in enumerate(ch["checkYourself"], 1):
        out += [f"**{n}.** {item['question']}  ", f"Answer: {item['answer']}", ""]
    story = unit["story"]
    out += [f"## The story: {story['title'][code]}", f"*{story['title']['en']}*", ""]
    if ch.get("storyIntro"):
        out += [ch["storyIntro"], ""]
    for line in story["sentences"]:
        out += [f"{line[code]}  ", f"*{line['en']}*{gloss_note(line, code)}", ""]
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
    code = course["teaches"]
    lang = language.get(code)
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
            add(f"meaning-{kind}", f"What does *{word[code]}* mean?", key, pick(meanings, key, 3, word[code]),
                word[code], word[code], explanation=f"*{word[code]}*: {word['en']}.")
    # How to say it: English to the language taught, the say-it lines.
    lines = unit["sayIt"]
    for line in lines[:3]:
        add("say", f"How do you say \"{line['en']}\"?", line[code], pick([l[code] for l in lines], line[code], 3, line["en"]),
            line[code], line[code], level="understand")
    # The idea: un or una, el or la (un / une, um / uma). Asked from the unit that teaches it on, never before: a
    # quiz does not test what a later unit teaches (units 0 and 1 did until 2026-12-26). Only nouns that carry
    # no gender note, and are counted in the sense the unit teaches ("count": false keeps a noun out: "a music",
    # "a Spanish"). A French noun behind l' is asked too: its `gender` says which.
    indefinite, definite = lang.data["indefinite"], lang.data["definiteFor"]

    def article_of(word):
        """(definite article, noun, is the gender hidden) for a noun a question can be made of, else None."""
        parts = word[code].split()
        if len(parts) == 2 and check_course.printed(parts[0]) in indefinite:
            return None if GENDER_NOTE.search(word.get("note", "")) else (parts[0], parts[1], False)
        if code != "es" and len(parts) == 1 and check_course.printed(parts[0]).startswith("l'") and word.get("gender"):
            return definite[word["gender"]], parts[0][2:], True
        return None

    teaches = article_units(course)
    regular = [w for w in by_kind.get("noun", []) if w.get("count", True) and article_of(w)]
    if not teaches or n < min(teaches):
        regular = []
    for word in regular[1::max(1, len(regular) // 3)][:3]:
        article, noun, hidden = article_of(word)
        a_word = indefinite[article.lower()]
        key = f"{a_word} {noun}"
        wrong = [f"{next(v for v in indefinite.values() if v != a_word)} {noun}",
                 f"{definite['m']} {noun}", f"{definite['f']} {noun}"]
        meaning = first_meaning(word["en"])
        a = "an" if meaning[:1].lower() in "aeiou" else "a"
        gender = f" ({'masculine' if word['gender'] == 'm' else 'feminine'})" if hidden else ""
        add("article", f"Which one means \"{a} {meaning}\"?", key, wrong, word[code],
            lang.data["articleConcept"], level="apply",
            explanation=f"It is *{word[code]}*{gender}, so \"{a} {meaning}\" is *{key}*.")
    # The scene: what a line of the dialogue means.
    asked = [line for line in unit["dialogue"] if "?" in line[code]]
    for line in asked[:3]:
        others = [l["en"] for l in unit["dialogue"]]
        who = speaker_name(course, line["speaker"])
        add("dialogue", f"{who} says *{line[code]}* What does that mean?", line["en"], pick(others, line["en"], 3, line[code]),
            line[code], line[code], level="understand")
    digest = hashlib.sha1(json.dumps(unit, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]
    return {"schema": "quiz-set.v2", "id": f"{course['id']}-{uid}", "title": f"{course['title']} · {unit['title'][code]}",
            "work": course["id"], "chapter": n, "unlocksAfter": n, "grounding": "source",
            "createdAt": datetime.date.today().isoformat(), "contentHash": digest, "questions": questions}


ITALIC = re.compile(r"\*([^*]+)\*")
POINTS_AT_TEXT = re.compile(r"\b(the (text|passage|chapter|story|dialogue)|above|below)\b", re.I)


def keep_stamps(old, new):
    """A question that reads as it did keeps what was stamped on it, and a quiz whose questions all read as they
    did keeps its date and its content hash. Building a unit again changes nothing by itself."""
    def text(question):
        return {key: value for key, value in question.items() if key != "validation"}
    before = {q["id"]: q for q in old.get("questions", [])}
    model = check_language.CONFIG["blindReader"]["model"]
    for q in new["questions"]:
        was = before.get(q["id"])
        if was and text(was) == text(q) and was.get("validation", {}).get("checker", model) == model:
            if "validation" in was:
                q["validation"] = json.loads(json.dumps(was["validation"]))
    if ([text(q) for q in old.get("questions", [])] == [text(q) for q in new["questions"]]
            and old.get("title") == new["title"]):
        for key in ("createdAt", "contentHash"):
            new[key] = old.get(key, new[key])


def blind_answer(q, code="es"):
    """The blind reader's pick for one question. Kept by what was asked (model, thinking, question, options),
    so a unit that is built again asks only the questions that changed. A silent reader is not kept."""
    reader = check_language.CONFIG["blindReader"]
    QUIZ_CACHE = quiz_cache(code)
    prompt = (f"A beginner's quiz question about {language.get(code).name}. Pick the one correct option, copied exactly.\n\n"
              f"Question: {q['question']}\nOptions:\n" + "\n".join(f"- {o}" for o in q["options"])
              + '\n\nAnswer with JSON only: {"answer": "<the option>"}')
    key = hashlib.sha1(json.dumps([reader["model"], reader.get("think"), prompt], ensure_ascii=False).encode()).hexdigest()
    kept = json.loads(QUIZ_CACHE.read_text()) if QUIZ_CACHE.exists() else {}
    if key not in kept:
        answer = check_language._ask(prompt, {"type": "object", "required": ["answer"],
                                             "properties": {"answer": {"type": "string", "enum": q["options"]}}})
        kept = {**(json.loads(QUIZ_CACHE.read_text()) if QUIZ_CACHE.exists() else {}), key: answer}
        QUIZ_CACHE.parent.mkdir(exist_ok=True)
        scratch = QUIZ_CACHE.with_suffix(f".{os.getpid()}.tmp")
        scratch.write_text(json.dumps(kept, ensure_ascii=False, indent=1))
        scratch.replace(QUIZ_CACHE)
    return kept[key]


def quiz_problems(course, unit, qset, knowledge, reader=None):
    problems = []
    code = course["teaches"]
    check_name = language.get(code).data["checkName"]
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
        taught = ITALIC.findall(q["question"])
        if q["correctAnswer"] in [l[code] for l in unit["sayIt"] + unit["dialogue"]] or q["tags"][-1] == "article":
            taught.append(q["correctAnswer"])
        for text in taught:
            for number, message in knowledge.problems(text, unit["order"]):
                problems.append(f"{qid}: check {number}: {message}")
        if reader and "blind_open_book" not in q.get("validation", {}).get("checks", []):
            try:
                answer = blind_answer(q, code)
            except check_language.ReaderSilent:
                # One silent question must not stop the unit (u00, 2026-12-25): report it and go on.
                problems.append(f"{qid}: the blind reader gave no answer in three tries; run --blind again")
                continue
            if answer["answer"] != q["correctAnswer"]:
                problems.append(f"{qid}: the blind reader chose '{answer['answer']}', not the key '{q['correctAnswer']}'")
            else:
                q.setdefault("validation", {"checks": [], "writer": "learning/tools/build_unit.py"})
                q["validation"]["checks"].append("blind_open_book")
                q["validation"]["checker"] = check_language.CONFIG["blindReader"]["model"]
                q["validation"]["date"] = datetime.date.today().isoformat()
    for q in qset["questions"]:
        q.setdefault("validation", {"checks": [], "writer": "learning/tools/build_unit.py"})
        q["validation"]["checks"] = ["derived_from_course", check_name] + [
            c for c in q["validation"]["checks"] if c not in ("derived_from_course", check_name)]
    return problems


# ── the speaking mission, as a TouchLanguage tutor ────────────────────────────

def persona(course, unit):
    mission = unit["mission"]
    tutor = mission["tutor"]
    places = course["story"].get("places", [])
    usual = language.get(course["teaches"]).data["courseDefaults"].get("region")
    region = course.get("region") or (usual["region"] if usual and usual["ifPlace"] in places else course["variety"])
    return {"id": tutor["id"], "name": tutor["name"], "language": course["teaches"], "locale": course["variety"],
            "region": region,
            "gender": tutor["gender"], "voiceName": tutor.get("voiceName", ""), "symbol": tutor.get("symbol", "person.fill"),
            "description": tutor.get("description", mission["role"]), "details": mission["tutorBrief"],
            "opening": mission["opening"]}


# ── the audio: inputs for the Library's audiobook builder ─────────────────────

_EN = ("one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen "
       "eighteen nineteen twenty twenty-one twenty-two twenty-three twenty-four twenty-five twenty-six twenty-seven "
       "twenty-eight twenty-nine thirty").split()
# How a part's number is spoken, to thirty-nine: a unit's audio has two parts, the whole book three a unit. The
# taught language's words are in learning/languages/<code>.json.
EN_NUMBERS = [""] + _EN + [f"thirty-{word}" for word in _EN[:9]]

# The Library's cover maker (mchatai_macOS/scripts/library/make_cover.py) and its openly licensed fonts,
# found beside this repo. The palette is the course's (`cover` in course.json).
FONTS = pathlib.Path(__file__).resolve().parents[3] / "mchatai_macOS" / "scripts" / "library" / "fonts"


def audio_source(course, units, out):
    """The audiobook builder's inputs. One unit: its dialogue and its story. Several: the book, three parts a unit."""
    code = course["teaches"]
    lang = language.get(code)
    say, defaults = lang.data["words"], lang.data["courseDefaults"]
    name = lang.name
    year = course.get("copyrightYear", defaults["copyrightYear"])
    cover = course.get("cover") or defaults.get("cover")
    if not cover:
        sys.exit("course.json: give the audio a `cover` (background, backgroundLift, ink, accent, ornament, title, subtitle)")
    src = out / "source"
    src.mkdir(parents=True, exist_ok=True)
    book = len(units) > 1
    unit = units[0]
    rows, chapters = [], []
    # Spanish rows keep their first names; every other book keys a row by the two language codes.
    own, english = ("spanish", "english") if code == "es" else (code, "en")
    dash = "—" if code == "es" else "—– "          # French writes a space after the dash of speech

    def part(title, en, lines, spoken=False):
        chapters.append({"number": len(chapters) + 1, code: title, "en": en, "start": len(rows) + 1})
        for line in lines:
            row = {"id": len(rows) + 1, own: line[code].lstrip(dash), english: line["en"].strip("“”")}
            if spoken:
                row = {"id": len(rows) + 1, own: line[code], english: line["en"], "speaker": line["speaker"]}
            rows.append({**row, "paragraphEnd": True})

    for u in units:
        n, story = u["order"], u["story"]
        title = u["title"]
        if book:
            part(f"{say['unit']} {n}, {title[code]}: {say['dialogue']}", f"Unit {n}, {title['en']}: dialogue", u["dialogue"], True)
            part(f"{say['unit']} {n}: {say['sayItAloud']}", f"Unit {n}: say it out loud", u["sayIt"])
            part(f"{say['unit']} {n}, {say['story']}: {story['title'][code]}", f"Unit {n}, story: {story['title']['en']}", story["sentences"])
        else:
            part(f"{say['dialogueTitle']}. {title[code]}", f"Dialogue. {title['en']}", u["dialogue"], True)
            part(story["title"][code], story["title"]["en"], story["sentences"])
    (src / "translations.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n")
    title = {code: f"{course['title']}, {say['unitInTitle']} {unit['order']}: {unit['title'][code]}",
             "en": f"{course['title']}, unit {unit['order']}: {unit['title']['en']}"}
    if book:
        title = {code: f"{course['title']}, {say['book']}", "en": f"{course['title']}. {course['subtitle']}"}
    item_id = out.name
    # The narrator (everything no speaker says) and English, then a voice for any speaker of the dialogue: the
    # course's `voices`, and over them a unit's `audio` (a passer-by or a waiter who has no name).
    speakers = dict(course.get("voices", {}))
    voices = {code: speakers.pop("narrator", lang.data["narrator"]), "en": lang.data["english"]["voice"]}
    for who, voice in speakers.items():
        voices[f"{code}:{who}"] = voice
    for u in units:
        for who, voice in (u.get("audio") or {}).items():
            voices[f"{code}:{who}"] = voice
    numbers = {code: [""] + lang.data["numbers"], "en": EN_NUMBERS}
    config = {
        "id": item_id, "title": title, "subtitle": f"{name}–English course audio", "author": "Seven Hills Studio",
        "languages": [code, "en"], "pattern": [code, "en", code], "gapSeconds": 0.6,
        "rights": {"audioCopyright": f"{year} Seven Hills Studio", "status": "original", "source": f"mchatai-source/learning/courses/{course['id']}",
                   "sourceCopyright": f"{year} Seven Hills Studio", "translation": "Written in both languages"},
        "narration": {"type": "digital-voice", "provider": f"Apple ({name}) and Ollama (English)",
                      "model": "macOS say; phonon:latest", "voice": "per speaker, see tts.voices",
                      "disclosure": "This course audio is voiced by digital voices."},
        "source": {"dir": str(src), "translations": "translations.json", "clip": "audio/{lang}_{id}.mp3", "language": code},
        "skipBefore": 0, "chapters": chapters, "splits": {}, "revoice": {},
        "headings": {code: say["part"], f"{code}Part": say["part"], "en": "Part {n}. {title}.",
                     "enPart": "Part {n}. {title}.", "numbers": numbers, "parts": numbers},
        "credits": {"openingTitle": "Opening", "closingTitle": "Closing",
                    "opening": {code: f"{title[code]}. {say['voices']}", "en": f"{title['en']}. Digital voices."},
                    # Credit tracks name the book (verify_audiobook.py listens for it).
                    "closing": {code: say["end"].format(title=title[code]),
                                "en": f"End of {title['en']}. Production copyright {year}, Seven Hills Studio."}},
        "audio": {"headSeconds": 0.75, "headingGapSeconds": 0.6, "afterHeadingSeconds": 1.2, "tailSeconds": 2.5,
                  "targetRmsDb": -20.0, "limitDb": -3.5, "rmsRangeDb": [-24.0, -14.0], "maxTrackMinutes": 30},
        "sample": {"maxSeconds": 120}, "qa": {"transcribeModel": "local"},
        "cover": {**{key: cover[key] for key in ("background", "backgroundLift", "ink", "accent", "ornament")},
                  "eyebrow": f"{course['title'].upper()} · " + ("BOOK 1" if book else f"UNIT {unit['order']}"),
                  "title": cover["title"] if book else [unit["title"][code]],
                  "subtitle": cover["subtitle"] if book else unit["title"]["en"],
                  "footer": [f"{name.upper()} · ENGLISH", f"COURSE AUDIO · LEVEL {course.get('level', 'A1')}"],
                  "fonts": {k: str(FONTS / f"LibreBaskerville-{v}.ttf")
                            for k, v in (("regular", "Regular"), ("bold", "Bold"), ("italic", "Italic"))}},
        # envFile /dev/null: a book with no key file cannot fall back to a paid voice.
        "tts": {"model": "gpt-4o-mini-tts", "voice": "alloy", "envFile": lang.data["envFile"],
                "instructions": {"en": "", code: ""}, "voices": voices},
    }
    (src / "book.json").write_text(json.dumps(config, ensure_ascii=False, indent=1) + "\n")
    return src / "book.json"


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("course")
    parser.add_argument("unit")
    parser.add_argument("--blind", action="store_true", help="the blind reader answers every quiz question")
    parser.add_argument("--audio", help="a Library build folder: write the audiobook builder's inputs into it")
    parser.add_argument("--out", help="write the unit's files under this folder, not under learning/courses/")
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
    if args.out:
        out = pathlib.Path(args.out).expanduser().resolve() / unit["id"]
    out.mkdir(parents=True, exist_ok=True)
    banner = f"<!-- Made from learning/courses/{course['id']}/course.json by learning/tools/build_unit.py. Do not edit. -->\n"
    (out / "chapter.md").write_text(banner + chapter_markdown(course, unit))
    qset = quiz_set(course, unit)
    if (out / "quiz.json").exists():
        keep_stamps(json.loads((out / "quiz.json").read_text()), qset)
    if course["teaches"] != "es" and not article_units(course):
        print("note: no unit's idea names the words for \"a\" "
              f"({language.get(course['teaches']).data['articleConcept']}): no article questions are made")
    problems = quiz_problems(course, unit, qset, check_language.Knowledge(course),
                             check_language.BlindReader(course["teaches"]) if args.blind else None)
    (out / "quiz.json").write_text(json.dumps(qset, ensure_ascii=False, indent=1) + "\n")
    (out / "touchlanguage-persona.json").write_text(json.dumps(persona(course, unit), ensure_ascii=False, indent=1) + "\n")
    print(f"{out.relative_to(ROOT) if out.is_relative_to(ROOT) else out}: chapter.md ({len((out / 'chapter.md').read_text().split())} words), "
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
