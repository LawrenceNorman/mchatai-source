#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["simplemma==2.0.0"]
# ///
"""Make a subject's Learning Guide files from its course (Phase LG, mchatai_macOS/docs/LEARNING_GUIDES_PLAN.md §6).

    uv run learning/tools/make_guide.py spanish-1

Writes into learning/guides/<subject>/ (made files: never edit them, edit the course file and run this again):
  guide.json      the map: every idea, its kind, what it needs first, where it is taught, what checks it
  materials.json  what exists on the subject, tagged to the ideas it teaches, practises or tests
  program.json    the daily program: each unit's seven day cards in words, with the material each one opens
and puts the guide in learning/guides/index.json, the list of guides the apps offer. A guide is offered only
once this tool has made it: a folder under learning/guides/ that is still being written is not in the list.

The subject is the first word of the course id (spanish-1 → spanish, french-1 → french). A language course (schema
mchatai.course/1) in any language of learning/languages/ is read. The other learning books write their own map, materials list and day cards
(mchatai_macOS/docs/LEARNING_BOOKS_SESSION_BRIEF.md); their program comes from those files in a later pass.

Then check it:  python3 learning/tools/check_guide.py spanish
"""
import argparse
import json
import pathlib
import re
import sys
import unicodedata

import build_unit
import check_course
import language

ROOT = pathlib.Path(__file__).resolve().parents[2]
GUIDES = ROOT / "learning" / "guides"
READING_WORDS_A_MINUTE = 180


def slug(text, limit=48):
    """A lowercase ASCII id part: 'el café' → 'el-cafe'."""
    text = text.replace("œ", "oe").replace("æ", "ae")
    plain = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", plain.lower()).strip("-")[:limit].strip("-")


def squeeze(text):
    return re.sub(r"\s+", " ", text).strip()


def first_sentence(text):
    paragraph = squeeze(text.split("\n\n")[0])
    match = re.match(r"(.+?[.!?])(\s|$)", paragraph)
    return match.group(1) if match else paragraph


def quote_in(chapter, *candidates):
    """The first candidate that is in the chapter word for word. A map never cites a line the book lacks."""
    flat = squeeze(chapter)
    for text in candidates:
        if text and squeeze(text) in flat:
            return squeeze(text)
    raise SystemExit(f"none of these is in the chapter: {candidates!r}")


def language_guide(course, units_dir):
    """A mchatai.course/1 course → (guide, materials, program). Words are facts, the unit's grammar idea is a
    procedure, the lines to say and the scene to follow are skills."""
    subject = course["id"].split("-")[0]
    code = course["teaches"]
    concept = language.get(code).data["articleConcept"]
    source = f"learning/courses/{course['id']}/units"
    library = f"{course['id']}-{course['teaches']}-{course['from']}"     # the audiobook's Library item
    voice = course.get("variety") or course["teaches"]                    # the language a card's `hear` lines are said in
    ideas, materials, program_units = [], [], []
    by_key = {}             # what a quiz question's `concept` holds → the idea it tests
    articles = min(build_unit.article_units(course), default=None)

    for unit in course["units"]:
        n, uid = unit["order"], unit["id"]
        p = f"u{n:02d}"
        chapter = (units_dir / uid / "chapter.md").read_text(encoding="utf-8")
        quiz = json.loads((units_dir / uid / "quiz.json").read_text(encoding="utf-8"))
        persona = json.loads((units_dir / uid / "touchlanguage-persona.json").read_text(encoding="utf-8"))
        taken = set()

        def add(tail, kind, title, can_do, needs, quote, keys=()):
            ident, k = f"{p}.{tail}", 2
            while ident in taken:
                ident, k = f"{p}.{tail}-{k}", k + 1
            taken.add(ident)
            idea = {"id": ident, "kind": kind, "title": title, "canDo": can_do, "needs": needs,
                    "taughtIn": [{"book": course["id"], "chapter": uid, "quote": quote}], "checks": []}
            keys = [key for key in keys if key != ident]
            if keys:
                idea["alsoRecordedAs"] = keys
            for key in keys:
                if key in by_key:
                    raise SystemExit(f"{uid}: {key!r} would be recorded for two ideas ({by_key[key]['id']} and {ident})")
                by_key[key] = idea
            ideas.append(idea)
            return ident

        how = unit["chapter"]["howItWorks"]
        can_do = unit["canDo"] if isinstance(unit["canDo"], str) else "; ".join(unit["canDo"])   # three short lines → one
        the_idea = add("idea", "skill" if n == 0 else "procedure", unit["idea"], can_do,
                       [f"u{n - 1:02d}.idea"] if n else [],
                       quote_in(chapter, first_sentence(how if isinstance(how, str) else " ".join(how)), unit["title"][code]),
                       [concept] if n == articles else [])
        unit_ideas = [the_idea]
        for word in unit["words"]:
            unit_ideas.append(add(slug(word[code]), "fact", word[code], f"Know what it means: {word['en']}", [],
                                  quote_in(chapter, check_course.printed(word[code]), word[code]), [word[code]]))
        recited = unit.get("set")
        if recited:
            unit_ideas.append(add(f"set-{slug(recited['id'])}", "fact", recited["title"], f"Recite them in order: {recited['title'].lower()}",
                                  [], quote_in(chapter, recited["items"][0][code], recited["title"])))
        said = []
        for line in unit["sayIt"]:
            said.append(add(f"say-{slug(line[code], 40)}", "skill", line[code], f"Say it out loud: {line['en']}",
                            [the_idea], quote_in(chapter, line[code]), [line[code]]))
        asked = [q["concept"] for q in quiz["questions"] if q["tags"][-1] == "dialogue"]
        scene = add("scene", "skill", f"The scene: {unit['title']['en']}", "Follow the scene by ear, with the page closed",
                    [the_idea], quote_in(chapter, unit["dialogue"][0][code]),
                    [line for line in dict.fromkeys(asked) if line not in by_key])
        unit_ideas += said + [scene]

        for q in quiz["questions"]:
            idea = by_key.get(q["concept"])
            if not idea:
                raise SystemExit(f"{quiz['id']}/{q['id']}: its concept {q['concept']!r} is no idea on the map")
            idea["checks"].append(f"{quiz['id']}/{q['id']}")
        tested = [i["id"] for i in ideas if any(c.startswith(quiz["id"] + "/") for c in i["checks"])]

        def material(tail, kind, title, where, covers, role, minutes=None, extra=None):
            row = {"id": f"{p}.{tail}", "kind": kind, "title": title, "where": where, "covers": covers,
                   "role": role, "level": course["level"]}
            if minutes:
                row["minutes"] = minutes
            if extra:
                row["x"] = extra
            materials.append(row)
            return row["id"]

        name = f"Unit {n} · {unit['title'][code]}"
        m = {
            "chapter": material("chapter", "book", f"{name}: the chapter", f"source:{source}/{uid}/chapter.md", unit_ideas,
                                "teaches", max(1, round(len(chapter.split()) / READING_WORDS_A_MINUTE))),
            "dialogue": material("audio-dialogue", "audio", f"{name}: the scene", f"library:{library}?chapter={3 * n + 1}",
                                 [scene, the_idea], "teaches"),
            "say": material("audio-say", "audio", f"{name}: say it out loud", f"library:{library}?chapter={3 * n + 2}", said, "practises"),
            "story": material("audio-story", "audio", f"{name}: the story, {unit['story']['title'][code]}",
                              f"library:{library}?chapter={3 * n + 3}", [the_idea], "practises"),
            "quiz": material("quiz", "quiz", f"{name}: the quiz", f"source:{source}/{uid}/quiz.json", tested, "tests",
                             max(1, round(len(quiz["questions"]) / 2)), {"set": quiz["id"]}),
            "tutor": material("tutor", "tutor", f"{name}: speak with {persona['name']}", f"tutor:{persona['id']}", said,
                              "practises", extra={"file": f"{source}/{uid}/touchlanguage-persona.json"}),
        }

        days = []
        for day in unit["days"]:
            what, review, say = build_unit.week_words(day)
            new = day.get("new") or {}
            opens = {"listen": m["story"] if new.get("part") == "story" else m["dialogue"], "read": m["chapter"],
                     "quiz": m["quiz"], "chat": m["tutor"]}.get(new.get("kind"))
            card = {"day": day["day"], "new": {"text": what, "material": opens} if new else None, "review": None, "do": None}
            # The card's own words (course.json `new.card`): a sentence that stands without the chapter, the short
            # thing itself as `lines`, and `hear`, said aloud at one press in the language taught. The chapter's
            # "Your week" table keeps the plain words.
            words = new.get("card") or {}
            if words.get("text"):
                card["new"]["text"] = words["text"]
            if words.get("lines"):
                card["new"]["lines"] = words["lines"]
            if words.get("hear"):
                card["new"]["hear"] = {"lang": voice, "lines": words["hear"]}
            if day.get("review"):
                card["review"] = {"mode": day["review"], "text": review}
                if day["review"] == "unitCheck":
                    card["review"]["material"] = m["quiz"]
            if day.get("say") or day.get("mission") or day.get("note"):
                do = {"text": " · ".join(x for x in ("Say these out loud" if day.get("say") else "",
                                                      build_unit.MISSION_NAMES.get(day.get("mission"), ""),
                                                      day.get("note", "")) if x)}
                if day.get("say"):
                    do["lines"] = day["say"]
                    do["hear"] = {"lang": voice, "lines": day["say"]}
                if day.get("mission"):
                    do["mission"] = day["mission"]
                    do["material"] = m["tutor"]
                card["do"] = do
            days.append(card)
        program_units.append({"id": uid, "order": n, "title": unit["title"][code], "subtitle": unit["title"]["en"],
                              "canDo": can_do, "idea": the_idea, "quizSet": quiz["id"], "days": days})

    head = {"id": subject, "course": course["id"], "title": course["title"]}
    made = f"Made from learning/courses/{course['id']}/course.json by learning/tools/make_guide.py. Do not edit."
    return ({"_comment": made, "schema": "mchatai.guide/1", **head, "ideas": ideas},
            {"_comment": made, "schema": "mchatai.materials/1", "guide": subject, "materials": materials},
            {"_comment": made, "schema": "mchatai.program/1", **head, "subtitle": course.get("subtitle", ""),
             "level": course["level"], "units": program_units})


def index_with(path, program):
    """The list of guides on offer, with this guide's row made new. The other rows stay as they are."""
    rows = json.loads(path.read_text(encoding="utf-8"))["guides"] if path.exists() else []
    row = {"id": program["id"], "course": program["course"], "title": program["title"],
           "subtitle": program.get("subtitle", ""), "level": program.get("level", ""),
           "units": len(program["units"]), "days": sum(len(u["days"]) for u in program["units"])}
    rows = sorted([r for r in rows if r["id"] != row["id"]] + [row], key=lambda r: r["id"])
    return {"_comment": "The guides the apps offer. Each row is made by learning/tools/make_guide.py <course>. Do not edit.",
            "schema": "mchatai.guides/1", "guides": rows}


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    scratch = path.with_suffix(".tmp")
    scratch.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    scratch.replace(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("course", help="the course id, as in learning/courses/<id>/")
    args = parser.parse_args()
    folder = ROOT / "learning" / "courses" / args.course
    course = json.loads((folder / "course.json").read_text(encoding="utf-8"))
    if course.get("schema") != "mchatai.course/1":
        sys.exit(f"{args.course}: only a mchatai.course/1 course is read today, not {course.get('schema')!r}")
    guide, materials, program = language_guide(course, folder / "units")
    out = GUIDES / guide["id"]
    write(out / "guide.json", guide)
    write(out / "materials.json", materials)
    write(out / "program.json", program)
    write(GUIDES / "index.json", index_with(GUIDES / "index.json", program))
    kinds = {}
    for idea in guide["ideas"]:
        kinds[idea["kind"]] = kinds.get(idea["kind"], 0) + 1
    print(f"{guide['id']}: {len(guide['ideas'])} ideas ({', '.join(f'{v} {k}' for k, v in sorted(kinds.items()))}) · "
          f"{len(materials['materials'])} materials · {len(program['units'])} units, "
          f"{sum(len(u['days']) for u in program['units'])} day cards → {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
