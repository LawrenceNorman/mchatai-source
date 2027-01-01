#!/usr/bin/env python3
"""Make the files of Learning Literature, Book 1, from its one course file.

    python3 learning/courses/literature-1/tools/build.py               # every unit, the map, the materials, the program
    python3 learning/courses/literature-1/tools/build.py --unit u03-people

Writes, never by hand:
    learning/courses/literature-1/units/<unit>/chapter.md, quiz.json, days.json, figures/*.svg
    learning/guides/literature/guide.json, materials.json, program.json

In a section, on a line of its own or inside one:
    [[main]]            the unit's drawing of that name (`figures`)
    [[text:hardy]]      a passage, printed from sources/hardy.txt, so that no literary text is ever typed
    [[scan:one]]        the lines marked for the beat under that name (`scan`)
"Read this one yourself" is written as kind "skill" with x.task { does, points }: no model grades it, the learner
checks his reading against the points printed in the answers.
The build calls no model; the blind reader's cached verdicts fill each question's `validation`.
Started from courses/philosophy-1/tools/build.py.
"""
import argparse
import hashlib
import json
import pathlib
import re

import figures
import texts

COURSE_DIR = pathlib.Path(__file__).resolve().parents[1]
LEARNING = COURSE_DIR.parents[1]
GUIDE_DIR = LEARNING / "guides" / "literature"
BLIND_CACHE = LEARNING / "tools" / ".cache" / "blind-literature-1.json"
MADE = "Made from learning/courses/literature-1/course.json by learning/courses/literature-1/tools/build.py. Do not edit."
LETTERS = "ABCD"
AUDIOBOOK = "learning-literature-1-en"     # its Library item: chapter n is unit n
AUDIO_MINUTES = [8, 9, 8, 8, 8, 8, 9, 8, 9, 8, 10, 10, 9]     # the published tracks, unit 1 first


def load():
    return json.loads((COURSE_DIR / "course.json").read_text())


def question_hash(q):
    return hashlib.sha1(json.dumps([q["question"], q["options"], q["correctAnswer"]], ensure_ascii=False)
                        .encode()).hexdigest()[:12]


def arranged(q):
    """The options in a fixed order made from the question, so the key is not always first."""
    return sorted(q["options"], key=lambda o: hashlib.sha1((q["id"] + q["question"] + o).encode()).hexdigest())


def task(unit):
    return next(i["x"]["task"] for i in unit["ideas"] if "task" in i.get("x", {}))


def ended(key):
    """The key with one stop at its end, unless it has its own."""
    return key if key.rstrip('"')[-1] in ".?!" else key + "."


def passage(sid):
    """A quoted block: one line of verse a line, an empty quoted line between stanzas and paragraphs."""
    return "\n".join(("> " + row).rstrip() for row in texts.printed(sid).split("\n"))


def scan_block(unit, name):
    return [r["marked"] for r in unit["scan"] if r["name"] == name]


def filled(unit, body):
    def scan(m):
        rows = scan_block(unit, m.group(1))
        return "\n".join(f"> {r}" for r in rows) if m.group(0) == body or m.string[max(0, m.start() - 1):m.start()] == "\n" else f"*{rows[0]}.*"
    body = re.sub(r"\[\[scan:([\w-]+)\]\]", scan, body)
    body = re.sub(r"^\[\[text:([\w-]+)\]\]$", lambda m: passage(m.group(1)), body, flags=re.M)
    return re.sub(r"^\[\[(\w+)\]\]$", lambda m: f"![{unit['figures'][m.group(1)]['caption']}]"
                  f"(figures/{unit['order']:02d}-{m.group(1)}.svg)", body, flags=re.M)


def figure_spec(unit, spec):
    """A `beats` drawing takes its lines from the unit's scan rows, so the marks are written once."""
    if spec["kind"] != "beats":
        return spec
    marked = [r["marked"] for name in spec["scan"] for r in unit["scan"] if r["name"] == name]
    return {**spec, "lines": [[s for word in texts.syllables(m) for s in word] for m in marked]}


def chapter_markdown(course, unit):
    s = unit["sections"]
    out = [f"<!-- {MADE} -->", f"# Unit {unit['order']}: {unit['title']}", ""]
    out += ["**After this unit you can:**", ""] + [f"- {c}" for c in unit["canDo"]] + [""]
    out += [f"**What you need:** {unit['assumes']}", ""]
    for heading, key in (("The problem", "problem"), (f"The text: {s['exampleTitle']}", "example"),
                         ("The idea", "idea"), ("A picture", "picture"), ("Worked example", "worked"),
                         ("Your turn", "yourTurn"), ("Read this one yourself", "tell"), ("Today", "today")):
        out += [f"## {heading}", "", filled(unit, s[key]), ""]
    out += ["## Where this comes from", ""]
    if s.get("sourcesNote"):
        out += [s["sourcesNote"], ""]
    for r in s["from"]:
        src = course["sources"][r["source"]]
        out += [f"**[{src['title']}]({src['url']})**, {src['by']}. “{r['quote']}” {r['note']}".rstrip(), ""]
    out += ["## Check yourself", "", "Answer these with the chapter closed. The answers are at the end.", ""]
    for n, q in enumerate(unit["quiz"], 1):
        out += [f"{n}. {q['question']}", ""]
        out += [f"   {LETTERS[i]}. {o}" for i, o in enumerate(arranged(q))] + [""]
    out += ["## Your week", "", "Five to ten minutes a day. The next card waits until you want it.", ""]
    out += ["| Day | Something new | A look back | Something to do |", "|---|---|---|---|"]
    out += [f"| {d['day']} | {d['new']} | {d['review']} | {d['do']} |" for d in unit["days"]]
    out += ["", f"## {s.get('nextTitle', 'Next')}", "", s["next"], "", "## Answers", "", "### Your turn", ""]
    for a in unit["answers"]:
        out += [f"**{a['n']}.** {filled(unit, a['text'])}", ""]
    points = task(unit)["points"]
    out += ["### Read this one yourself", "", "A good reading has most of these, in any order and in your words. If you saw something else and can point at the line, keep it:", ""]
    out += [f"- {filled(unit, p).lstrip('> ')}" for p in points] + [""]
    out += ["### Check yourself", ""]
    for n, q in enumerate(unit["quiz"], 1):
        out += [f"**{n}. {LETTERS[arranged(q).index(q['correctAnswer'])]}: {ended(q['correctAnswer'])}** {q['explanation']}", ""]
    return spoken_lines("\n".join(out).rstrip() + "\n")


def spoken_lines(text):
    """Verse is one quoted line per line of the poem. Two spaces at the end of a quoted line that another follows make a
    Markdown hard break, so a reader that joins soft breaks still shows the poem's own lines."""
    lines = text.split("\n")
    return "\n".join(line + "  " if line.startswith("> ") and i + 1 < len(lines) and lines[i + 1].startswith("> ") else line
                     for i, line in enumerate(lines))


def quiz_set(course, unit, verdicts):
    questions = []
    for q in unit["quiz"]:
        checks, checker = ["derived_from_course"], None
        v = verdicts.get(f"{unit['id']}/{q['id']}")
        if v and v.get("hash") == question_hash(q) and v.get("answer") == q["correctAnswer"]:
            checks.append("blind_closed_book")
            checker = v
        questions.append({
            "id": q["id"], "type": "mc", "question": q["question"], "options": arranged(q),
            "correctAnswer": q["correctAnswer"], "explanation": q["explanation"],
            "tags": [course["id"], unit["id"], q["kind"]], "topic": unit["title"], "difficulty": "medium",
            "concept": q["concept"], "level": q["level"], "source": {"chapter": unit["order"], "quote": q["quote"]},
            "validation": {"checks": checks, "writer": "learning/courses/literature-1/tools/build.py",
                           **({"checker": checker["model"], "date": checker["date"]} if checker else {})},
            "x": {k: q[k] for k in ("kind", "wrongIdea") if k in q}})
    return {"schema": "quiz-set.v2", "id": f"{course['id']}-{unit['id']}", "title": f"{course['title']} · {unit['title']}",
            "work": course["id"], "chapter": unit["order"], "unlocksAfter": unit["order"], "grounding": "source",
            "questions": questions, "contentHash": hashlib.sha1(
                json.dumps(questions, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]}


def guide(course):
    ideas = []
    for unit in course["units"]:
        for idea in unit["ideas"]:
            row = {"id": idea["id"], "kind": idea["kind"], "title": idea["title"], "canDo": idea["canDo"],
                   "needs": idea["needs"],
                   "taughtIn": [{"book": course["id"], "chapter": unit["id"], "quote": idea["quote"]}],
                   "checks": [f"{course['id']}-{unit['id']}/{q['id']}" for q in unit["quiz"] if q["concept"] == idea["id"]]}
            if idea.get("x"):
                row["x"] = idea["x"]
            ideas.append(row)
    return {"schema": "mchatai.guide/1", "id": "literature", "course": course["id"], "title": course["title"],
            "_comment": MADE, "ideas": ideas}


def materials(course):
    out, by_source, lean = [], {}, {}
    for unit in course["units"]:
        covers = [i["id"] for i in unit["ideas"]]
        base = f"source:learning/courses/{course['id']}/units/{unit['id']}"
        out.append({"id": f"{course['id']}-{unit['id']}-chapter", "kind": "book",
                    "title": f"{course['title']}, unit {unit['order']}: {unit['title']}", "where": f"{base}/chapter.md",
                    "covers": covers, "role": "teaches", "level": course["level"], "minutes": unit["minutes"]})
        out.append({"id": f"{course['id']}-{unit['id']}-quiz", "kind": "quiz",
                    "title": f"Check yourself: unit {unit['order']}", "where": f"{base}/quiz.json",
                    "covers": [i["id"] for i in unit["ideas"] if "task" not in i.get("x", {})],
                    "role": "tests", "level": course["level"], "minutes": 5,
                    "x": {"set": f"{course['id']}-{unit['id']}"}})      # the Mac opens a missed question by its set
        out.append({"id": f"{course['id']}-{unit['id']}-audio", "kind": "audio",
                    "title": f"{course['title']}, unit {unit['order']}, read aloud",
                    "where": f"library:{AUDIOBOOK}?chapter={unit['order']}", "covers": covers, "role": "teaches",
                    "level": course["level"], "minutes": AUDIO_MINUTES[unit["order"] - 1]})
        for ref in unit.get("leansOn", []):
            lean.setdefault(ref, []).extend(covers)
        for r in unit["sections"]["from"]:
            ideas = by_source.setdefault(r["source"], [])
            ideas.extend(i for i in r["ideas"] if i not in ideas)
    for ref, covers in lean.items():
        other, uid = ref.split("/")
        book = json.loads((LEARNING / "courses" / other / "course.json").read_text())
        theirs = next(u for u in book["units"] if u["id"] == uid)
        out.append({"id": f"{other}-{uid}-chapter", "kind": "book", "title": f"{book['title']}: {theirs['title']}",
                    "where": f"source:learning/courses/{other}/units/{uid}/chapter.md", "covers": covers,
                    "role": "teaches", "level": book.get("level", course["level"]), "minutes": theirs.get("minutes", 20)})
    for sid, covers in by_source.items():
        src = course["sources"][sid]
        out.append({"id": f"src-{sid}", "kind": "article", "title": f"{src['title']} ({src['by']})", "where": src["url"],
                    "covers": covers, "role": "teaches", "level": "general reader", "minutes": src["minutes"]})
    return {"schema": "mchatai.materials/1", "guide": "literature", "_comment": MADE, "materials": out}


def program(course):
    units = []
    for unit in course["units"]:
        chapter_id, quiz_id = (f"{course['id']}-{unit['id']}-{k}" for k in ("chapter", "quiz"))
        days = []
        for d in unit["days"]:
            do = {"text": d["do"]}
            if d["do"].startswith("Check yourself"):
                do["material"] = quiz_id
            days.append({"day": d["day"],
                         "new": None if d["new"].startswith("Nothing new") else {"text": d["new"], "material": chapter_id},
                         "review": {"text": d["review"], "mode": "missing" if d["day"] == 7 else "due"}, "do": do})
        units.append({"id": unit["id"], "order": unit["order"], "title": unit["title"], "canDo": "; ".join(unit["canDo"]),
                      "idea": unit["ideas"][0]["id"], "quizSet": f"{course['id']}-{unit['id']}", "days": days})
    return {"_comment": MADE, "schema": "mchatai.program/1", "id": "literature", "course": course["id"],
            "title": course["title"], "subtitle": course["subtitle"], "level": course["level"], "units": units}


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.read_text() == text:
        return False
    path.write_text(text)
    return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--unit")
    args = parser.parse_args()
    course = load()
    verdicts = json.loads(BLIND_CACHE.read_text()) if BLIND_CACHE.exists() else {}
    changed = []
    dump = lambda body: json.dumps(body, indent=1, ensure_ascii=False) + "\n"
    for unit in course["units"]:
        if args.unit and unit["id"] != args.unit:
            continue
        for name, text in (("chapter.md", chapter_markdown(course, unit)),
                           ("quiz.json", dump(quiz_set(course, unit, verdicts))), ("days.json", dump(unit["days"]))):
            if write(COURSE_DIR / "units" / unit["id"] / name, text):
                changed.append(f"{unit['id']}/{name}")
        folder = COURSE_DIR / "units" / unit["id"] / "figures"
        for name, spec in unit["figures"].items():
            if write(folder / f"{unit['order']:02d}-{name}.svg", figures.draw(figure_spec(unit, spec))):
                changed.append(f"{unit['id']}/figures/{name}")
    for name, body in (("guide.json", guide(course)), ("materials.json", materials(course)), ("program.json", program(course))):
        if write(GUIDE_DIR / name, dump(body)):
            changed.append(f"guides/literature/{name}")
    print(f"{len(changed)} files changed")


if __name__ == "__main__":
    main()
