#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pint==0.24.4", "simplemma==2.0.0"]
# ///
"""The checks of Learning Physics, every unit, every run: Book 1 unless --book 2 or 3. No model unless --blind.

    uv run learning/courses/physics-1/tools/check.py                    # every written unit
    uv run learning/courses/physics-1/tools/check.py --unit u03-falling
    uv run learning/courses/physics-1/tools/check.py --blind            # + the local blind reader on concept questions

What it checks (LEARNING_BOOKS_SESSION_BRIEF.md §5; LEARN_PHYSICS_BOOK.md):
 1. Computed. Every calc works, in the unit it claims, keeping no more figures than its data (qty.py). Every
    number the chapter prints is one the code worked, a given, a constant, a small count (20 or less), a power of
    ten, or a number the unit lists in `plain` with its reason.
 2. Taught before used. No term a later unit teaches appears earlier (`terms`); no symbol or unit before the unit
    that explains it (`notation`). An idea `needs` only ideas of its own or an earlier unit, with no loops.
 3. Story. Every "Read around this" quote is found, word for word, in the text of his chapter (read through the
    tunnel into tools/.cache/history/; fill it with storymaker.py fetch). Nothing links to a volume with no chapters.
    A unit whose story none of his volumes tells says so in `noHistory`, and points at Wikipedia articles instead.
 4. Concept. Every concept question names its common wrong idea as one of its options. --blind: the local blind
    reader (learning/local-checks.json, another model family, free) answers each concept question without the
    key; a disagreement is a dispute, fixed in the course file or accepted in reader-accepted.json with a reason.
 5. Shape. Four distinct options and one key per question; seven day cards with no streak or guilt lines; every
    figure drawn; each idea checked by at least one question and quoted from its own chapter; 1,500 to 2,200
    words of teaching (the chapter without its quiz and answers).
"""
import argparse
import hashlib
import json
import os
import pathlib
import re
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build  # noqa: E402
import qty    # noqa: E402

LEARNING = build.LEARNING
HISTORY_CACHE = HERE / ".cache" / "history"
SHARED_CACHE = LEARNING / "tools" / ".cache"
BLIND_CACHE = SHARED_CACHE / f"blind-{build.COURSE_ID}.json"
LOCK = SHARED_CACHE / "reader.lock"
ACCEPTED = build.COURSE_DIR / "reader-accepted.json"

NUMBER = re.compile(r"(?<![\w.\-−/])[−-]?\d[\d,]*(?:\.\d+)?(?:\s?×\s?10[⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+)?")
GUILT = re.compile(r"\b(streak|don't break|you missed|missed day|behind schedule|catch up)\b", re.I)
WORDS_MIN, WORDS_MAX = 1500, 2200


def norm(text):
    return re.sub(r"\s+", " ", text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')).strip()


def section(text, heading):
    """The text of one ## section."""
    m = re.search(rf"^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1) if m else ""


def without(text, *headings):
    for h in headings:
        text = re.sub(rf"^## {re.escape(h)}\n.*?(?=^## |\Z)", "", text, flags=re.M | re.S)
    return text


def teaching_words(text):
    return len(without(text, "Check yourself", "Answers").split())


def registered_numbers(calc, unit):
    values = []
    for v in calc.env.values():
        try:
            values.append(qty.number_value(v.shown))
        except ValueError:
            pass
    for key in unit.get("plain", {}):
        values.append(qty.number_value(key))
    return values


def is_power_of_ten(x):
    return x > 0 and abs(round(__import__("math").log10(x)) - __import__("math").log10(x)) < 1e-12


def audit_numbers(text, calc, unit, made=None):
    """Every number printed must come from the code, or be a count, a power of ten, or a listed plain number."""
    problems = []
    worked_options = [o for q in (made or {}).get("questions", []) if q["kind"] == "procedure" for o in q["options"]]
    body = without(text, "Read around this")
    body = "\n".join(l for l in body.splitlines() if not l.startswith(("![", "<!--", "# Unit")))
    known = registered_numbers(calc, unit)
    for o in worked_options:      # a computed question's wrong options are worked by code too (qty.Calc.slip)
        m = NUMBER.search(o)
        if m:
            known.append(qty.number_value(m.group(0).rstrip(",")))
    for m in NUMBER.finditer(body):
        raw = m.group(0).rstrip(",")
        try:
            x = qty.number_value(raw)
        except ValueError:
            continue
        if float(x).is_integer() and 0 <= abs(x) <= 20:
            continue
        if float(x).is_integer() and re.search(r"[Uu]nits? (?:\d+(?:, | to | and ))*$", body[max(0, m.start() - 24):m.start()]):
            continue      # a unit's number ("unit 21"): Books 2 and 3 count on from Book 1
        if is_power_of_ten(abs(x)):
            continue
        if any(abs(x - k) <= 1e-9 * max(1.0, abs(k)) for k in known):
            continue
        start = max(0, m.start() - 40)
        problems.append(f"{unit['id']}: the number {raw} is not one the code worked: …{body[start:m.end() + 20].strip()}…")
    return problems


def history_text(course, volume_key, position):
    v = build.volume_of(course, volume_key)
    for c in v["chapters"]:
        if c["position"] == position:
            path = HISTORY_CACHE / f"{c['id']}.txt"
            return c, (path.read_text() if path.exists() else None)
    return None, None


def check_unit(course, unit, made, calc, later_terms, notation, unit_index):
    problems = list(calc.problems)
    uid = unit["id"]
    text = made["chapter"]
    teach = text.replace(qty.fill(unit.get("next", ""), calc, uid), "") if unit.get("next") else text
    flat = norm(text)

    # 1. computed
    problems += audit_numbers(text, calc, unit, made)

    # 2. taught before used
    plain = norm(without(teach, "Read around this")).lower()
    for term, owner in later_terms:
        if re.search(rf"(?<![\w-]){re.escape(term.lower())}(s|es)?(?![\w-])", plain):
            problems.append(f"{uid}: uses '{term}', which unit {owner} teaches")
    for sym, owner in notation.items():
        pattern = rf"(?<![A-Za-z]){re.escape(sym)}(?![A-Za-z])" if sym.isalpha() else re.escape(sym)
        if unit_index.get(owner, 99) > unit["order"] and re.search(pattern, without(teach, "Read around this")):
            problems.append(f"{uid}: uses the notation '{sym}', which {owner} explains")
    for unit_sym, owner in course.get("unitSymbols", {}).items():
        if unit_index.get(owner, 99) > unit["order"] and re.search(rf"\d {re.escape(unit_sym)}(?![\w/])", without(teach, "Read around this")):
            problems.append(f"{uid}: prints the unit {unit_sym}, which {owner} introduces")

    # 3. story
    for r in unit.get("readAround", []):
        if r["volume"] == "heat":
            problems.append(f"{uid}: links to the heat volume, which has no chapters")
            continue
        chapter, htext = history_text(course, r["volume"], r["position"])
        if chapter is None:
            problems.append(f"{uid}: no chapter {r['position']} in volume {r['volume']}")
            continue
        if chapter["title"] != r["chapter"]:
            problems.append(f"{uid}: chapter {r['position']} of {r['volume']} is '{chapter['title']}', not '{r['chapter']}'")
        if htext is None:
            problems.append(f"{uid}: chapter '{r['chapter']}' is not in the cache: run storymaker.py fetch")
        elif norm(r["quote"]) not in norm(htext):
            problems.append(f"{uid}: the quote is not in '{r['chapter']}': {r['quote'][:80]}")
    for fact in unit.get("facts", []):
        # a fact in Today that his book already sourced: its quote must be in his chapter
        chapter, htext = history_text(course, fact["volume"], fact["position"])
        if htext is None or norm(fact["quote"]) not in norm(htext):
            problems.append(f"{uid}: fact not found in {fact['volume']} chapter {fact['position']}: {fact['quote'][:70]}")
    if not unit.get("readAround"):
        if not unit.get("noHistory"):
            problems.append(f"{uid}: no Read around this (link his history, or say in noHistory why none of it fits)")
        elif not any(a.get("about") for a in unit.get("articles", [])):
            problems.append(f"{uid}: no history fits, so Read around this needs an article with an 'about'")

    # 4 and 5. the quiz
    ideas = {i["id"] for i in unit["ideas"]}
    for q in made["questions"]:
        qid = f"{uid} {q['id']}"
        if len(q["options"]) != 4 or len(set(q["options"])) != 4:
            problems.append(f"{qid}: needs four distinct options: {q['options']}")
        if q["options"].count(q["key"]) != 1:
            problems.append(f"{qid}: the key '{q['key']}' is not exactly one of the options")
        if q["concept"] not in ideas:
            problems.append(f"{qid}: concept '{q['concept']}' is not one of this unit's ideas")
        if q["kind"] == "concept":
            if not q["wrong"] or q["wrong"]["option"] not in q["options"]:
                problems.append(f"{qid}: a concept question names its common wrong idea as one of its options")
            elif q["wrong"]["option"] == q["key"]:
                problems.append(f"{qid}: the named wrong idea is the key")
        if q["quote"] and norm(q["quote"]) not in flat:
            problems.append(f"{qid}: its quote is not in the chapter: {q['quote'][:70]}")
        if q["kind"] == "procedure" and len(q["slips"]) != 3:
            problems.append(f"{qid}: a computed question needs three slips that give three different wrong answers")
    if not unit.get("predict"):
        problems.append(f"{uid}: no prediction")
    else:
        ask, first_working = qty.fill(unit["predict"]["ask"], calc, uid), text.find("\n> ")
        if first_working != -1 and text.find(ask) > first_working:
            problems.append(f"{uid}: a worked line comes before the prediction; predict first")

    # days
    days = made["days"]
    if [d["day"] for d in days] != list(range(1, 8)):
        problems.append(f"{uid}: needs seven day cards, days 1 to 7")
    for d in days:
        for k in ("new", "review", "do"):
            if not d.get(k):
                problems.append(f"{uid}: day {d['day']} has no '{k}'")
        if GUILT.search(json.dumps(d)):
            problems.append(f"{uid}: day {d['day']} has a streak or guilt line")

    # ideas
    for idea in unit["ideas"]:
        if not re.fullmatch(rf"u{unit['order']:02d}\.[a-z0-9-]+", idea["id"]):
            problems.append(f"{uid}: idea id '{idea['id']}' is not u{unit['order']:02d}.slug")
        if idea["kind"] not in ("fact", "procedure", "concept", "story", "skill"):
            problems.append(f"{uid}: idea {idea['id']} has kind '{idea['kind']}'")
        if norm(idea["quote"]) not in flat:
            problems.append(f"{uid}: idea {idea['id']}'s quote is not in the chapter: {idea['quote'][:70]}")
        if not any(q["concept"] == idea["id"] for q in made["questions"]):
            problems.append(f"{uid}: idea {idea['id']} has no question that checks it")

    # figures, assumes, words
    used = {b.get("figure") for b in unit["body"]}
    for w in unit.get("worked", {}).values():
        used |= {l.get("figure") for l in w["lines"]}
    for fid in unit.get("figures", {}):
        if fid not in used:
            problems.append(f"{uid}: figure {fid} is drawn but never placed")
        elif fid not in made["svgs"]:
            problems.append(f"{uid}: figure {fid} could not be drawn")
    placed = {b.get("worked") for b in unit["body"]}
    for wid in unit.get("worked", {}):
        if wid not in placed:
            problems.append(f"{uid}: worked example {wid} is written but never placed")
    if not unit.get("assumes"):
        problems.append(f"{uid}: 'assumes' is empty: say what it needs from maths, in plain words")
    words = teaching_words(text)
    if not WORDS_MIN <= words <= WORDS_MAX:
        problems.append(f"{uid}: {words} words of teaching, outside {WORDS_MIN} to {WORDS_MAX}")
    return problems, words


def check_course_wide(course):
    problems = []
    for name, c in course["constants"].items():
        if not c.get("source", {}).get("title") or not c["source"].get("url"):
            problems.append(f"constant {name}: needs a source with a title and a url")
    seen = {}
    order = {u["id"]: u["order"] for u in course.get("earlierUnits", []) + course["units"]}
    for u in course.get("earlierUnits", []):          # an earlier book's ideas are on the map already
        for idea in u.get("ideas", []):
            seen[idea["id"]] = (u["order"], [])
    for u in course["units"]:
        for idea in u.get("ideas", []):
            if idea["id"] in seen:
                problems.append(f"idea {idea['id']} is written twice")
            seen[idea["id"]] = (u["order"], idea.get("needs", []))
    for iid, (n, needs) in seen.items():
        for need in needs:
            if need not in seen:
                problems.append(f"idea {iid} needs '{need}', which is not on the map")
            elif seen[need][0] > n:
                problems.append(f"idea {iid} needs '{need}', which a later unit teaches")
    # no loops
    state = {}

    def visit(i, path):
        if state.get(i) == 1:
            problems.append("a loop in needs: " + " → ".join(path + [i]))
            return
        if state.get(i) == 2 or i not in seen:
            return
        state[i] = 1
        for need in seen[i][1]:
            visit(need, path + [i])
        state[i] = 2
    for i in seen:
        visit(i, [])
    for sym, owner in course.get("notation", {}).items():
        if owner not in order and len(course["units"]) >= 13:
            problems.append(f"notation '{sym}' names unit {owner}, which does not exist")
    return problems


# ── the blind reader ─────────────────────────────────────────────────────────

def blind_prompt(q):
    return ("A physics quiz question for an adult learner. Pick the one correct option, copied exactly.\n\n"
            f"Question: {q['ask']}\nOptions:\n" + "\n".join(f"- {o}" for o in q["options"])
            + '\n\nAnswer with JSON only: {"answer": "<the option>"}')


def take_lock():
    SHARED_CACHE.mkdir(parents=True, exist_ok=True)
    while True:
        try:
            LOCK.mkdir()
            return
        except FileExistsError:
            if time.time() - LOCK.stat().st_mtime > 3 * 3600:
                print("the reader lock is older than three hours: removing it as stale")
                LOCK.rmdir()
                continue
            print("another session holds the local reader: waiting a minute")
            time.sleep(60)


def blind(course, made_all, only):
    sys.path.insert(0, str(LEARNING / "tools"))
    import check_spanish   # noqa: E402  (its _ask: the configured reader, three different tries)
    reader = check_spanish.CONFIG["blindReader"]
    if reader["family"] == check_spanish.CONFIG["writerFamily"]:
        sys.exit("learning/local-checks.json: the blind reader must not be the writer's model family")
    cache = json.loads(BLIND_CACHE.read_text()) if BLIND_CACHE.exists() else {}
    accepted = {(a["question"], a["key"]): a["why"] for a in json.loads(ACCEPTED.read_text())["accepted"]} if ACCEPTED.exists() else {}
    disputes, asked, agreed, listed = [], 0, 0, []
    take_lock()
    try:
        for unit in course["units"]:
            if unit["id"] not in made_all or (only and unit["id"] != only):
                continue
            for q in made_all[unit["id"]]["questions"]:
                if q["kind"] != "concept":
                    continue
                prompt = blind_prompt(q)
                key = hashlib.sha1(f"{reader['model']}|{prompt}".encode()).hexdigest()
                if key not in cache:
                    try:
                        answer = check_spanish._ask(prompt, {"type": "object", "required": ["answer"],
                                                             "properties": {"answer": {"type": "string", "enum": q["options"]}}})
                    except check_spanish.ReaderSilent as silent:
                        disputes.append(f"{unit['id']} {q['id']}: the reader gave no answer in three tries ({silent})")
                        continue
                    asked += 1
                    fresh = json.loads(BLIND_CACHE.read_text()) if BLIND_CACHE.exists() else {}
                    cache = {**fresh, **cache, key: {"answer": answer["answer"], "think": answer.get("think"),
                                                     "unit": unit["id"], "q": q["id"], "model": reader["model"]}}
                    BLIND_CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=1))
                got = cache[key]["answer"]
                if got == q["key"]:
                    agreed += 1
                elif (q["ask"], q["key"]) in accepted:
                    listed.append(f"{unit['id']} {q['id']}: reader chose '{got}'; accepted: {accepted[(q['ask'], q['key'])]}")
                else:
                    note = " (answered without thinking)" if cache[key].get("think") is False else ""
                    disputes.append(f"{unit['id']} {q['id']}: the reader chose '{got}', not the key '{q['key']}'{note}")
    finally:
        LOCK.rmdir()
    return disputes, listed, asked, agreed


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--unit")
    parser.add_argument("--blind", action="store_true")
    parser.add_argument("--book", type=int, default=build.BOOK)
    args = parser.parse_args()
    course = build.load_course()
    written = [u for u in course["units"] if u.get("status") != "outline"]
    unit_index = {u["id"]: u["order"] for u in course.get("earlierUnits", []) + course["units"]}
    terms = [(t, u["order"], u["id"]) for u in written for t in u.get("terms", [])]
    problems = check_course_wide(course)
    made_all, total_words, counts = {}, 0, {"calcs": 0, "questions": 0, "computed": 0, "figures": 0}
    for unit in written:
        made, calc = build.build_unit(course, unit, write=False)
        made_all[unit["id"]] = made
        if args.unit and unit["id"] != args.unit:
            continue
        later = [(t, oid) for t, order, oid in terms if order > unit["order"]]
        found, words = check_unit(course, unit, made, calc, later, course.get("notation", {}), unit_index)
        problems += found
        total_words += words
        counts["calcs"] += len(unit.get("calc", []))
        counts["questions"] += len(made["questions"])
        counts["computed"] += sum(q["kind"] == "procedure" for q in made["questions"])
        counts["figures"] += len(made["svgs"])
        print(f"{unit['id']}: {words} words of teaching, {len(unit.get('calc', []))} calcs, "
              f"{len(made['questions'])} questions, {len(made['svgs'])} figures, {len(found)} problems")
    print(f"\n{len(written)} units written; {counts['calcs']} quantities worked by code, "
          f"{counts['computed']} of {counts['questions']} questions computed, {counts['figures']} figures, "
          f"{total_words} words of teaching")
    if args.blind:
        disputes, listed, asked, agreed = blind(course, made_all, args.unit)
        print(f"blind reader: {agreed} agreed, {len(disputes)} disputed, {len(listed)} accepted ({asked} asked this run)")
        for line in listed:
            print("  accepted:", line)
        problems += disputes
    for p in problems:
        print("  problem:", p)
    print(f"{len(problems)} problems")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
