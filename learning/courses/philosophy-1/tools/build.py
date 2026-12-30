#!/usr/bin/env python3
"""Make the files of Learning Philosophy, Book 1, from its one course file.

    python3 learning/courses/philosophy-1/tools/build.py               # every unit, the map, the materials, the program
    python3 learning/courses/philosophy-1/tools/build.py --unit u03-if-then

Writes, never by hand:
    learning/courses/philosophy-1/units/<unit>/chapter.md, quiz.json, days.json, figures/*.svg
    learning/guides/philosophy/guide.json, materials.json, program.json

In a section, [[name]] on its own line is a drawing (`figures`), and [[truth:name]] is a truth table worked out by
logic.py from the `logic` row of that name, so no table is typed.
"In your own words" is written as kind "skill" with x.task { does, points }: no model grades it, the learner checks
his sentences against the points printed in the answers.
The build calls no model; the blind reader's cached verdicts fill each question's `validation`.
Started from courses/philosophy-1/tools/build.py.
"""
import argparse
import hashlib
import json
import pathlib
import re

import figures
import logic

COURSE_DIR = pathlib.Path(__file__).resolve().parents[1]
LEARNING = COURSE_DIR.parents[1]
GUIDE_DIR = LEARNING / "guides" / "philosophy"
BLIND_CACHE = LEARNING / "tools" / ".cache" / "blind-philosophy-1.json"
MADE = "Made from learning/courses/philosophy-1/course.json by learning/courses/philosophy-1/tools/build.py. Do not edit."
LETTERS = "ABCD"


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


def truth_table(row):
    """A Markdown truth table of an if-then argument. The lines where the premises hold and the conclusion fails say so."""
    names, lines = logic.letters([*row["premises"], row["conclusion"]]), logic.rows(row["premises"], row["conclusion"])
    yes = lambda v: "true" if v else "false"
    # a premise that is one bare letter already has its column
    shown = [i for i, p in enumerate(row["premises"]) if p not in names]
    ends = row["conclusion"] not in names
    head = [row["reads"][n] for n in names] + [row["says"][i] for i in shown] + ([row["says"][-1]] if ends else [])
    head.append("Premises all true, conclusion false?")
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for case, premises, conclusion, breaks in lines:
        cells = [yes(case[n]) for n in names] + [yes(premises[i]) for i in shown] + ([yes(conclusion)] if ends else [])
        out.append("| " + " | ".join(cells + ["**yes**" if breaks else "no"]) + " |")
    return "\n".join(out)


def filled(unit, body):
    rows = {r["name"]: r for r in unit.get("logic", [])}
    body = re.sub(r"^\[\[truth:([\w-]+)\]\]$", lambda m: truth_table(rows[m.group(1)]), body, flags=re.M)
    return re.sub(r"^\[\[(\w+)\]\]$", lambda m: f"![{unit['figures'][m.group(1)]['caption']}]"
                  f"(figures/{unit['order']:02d}-{m.group(1)}.svg)", body, flags=re.M)


def chapter_markdown(course, unit):
    s = unit["sections"]
    out = [f"<!-- {MADE} -->", f"# Unit {unit['order']}: {unit['title']}", ""]
    out += ["**After this unit you can:**", ""] + [f"- {c}" for c in unit["canDo"]] + [""]
    out += [f"**What you need:** {unit['assumes']}", ""]
    for heading, key in (("The problem", "problem"), (f"The example: {s['exampleTitle']}", "example"),
                         ("The idea", "idea"), ("A picture", "picture"), ("Worked example", "worked"),
                         ("Your turn", "yourTurn"), ("In your own words", "tell"), ("Today", "today")):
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
        out += [f"**{a['n']}.** {a['text']}", ""]
    points = task(unit)["points"]
    out += ["### In your own words", "", "A good explanation has these points, in any order and in your words:", ""]
    out += [f"- {p}" for p in points] + [""]
    out += ["### Check yourself", ""]
    for n, q in enumerate(unit["quiz"], 1):
        out += [f"**{n}. {LETTERS[arranged(q).index(q['correctAnswer'])]}: {q['correctAnswer'].rstrip('.')}.** {q['explanation']}", ""]
    return spoken_lines("\n".join(out).rstrip() + "\n")


def spoken_lines(text):
    """A dialogue is one quoted line per speaker. Two spaces at the end of a quoted line that another follows make a
    Markdown hard break, so a reader that joins soft breaks still shows one speaker a line."""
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
        if q.get("logic"):
            checks.append("recomputed_by_code")
        questions.append({
            "id": q["id"], "type": "mc", "question": q["question"], "options": arranged(q),
            "correctAnswer": q["correctAnswer"], "explanation": q["explanation"],
            "tags": [course["id"], unit["id"], q["kind"]], "topic": unit["title"], "difficulty": "medium",
            "concept": q["concept"], "level": q["level"], "source": {"chapter": unit["order"], "quote": q["quote"]},
            "validation": {"checks": checks, "writer": "learning/courses/philosophy-1/tools/build.py",
                           **({"checker": checker["model"], "date": checker["date"]} if checker else {})},
            "x": {k: q[k] for k in ("kind", "wrongIdea", "logic") if k in q}})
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
    return {"schema": "mchatai.guide/1", "id": "philosophy", "course": course["id"], "title": course["title"],
            "_comment": MADE, "ideas": ideas}


AUDIOBOOK = "learning-philosophy-1-en"      # its Library item: the Mac starts the guide from this book's page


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
                    "level": course["level"], "minutes": 10})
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
    return {"schema": "mchatai.materials/1", "guide": "philosophy", "_comment": MADE, "materials": out}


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
    return {"_comment": MADE, "schema": "mchatai.program/1", "id": "philosophy", "course": course["id"],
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
            if write(folder / f"{unit['order']:02d}-{name}.svg", figures.draw(spec)):
                changed.append(f"{unit['id']}/figures/{name}")
    for name, body in (("guide.json", guide(course)), ("materials.json", materials(course)), ("program.json", program(course))):
        if write(GUIDE_DIR / name, dump(body)):
            changed.append(f"guides/philosophy/{name}")
    print(f"{len(changed)} files changed")


if __name__ == "__main__":
    main()
