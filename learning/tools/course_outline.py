#!/usr/bin/env python3
"""Print a course file as a page a person can read: the story, the cast, and each unit's scene, aims, idea
and words. The course file stays the only source; this page is made from it and never edited by hand.

    python3 learning/tools/course_outline.py spanish-1 > outline.md
"""
import sys

import check_course


def outline(course):
    units = course["units"]
    code = course["teaches"]
    traveller = course["story"]["people"][0]["name"]      # the first of the cast is the one the learner stands with
    words = sum(len(unit["words"]) for unit in units)
    in_sets = sum(len(unit.get("set", {}).get("items", [])) for unit in units)
    lines = [
        f"# {course['title']}: the outline",
        "",
        f"> Made from `mchatai-source/learning/courses/{course['id']}/course.json` by "
        f"`learning/tools/course_outline.py`. Change the course file, then run the tool again.",
        "",
        f"**{course.get('subtitle', '')}** · level {course['level']} · {len(units)} units · "
        f"{words + in_sets} words ({words} in the units, {in_sets} in recited sets: numbers, days, months).",
        "",
        course["story"]["premise"],
        "",
        f"| Who | | {traveller} says |",
        "|---|---|---|",
    ]
    for person in course["story"]["people"]:
        lines.append(f"| **{person['name']}** | {person['who']} | {person.get('address', '')} |")
    lines += ["", "## The units at a glance", "", "| # | Unit | The one idea | Words |", "|---|---|---|---|"]
    for unit in units:
        count = str(len(unit["words"])) + (f" + {len(unit['set']['items'])}" if unit.get("set") else "")
        lines.append(f"| {unit['order']} | **{unit['title'][code]}** ({unit['title']['en']}) | {unit['idea']} | {count} |")

    for unit in units:
        lines += ["", f"## {unit['order']}. {unit['title'][code]} ({unit['title']['en']})", "",
                  f"**The scene.** {unit['scene']}", "",
                  "**The learner can:** " + "; ".join(unit["canDo"]) + ".", "",
                  f"**The one idea.** {unit['idea']}", "",
                  f"**Speaking mission.** The tutor plays: {unit['mission']['role']}. {unit['mission']['setting']}"]
        if unit.get("inTheWild"):
            lines += ["", f"**Where you'll hear this.** {unit['inTheWild']}"]
        lines += ["", f"**Words ({len(unit['words'])}).** "
                  + " · ".join(f"**{word[code]}** {word['en']}" for word in unit["words"])]
        if unit.get("set"):
            group = unit["set"]
            lines += ["", f"**{group['title']} ({len(group['items'])}).** "
                      + " · ".join(f"**{item[code]}** {item['en']}" for item in group["items"])]
            if group.get("note"):
                lines.append(f"  {group['note']}")
        notes = [word for word in unit["words"] if word.get("note")]
        if notes:
            lines += ["", "Notes for the Words box:"]
            lines += [f"- **{word[code]}**: {word['note']}" for word in notes]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.stdout.write(outline(check_course.load(sys.argv[1])))
