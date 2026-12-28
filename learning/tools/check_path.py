#!/usr/bin/env python3
"""Check a learning path (mchatai_macOS/docs/LEARNING_GUIDES_PLAN.md §0.5).

    python3 learning/tools/check_path.py mexico-city-trip     # one path
    python3 learning/tools/check_path.py                      # every folder in learning/paths/

A path is the stages between where a learner is and a goal: learn, make, meet, show, work. It teaches nothing
itself. A learn step points at an idea on a guide's map; every other step is something to do. Exit 1 on a problem.
What it holds a path to:

  the goal     an outcome the learner can be seen to reach; the Home areas it lives in are real ones
               (topics/areas.json); a check-in, if there is one, is daily or weekly and has its question
  learn steps  the idea is on the map of a guide the path draws on, and everything it needs was taught by an
               earlier step of this path (taught before used, across the path)
  other steps  a title, a quadrant, and a check that is not a quiz: the learner judges it against a stated
               result (self), marks it done (log), or shows it to someone (shown). What a step proves was
               taught earlier; what it opens exists, and never covers a unit the path has not reached
  the order    before the goal's day, then there, then after
  the words    plain English letters only: anything in the language being taught is pointed at by id, so no
               unchecked sentence is written here. No years: the goal's date lives with the learner
  outside      a link is https and carries "checkedByUs": false, so the card can say so

A hold is not a problem. The path is sound but cannot be offered yet, for example because it opens an assistant
that is not listed.
"""
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from check_guide import IDEA_ID  # noqa: E402  idea ids are uNN.slug on every map

ROOT = pathlib.Path(__file__).resolve().parents[2]
PATHS = ROOT / "learning" / "paths"
GUIDES = ROOT / "learning" / "guides"

STAGES = ("learn", "make", "meet", "show", "work")
WHEN = ("before", "there", "after")
QUADRANTS = {"reason", "story", "craft", "care", "people"}
CHECKS = {"self", "log", "shown"}
EVERY = {"day", "week"}
SLUG = re.compile(r"^[a-z0-9][a-z0-9-]*$")
A_YEAR = re.compile(r"\b(?:19|20)\d\d\b")


def not_plain(text):
    """The first letter that is not a plain English one, or None."""
    for ch in text:
        if ord(ch) > 127 and ch.isalpha():
            return ch
    return None


def unit_of(idea_id):
    found = IDEA_ID.match(idea_id)
    return int(found.group(1)) if found else None


def split(ref):
    """'<guide>/<id>' as (guide, id)."""
    guide, _, rest = ref.partition("/")
    return guide, rest


def check(path, guides, areas, assistants, folder=None):
    """(problems, holds), each a line a person can act on.

    `guides` is {guide id: {"ideas": {id: idea}, "materials": {id: material}}} for the guides that exist,
    `areas` the Home area ids, `assistants` {assistant id: listed?}, `folder` the path's folder name.
    """
    problems, holds = [], []
    say = problems.append

    if path.get("schema") != "mchatai.path/1":
        say('schema must be "mchatai.path/1"')
    path_id = path.get("id", "")
    if not SLUG.match(path_id):
        say("the path needs an id in lowercase letters, digits and hyphens")
    elif folder is not None and folder != path_id:
        say(f"id {path_id!r} does not match its folder {folder!r}")
    if not path.get("title", "").strip():
        say("the path needs a title")

    goal = path.get("goal") or {}
    if not goal.get("outcome", "").strip():
        say("goal.outcome is missing: what the learner can be seen to do at the end")
    if not goal.get("areas"):
        say("goal.areas is empty: name the Home area this goal lives in")
    for area in goal.get("areas", []):
        if area not in areas:
            say(f"goal.areas: {area!r} is not a Home area in topics/areas.json")
    check_in = goal.get("checkIn")
    if check_in is not None:
        if check_in.get("every") not in EVERY:
            say(f"goal.checkIn.every must be one of {', '.join(sorted(EVERY))}")
        if not check_in.get("ask", "").strip():
            say("goal.checkIn.ask is missing: the one question the check-in asks")

    draws = path.get("draws", [])
    for name in draws:
        if name not in guides:
            say(f"draws: there is no guide {name!r} with a map and a materials list")

    taught, seen, highest = set(), set(), {}

    def idea_at(ref, where):
        guide, idea = split(ref)
        if guide not in draws:
            say(f"{where}: {ref!r} names a guide the path does not draw on")
            return None
        if guide not in guides:
            return None
        found = guides[guide]["ideas"].get(idea)
        if found is None:
            say(f"{where}: {ref!r} is not on the {guide} map")
        return found

    def opens(row, where):
        target = row.get("opens")
        if target is None:
            return
        if target.startswith("https://"):
            if row.get("checkedByUs") is not False:
                say(f'{where}: an outside link needs "checkedByUs": false, so the card can say so')
        elif target.startswith("http://"):
            say(f"{where}: a link must be https")
        elif target.startswith("assistant:"):
            name = target[len("assistant:"):]
            if name not in assistants:
                say(f"{where}: there is no assistant {name!r}")
            elif not assistants[name]:
                holds.append(f"{where}: the {name} assistant is not listed yet, so this path cannot be offered")
        elif target.startswith("find:"):
            if not target[len("find:"):].strip():
                say(f"{where}: find: needs the words to look for")
        else:
            guide, material = split(target)
            if guide not in draws:
                say(f"{where}: opens {target!r}, in a guide the path does not draw on")
                return
            if guide not in guides:
                return
            found = guides[guide]["materials"].get(material)
            if found is None:
                say(f"{where}: {target!r} is not in the {guide} materials list")
                return
            ahead = sorted(i for i in found.get("covers", []) if (unit_of(i) or 0) > highest.get(guide, -1))
            if ahead:
                say(f"{where}: opens {target!r}, which covers {ahead[0]!r} before the path has taught that unit")

    steps = path.get("steps", [])
    furthest = 0
    for n, step in enumerate(steps, 1):
        step_id = step.get("id", "")
        where = f"step {n} ({step_id or 'no id'})"
        if not SLUG.match(step_id):
            say(f"{where}: needs an id in lowercase letters, digits and hyphens")
        elif step_id in seen:
            say(f"{where}: the id is used twice")
        stage = step.get("stage")
        if stage not in STAGES:
            say(f"{where}: stage must be one of {', '.join(STAGES)}")
        when = step.get("when")
        if when not in WHEN:
            say(f"{where}: when must be one of {', '.join(WHEN)}")
        else:
            if WHEN.index(when) < furthest:
                say(f"{where}: a {when!r} step comes after a later part of the path")
            furthest = max(furthest, WHEN.index(when))

        if stage == "learn":
            ref = step.get("idea")
            if not ref:
                say(f"{where}: a learn step names an idea, as <guide>/<idea id>")
            else:
                idea = idea_at(ref, where)
                if idea is not None:
                    guide = split(ref)[0]
                    for need in idea.get("needs", []):
                        if f"{guide}/{need}" not in taught:
                            say(f"{where}: {ref} needs {need}, which no earlier step teaches")
                    taught.add(ref)
                    unit = unit_of(idea["id"])
                    if unit is not None:
                        highest[guide] = max(highest.get(guide, -1), unit)
        elif stage in STAGES:
            if not step.get("title", "").strip():
                say(f"{where}: needs a title, the words on the card")
            if "titleWithDay" in step and step["titleWithDay"].count("{day}") != 1:
                say(f"{where}: titleWithDay is the title with the goal's day in it, written {{day}}, once")
            if step.get("quadrant") not in QUADRANTS:
                say(f"{where}: quadrant must be one of {', '.join(sorted(QUADRANTS))}")
            how = step.get("check") or {}
            if how.get("by") not in CHECKS:
                say(f"{where}: check.by must be one of {', '.join(sorted(CHECKS))}: a step that is done is not quizzed")
            elif how["by"] == "self" and not how.get("result", "").strip():
                say(f"{where}: a self check states the result to judge against")
            after = step.get("after")
            if after is not None and after not in seen:
                say(f"{where}: after {after!r} is not an earlier step")
            for ref in step.get("proves", []):
                if idea_at(ref, where) is not None and ref not in taught:
                    say(f"{where}: proves {ref}, which no earlier step teaches")
            opens(step, where)
        seen.add(step_id)

    if not any(s.get("stage") == "learn" for s in steps):
        say("a path needs at least one learn step")
    if not any(s.get("stage") in STAGES[1:] for s in steps):
        say("a path needs at least one step that is something to do")

    for n, touch in enumerate(path.get("touches", []), 1):
        touch_id = touch.get("id", "")
        where = f"touch {n} ({touch_id or 'no id'})"
        if not SLUG.match(touch_id):
            say(f"{where}: needs an id in lowercase letters, digits and hyphens")
        elif touch_id in seen:
            say(f"{where}: the id is used twice")
        seen.add(touch_id)
        if touch.get("quadrant") not in QUADRANTS:
            say(f"{where}: quadrant must be one of {', '.join(sorted(QUADRANTS))}")
        if not touch.get("title", "").strip():
            say(f"{where}: needs a title, the words on the card")
        if not touch.get("opens"):
            say(f"{where}: a touch opens something")
        near = touch.get("near")
        if near is not None and near not in {s.get("id") for s in steps}:
            say(f"{where}: near {near!r} is not a step of this path")
        opens(touch, where)

    words = [("title", path.get("title", "")), ("goal.outcome", goal.get("outcome", "")),
             ("goal.checkIn.ask", (check_in or {}).get("ask", ""))]
    for row in steps + path.get("touches", []):
        words.append((f"{row.get('id', '?')}: title", row.get("title", "")))
        words.append((f"{row.get('id', '?')}: titleWithDay", row.get("titleWithDay", "")))
        words.append((f"{row.get('id', '?')}: check.result", (row.get("check") or {}).get("result", "")))
        words.append((f"{row.get('id', '?')}: say", row.get("say", "")))
    for where, text in words:
        letter = not_plain(text)
        if letter:
            say(f"{where}: write the card in plain English letters and point at an idea for anything in the "
                f"language being taught (found {letter!r})")
        if A_YEAR.search(text):
            say(f"{where}: a path carries no dates; the goal's date lives with the learner")

    return problems, holds


def read(file):
    return json.loads(file.read_text(encoding="utf-8"))


def load(path_id):
    path = read(PATHS / path_id / "path.json")
    guides = {}
    for name in path.get("draws", []):
        folder = GUIDES / name
        if (folder / "guide.json").exists() and (folder / "materials.json").exists():
            guides[name] = {"ideas": {i["id"]: i for i in read(folder / "guide.json")["ideas"]},
                            "materials": {m["id"]: m for m in read(folder / "materials.json")["materials"]}}
    areas = {a["id"] for a in read(ROOT / "topics" / "areas.json")["areas"]}
    assistants = {f.parent.name: read(f).get("listed", True) is not False
                  for f in (ROOT / "assistants").glob("*/assistant.json")}
    return path, guides, areas, assistants


def main():
    names = sys.argv[1:] or sorted(p.parent.name for p in PATHS.glob("*/path.json"))
    total = 0
    for name in names:
        if not (PATHS / name / "path.json").exists():
            print(f"{name}: there is no learning/paths/{name}/path.json")
            total += 1
            continue
        path, *rest = load(name)
        problems, holds = check(path, *rest, folder=name)
        total += len(problems)
        for line in problems:
            print(f"{name}: {line}")
        for line in holds:
            print(f"{name}: hold: {line}")
        print(f"{name}: {len(path.get('steps', []))} steps · {len(path.get('touches', []))} touches · "
              f"{len(problems)} problems · {len(holds)} holds")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
