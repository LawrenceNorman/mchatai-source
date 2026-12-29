#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pint==0.24.4"]
# ///
"""Build Learning Physics from its course files: Book 1 (physics-1) unless --book 2 or --book 3.

    uv run learning/courses/physics-1/tools/build.py                 # every unit, the map and the materials
    uv run learning/courses/physics-1/tools/build.py --unit u03-falling
    uv run learning/courses/physics-1/tools/build.py --book 2        # Book 2 (learning/courses/physics-2)

The three books are one series. A later book `follows` the earlier ones: it shares their constants table, their
history volumes, notation and unit symbols, and its units go on numbering from theirs (Book 2 starts at Unit 14),
so an idea in Book 2 may need one from Book 1. The tools live here, in physics-1/tools, for all three.

Writes, never by hand:
  courses/physics-1/units/<unit>/chapter.md    the chapter (StoryMaker gets the same text)
  courses/physics-1/units/<unit>/quiz.json     the quiz set (learning/schemas/quiz-set.v2.schema.json)
  courses/physics-1/units/<unit>/days.json     seven day cards
  courses/physics-1/units/<unit>/figures/*.svg the pictures, drawn from the unit's own numbers
  guides/physics/guide.json                    the map (mchatai.guide/1), from the units' ideas
  guides/physics/materials.json                what exists, tagged to ideas (mchatai.materials/1)

Every number printed comes from qty.Calc. A build with problems still writes its files (so they can be read)
and exits 1; check.py runs the rest of the checks.
"""
import argparse
import datetime
import hashlib
import json
import os
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import figures   # noqa: E402
import qty       # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
LEARNING = HERE.parents[2]
SERIES = ["physics-1", "physics-2", "physics-3"]


def chosen_book():
    """The book the tools work on: --book N (read here, before any argparse, so every tool and every module it
    imports agree), else PHYSICS_BOOK, else 1."""
    book = os.environ.get("PHYSICS_BOOK", "1")
    for i, a in enumerate(sys.argv):
        if a == "--book" and i + 1 < len(sys.argv):
            book = sys.argv[i + 1]
        elif a.startswith("--book="):
            book = a.split("=", 1)[1]
    return int(book)


BOOK = chosen_book()
COURSE_ID = f"physics-{BOOK}"
COURSE_DIR = LEARNING / "courses" / COURSE_ID
COURSE_FILE = COURSE_DIR / "course.json"
GUIDE_DIR = LEARNING / "guides" / "physics"
def stamp(course):
    return f"<!-- Made from learning/courses/{course['id']}/course.json by courses/physics-1/tools/build.py. Do not edit. -->"


STAMP = stamp({"id": COURSE_ID})
LETTERS = "ABCD"


def course_dir(course):
    return LEARNING / "courses" / course["id"]


def raw_course(course_id):
    return json.loads((LEARNING / "courses" / course_id / "course.json").read_text())


def load_course(course_id=None):
    """A book's course file, with what it inherits from the books it `follows`: the one constants table, the
    history volumes, the notation and unit symbols, and the earlier units (`earlierUnits`), for `needs` and
    for the order of what is taught. A constant may not be defined twice in the series."""
    course = raw_course(course_id or COURSE_ID)
    earlier = [raw_course(c) for c in course.get("follows", [])]
    if not earlier:
        return course
    constants, notation, unit_symbols, units = {}, {}, {}, []
    for e in earlier:
        constants.update(e["constants"])
        notation.update(e.get("notation", {}))
        unit_symbols.update(e.get("unitSymbols", {}))
        units += [u for u in e["units"] if u.get("status") == "written"]
    twice = set(constants) & set(course.get("constants", {}))
    if twice:
        raise SystemExit(f"{course['id']}: {sorted(twice)} already in an earlier book's constants table")
    course = dict(course)
    course["constants"] = {**constants, **course.get("constants", {})}
    course["notation"] = {**notation, **course.get("notation", {})}
    course["unitSymbols"] = {**unit_symbols, **course.get("unitSymbols", {})}
    course.setdefault("history", earlier[0]["history"])
    course["earlierUnits"] = units
    return course


def series():
    """Every physics book that has a course file, loaded."""
    return [load_course(c) for c in SERIES if (LEARNING / "courses" / c / "course.json").exists()]


def unit_calc(course, unit):
    return qty.Calc(course["constants"], unit.get("vars", {}), unit.get("calc", []), where=unit["id"])


def stable_order(items, salt):
    """The same shuffle on every build: options are ordered by a hash, not by where the key was written."""
    return sorted(items, key=lambda s: hashlib.sha1(f"{salt}|{s}".encode()).hexdigest())


def volume_of(course, key):
    for v in course["history"]["volumes"]:
        if v["key"] == key:
            return v
    raise KeyError(f"no history volume with key {key!r}")


def app_link(project_id):
    return f"com.sevenhillsstudio.mchatai://product/{project_id}?applet=StoryMaker"


# ── the quiz ─────────────────────────────────────────────────────────────────

def quiz_questions(course, unit, calc):
    """The unit's questions, worked: a concept question as written; a procedure question's options are the
    key and the slips, each worked by code."""
    out = []
    where = unit["id"]
    items = []
    if unit.get("predict"):
        items.append({**unit["predict"], "kind": "concept", "isPredict": True})
    items += unit.get("quiz", [])
    for i, q in enumerate(items, 1):
        qid = f"q{i:02d}"
        ask = qty.fill(q["ask"], calc, f"{where} {qid}")
        if q["kind"] == "procedure":
            key = calc.text(q["key"]) if q["key"] in calc.env else "?"
            options = [key]
            slips = {}
            for s in q.get("slips", []):
                try:
                    text = calc.slip(s["be"], q["key"])
                except Exception as error:   # a slip that cannot be worked is a problem, not a crash
                    calc.problems.append(f"{where} {qid}: slip {s['be']!r}: {error}")
                    continue
                options.append(text)
                slips[text] = s["why"]
            explanation = calc.text(q["key"], "line") + "."
            if q.get("why"):
                explanation += " " + qty.fill(q["why"], calc, f"{where} {qid}")
            wrong = None
        else:
            options = [qty.fill(o, calc, f"{where} {qid}") for o in q["options"]]
            key = qty.fill(q["key"], calc, f"{where} {qid}")
            explanation = qty.fill(q.get("why", ""), calc, f"{where} {qid}")
            slips = {}
            wrong = {"option": qty.fill(q["wrong"]["option"], calc, where), "idea": q["wrong"]["idea"]} if q.get("wrong") else None
        out.append({"id": qid, "kind": q["kind"], "concept": q["concept"], "ask": ask,
                    "options": stable_order(options, f"{unit['id']}|{qid}") if not q.get("keepOrder") else options,
                    "key": key, "explanation": explanation, "slips": slips, "wrong": wrong,
                    "quote": qty.fill(q.get("quote", ""), calc, where), "isPredict": q.get("isPredict", False),
                    "difficulty": q.get("difficulty", "medium")})
    return out


def quiz_set(course, unit, questions, chapter_text):
    """The quiz set. A rebuild that changes no question keeps the date it was first written,
    so the files and the built-files test stay still from one day to the next."""
    quiz = quiz_set_on(datetime.date.today().isoformat(), course, unit, questions)
    try:
        before = json.loads((COURSE_DIR / "units" / unit["id"] / "quiz.json").read_text())
    except (OSError, ValueError):
        return quiz
    kept = quiz_set_on(before.get("createdAt", quiz["createdAt"]), course, unit, questions)
    return kept if kept == before else quiz


def quiz_set_on(today, course, unit, questions):
    qs = []
    for q in questions:
        tag = "predict" if q["isPredict"] else q["kind"]
        explanation = q["explanation"]
        if q["wrong"]:
            explanation += f" The common wrong idea: {q['wrong']['idea']}"
        if q["slips"]:
            explanation += " " + " ".join(f"{opt} comes from this slip: {why}." for opt, why in q["slips"].items())
        quote = q["quote"] or (q["explanation"].rstrip(".") if q["kind"] == "procedure" else "")
        qs.append({
            "id": q["id"], "type": "mc", "question": q["ask"], "options": q["options"],
            "correctAnswer": q["key"], "explanation": explanation.strip(),
            "tags": [course["id"], unit["id"], tag], "topic": unit["title"], "difficulty": q["difficulty"],
            "concept": q["concept"], "level": "apply" if q["kind"] == "procedure" else "understand",
            "source": {"chapter": unit["order"], "quote": quote},
            "validation": {"checks": ["derived_from_course"] + (["computed_by_code"] if q["kind"] == "procedure" else []),
                           "writer": "learning/courses/physics-1/tools/build.py", "date": today},
        })
    body = json.dumps(qs, ensure_ascii=False, sort_keys=True)
    return {"schema": "quiz-set.v2", "id": f"{course['id']}-{unit['id']}",
            "title": f"{course['title']} · {unit['title']}", "work": course["id"], "chapter": unit["order"],
            "unlocksAfter": unit["order"], "grounding": "source", "createdAt": today,
            "contentHash": hashlib.sha1(body.encode()).hexdigest()[:16], "questions": qs}


# ── the chapter ──────────────────────────────────────────────────────────────

def working(calc, name, unit):
    if name not in calc.env:
        calc.problems.append(f"{unit['id']}: working line {name!r} names no calc")
        return f"> ({name}?)"
    return "> " + calc.text(name, "line")


def block_md(block, unit, calc, course, figure_url):
    where = unit["id"]
    f = lambda s: qty.fill(s, calc, where)
    if "h" in block:
        return f"## {f(block['h'])}"
    if "h3" in block:
        return f"### {f(block['h3'])}"
    if "p" in block:
        return f(block["p"])
    if "calc" in block:
        names = block["calc"] if isinstance(block["calc"], list) else [block["calc"]]
        return "\n>\n".join(working(calc, n, unit) for n in names)
    if "list" in block:
        return "\n".join(f"- {f(item)}" for item in block["list"])
    if "steps" in block:
        return "\n".join(f"{i}. {f(item)}" for i, item in enumerate(block["steps"], 1))
    if "table" in block:
        head, rows = block["table"]["head"], block["table"]["rows"]
        lines = ["| " + " | ".join(f(h) for h in head) + " |", "|" + "---|" * len(head)]
        lines += ["| " + " | ".join(f(c) for c in row) + " |" for row in rows]
        return "\n".join(lines)
    if "figure" in block:
        fid = block["figure"]
        spec = unit.get("figures", {}).get(fid)
        if not spec:
            calc.problems.append(f"{where}: figure {fid!r} has no spec")
            return ""
        return f"![{f(spec['caption'])}]({figure_url(fid)})"
    if "worked" in block:
        w = unit.get("worked", {}).get(block["worked"])
        if not w:
            calc.problems.append(f"{where}: worked example {block['worked']!r} has no spec")
            return ""
        out = [f"### Worked example: {f(w['title'])}"]
        for line in w["lines"]:
            out.append(block_md(line, unit, calc, course, figure_url))
        return "\n\n".join(out)
    if "predict" in block:
        p = unit["predict"]
        opts = [f(o) for o in p["options"]]
        out = ["## Predict first", f(p["ask"]), "\n".join(f"- **{LETTERS[i]}.** {o}" for i, o in enumerate(opts)),
               f(p.get("commit", "Pick one and keep it in mind. The rest of the unit shows which is right, and why the others feel right."))]
        return "\n\n".join(out)
    calc.problems.append(f"{where}: a body block of unknown shape: {sorted(block)}")
    return ""


def chapter(course, unit, calc, questions, figure_url=lambda fid: f"figures/{fid}.svg"):
    where = unit["id"]
    f = lambda s: qty.fill(s, calc, where)
    parts = [stamp(course), f"# Unit {unit['order']} · {unit['title']}", f"*After this unit you can {f(unit['canDo'])}*"]
    parts.append("**From maths you'll use:** " + "; ".join(f(a) for a in unit["assumes"]) + ".")
    for block in unit["body"]:
        parts.append(block_md(block, unit, calc, course, figure_url))
    turn = unit["yourTurn"]
    parts.append("## Your turn")
    if turn.get("intro"):
        parts.append(f(turn["intro"]))
    if turn.get("guided"):
        g = turn["guided"]
        parts.append(f"**With some help.** {f(g['ask'])}")
        parts.append("\n".join(f"{i}. {f(s)}" for i, s in enumerate(g["steps"], 1)))
        parts.append("**On your own.**")
    parts.append("\n".join(f"{i}. {f(p['ask'])}" for i, p in enumerate(turn["problems"], 1)))
    parts.append("## Today")
    parts += [f(p) for p in unit["today"]]
    parts.append("## Read around this")
    for r in unit["readAround"]:
        v = volume_of(course, r["volume"])
        parts.append(f"**[{v['title']}]({app_link(v['id'])})**, chapter {r['position']}, *{r['chapter']}*. "
                     f"{f(r['about'])} It says: “{r['quote']}”")
    if not unit["readAround"] and unit.get("noHistory"):
        # his history volumes don't tell this story: say so, and point at the encyclopedia instead
        parts.append(f(unit["noHistory"]))
        for a in unit.get("articles", []):
            if a.get("about"):
                parts.append(f"**[{a['title']}]({a['url']})**, on Wikipedia. {f(a['about'])}")
    parts.append("## Check yourself")
    parts.append("Answer these with the chapter closed. The answers are at the end.")
    qlines = []
    for i, q in enumerate(questions, 1):
        opts = "\n".join(f"   - **{LETTERS[k]}.** {o}" for k, o in enumerate(q["options"]))
        qlines.append(f"{i}. {q['ask']}\n{opts}")
    parts.append("\n".join(qlines))
    parts.append("## Your week")
    parts.append("Five to ten minutes a day. A day you miss just waits for you.")
    for d in unit["days"]:
        parts.append(f"**Day {d['day']}.** *New:* {f(d['new'])} *Review:* {f(d['review'])} *Do:* {f(d['do'])}")
    parts.append("## Answers")
    if turn.get("guided"):
        parts.append("**With some help.**")
        parts.append("\n>\n".join(working(calc, n, unit) for n in turn["guided"]["answer"]))
        if turn["guided"].get("note"):
            parts.append(f(turn["guided"]["note"]))
    parts.append("**Your turn.**")
    for i, p in enumerate(turn["problems"], 1):
        lines = [working(calc, n, unit) for n in p["answer"]]
        note = f" {f(p['note'])}" if p.get("note") else ""
        parts.append(f"{i}.{note}\n\n" + "\n>\n".join(lines))
    parts.append("**Check yourself.**")
    alines = []
    for i, q in enumerate(questions, 1):
        letter = LETTERS[q["options"].index(q["key"])] if q["key"] in q["options"] else "?"
        alines.append(f"{i}. **{letter}.** {q['explanation']}")
    parts.append("\n".join(alines))
    if unit.get("next"):
        parts.append(f(unit["next"]))
    return "\n\n".join(p for p in parts if p is not None and p != "") + "\n"


def days_json(unit, calc):
    f = lambda s: qty.fill(s, calc, unit["id"])
    return [{"day": d["day"], "new": f(d["new"]), "review": f(d["review"]), "do": f(d["do"])} for d in unit["days"]]


def build_unit(course, unit, write=True):
    """Everything one unit makes. Returns (made, calc): made holds the texts and stats; calc.problems lists
    what the build found."""
    calc = unit_calc(course, unit)
    questions = quiz_questions(course, unit, calc)
    text = chapter(course, unit, calc, questions)
    svgs = {}
    for fid, spec in unit.get("figures", {}).items():
        svg = figures.draw(spec, calc, f"{unit['id']} figure {fid}")
        if svg:
            svgs[fid] = svg
    quiz = quiz_set(course, unit, questions, text)
    days = days_json(unit, calc)
    out = course_dir(course) / "units" / unit["id"]
    if write:
        (out / "figures").mkdir(parents=True, exist_ok=True)
        (out / "chapter.md").write_text(text)
        (out / "quiz.json").write_text(json.dumps(quiz, ensure_ascii=False, indent=1) + "\n")
        (out / "days.json").write_text(json.dumps(days, ensure_ascii=False, indent=1) + "\n")
        for old in (out / "figures").glob("*.svg"):
            if old.stem not in svgs:
                old.unlink()
        for fid, svg in svgs.items():
            (out / "figures" / f"{fid}.svg").write_text(svg)
    return {"chapter": text, "quiz": quiz, "days": days, "svgs": svgs, "questions": questions}, calc


def chapter_for_storymaker(course, unit):
    """The chapter as StoryMaker gets it: no build stamp, and each figure as a file URL on this Mac."""
    calc = unit_calc(course, unit)
    questions = quiz_questions(course, unit, calc)
    base = course_dir(course) / "units" / unit["id"] / "figures"
    text = chapter(course, unit, calc, questions, figure_url=lambda fid: (base / f"{fid}.svg").resolve().as_uri())
    return text.replace(stamp(course) + "\n\n", "")


# ── the map and the materials ────────────────────────────────────────────────

def guide(books):
    """The one map of physics ideas, over every book written so far. books: [(course, made)]."""
    ideas = []
    for course, made in books:
        for unit in course["units"]:
            if unit.get("status") == "outline" or unit["id"] not in made:
                continue
            qset = made[unit["id"]]["quiz"]
            for idea in unit["ideas"]:
                taught = [{"book": course["id"], "chapter": f"Unit {unit['order']} · {unit['title']}", "quote": idea["quote"]}]
                for r in unit["readAround"]:
                    if idea["id"] in r.get("ideas", []):
                        taught.append({"book": volume_of(course, r["volume"])["title"], "chapter": r["chapter"],
                                       "quote": r["quote"]})
                checks = [f"{qset['id']}/{q['id']}" for q in qset["questions"] if q["concept"] == idea["id"]]
                ideas.append({"id": idea["id"], "kind": idea["kind"], "title": idea["title"], "canDo": idea["canDo"],
                              "needs": idea.get("needs", []), "taughtIn": taught, "checks": checks})
    first = books[0][0]
    out = {"schema": "mchatai.guide/1", "id": "physics", "course": first["id"],
           "title": f"{first['title']}, Book {first['book']}: {first['subtitle']}", "ideas": ideas}
    if len(books) > 1:
        out["title"] = f"{first['title']}, Books 1 to {len(books)}"
        out["x"] = {"courses": [c["id"] for c, _ in books]}
    return out


def materials(books):
    rows = []
    for course, made in books:
        cid = course["id"]
        for unit in course["units"]:
            if unit.get("status") == "outline" or unit["id"] not in made:
                continue
            covers = [i["id"] for i in unit["ideas"]]
            words = len(made[unit["id"]]["chapter"].split())
            rows.append({"id": f"{cid}-{unit['id']}-chapter", "kind": "book",
                         "where": f"StoryMaker: {course['title']}, Unit {unit['order']} · {unit['title']}",
                         "covers": covers, "role": "teaches", "level": course["level"], "minutes": round(words / 200)})
            rows.append({"id": f"{cid}-{unit['id']}-quiz", "kind": "quiz",
                         "where": f"learning/courses/{cid}/units/{unit['id']}/quiz.json",
                         "covers": covers, "role": "tests", "level": course["level"],
                         "minutes": len(made[unit["id"]]["quiz"]["questions"])})
            for r in unit["readAround"]:
                v = volume_of(course, r["volume"])
                rows.append({"id": f"history-{v['key']}-{r['position']}", "kind": "book",
                             "where": f"StoryMaker: {v['title']}, chapter {r['position']}, {r['chapter']}",
                             "covers": r.get("ideas", covers), "role": "teaches", "level": "history", "minutes": r.get("minutes", 8)})
            for a in unit.get("articles", []):
                rows.append({"id": "wikipedia-" + re.sub(r"[^a-z0-9]+", "-", a["title"].lower()).strip("-"),
                             "kind": "article", "where": a["url"], "covers": a["ideas"], "role": "teaches",
                             "level": a.get("level", "reference"), "minutes": a.get("minutes", 10)})
        for m in course.get("materials", []):
            rows.append(m)
    seen, unique = set(), []
    for r in rows:   # a history chapter read for two units is one material covering both
        if r["id"] in seen:
            for u in unique:
                if u["id"] == r["id"]:
                    u["covers"] = sorted(set(u["covers"]) | set(r["covers"]))
            continue
        seen.add(r["id"])
        unique.append(r)
    return {"schema": "mchatai.materials/1", "guide": "physics", "materials": unique}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--unit", help="one unit id")
    parser.add_argument("--book", type=int, default=BOOK, help="1, 2 or 3 (read before argparse; see chosen_book)")
    args = parser.parse_args()
    course = load_course()
    problems = []
    made = {}
    for unit in course["units"]:
        if unit.get("status") == "outline":
            continue
        result, calc = build_unit(course, unit, write=args.unit in (None, unit["id"]))
        made[unit["id"]] = result
        problems += calc.problems
        if args.unit in (None, unit["id"]):
            words = len(result["chapter"].split())
            print(f"{unit['id']}: {words} words, {len(result['quiz']['questions'])} questions, "
                  f"{len(result['svgs'])} figures, {len(calc.problems)} build problems")
    if not args.unit:
        books = []
        for other in series():
            if other["id"] == course["id"]:
                books.append((course, made))
                continue
            done = {u["id"]: build_unit(other, u, write=False)[0] for u in other["units"] if u.get("status") == "written"}
            if done:
                books.append((other, done))
        GUIDE_DIR.mkdir(parents=True, exist_ok=True)
        (GUIDE_DIR / "guide.json").write_text(json.dumps(guide(books), ensure_ascii=False, indent=1) + "\n")
        (GUIDE_DIR / "materials.json").write_text(json.dumps(materials(books), ensure_ascii=False, indent=1) + "\n")
    for p in problems:
        print("  problem:", p)
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
