#!/usr/bin/env python3
"""Make every file of a learning book from its course folder. The same tool sits in each of the nine books of
2026-12-30 (money-1, calm-1, work-1, parenting-1, history-1, civics-1, gardening-1, repair-1, video-1) and finds its
own book from where it is.

    python3 learning/courses/<course id>/tools/build.py

Reads, written by hand:
    course/book.json                 the book: title, sources, gate, what the voice needs
    course/uNN-<slug>.json           a unit's lists: ideas, terms, quiz, day cards, sources, answers, figures
    course/uNN-<slug>.md             a unit's prose, under "## problem", "## example: <title>", "## idea", "## worked",
                                     "## yourTurn", "## stand" (optional), "## today", "## next"
Writes, never by hand:
    course.json                      the whole book as one file (shape: schema.json)
    units/<unit>/chapter.md, quiz.json, days.json, figures/*.svg
    learning/guides/<subject>/guide.json, materials.json, program.json

A unit ends in what its quadrant asks for (`does`): an explanation with the points a good one has, or a task with the
short list that says it is done. A unit may also carry a habit. These are ideas of kind `skill`: no question tests
them and nothing scores them. The blind reader's verdicts (check.py --blind) are read from its cache to fill each
question's `validation`; no model is called here.
"""
import hashlib
import json
import pathlib
import re
import sys

TOOLS = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import figures  # noqa: E402

COURSE_DIR = TOOLS.parent
COURSE_ID = COURSE_DIR.name
SRC = COURSE_DIR / "course"
LEARNING = COURSE_DIR.parents[1]
BLIND_CACHE = LEARNING / "tools" / ".cache" / f"blind-{COURSE_ID}.json"
MADE = f"Made from learning/courses/{COURSE_ID}/course/ by learning/courses/{COURSE_ID}/tools/build.py. Do not edit."
LETTERS = "ABCD"
SECTIONS = ("problem", "example", "idea", "worked", "yourTurn", "stand", "today", "next")
NEEDED = ("problem", "example", "idea", "worked", "yourTurn", "today", "next")
LEVELS = {"settled": "Settled", "promising": "Promising", "notShown": "Not shown"}
TAIL = {"explain": "Three to five sentences, said to someone or written down. The points a good answer has are at the "
                   "end of the chapter.",
        "task": "When you have done it, run the short list at the end of the chapter."}
LEAD = {"explain": "A good answer has these points:", "task": "Done right, you can say yes to each of these:"}
TIMES = {1: "once", 2: "twice"}


def sections_of(markdown, where):
    """A unit's prose file cut at its "## name" lines. Any other heading inside a section must be "###" or smaller."""
    out, name = {}, None
    for line in markdown.split("\n"):
        m = re.match(r"^## (\w+)(?::\s*(.+?))?\s*$", line)
        if m:
            if m.group(1) not in SECTIONS:
                sys.exit(f"{where}: '## {m.group(1)}' is not a section; use one of {', '.join(SECTIONS)}, or '###' inside one")
            name = m.group(1)
            out[name] = []
            if name == "example":
                out["exampleTitle"] = (m.group(2) or "").strip()
            continue
        if name:
            out[name].append(line)
    out = {k: (v if isinstance(v, str) else "\n".join(v).strip()) for k, v in out.items()}
    missing = [s for s in NEEDED if not out.get(s)] + ([] if out.get("exampleTitle") else ["example: <title>"])
    if missing:
        sys.exit(f"{where}: no '## {missing[0]}' section")
    return out


def load():
    """The book and its units, in order, as one course."""
    course = json.loads((SRC / "book.json").read_text())
    course["units"] = []
    for path in sorted(SRC.glob("u[0-9][0-9]-*.json")):
        unit = json.loads(path.read_text())
        if unit["id"] != path.stem:
            sys.exit(f"{path.name}: its id is {unit['id']}")
        unit["status"] = "written"
        unit["sections"] = sections_of(path.with_suffix(".md").read_text(), path.stem + ".md")
        for key, empty in (("findings", []), ("figures", {}), ("terms", []), ("answers", []), ("cites", [])):
            unit.setdefault(key, empty)
        course["units"].append(unit)
    course["units"].sort(key=lambda u: u["order"])
    return course


def question_hash(q):
    return hashlib.sha1(json.dumps([q["question"], q["options"], q["correctAnswer"]], ensure_ascii=False).encode()).hexdigest()[:12]


def arranged(q):
    """Plain amounts in increasing order; anything else in a fixed order made from the question."""
    opts = list(q["options"])
    if all(re.fullmatch(r"(about )?[$−-]?[\d.,]+ ?(%|°[FC]|[a-z]+( [a-z]+)?)?", o) for o in opts):
        return sorted(opts, key=lambda o: float(re.search(r"[\d.,]*\d", o).group(0).replace(",", "")) * (-1 if o.lstrip("about $")[:1] in "−-" else 1))
    return sorted(opts, key=lambda o: hashlib.sha1((q["id"] + q["question"] + o).encode()).hexdigest())


def habit_line(h):
    often = TIMES.get(h["times"], f"{h['times']} times")
    return (f"**{h['does']}**, {often} a {h['every']}. {h.get('note', '')}".strip()
            + "\n\nYou mark it yourself when you do it. Only the days you did it are kept; nothing counts the others.")


def chapter_markdown(course, unit):
    s, src, x = unit["sections"], course["sources"], course.get("x", {})

    def link(key):
        return f"[{src[key]['who']}]({src[key]['url']})"

    def section(heading, body):
        """A line that reads [[f1]] becomes the picture f1 with its caption."""
        body = re.sub(r"^(.*\S)[ \t]+(\[\[\w+\]\])[ \t]*$", r"\1\n\n\2", body, flags=re.M)   # a tag ending a paragraph
        body = re.sub(r"^\[\[(\w+)\]\]$", lambda m: f"![{unit['figures'][m.group(1)]['caption']}](figures/{unit['order']:02d}-{m.group(1)}.svg)",
                      body, flags=re.M)
        return [f"## {heading}", "", body, ""]

    out = [f"<!-- {MADE} -->", f"# Unit {unit['order']} · {unit['title']}", ""]
    out += ["**After this unit you can:**", ""] + [f"- {c}" for c in unit["canDo"]] + [""]
    out += [f"**What this unit uses:** {'; '.join(unit['assumes'])}.", ""]
    out += section("The problem", s["problem"])
    out += section(s["exampleTitle"], s["example"])
    out += section("The idea", s["idea"])
    out += section("Worked example", s["worked"])
    out += section("Your turn", s["yourTurn"])
    for d in unit["does"]:
        out += section(d["heading"], d["prompt"] + "\n\n" + d.get("tail", TAIL[d["kind"]]))
    if unit.get("habit"):
        out += section("A habit to keep", habit_line(unit["habit"]))
    if unit["findings"]:
        out += ["## What the evidence says", ""]
        out += [f"- **{LEVELS[f['level']]}.** {f['claim'].rstrip('.')}. Source: {link(f['source'])}." for f in unit["findings"]] + [""]
    if s.get("stand"):
        out += section(x.get("standHeading", "Where people disagree"), s["stand"])
    out += section("Today", s["today"])
    out += ["## Where this comes from", ""]
    for r in unit["cites"]:
        said = f" “{r['quote']}”" if r.get("quote") else ""
        out += [f"- **[{src[r['source']]['title']}]({src[r['source']]['url']})** ({src[r['source']]['who']}, {src[r['source']]['date']}). {r['note']}{said}"]
    out += ["", "## Check yourself", "", "Answer these with the chapter closed. The answers are at the end.", ""]
    for n, q in enumerate(unit["quiz"], 1):
        out += [f"{n}. {q['question']}"] + [f"   - **{LETTERS[i]}.** {o}" for i, o in enumerate(arranged(q))]
    out += ["", "## Your week", "", "Five to ten minutes a day. A day you miss just waits for you.", ""]
    for d in unit["days"]:
        out += [f"**Day {d['day']}.** *New:* {d['new']} *Review:* {d['review']} *Do:* {d['do']}", ""]
    out += ["## Next", "", s["next"], "", "## Answers", ""]
    if unit["answers"]:
        out += ["**Your turn.**", ""] + [f"{a['n']}. {a['text']}" for a in unit["answers"]] + [""]
    for d in unit["does"]:
        out += [f"**{d['heading']}.** {d.get('lead', LEAD[d['kind']])}", ""] + [f"- {p}" for p in d["points"]] + [""]
    out += ["**Check yourself.**", ""]
    for n, q in enumerate(unit["quiz"], 1):
        out += [f"{n}. **{LETTERS[arranged(q).index(q['correctAnswer'])]}.** {q['explanation']}"]
    return "\n".join(out).rstrip() + "\n"


def quiz_set(course, unit, verdicts):
    questions = []
    for q in unit["quiz"]:
        checks, checker = ["derived_from_course"] + (["computed"] if q["kind"] == "procedure" else []), None
        v = verdicts.get(f"{unit['id']}/{q['id']}")
        if v and v.get("hash") == question_hash(q) and v.get("answer") == q["correctAnswer"]:
            checks.append("blind_closed_book")
            checker = v
        questions.append({
            "id": q["id"], "type": "mc", "question": q["question"], "options": arranged(q), "correctAnswer": q["correctAnswer"],
            "explanation": q["explanation"], "tags": [course["id"], unit["id"], q["kind"]], "topic": unit["title"],
            "difficulty": "medium", "concept": q["concept"], "level": q["level"],
            "source": {"chapter": unit["order"], "quote": q["quote"]},
            "validation": {"checks": checks, "writer": f"learning/courses/{COURSE_ID}/tools/build.py",
                           **({"checker": checker["model"], "date": checker["date"]} if checker else {})},
            "x": {k: q[k] for k in ("kind", "wrongIdea", "compute") if k in q}})
    body = {"schema": "quiz-set.v2", "id": f"{course['id']}-{unit['id']}", "title": f"{course['title']} · {unit['title']}",
            "work": course["id"], "chapter": unit["order"], "unlocksAfter": unit["order"], "grounding": "source", "questions": questions}
    body["contentHash"] = hashlib.sha1(json.dumps(questions, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]
    return body


def skill_x(course, unit, idea_id):
    """What a skill idea carries for the Guide: the task with its short list, or the habit."""
    for d in unit["does"]:
        if d["id"] == idea_id:
            task = {"does": d["prompt"], "check": "self", "points": d["points"]}
            if "tested" in d:
                task["tested"] = d["tested"]
            return {"task": task}
    h = unit.get("habit")
    if h and h["id"] == idea_id:
        return {"habit": {k: h[k] for k in ("does", "times", "every", "log")}}
    return None


def guide(course):
    ideas = []
    for unit in course["units"]:
        for i in unit["ideas"]:
            x = {**(i.get("x") or {}), **(skill_x(course, unit, i["id"]) or {})}
            ideas.append({"id": i["id"], "kind": i["kind"], "title": i["title"], "canDo": i["canDo"], "needs": i["needs"],
                          "taughtIn": [{"book": course["id"], "chapter": unit["id"], "quote": i["quote"]}],
                          "checks": [f"{course['id']}-{unit['id']}/{q['id']}" for q in unit["quiz"] if q["concept"] == i["id"]],
                          **({"x": x} if x else {})})
    return {"_comment": MADE, "schema": "mchatai.guide/1", "id": course["subject"], "course": course["id"], "title": course["title"], "ideas": ideas}


def materials(course):
    out, cited, x = [], {}, course.get("x", {})
    minutes = x.get("audioMinutes") or []          # the published tracks, unit 1 first; empty until the audiobook is out
    for unit in course["units"]:
        covers = [i["id"] for i in unit["ideas"]]
        quizzed = [i for i in covers if any(q["concept"] == i for q in unit["quiz"])]
        base = f"source:learning/courses/{course['id']}/units/{unit['id']}"
        out += [{"id": f"{course['id']}-{unit['id']}-chapter", "kind": "book", "title": f"{course['title']}, unit {unit['order']}: {unit['title']}",
                 "where": f"{base}/chapter.md", "covers": covers, "role": "teaches", "level": course["level"], "minutes": unit["minutes"]},
                {"id": f"{course['id']}-{unit['id']}-quiz", "kind": "quiz", "title": f"Check yourself: unit {unit['order']}",
                 "where": f"{base}/quiz.json", "covers": quizzed, "role": "tests", "level": course["level"], "minutes": 5,
                 "x": {"set": f"{course['id']}-{unit['id']}"}}]
        if len(minutes) >= unit["order"]:
            out.append({"id": f"{course['id']}-{unit['id']}-audio", "kind": "audio", "title": f"{course['title']}, unit {unit['order']}, read aloud",
                        "where": f"library:{x['audiobook']}?chapter={unit['order']}", "covers": covers, "role": "teaches",
                        "level": course["level"], "minutes": minutes[unit["order"] - 1]})
        for c in unit["cites"]:
            cited.setdefault(c["source"], [])
            cited[c["source"]] += [i for i in c["ideas"] if i not in cited[c["source"]]]
    for key, covers in cited.items():
        s = course["sources"][key]
        out.append({"id": f"source-{key}", "kind": "article", "title": f"{s['title']} ({s['who']})", "where": s["url"], "covers": covers,
                    "role": "teaches", "level": course["level"], "minutes": s.get("minutes", 5)})
    return {"_comment": MADE, "schema": "mchatai.materials/1", "guide": course["subject"], "materials": out + course.get("materials", [])}


def program(course):
    units = []
    for unit in course["units"]:
        chapter = f"{course['id']}-{unit['id']}-chapter"
        days = []
        for d in unit["days"]:
            new = None if d["new"].startswith("Nothing new") else {"text": d["new"], "material": chapter}
            review = {"text": d["review"], "mode": "missing" if d["day"] == 7 else "due"}
            if d["review"].startswith("Check yourself"):
                # The server opens a set only for a unit check; on any other review it drops the material.
                review.update(mode="unitCheck", material=f"{course['id']}-{unit['id']}-quiz")
            days.append({"day": d["day"], "new": new, "review": review, "do": {"text": d["do"]}})
        units.append({"id": unit["id"], "order": unit["order"], "title": unit["title"], "canDo": "; ".join(unit["canDo"]),
                      "idea": unit["ideas"][0]["id"], "quizSet": f"{course['id']}-{unit['id']}", "days": days})
    return {"_comment": MADE, "schema": "mchatai.program/1", "id": course["subject"], "course": course["id"], "title": course["title"],
            "subtitle": course["subtitle"], "level": course["level"], "units": units}


def main():
    course, changed = load(), []
    verdicts = json.loads(BLIND_CACHE.read_text()) if BLIND_CACHE.exists() else {}
    guide_dir = LEARNING / "guides" / course["subject"]

    def write(path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists() or path.read_text() != text:
            path.write_text(text)
            changed.append(str(path.relative_to(LEARNING)))

    dump = lambda body: json.dumps(body, indent=1, ensure_ascii=False) + "\n"
    write(COURSE_DIR / "course.json", dump({"_comment": MADE, **course}))
    for unit in course["units"]:
        folder = COURSE_DIR / "units" / unit["id"]
        write(folder / "chapter.md", chapter_markdown(course, unit))
        write(folder / "quiz.json", dump(quiz_set(course, unit, verdicts)))
        write(folder / "days.json", dump(unit["days"]))
        for name, spec in unit["figures"].items():
            write(folder / "figures" / f"{unit['order']:02d}-{name}.svg", figures.draw(spec))
    if len(course["units"]) > 0:
        for name, body in (("guide.json", guide(course)), ("materials.json", materials(course)), ("program.json", program(course))):
            write(guide_dir / name, dump(body))
    print(f"{len(course['units'])} units; {len(changed)} files changed")


if __name__ == "__main__":
    main()
