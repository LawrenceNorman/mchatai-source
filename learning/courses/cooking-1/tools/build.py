#!/usr/bin/env python3
"""Make the files of Learning Cooking, Book 1, from its one course file.

    python3 learning/courses/cooking-1/tools/build.py

Writes, never by hand:
    learning/courses/cooking-1/units/<unit>/chapter.md, recipes.md, quiz.json, days.json, figures/*.svg
    learning/guides/cooking/guide.json, materials.json, program.json

The dish of a unit comes from recipes/<id>.json through recipes.py, which computes its facts. A wellness statement in
"What it does for you" carries its level (settled, promising, notShown). A habit is an idea of kind `skill` with `x.habit` ({does, times, every, log}); it has no quiz question. The blind
reader's verdicts (check.py --blind) are read from its cache to fill each question's `validation`; no model is called.
"""
import hashlib
import json
import pathlib
import re
import sys

TOOLS = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import figures  # noqa: E402
import recipes  # noqa: E402

COURSE_DIR = TOOLS.parent
LEARNING = COURSE_DIR.parents[1]
GUIDE_DIR = LEARNING / "guides" / "cooking"
BLIND_CACHE = LEARNING / "tools" / ".cache" / "blind-cooking-1.json"
MADE = "Made from learning/courses/cooking-1/course.json by learning/courses/cooking-1/tools/build.py. Do not edit."
LETTERS = "ABCD"
AUDIOBOOK = "learning-cooking-1-en"     # its Library item: chapter n is unit n
AUDIO_MINUTES = [12, 11, 10, 10, 11, 11, 10, 12, 12, 11, 10, 11, 12]     # the published tracks, unit 1 first
LEVELS = {"settled": "Settled.", "promising": "Promising.", "notShown": "Not shown."}


def load():
    return json.loads((COURSE_DIR / "course.json").read_text())


def question_hash(q):
    return hashlib.sha1(json.dumps([q["question"], q["options"], q["correctAnswer"]], ensure_ascii=False).encode()).hexdigest()[:12]


def arranged(q):
    """Plain amounts in increasing order; anything else in a fixed order made from the question."""
    opts = list(q["options"])
    if all(re.fullmatch(r"(about )?[\d.,]+ ?(%|[a-z]+( [a-z]+)?)?", o) for o in opts):
        return sorted(opts, key=lambda o: float(re.search(r"[\d.,]+", o).group(0).replace(",", "")))
    return sorted(opts, key=lambda o: hashlib.sha1((q["id"] + q["question"] + o).encode()).hexdigest())


def chapter_markdown(course, unit):
    s, src = unit["sections"], course["sources"]

    def section(heading, body):
        """A line that reads [[f1]] becomes the picture f1 with its caption."""
        body = re.sub(r"^\[\[(\w+)\]\]$", lambda m: f"![{unit['figures'][m.group(1)]['caption']}](figures/{unit['order']:02d}-{m.group(1)}.svg)",
                      body, flags=re.M)
        return [f"## {heading}", "", body, ""]

    out = [f"<!-- {MADE} -->", f"# Unit {unit['order']} · {unit['title']}", ""]
    out += ["**After this unit you can:**", ""] + [f"- {c}" for c in unit["canDo"]] + [""]
    out += [f"**What this unit uses:** {'; '.join(unit['assumes'])}.", ""]
    out += section("The problem", s["problem"])
    if s.get("safety"):
        out += section("Before you start", s["safety"])
    out += section(s["exampleTitle"], s["example"])
    out += section("The idea", s["idea"])
    others = [r for r in recipes.everything() if r["unit"] == unit["order"] and r["id"] != unit["dish"]]
    out += section("The dish", recipes.markdown(recipes.load(unit["dish"])) + f"\n\nTwo more for this unit are in *{course['recipeBook']['title']}*:\n\n"
                   + "\n".join(f"- {r['title']}" for r in others))
    out += section("Worked example", s["worked"])
    out += section("Your turn", s["yourTurn"])
    habits = [i for i in unit["ideas"] if "habit" in i.get("x", {})]
    out += section("The habit", "\n\n".join(f"**{i['title']}.** {i['quote']}" for i in habits) + "\n\n" + s["habit"])
    out += section("The story", s["story"])
    out += section("What it does for you", "\n\n".join((f"**{LEVELS[w['level']]}** " if w["level"] else "") + w["text"] for w in unit["forYou"]))
    out += section("Today", s["today"])
    out += ["## Where this comes from", ""]
    for r in unit["cites"]:
        out += [f"- **[{src[r['source']]['title']}]({src[r['source']]['url']})** ({src[r['source']]['who']}, {src[r['source']]['date']}). "
                f"{r['note']} “{r['quote']}”"]
    out += ["", "## Check yourself", "", "Answer these with the chapter closed. The answers are at the end.", ""]
    for n, q in enumerate(unit["quiz"], 1):
        out += [f"{n}. {q['question']}"] + [f"   - **{LETTERS[i]}.** {o}" for i, o in enumerate(arranged(q))]
    out += ["", "## Your week", "", "Five to ten minutes a day. A day you miss just waits for you.", ""]
    for d in unit["days"]:
        out += [f"**Day {d['day']}.** *New:* {d['new']} *Review:* {d['review']} *Do:* {d['do']}", ""]
    out += ["## Next", "", s["next"], "", "## Answers", "", "**Your turn.**", ""]
    for a in unit["answers"]:
        out += [f"{a['n']}. {a['text']}"]
    out += ["", "**Check yourself.**", ""]
    for n, q in enumerate(unit["quiz"], 1):
        out += [f"{n}. **{LETTERS[arranged(q).index(q['correctAnswer'])]}.** {q['explanation']}"]
    return "\n".join(out).rstrip() + "\n"


def recipes_markdown(course, unit):
    """One chapter of the second book: the unit's two other recipes."""
    out = [f"<!-- {MADE} -->", f"# Unit {unit['order']} · {unit['title']}: two more to cook", ""]
    if unit["order"] == 1:
        out += [course["recipeBook"]["intro"], ""]
    out += [course["recipeBook"]["leads"][unit["id"]], ""]
    for r in recipes.everything():
        if r["unit"] == unit["order"] and r["id"] != unit["dish"]:
            out += [recipes.markdown(r, level="##"), ""]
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
            "validation": {"checks": checks, "writer": "learning/courses/cooking-1/tools/build.py",
                           **({"checker": checker["model"], "date": checker["date"]} if checker else {})},
            "x": {k: q[k] for k in ("kind", "wrongIdea", "compute") if k in q}})
    body = {"schema": "quiz-set.v2", "id": f"{course['id']}-{unit['id']}", "title": f"{course['title']} · {unit['title']}",
            "work": course["id"], "chapter": unit["order"], "unlocksAfter": unit["order"], "grounding": "source", "questions": questions}
    body["contentHash"] = hashlib.sha1(json.dumps(questions, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]
    return body


def guide(course):
    ideas = []
    for unit in course["units"]:
        for i in unit["ideas"]:
            ideas.append({"id": i["id"], "kind": i["kind"], "title": i["title"], "canDo": i["canDo"], "needs": i["needs"],
                          "taughtIn": [{"book": course["id"], "chapter": unit["id"], "quote": i["quote"]}],
                          "checks": [f"{course['id']}-{unit['id']}/{q['id']}" for q in unit["quiz"] if q["concept"] == i["id"]],
                          **({"x": i["x"]} if i.get("x") else {})})
    return {"_comment": MADE, "schema": "mchatai.guide/1", "id": "cooking", "course": course["id"], "title": course["title"], "ideas": ideas}


def materials(course):
    out, cited = [], {}
    for unit in course["units"]:
        covers = [i["id"] for i in unit["ideas"]]
        quizzed = [i for i in covers if any(q["concept"] == i for q in unit["quiz"])]
        base = f"source:learning/courses/{course['id']}/units/{unit['id']}"
        out += [{"id": f"{course['id']}-{unit['id']}-chapter", "kind": "book", "title": f"{course['title']}, unit {unit['order']}: {unit['title']}",
                 "where": f"{base}/chapter.md", "covers": covers, "role": "teaches", "level": course["level"], "minutes": unit["minutes"]},
                {"id": f"{course['id']}-{unit['id']}-quiz", "kind": "quiz", "title": f"Check yourself: unit {unit['order']}",
                 "where": f"{base}/quiz.json", "covers": quizzed, "role": "tests", "level": course["level"], "minutes": 5,
                 "x": {"set": f"{course['id']}-{unit['id']}"}},      # the Mac opens a missed question by its set
                {"id": f"{course['id']}-{unit['id']}-audio", "kind": "audio", "title": f"{course['title']}, unit {unit['order']}, read aloud",
                 "where": f"library:{AUDIOBOOK}?chapter={unit['order']}", "covers": covers, "role": "teaches", "level": course["level"],
                 "minutes": AUDIO_MINUTES[unit["order"] - 1]}]
        for c in unit["cites"]:
            cited.setdefault(c["source"], [])
            cited[c["source"]] += [i for i in c["ideas"] if i not in cited[c["source"]]]
    for key, covers in cited.items():
        s = course["sources"][key]
        out.append({"id": f"source-{key}", "kind": "article", "title": f"{s['title']} ({s['who']})", "where": s["url"], "covers": covers,
                    "role": "teaches", "level": course["level"], "minutes": s.get("minutes", 5)})
    return {"_comment": MADE, "schema": "mchatai.materials/1", "guide": "cooking", "materials": out + course.get("materials", [])}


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
    return {"_comment": MADE, "schema": "mchatai.program/1", "id": "cooking", "course": course["id"], "title": course["title"],
            "subtitle": course["subtitle"], "level": course["level"], "units": units}


def main():
    course, changed = load(), []
    verdicts = json.loads(BLIND_CACHE.read_text()) if BLIND_CACHE.exists() else {}

    def write(path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists() or path.read_text() != text:
            path.write_text(text)
            changed.append(str(path.relative_to(LEARNING)))

    dump = lambda body: json.dumps(body, indent=1, ensure_ascii=False) + "\n"
    for unit in course["units"]:
        folder = COURSE_DIR / "units" / unit["id"]
        write(folder / "chapter.md", chapter_markdown(course, unit))
        write(folder / "recipes.md", recipes_markdown(course, unit))
        write(folder / "quiz.json", dump(quiz_set(course, unit, verdicts)))
        write(folder / "days.json", dump(unit["days"]))
        for name, spec in unit["figures"].items():
            write(folder / "figures" / f"{unit['order']:02d}-{name}.svg", figures.draw(spec))
    for name, body in (("guide.json", guide(course)), ("materials.json", materials(course)), ("program.json", program(course))):
        write(GUIDE_DIR / name, dump(body))
    print(f"{len(course['units'])} units; {len(changed)} files changed")


if __name__ == "__main__":
    main()
