#!/usr/bin/env python3
"""Check a subject's Learning Guide files (Phase LG, mchatai_macOS/docs/LEARNING_GUIDES_PLAN.md §6).

    python3 learning/tools/check_guide.py spanish        # one guide
    python3 learning/tools/check_guide.py                # every guide in learning/guides/index.json

Reads learning/guides/<subject>/guide.json, materials.json and program.json, the course's made chapters and
quiz sets, and learning/guides/index.json. Exit 1 on a problem. What it holds a guide to:

  the map       every idea has an id (uNN.slug), a kind, a title and something the learner can do; what it
                needs exists, comes no later in the book, and never loops; its first quote is in this course's
                own chapter, word for word; a quiz question is the check of one idea, and never of an idea a
                later unit teaches
  the materials each has a kind, a role, a place, and covers ideas that are on the map; a file it names exists
  the program   the units in the book's order, seven day cards each, and every material a card opens exists
  the index     lists the guide, with its unit count
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
GUIDES = ROOT / "learning" / "guides"

KINDS = {"fact", "procedure", "concept", "story", "skill"}
MATERIAL_KINDS = {"book", "audio", "quiz", "game", "tutor", "podcast", "article", "song"}
ROLES = {"teaches", "practises", "tests"}
REVIEW_MODES = {"due", "missing", "unitCheck"}
PLACES = ("source:", "library:", "tutor:", "https://")
IDEA_ID = re.compile(r"^u(\d\d)\.[a-z0-9][a-z0-9-]*$")
DAYS_IN_A_UNIT = 7


def squeeze(text):
    return re.sub(r"\s+", " ", text).strip()


def check(guide, materials, program, chapters, quizzes, index=None, files=None):
    """Every problem, as a line a person can act on. `chapters` is {unit id: the chapter's text} and `quizzes`
    is {set id: the quiz set}; `files` is the set of repo paths that exist (None: do not look)."""
    problems = []
    say = problems.append
    course = guide.get("course")
    if guide.get("schema") != "mchatai.guide/1":
        say("guide.json: schema must be mchatai.guide/1")
    if materials.get("schema") != "mchatai.materials/1" or materials.get("guide") != guide.get("id"):
        say("materials.json: schema must be mchatai.materials/1 and guide must be this guide's id")
    if program.get("schema") != "mchatai.program/1" or program.get("id") != guide.get("id") or program.get("course") != course:
        say("program.json: schema must be mchatai.program/1, with this guide's id and course")

    # ── the program: the book's order ─────────────────────────────────────────
    units = program.get("units", [])
    order_of = {}                                    # "02" → the unit
    for at, unit in enumerate(units):
        where = f"program unit {unit.get('id', at)}"
        if not isinstance(unit.get("order"), int) or (at and unit["order"] <= units[at - 1].get("order", -1)):
            say(f"{where}: units must be in the book's order, each order higher than the last")
            continue
        order_of[f"{unit['order']:02d}"] = unit
        for field in ("id", "title", "canDo"):
            if not isinstance(unit.get(field), str) or not unit[field].strip():
                say(f"{where}: needs {field}, in words")
        days = unit.get("days", [])
        if [d.get("day") for d in days] != list(range(1, DAYS_IN_A_UNIT + 1)):
            say(f"{where}: needs day cards 1 to {DAYS_IN_A_UNIT}, in order")

    # ── the map ───────────────────────────────────────────────────────────────
    ideas = {}
    recorded = {}                                    # what a record may call an idea → the idea's id
    for idea in guide.get("ideas", []):
        ident = idea.get("id", "")
        found = IDEA_ID.match(ident)
        if not found:
            say(f"idea {ident!r}: an id is uNN.slug, lowercase")
            continue
        if ident in ideas:
            say(f"idea {ident}: the id is used twice")
            continue
        ideas[ident] = idea
        if found.group(1) not in order_of:
            say(f"idea {ident}: the program has no unit {int(found.group(1))}")
        if idea.get("kind") not in KINDS:
            say(f"idea {ident}: kind must be one of {', '.join(sorted(KINDS))}")
        for field in ("title", "canDo"):
            if not isinstance(idea.get(field), str) or not idea[field].strip():
                say(f"idea {ident}: needs {field}, in words")
    for ident, idea in ideas.items():
        for key in [ident] + idea.get("alsoRecordedAs", []):
            if key in recorded and recorded[key] != ident:
                say(f"idea {ident}: {key!r} is already how {recorded[key]} is recorded")
            recorded.setdefault(key, ident)
    unit_of = lambda ident: int(IDEA_ID.match(ident).group(1))
    for ident, idea in ideas.items():
        for need in idea.get("needs", []):
            if need not in ideas:
                say(f"idea {ident}: needs {need}, which is not on the map")
            elif need == ident or unit_of(need) > unit_of(ident):
                say(f"idea {ident}: needs {need}, which is taught no earlier (taught before used)")
        taught = idea.get("taughtIn", [])
        if not taught or taught[0].get("book") != course:
            say(f"idea {ident}: its first taughtIn must be this course, {course}")
        for row in taught:
            if not str(row.get("quote", "")).strip() or not row.get("chapter"):
                say(f"idea {ident}: a taughtIn needs a chapter and a quote")
            elif row.get("book") == course:
                text = chapters.get(row["chapter"])
                if text is None:
                    say(f"idea {ident}: the course has no chapter {row['chapter']!r}")
                elif squeeze(row["quote"]) not in squeeze(text):
                    say(f"idea {ident}: its quote is not in chapter {row['chapter']}: {row['quote'][:60]!r}")
    # no loops in needs
    state = {}

    def loops(ident, trail):
        if state.get(ident) == "done":
            return False
        if state.get(ident) == "open":
            say(f"needs loop: {' → '.join(trail + [ident])}")
            return True
        state[ident] = "open"
        found = any(loops(n, trail + [ident]) for n in ideas[ident].get("needs", []) if n in ideas)
        state[ident] = "done"
        return found

    for ident in ideas:
        loops(ident, [])
    for digits, unit in order_of.items():
        if not any(ident.startswith(f"u{digits}.") for ident in ideas):
            say(f"program unit {unit.get('id')}: the map has no idea for it")
        if unit.get("idea") and unit["idea"] not in ideas:
            say(f"program unit {unit.get('id')}: its idea {unit['idea']} is not on the map")

    # ── the checks: one question, one idea, never ahead of the book ─────────────
    set_unit = {unit.get("quizSet"): unit for unit in units if unit.get("quizSet")}
    claimed = {}
    for ident, idea in ideas.items():
        for ref in idea.get("checks", []):
            set_id, _, qid = ref.partition("/")
            question = next((q for q in quizzes.get(set_id, {}).get("questions", []) if q.get("id") == qid), None)
            if not question:
                say(f"idea {ident}: its check {ref} is no question in the course's quiz sets")
                continue
            if ref in claimed:
                say(f"question {ref}: it is the check of two ideas, {claimed[ref]} and {ident}")
            claimed[ref] = ident
            if recorded.get(question.get("concept")) != ident:
                say(f"question {ref}: its concept {question.get('concept')!r} does not name {ident}")
            asked_in = set_unit.get(set_id)
            if asked_in and unit_of(ident) > asked_in["order"]:
                say(f"question {ref}: unit {asked_in['order']} asks about {ident}, which unit {unit_of(ident)} teaches")
    for set_id, unit in set_unit.items():
        if set_id not in quizzes:
            say(f"program unit {unit.get('id')}: its quiz set {set_id} was not found")
            continue
        for question in quizzes[set_id].get("questions", []):
            if f"{set_id}/{question.get('id')}" not in claimed:
                say(f"question {set_id}/{question.get('id')}: no idea on the map has it as a check")

    # ── the materials ─────────────────────────────────────────────────────────
    known = {}
    for row in materials.get("materials", []):
        ident = row.get("id", "")
        if not ident or ident in known:
            say(f"material {ident!r}: needs an id of its own")
            continue
        known[ident] = row
        if row.get("kind") not in MATERIAL_KINDS:
            say(f"material {ident}: kind must be one of {', '.join(sorted(MATERIAL_KINDS))}")
        if row.get("role") not in ROLES:
            say(f"material {ident}: role must be one of {', '.join(sorted(ROLES))}")
        where = str(row.get("where", ""))
        if not where.startswith(PLACES):
            say(f"material {ident}: where must start with one of {', '.join(PLACES)}")
        elif where.startswith("source:") and files is not None and where[len("source:"):] not in files:
            say(f"material {ident}: {where[len('source:'):]} does not exist")
        for covered in row.get("covers", []):
            if covered not in ideas:
                say(f"material {ident}: covers {covered}, which is not on the map")
    # A review of due or missed questions names each by its set, and the app finds the set's file through the quiz
    # material that names it (x.set: Mac LearnGuideRules.quizPaths). With none, that review has nothing to open.
    named = {(row.get("x") or {}).get("set") for row in known.values() if row.get("kind") == "quiz"}
    for set_id, unit in set_unit.items():
        if set_id not in named:
            say(f"program unit {unit.get('id')}: no quiz material names its set {set_id} (x.set)")

    # ── the day cards ─────────────────────────────────────────────────────────
    for unit in units:
        for day in unit.get("days", []):
            where = f"program unit {unit.get('id')} day {day.get('day')}"
            parts = {name: day.get(name) for name in ("new", "review", "do")}
            if not any(parts.values()):
                say(f"{where}: an empty card")
            for name, part in parts.items():
                if part is None:
                    continue
                if not isinstance(part, dict) or not str(part.get("text", "")).strip():
                    say(f"{where}: {name} needs text")
                    continue
                if part.get("material") and part["material"] not in known:
                    say(f"{where}: {name} opens {part['material']}, which is not in the materials list")
            review = parts["review"]
            if isinstance(review, dict) and review.get("mode") not in REVIEW_MODES:
                say(f"{where}: review mode must be one of {', '.join(sorted(REVIEW_MODES))}")
            elif isinstance(review, dict) and review.get("material") and review.get("mode") != "unitCheck":
                # The server builds a due or missing review from the learner's record and drops its material,
                # so the card would show the words with nothing to open (web-api learningGuide.js, buildCard).
                say(f"{where}: a review that opens a material must have the mode unitCheck")

    # ── the index ─────────────────────────────────────────────────────────────
    if index is not None:
        row = next((g for g in index.get("guides", []) if g.get("id") == guide.get("id")), None)
        if not row:
            say("index.json does not list this guide: run make_guide.py")
        elif row.get("course") != course or row.get("units") != len(units):
            say("index.json is out of date for this guide: run make_guide.py")
    return problems


def load(subject):
    folder = GUIDES / subject
    read = lambda path: json.loads(path.read_text(encoding="utf-8"))
    guide, materials, program = (read(folder / name) for name in ("guide.json", "materials.json", "program.json"))
    units = ROOT / "learning" / "courses" / guide["course"] / "units"
    chapters = {p.parent.name: p.read_text(encoding="utf-8") for p in units.glob("*/chapter.md")}
    quizzes = {}
    for path in units.glob("*/quiz.json"):
        quiz = read(path)
        quizzes[quiz["id"]] = quiz
    files = {str(p.relative_to(ROOT)) for p in (ROOT / "learning").rglob("*") if p.is_file()}
    return guide, materials, program, chapters, quizzes, read(GUIDES / "index.json"), files


def main():
    offered = [g["id"] for g in json.loads((GUIDES / "index.json").read_text(encoding="utf-8"))["guides"]]
    subjects = sys.argv[1:] or offered
    total = 0
    for subject in subjects:
        missing = [name for name in ("guide.json", "materials.json", "program.json") if not (GUIDES / subject / name).exists()]
        if missing:                 # a book still being written has its map before its program
            print(f"{subject}: not checked, it has no {' or '.join(missing)} yet")
            total += subject in offered
            continue
        guide, *rest = load(subject)
        problems = check(guide, *rest)
        total += len(problems)
        for line in problems:
            print(f"{subject}: {line}")
        print(f"{subject}: {len(guide.get('ideas', []))} ideas · {len(problems)} problems")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
