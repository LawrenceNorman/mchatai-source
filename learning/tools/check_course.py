#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["simplemma==2.0.0"]
# ///
"""Check a course file: its shape, and the rules that hold a course's formats together. A course of any language
in learning/languages/ is read: every pair in it carries the course's two codes (`teaches` and `from`).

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
A course in another language than Spanish is also asked for: its cover and region, a gender on a noun whose
article hides it (l', les), grammar keys and forms of "you" its language has, and voices that are installed.
With --common: a word outside the 5,000 most common must be marked `"scene": true` (the story needs it).
A recited set is exempt: nobody drops diecisiete from the numbers because films rarely say it.
"""
import argparse
import collections
import json
import pathlib
import re
import shutil
import subprocess
import sys

import language

ROOT = pathlib.Path(__file__).resolve().parents[2]
SCHEMA = ROOT / "learning/schemas/course.v1.schema.json"
ARTICLES = ("el ", "la ", "los ", "las ")      # Spanish's; another language's are in learning/languages/
PROSE_FIELDS = ("dialogue", "sayIt", "story", "days", "chapter")
OWN_DICTIONARY_FORM = ("noun", "verb", "adjective", "word")   # a phrase or a form does not claim one
RARE_AFTER = 5000
TYPES = {"object": dict, "array": list, "string": str, "integer": int, "boolean": bool}


def schema_problems(value, rule, schema, where="course", codes=("es", "en")):
    """The part of JSON Schema this repo's course schema uses: enough to check shape with no dependency."""
    if "$ref" in rule:
        rule = schema["$defs"][rule["$ref"].rsplit("/", 1)[1]]
    if "const" in rule:
        return [] if value == rule["const"] else [f"{where}: must be {rule['const']!r}"]
    kind = rule.get("type")
    if kind and (not isinstance(value, TYPES[kind]) or (kind == "integer" and isinstance(value, bool))):
        return [f"{where}: must be a {kind}"]
    problems = []
    if rule.get("x-languagePair"):      # the course's two codes, and no other language's
        pair = {code: {"type": "string", "minLength": 1} for code in codes}
        rule = {**rule, "required": [*codes, *(k for k in rule.get("required", []) if k not in codes)],
                "properties": {**pair, **rule.get("properties", {})}}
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
            problems += schema_problems(item, rule.get("items", {}), schema, f"{where}[{index}]", codes)
    if isinstance(value, dict):
        known = {key: sub for key, sub in rule.get("properties", {}).items()
                 if codes[0] in sub.get("x-languages", [codes[0]])}
        for key in rule.get("required", []):
            if key not in value:
                problems.append(f"{where}: missing {key!r}")
        for key, item in value.items():
            if key in known:
                problems += schema_problems(item, known[key], schema, f"{where}.{key}", codes)
            elif isinstance(rule.get("additionalProperties"), dict):
                problems += schema_problems(item, rule["additionalProperties"], schema, f"{where}.{key}", codes)
            elif rule.get("additionalProperties") is False:
                problems.append(f"{where}: unknown field {key!r}")
    return problems


def printed(text):
    """A word or line as compared: lower case, without question and exclamation marks or the trailing …"""
    return " ".join(re.sub(r"[¿?¡!….,;:«»]", " ", text.lower().replace("\u2019", "'")).split())


def dictionary_form(word, code="es"):
    if word.get("lemma"):
        return word["lemma"].lower()
    form = printed(word[code])
    if word.get("kind") == "noun":
        for article in ARTICLES if code == "es" else language.get(code).articles:
            prefix = article if article.endswith(("'", " ")) else article + " "
            if form.startswith(prefix):
                return form[len(prefix):]
    return form


def taught(unit):
    """Everything a unit teaches, as word entries: its words, then its recited set."""
    items = [dict(item, kind="word") for item in unit.get("set", {}).get("items", [])]
    return unit.get("words", []) + items


def check(course):
    """Every problem in a course, as sentences. An empty list means the course holds together."""
    schema = json.loads(SCHEMA.read_text())
    code, origin = (course.get("teaches"), course.get("from")) if isinstance(course, dict) else (None, None)
    if not (language.DATA / f"{code}.json").exists():
        have = ", ".join(sorted(p.stem for p in language.DATA.glob("*.json")))
        return [f"course.teaches: {code!r} is no language in learning/languages/ ({have})"]
    if origin != "en":
        return [f"course.from: {origin!r}; the tools write courses for English speakers (\"en\")"]
    lang = language.get(code)
    problems = schema_problems(course, schema, schema, codes=(code, origin))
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
    verbs = {dictionary_form(w, code) for unit in units for w in unit["words"] if w["kind"] == "verb"}
    for unit in units:
        name = unit["id"]
        if len(unit["words"]) > limits["wordsPerUnit"]:
            problems.append(f"{name}: {len(unit['words'])} words, over the cap of {limits['wordsPerUnit']}")
        set_size = len(unit.get("set", {}).get("items", []))
        if set_size > limits["setItemsPerUnit"]:
            problems.append(f"{name}: its set has {set_size} items, over the cap of {limits['setItemsPerUnit']}")

        for word in taught(unit):
            es, kind = word[code], word["kind"]
            for text in [es] + word.get("also", []):
                first = seen_printed.setdefault(printed(text), name)
                if first != name:
                    problems.append(f"{name}: '{text}' is already taught in {first}")
                elif [printed(w[code]) for w in taught(unit)].count(printed(text)) > 1:
                    problems.append(f"{name}: '{text}' is listed twice")
            if kind in OWN_DICTIONARY_FORM:
                first = seen_form.setdefault(dictionary_form(word, code), name)
                if first != name:
                    problems.append(f"{name}: '{es}' has the dictionary form '{dictionary_form(word, code)}', "
                                    f"already taught in {first}")
            if code == "es":
                if kind == "noun" and not printed(es).startswith(ARTICLES):
                    problems.append(f"{name}: the noun '{es}' is listed without el or la")
            elif kind == "noun":
                prefixes = tuple(a if a.endswith("'") else a + " " for a in lang.articles)
                if not printed(es).startswith(prefixes):
                    problems.append(f"{name}: the noun '{es}' is listed without its article "
                                    f"({', '.join(lang.articles)})")
                else:
                    article = next(a for a, p in zip(lang.articles, prefixes) if printed(es).startswith(p))
                    if article in lang.data["genderHidden"] and "gender" not in word:
                        problems.append(f"{name}: '{es}': {article} hides the gender; give the word row "
                                        f"\"gender\": \"m\" or \"f\"")
            verb_form = printed(es) if code == "es" else lang.grammar.base(printed(es))
            if kind == "verb" and not re.search(lang.data["verbPattern"], verb_form):
                problems.append(f"{name}: the verb '{es}' is not in its dictionary form")
            if kind == "form":
                if not word.get("of"):
                    problems.append(f"{name}: the form '{es}' does not name its verb (`of`)")
                elif word["of"] not in verbs:
                    problems.append(f"{name}: the form '{es}' belongs to '{word['of']}', "
                                    f"which no unit teaches as a verb")
            elif "of" in word:
                problems.append(f"{name}: '{es}' has `of` but is not a form")

        say_it = {printed(line[code]) for line in unit.get("sayIt", [])}
        spoken = say_it | {printed(line[code]) for line in unit.get("dialogue", []) + unit.get("story", {}).get("sentences", [])}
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
    if code != "es":
        problems += language_problems(course, lang)
    # "listed twice" is found once per copy; say it once.
    return list(dict.fromkeys(problems))


def installed_voices():
    """{voice name: its locales} as macOS `say` has them, or None where there is no `say`. `say -v <a missing
    voice>` speaks in another voice without a word, so a name is checked here. `say` lists a voice as "Thomas" or
    as "Thomas (French (France))" depending on who asks, and takes either: both are known here. A bare name two
    languages share (Eddy, Shelley) is not, because say would pick one of them."""
    if not shutil.which("say"):
        return None
    listing = subprocess.run(["say", "-v", "?"], capture_output=True, text=True, check=True).stdout
    full, bare = {}, {}
    for line in listing.splitlines():
        match = re.match(r"(.+?)\s+([a-z]{2,3})[_-][A-Za-z0-9]+\s+#", line)
        if match:
            name, locale = match.group(1), match.group(2)
            full.setdefault(name, set()).add(locale)
            bare.setdefault(name.split(" (", 1)[0], set()).add(locale)
    return {**{name: locales for name, locales in bare.items() if len(locales) == 1}, **full}


def voice_names(course):
    """(where, voice name) for every macOS voice a course names: the book's, a unit's, a tutor's."""
    found = [(f"course.voices.{who}", spec["voice"]) for who, spec in course.get("voices", {}).items()
             if spec["provider"] == "apple"]
    for unit in course["units"]:
        found += [(f"{unit['id']}: audio.{who}", spec["voice"]) for who, spec in unit.get("audio", {}).items()
                  if spec["provider"] == "apple"]
        tutor = unit["mission"].get("tutor", {})
        if tutor.get("voiceName"):
            found.append((f"{unit['id']}: mission.tutor.voiceName", tutor["voiceName"]))
    return found


def language_problems(course, lang):
    """What a course in a language added after Spanish is also held to."""
    problems = []
    if not course["variety"].startswith(lang.code + "-"):
        problems.append(f"course.variety: '{course['variety']}' is not a variety of {lang.name}")
    for key in ("cover", "region"):
        if key not in course:
            problems.append(f"course: missing '{key}' (the {'audio cover' if key == 'cover' else 'tutor’s city'})")
    for person in course["story"]["people"]:
        if person.get("address") and person["address"] not in lang.data["address"]:
            problems.append(f"{person['id']}: address '{person['address']}' is not one of {', '.join(lang.data['address'])}")
    verbs = {lang.grammar.base(printed(w.get("of") or w[lang.code])) for unit in course["units"]
             for w in unit["words"] if w["kind"] == "verb" or w.get("of")}
    for unit in course["units"]:
        for key in unit.get("grammar", []):
            if not lang.grammar.valid_key(key, verbs):
                problems.append(f"{unit['id']}: '{key}' is no {lang.name} grammar key")
    voices = installed_voices()
    if voices is not None:
        for where, name in voice_names(course):
            if name not in voices:
                problems.append(f"{where}: '{name}' is not a voice in `say -v '?'` (write it as listed there, e.g. "
                                f"\"Shelley (French (France))\"); say would use another one")
            elif lang.code not in voices[name]:
                problems.append(f"{where}: '{name}' is not a {lang.name} voice")
    return problems


def common_report(course):
    """How common the course's single words are, and which rare ones are not marked as scene words."""
    code = course["teaches"]
    lang = language.get(code)
    bands = collections.Counter()
    rare, problems = [], []
    for unit in course["units"]:
        in_set = {printed(item[code]) for item in unit.get("set", {}).get("items", [])}
        for word in taught(unit):
            form = dictionary_form(word, code)
            if word["kind"] not in OWN_DICTIONARY_FORM or " " in form:
                continue
            place = lang.rank(form)
            band = next((f"in the top {limit:,}" for limit in (500, 1000, 2000, RARE_AFTER)
                         if place and place <= limit), "rarer")
            bands[band] += 1
            if band == "rarer":
                rare.append(f"{word[code]} ({unit['id']}, {'rank ' + format(place, ',') if place else 'not in the list'})")
                if not word.get("scene") and printed(word[code]) not in in_set:
                    problems.append(f"{unit['id']}: '{word[code]}' is outside the {RARE_AFTER:,} most common words "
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
            print(f"  {unit['order']:>2}  {unit['title'][course['teaches']]:26} {len(unit['words']):>3} words{extra}")
    for problem in problems:
        print("PROBLEM  " + problem)
    print(f"\n{len(units)} units · {words} words + {in_sets} in recited sets = {words + in_sets} · "
          f"{len(problems)} problems")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
