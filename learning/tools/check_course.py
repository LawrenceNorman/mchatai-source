#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["simplemma==2.0.0"]
# ///
"""Check a course file: its shape, and the rules that hold a course's formats together.

    python3 learning/tools/check_course.py spanish-1            # exit 1 on any problem
    uv run  learning/tools/check_course.py spanish-1 --common   # also: how common the course's words are

The plain check needs nothing but Python. `--common` reads the frequency list named in `sources.json`
and needs `uv run`.

Rules beyond the schema (`learning/schemas/course.v1.schema.json`):
  - units are numbered 0, 1, 2 … with no gap, and every id is used once
  - a word belongs to one unit: the same printed word, or the same dictionary form, is never taught twice
  - a unit stays under the course's word cap, and its recited set under the set cap
  - a noun is listed with its article, a verb in its dictionary form
  - a form (soy, fui) names its verb, and that verb is taught as a whole somewhere in the course
  - every line a mission says the learner must say is one of the unit's say-it lines
  - a unit marked written or checked has every prose field
With --common: a word outside the 5,000 most common must be marked `"scene": true` (the story needs it).
A recited set is exempt: nobody drops diecisiete from the numbers because films rarely say it.
"""
import argparse
import collections
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SCHEMA = ROOT / "learning/schemas/course.v1.schema.json"
ARTICLES = ("el ", "la ", "los ", "las ")
PROSE_FIELDS = ("dialogue", "sayIt", "story", "days", "chapter")
OWN_DICTIONARY_FORM = ("noun", "verb", "adjective", "word")   # a phrase or a form does not claim one
RARE_AFTER = 5000
TYPES = {"object": dict, "array": list, "string": str, "integer": int, "boolean": bool}


def schema_problems(value, rule, schema, where="course"):
    """The part of JSON Schema this repo's course schema uses: enough to check shape with no dependency."""
    if "$ref" in rule:
        rule = schema["$defs"][rule["$ref"].rsplit("/", 1)[1]]
    if "const" in rule:
        return [] if value == rule["const"] else [f"{where}: must be {rule['const']!r}"]
    kind = rule.get("type")
    if kind and (not isinstance(value, TYPES[kind]) or (kind == "integer" and isinstance(value, bool))):
        return [f"{where}: must be a {kind}"]
    problems = []
    if "enum" in rule and value not in rule["enum"]:
        problems.append(f"{where}: {value!r} is not one of {', '.join(rule['enum'])}")
    if isinstance(value, str):
        if len(value) < rule.get("minLength", 0):
            problems.append(f"{where}: is empty")
        if "pattern" in rule and not re.search(rule["pattern"], value):
            problems.append(f"{where}: {value!r} does not match {rule['pattern']}")
    if isinstance(value, int) and not isinstance(value, bool) and value < rule.get("minimum", value):
        problems.append(f"{where}: {value} is below {rule['minimum']}")
    if isinstance(value, list):
        if len(value) < rule.get("minItems", 0):
            problems.append(f"{where}: needs at least {rule['minItems']}")
        for index, item in enumerate(value):
            problems += schema_problems(item, rule.get("items", {}), schema, f"{where}[{index}]")
    if isinstance(value, dict):
        known = rule.get("properties", {})
        for key in rule.get("required", []):
            if key not in value:
                problems.append(f"{where}: missing {key!r}")
        for key, item in value.items():
            if key in known:
                problems += schema_problems(item, known[key], schema, f"{where}.{key}")
            elif rule.get("additionalProperties") is False:
                problems.append(f"{where}: unknown field {key!r}")
    return problems


def printed(text):
    """A word or line as compared: lower case, without question and exclamation marks or the trailing …"""
    return " ".join(re.sub(r"[¿?¡!….,]", " ", text.lower()).split())


def dictionary_form(word):
    if word.get("lemma"):
        return word["lemma"].lower()
    form = printed(word["es"])
    if word.get("kind") == "noun":
        for article in ARTICLES:
            if form.startswith(article):
                return form[len(article):]
    return form


def taught(unit):
    """Everything a unit teaches, as word entries: its words, then its recited set."""
    items = [dict(item, kind="word") for item in unit.get("set", {}).get("items", [])]
    return unit.get("words", []) + items


def check(course):
    """Every problem in a course, as sentences. An empty list means the course holds together."""
    schema = json.loads(SCHEMA.read_text())
    problems = schema_problems(course, schema, schema)
    if problems:
        return problems          # the rules below assume the shape is right

    units = course["units"]
    limits = course["limits"]
    for index, unit in enumerate(units):
        if unit["order"] != index:
            problems.append(f"{unit['id']}: order is {unit['order']}, expected {index} (0, 1, 2 … with no gap)")
    for unit_id, count in collections.Counter(unit["id"] for unit in units).items():
        if count > 1:
            problems.append(f"{unit_id}: this unit id is used {count} times")

    seen_printed, seen_form = {}, {}
    verbs = {dictionary_form(w) for unit in units for w in unit["words"] if w["kind"] == "verb"}
    for unit in units:
        name = unit["id"]
        if len(unit["words"]) > limits["wordsPerUnit"]:
            problems.append(f"{name}: {len(unit['words'])} words, over the cap of {limits['wordsPerUnit']}")
        set_size = len(unit.get("set", {}).get("items", []))
        if set_size > limits["setItemsPerUnit"]:
            problems.append(f"{name}: its set has {set_size} items, over the cap of {limits['setItemsPerUnit']}")

        for word in taught(unit):
            es, kind = word["es"], word["kind"]
            for text in [es] + word.get("also", []):
                first = seen_printed.setdefault(printed(text), name)
                if first != name:
                    problems.append(f"{name}: '{text}' is already taught in {first}")
                elif [printed(w["es"]) for w in taught(unit)].count(printed(text)) > 1:
                    problems.append(f"{name}: '{text}' is listed twice")
            if kind in OWN_DICTIONARY_FORM:
                first = seen_form.setdefault(dictionary_form(word), name)
                if first != name:
                    problems.append(f"{name}: '{es}' has the dictionary form '{dictionary_form(word)}', "
                                    f"already taught in {first}")
            if kind == "noun" and not printed(es).startswith(ARTICLES):
                problems.append(f"{name}: the noun '{es}' is listed without el or la")
            if kind == "verb" and not re.search(r"(ar|er|ir)(se)?$", printed(es)):
                problems.append(f"{name}: the verb '{es}' is not in its dictionary form")
            if kind == "form":
                if not word.get("of"):
                    problems.append(f"{name}: the form '{es}' does not name its verb (`of`)")
                elif word["of"] not in verbs:
                    problems.append(f"{name}: the form '{es}' belongs to '{word['of']}', "
                                    f"which no unit teaches as a verb")
            elif "of" in word:
                problems.append(f"{name}: '{es}' has `of` but is not a form")

        say_it = {printed(line["es"]) for line in unit.get("sayIt", [])}
        spoken = say_it | {printed(line["es"]) for line in unit.get("dialogue", []) + unit.get("story", {}).get("sentences", [])}
        for day in unit.get("days", []):
            for line in day.get("say", []):
                if printed(line) not in spoken:
                    problems.append(f"{name}: day {day.get('day')} asks the learner to say '{line}', "
                                    f"which is not a say-it, dialogue or story line")
        for line in unit["mission"].get("mustSay", []):
            if printed(line) not in say_it:
                problems.append(f"{name}: the mission line '{line}' is not one of the unit's say-it lines")
        if unit["status"] != "outline":
            for field in PROSE_FIELDS:
                if not unit.get(field):
                    problems.append(f"{name}: marked {unit['status']} but has no {field}")
            if not unit["mission"].get("mustSay"):
                problems.append(f"{name}: marked {unit['status']} but its mission has no mustSay lines")
    # "listed twice" is found once per copy; say it once.
    return list(dict.fromkeys(problems))


def common_report(course):
    """How common the course's single words are, and which rare ones are not marked as scene words."""
    import spanish_words as sw
    bands = collections.Counter()
    rare, problems = [], []
    for unit in course["units"]:
        in_set = {printed(item["es"]) for item in unit.get("set", {}).get("items", [])}
        for word in taught(unit):
            form = dictionary_form(word)
            if word["kind"] not in OWN_DICTIONARY_FORM or " " in form:
                continue
            place = sw.rank(form)
            band = next((f"in the top {limit:,}" for limit in (500, 1000, 2000, RARE_AFTER)
                         if place and place <= limit), "rarer")
            bands[band] += 1
            if band == "rarer":
                rare.append(f"{word['es']} ({unit['id']}, {'rank ' + format(place, ',') if place else 'not in the list'})")
                if not word.get("scene") and printed(word["es"]) not in in_set:
                    problems.append(f"{unit['id']}: '{word['es']}' is outside the {RARE_AFTER:,} most common words "
                                    f"and is not marked \"scene\": true")
    total = sum(bands.values())
    print(f"\nHow common the {total} single words are (by dictionary form, in everyday speech):")
    running = 0
    for band in [f"in the top {limit:,}" for limit in (500, 1000, 2000, RARE_AFTER)] + ["rarer"]:
        running += bands[band]
        print(f"  {band:>16}: {bands[band]:>3}   (running total {running}, {running / total:.0%})")
    print("  rarer words: " + "; ".join(rare))
    return problems


def load(course):
    path = pathlib.Path(course)
    if not path.suffix:
        path = ROOT / "learning/courses" / course / "course.json"
    return json.loads(path.read_text())


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("course", help="a course id (spanish-1) or a path to a course.json")
    parser.add_argument("--common", action="store_true", help="report how common the words are (needs uv run)")
    args = parser.parse_args()

    course = load(args.course)
    problems = check(course)
    if not problems and args.common:
        problems += common_report(course)

    units = course.get("units", [])
    words = sum(len(unit.get("words", [])) for unit in units)
    in_sets = sum(len(unit.get("set", {}).get("items", [])) for unit in units)
    if not problems:
        print()
        for unit in units:
            extra = f" + {len(unit['set']['items'])} in a set" if unit.get("set") else ""
            print(f"  {unit['order']:>2}  {unit['title']['es']:26} {len(unit['words']):>3} words{extra}")
    for problem in problems:
        print("PROBLEM  " + problem)
    print(f"\n{len(units)} units · {words} words + {in_sets} in recited sets = {words + in_sets} · "
          f"{len(problems)} problems")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
