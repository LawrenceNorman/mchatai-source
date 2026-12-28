#!/usr/bin/env python3
"""Make the readable page of a learning path (mchatai_macOS/docs/LEARNING_GUIDES_PLAN.md §0.5).

    python3 learning/tools/path_page.py mexico-city-trip      # writes learning/paths/mexico-city-trip/path.md

The page is made from path.json and from the guides it draws on, so a unit's title and what the learner can do
after it are the book's own words, never typed twice. It refuses a path that check_path.py does not pass.
"""
import json
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import check_path  # noqa: E402

STAGE = {"learn": "Learn", "make": "Make", "meet": "Meet", "show": "Show", "work": "Work"}
WHEN = [("before", "Before you go"), ("there", "While you are there"), ("after", "When you are back")]
CHECK = {"log": "you mark it done", "shown": "you show it to someone"}
QUADRANT = {"reason": "Reason", "story": "Story", "craft": "Craft", "care": "Care", "people": "People"}


def lower_first(text):
    return text[:1].lower() + text[1:]


def page(path, guides, programs):
    """The page as text. `programs` is {guide id: program.json}, for the units' own words."""
    unit_of = {}
    for guide, program in programs.items():
        for unit in program.get("units", []):
            unit_of[f"{guide}/{unit['idea']}"] = unit

    def what_opens(row):
        target = row.get("opens")
        if not target:
            return ""
        if target.startswith("https://"):
            return f" Opens: <{target}> (an outside page, not checked by us)."
        if target.startswith("assistant:"):
            return f" Opens: the {target[len('assistant:'):].capitalize()} assistant."
        if target.startswith("find:"):
            return f" Opens: a search for \"{target[len('find:'):]}\" near you."
        guide, material = check_path.split(target)
        title = guides.get(guide, {}).get("materials", {}).get(material, {}).get("title", target)
        return f" Opens: {title}."

    goal = path["goal"]
    out = [f"# {path['title']}", "",
           "<!-- Made from path.json by learning/tools/path_page.py. Do not edit. -->", "",
           f"**The goal.** {goal['outcome']}."]
    if goal.get("checkIn"):
        out += ["", f"**The check-in, once a {goal['checkIn']['every']}.** {goal['checkIn']['ask']}"]

    days, finished = 0, {}                          # step id of a learn step -> (weeks so far, its unit)
    for step in path["steps"]:
        unit = unit_of.get(step.get("idea", ""))
        if step["stage"] == "learn" and unit:
            days += len(unit.get("days", []))
            finished[step["id"]] = (math.ceil(days / 7), unit)
    ready = [(finished[s["after"]][0], finished[s["after"]][1], s) for s in path["steps"]
             if s["when"] == "there" and s.get("after") in finished]
    if ready:
        out += ["", "## What you are ready for, and when", "",
                "The units come in the book's order, because each one needs the one before it. None can be "
                "skipped. Count back from the day you leave.", "",
                "| Weeks of study | You have finished | So on the trip you can |", "|---|---|---|"]
        for weeks, unit, step in sorted(ready, key=lambda row: row[0]):
            out.append(f"| {weeks} | Unit {unit['order']} · {unit['title']} | {step['title']} |")

    number = 0
    for when, heading in WHEN:
        rows = [s for s in path["steps"] if s["when"] == when]
        if not rows:
            continue
        out += ["", f"## {heading}", ""]
        for step in rows:
            number += 1
            if step["stage"] == "learn":
                unit = unit_of.get(step["idea"])
                if unit:
                    can = "; ".join(lower_first(part.strip()) for part in unit["canDo"].split(";"))
                    line = (f"Unit {unit['order']} · {unit['title']} ({unit['subtitle']}). After it you can: {can}. "
                            f"Check: the unit's quiz.")
                else:
                    line = f"{step['idea']}. Check: the unit's quiz."
            else:
                how = step["check"]
                check = f"you judge it yourself: {lower_first(how['result'])}" if how["by"] == "self" else CHECK[how["by"]]
                line = f"{step['title']}.{what_opens(step)} Check: {check}."
            out.append(f"{number}. **{STAGE[step['stage']]}** · {line}")

    touches = path.get("touches", [])
    if touches:
        out += ["", "## Around the path", "",
                "The guide may offer one of these in a quiet week. None is needed for the goal.", ""]
        for touch in touches:
            out.append(f"- **{QUADRANT[touch['quadrant']]}** · {touch['title']}.{what_opens(touch)}")
    return "\n".join(out) + "\n"


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    name = sys.argv[1]
    path, guides, areas, assistants = check_path.load(name)
    problems, _ = check_path.check(path, guides, areas, assistants, folder=name)
    if problems:
        sys.exit(f"{name}: check_path.py finds {len(problems)} problems; no page made")
    programs = {}
    for guide in path["draws"]:
        file = check_path.GUIDES / guide / "program.json"
        if file.exists():
            programs[guide] = json.loads(file.read_text(encoding="utf-8"))
    target = check_path.PATHS / name / "path.md"
    target.write_text(page(path, guides, programs), encoding="utf-8")
    print(f"wrote {target.relative_to(check_path.ROOT)}")


if __name__ == "__main__":
    main()
