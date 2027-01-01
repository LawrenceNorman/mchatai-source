#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["simplemma==2.0.0"]
# ///
"""The checks of a learning book. None of them is the writer. The same tool sits in each of the nine books of
2026-12-30 and finds its own book from where it is.

    python3 learning/courses/<course id>/tools/check.py              # every check that needs no model
    python3 learning/courses/<course id>/tools/check.py --notes      # also word counts and the lines a person should read
    python3 learning/courses/<course id>/tools/check.py --unit u03   # only the units whose id starts so (while writing)
    uv run learning/courses/<course id>/tools/check.py --blind       # also the local blind reader, one run at a time
                                                                     # across sessions (learning/tools/.cache/reader.lock)

  worked    every line of arithmetic in a chapter's plain ``` blocks is recomputed (calc.py)
  answers   each "Your turn" answer with a `check` expression is recomputed, and its value is in its text
  keys      each procedure question's `compute` gives its key, and no other option
  quotes    each quote under "Where this comes from" and each finding's quote is in the saved extract of its source
            (sources/<key>.txt), and each idea's and question's quote is in the chapter
  taught    a glossary term is not used before the unit that teaches it (allowEarly lists reasons)
  shown     each figure a source is cited for (`shown`) is in that source's extract and in the chapter's own text
  dated     where the book says so (x.dated), a cited figure carries its year, in the cite and beside it in the text
  evidence  where the book says so (x.evidence), every unit places at least one finding: settled, promising, notShown
  gate      the book's own list of what it never asks the reader to do (x.gate), and the lines every book avoids:
            hype, a party or politician, a score, streak or guilt line
  does      every unit ends in one or two things the reader does, each with three to six points, never quizzed;
            where only a person can test it (x.untested) each says "tested": false
  says      unit 1 says what the book is not (x.unitOneSays: not advice, written for one country)
  lengths   the key is not the longest option too often: length must not give it away
  blind     the local reader (another model family) answers each concept and fact question without the key; a dispute
            is fixed, or accepted in reader-accepted.json with its reason
"""
import argparse
import datetime
import json
import pathlib
import re
import sys
import time

TOOLS = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import build  # noqa: E402
import calc  # noqa: E402

LEARNING = build.LEARNING
LOCK = LEARNING / "tools" / ".cache" / "reader.lock"
ACCEPTED = build.COURSE_DIR / "reader-accepted.json"
HYPE = re.compile(r"\b(proven to|guaranteed|trains? your brain|protects? your brain|boosts? (your )?immun\w+|adds? years|"
                  r"miracle|life-changing|game-changing|secret (to|of)|hack)\b", re.I)
PARTY = re.compile(r"\b(Democrats?|Republicans?(?! Form of Government)|GOP|Trump|Biden|Obama|Harris|Vance|left-wing|right-wing)\b")
GUILT = re.compile(r"\bstreaks?\b|you missed|you skipped|catch up|make up for|don't break|failed|falling behind|behind schedule", re.I)
POINTS = re.compile(r"\b(the (text|passage|chapter|worked example)|above|below)\b", re.I)
YEAR = re.compile(r"\b(1[6-9]\d\d|20\d\d)\b")


def norm(t):
    for a, b in (("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"'), ("\u00a0", " ")):
        t = t.replace(a, b)
    return re.sub(r"\s+", " ", t).strip()


def words(markdown):
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’.,%-]*", re.sub(r"<!--.*?-->|```.*?```", " ", markdown, flags=re.S)))


def compute(expression):
    return eval(expression, {"__builtins__": {}, **calc.helpers()})


def sentence_at(text, start, end):
    a = max(text.rfind(". ", 0, start), text.rfind("\n", 0, start)) + 1
    ends = [i for i in (text.find(". ", end), text.find("\n", end)) if i != -1]
    return text[a:min(ends) + 1 if ends else len(text)].strip()


class Report:
    def __init__(self):
        self.problems, self.notes, self.counts = [], [], {}

    def bad(self, where, message):
        self.problems.append(f"{where}: {message}")

    def count(self, key, n=1):
        self.counts[key] = self.counts.get(key, 0) + n


def extract(key):
    saved = build.COURSE_DIR / "sources" / f"{key}.txt"
    return norm(saved.read_text()) if saved.exists() else None


def check_unit(course, unit, chapter, before, report):
    where, s, x = unit["id"], unit["sections"], course.get("x", {})
    body = chapter[:chapter.index("## Where this comes from")]
    c = calc.Calc()
    for part in ("example", "idea", "worked", "yourTurn", "stand", "today"):
        c.markdown(s.get(part, ""), f"{where} {part}")
    report.count("worked lines recomputed", c.checked)
    report.problems += c.problems
    report.notes += [f"not computable: {u}" for u in c.unchecked]
    for a in unit["answers"]:
        if "check" not in a:
            report.notes.append(f"{where}: answer {a['n']} has no arithmetic, a person reads it")
            continue
        try:
            got = compute(a["check"])
        except Exception as e:
            report.bad(where, f"answer {a['n']}: its check does not run ({e})")
            continue
        report.count("answers recomputed")
        if not calc.matches(got, a["value"]) or a["value"] not in a["text"]:
            report.bad(where, f"answer {a['n']}: computed {got}, printed {a['value']}")
    if len(re.findall(r"^\d+\. ", s["yourTurn"], flags=re.M)) != len(unit["answers"]):
        report.bad(where, "the answers do not match the numbered problems of Your turn")
    # ideas
    own, skills = [], set()
    for i in unit["ideas"]:
        if not i["id"].startswith(f"u{unit['order']:02d}."):
            report.bad(where, f"idea {i['id']} is not named for its unit")
        if i["kind"] not in ("fact", "procedure", "concept", "story", "skill"):
            report.bad(where, f"idea {i['id']}: kind {i['kind']}")
        for n in i["needs"]:
            if n not in before and n not in own:
                report.bad(where, f"idea {i['id']} needs {n}, not taught before it")
        if norm(i["quote"]) not in norm(chapter):
            report.bad(where, f"idea {i['id']}: its quote is not in the chapter")
        own.append(i["id"])
        if i["kind"] == "skill":
            skills.add(i["id"])
    # what the unit ends in
    does = unit.get("does", [])
    if not 1 <= len(does) <= 2:
        report.bad(where, "a unit ends in one or two things the reader does (`does`)")
    for d in does:
        if d.get("kind") not in ("explain", "task") or not 3 <= len(d.get("points", [])) <= 6 or not d.get("heading") or not d.get("prompt"):
            report.bad(where, f"{d.get('id')}: a kind (explain or task), a heading, a prompt and three to six points")
        if x.get("untested") and d.get("kind") == "task" and d.get("tested") is not False:
            report.bad(where, f"{d.get('id')}: only a person can test it, so it says \"tested\": false")
        report.count("things the reader does")
    habit = unit.get("habit")
    if habit:
        report.count("habits")
        if not all(habit.get(k) for k in ("id", "does", "times", "every", "log")) or habit["every"] not in ("day", "week", "month"):
            report.bad(where, "the habit needs id, does, times, every (day, week or month) and log")
        elif not re.fullmatch(r"self|health:\w+|contacts:checkIn", habit["log"]):
            report.bad(where, f"habit log {habit['log']}")
    declared = {d.get("id") for d in does} | ({habit["id"]} if habit and habit.get("id") else set())
    if skills != declared:
        report.bad(where, f"the skill ideas {sorted(skills)} are not the things the unit ends in {sorted(declared)}")
    # questions
    tested = {q["concept"] for q in unit["quiz"]}
    for i in own:
        if i not in skills and i not in tested:
            report.bad(where, f"no question tests {i}")
    if not 5 <= len(unit["quiz"]) <= 10:
        report.bad(where, f"{len(unit['quiz'])} questions")
    seen = set()
    for q in unit["quiz"]:
        o = q["options"]
        if q["id"] in seen:
            report.bad(where, f"{q['id']} is used twice")
        seen.add(q["id"])
        if q["kind"] not in ("fact", "procedure", "concept"):
            report.bad(where, f"{q['id']}: kind {q['kind']}")
        if len(set(o)) != 4 or q["correctAnswer"] not in o:
            report.bad(where, f"{q['id']}: four different options with the key among them")
        if q["concept"] not in own and q["concept"] not in before:
            report.bad(where, f"{q['id']}: {q['concept']} is not an idea of the book so far")
        if q["concept"] in skills:
            report.bad(where, f"{q['id']}: it quizzes something the reader does")
        if norm(q["quote"]) not in norm(chapter):
            report.bad(where, f"{q['id']}: its quote is not in the chapter")
        if POINTS.search(q["question"]):
            report.bad(where, f"{q['id']}: it points at the text")
        if q["kind"] == "concept" and (q.get("wrongIdea") not in o or q.get("wrongIdea") == q["correctAnswer"]):
            report.bad(where, f"{q['id']}: no named wrong idea among the options")
        if q["kind"] == "procedure":
            try:
                got = compute(q["compute"])
            except Exception as e:
                report.bad(where, f"{q['id']}: its compute does not run ({e})")
                continue
            report.count("quiz keys recomputed")
            hits = [opt for opt in o if calc.matches(got, opt)]
            if hits != [q["correctAnswer"]]:
                report.bad(where, f"{q['id']}: computed {got}, options that match: {hits}")
    report.count("questions", len(unit["quiz"]))
    # sources
    if not unit["cites"]:
        report.bad(where, "no source under Where this comes from")
    for r in unit["cites"]:
        if r["source"] not in course["sources"]:
            report.bad(where, f"source {r['source']} is not in book.json")
            continue
        text = extract(r["source"])
        if text is None:
            report.bad(where, f"sources/{r['source']}.txt is missing")
            continue
        if r.get("quote"):
            report.count("source quotes found")
            if norm(r["quote"]) not in text:
                report.bad(where, f"quote not in sources/{r['source']}.txt: {r['quote'][:70]}")
        for figure in r.get("shown", []):
            report.count("source figures found")
            if figure not in text or figure not in body:
                report.bad(where, f"figure {figure} ({r['source']}) is not in " + ("the source" if figure not in text else "the chapter"))
            elif x.get("dated"):
                report.count("dated figures with their year")
                if not isinstance(r.get("year"), int):
                    report.bad(where, f"figure {figure} ({r['source']}): the cite has no year")
                elif not any(figure in p and YEAR.search(p) for p in body.split("\n\n")):
                    report.bad(where, f"figure {figure} ({r['source']}): no paragraph of the chapter gives it with a year")
        if not r.get("quote") and not r.get("shown"):
            report.bad(where, f"source {r['source']} has neither a quote nor a figure")
        for i in r["ideas"]:
            if i not in own:
                report.bad(where, f"source {r['source']} names {i}, not this unit's")
    # findings
    if x.get("evidence") and not unit["findings"]:
        report.bad(where, "no finding with its level (settled, promising or notShown)")
    for f in unit["findings"]:
        report.count(f"findings: {f.get('level')}")
        text = extract(f.get("source", ""))
        if f.get("level") not in build.LEVELS:
            report.bad(where, f"finding level {f.get('level')}")
        if f.get("source") not in course["sources"] or text is None:
            report.bad(where, f"finding source {f.get('source')} is not saved")
        elif norm(f.get("quote", "")) not in text or not f.get("quote"):
            report.bad(where, f"finding quote not in sources/{f['source']}.txt: {f.get('quote', '')[:70]}")
    # days, gate, length
    if [d["day"] for d in unit["days"]] != list(range(1, 8)) or not all(d["new"] and d["review"] and d["do"] for d in unit["days"]):
        report.bad(where, "seven full day cards")
    for d in unit["days"]:
        if GUILT.search(json.dumps(d)):
            report.bad(where, f"day {d['day']}: a score or guilt line")
    off = set(x.get("gateOff", []))
    flat = re.sub(r"[ \t]*\n[ \t]*", "\n", chapter)
    for name, pattern in (("hype", HYPE), ("party", PARTY)):
        if name not in off:
            for m in pattern.finditer(body):
                report.bad(where, f"{name}: '{m.group(0)}' in: {sentence_at(body, m.start(), m.end())[:140]}")
    for g in x.get("gate", []):
        for m in re.finditer(g["pattern"], flat, re.I):
            sentence = sentence_at(flat, m.start(), m.end())
            if g.get("unless") and re.search(g["unless"], sentence, re.I):
                report.count("gate lines allowed by their own rule")
                continue
            report.bad(where, f"gate ({g['why']}): '{m.group(0)}' in: {sentence[:160]}")
    n = words(chapter)
    report.notes.append(f"{where}: {n} words")
    if not 1500 <= n <= 2300:
        report.bad(where, f"{n} words (1,500 to 2,300)")
    for l in chapter.splitlines():
        if "mChatAI" in l and not l.startswith("<!--"):
            report.notes.append(f"{where}: names mChatAI: {l[:200]}")
    return own


def check_book(course, chapters, report):
    x = course.get("x", {})
    for key in ("prefix", "audiobook", "field"):
        if not x.get(key):
            report.bad("book.json", f"x.{key} is missing")
    for g in x.get("gate", []):
        report.count("gate rules")
        try:
            re.compile(g["pattern"])
            re.compile(g.get("unless", ""))
        except re.error as e:
            report.bad("book.json", f"gate pattern {g['pattern']!r}: {e}")
    first = norm(chapters[course["units"][0]["id"]]) if course["units"] and course["units"][0]["order"] == 1 else None
    for line in x.get("unitOneSays", []):
        if first is not None and norm(line) not in first:
            report.bad("u01", f"unit 1 does not say: {line}")
    used = {c["source"] for u in course["units"] for c in u["cites"]} | {f["source"] for u in course["units"] for f in u["findings"]}
    for key in course["sources"]:
        if key not in used and len(course["units"]) >= 13:
            report.notes.append(f"source {key} is listed and never cited")
        s = course["sources"][key]
        if not all(s.get(k) for k in ("title", "url", "who", "date")):
            report.bad("book.json", f"source {key} needs title, url, who and date")
    orders = [u["order"] for u in course["units"]]
    if orders != sorted(set(orders)):
        report.bad("course", f"unit orders {orders}")


def check_taught(course, chapters, report):
    for unit in course["units"]:
        for t in unit["terms"]:
            report.count("terms checked")
            pattern = re.compile(rf"(?<![\w-]){re.escape(t['term'])}s?(?![\w-])", re.I)
            for early in course["units"]:
                if early["order"] < unit["order"] and early["id"] not in t.get("allowEarly", []):
                    m = pattern.search(chapters[early["id"]])
                    if m:
                        report.bad(early["id"], f"'{t['term']}' is used before unit {unit['order']} teaches it: "
                                   + chapters[early["id"]][max(0, m.start() - 45):m.end() + 45].replace("\n", " "))


def check_lengths(course, report):
    written = [q for u in course["units"] for q in u["quiz"] if q["kind"] != "procedure"]
    longest = sum(len(q["correctAnswer"]) == max(map(len, q["options"])) for q in written)
    report.count("written questions whose key is the longest option", longest)
    if written and longest > 0.4 * len(written):
        report.bad("course", f"the key is the longest option in {longest} of {len(written)} written questions, so length gives it away")


def blind(course, report):
    sys.path.insert(0, str(LEARNING / "tools"))
    import check_spanish        # the shared reader call: retries, timeouts, another model family
    reader = check_spanish.CONFIG["blindReader"]
    if reader["family"] == check_spanish.CONFIG["writerFamily"]:
        sys.exit("the blind reader must not be the writer's model family")
    cache = json.loads(build.BLIND_CACHE.read_text()) if build.BLIND_CACHE.exists() else {}
    accepted = {(a["unit"], a["question"], a["hash"]): a for a in json.loads(ACCEPTED.read_text())["accepted"]} if ACCEPTED.exists() else {}
    field = course.get("x", {}).get("field", course["title"])
    while True:
        try:
            LOCK.mkdir(parents=True)
            break
        except FileExistsError:
            if time.time() - LOCK.stat().st_mtime > 3 * 3600:
                LOCK.rmdir()
                continue
            print("the reader lock is held by another session; waiting a minute", flush=True)
            time.sleep(60)
    try:
        for unit in course["units"]:
            for q in unit["quiz"]:
                if q["kind"] == "procedure":
                    continue
                key, h = f"{unit['id']}/{q['id']}", build.question_hash(q)
                v = cache.get(key)
                if not v or v["hash"] != h or v["model"] != reader["model"]:
                    opts = build.arranged(q)
                    prompt = (f"A quiz question from an introductory course on {field} for adults. "
                              "Pick the one correct option, copied exactly. Answer from what you know; there is no text to read.\n\n"
                              f"Question: {q['question']}\nOptions:\n" + "\n".join(f"- {o}" for o in opts)
                              + '\n\nAnswer with JSON only: {"answer": "<the option>", "why": "<one sentence>"}')
                    schema = {"type": "object", "required": ["answer", "why"],
                              "properties": {"answer": {"type": "string", "enum": opts}, "why": {"type": "string"}}}
                    try:
                        a = check_spanish._ask(prompt, schema)
                    except check_spanish.ReaderSilent as silent:
                        report.bad(unit["id"], f"{q['id']}: the blind reader gave no answer ({silent}); run --blind again")
                        continue
                    v = cache[key] = {"hash": h, "answer": a["answer"], "why": a.get("why", ""), "model": reader["model"],
                                      "date": datetime.date.today().isoformat(), **({"think": a["think"]} if "think" in a else {})}
                    build.BLIND_CACHE.write_text(json.dumps(cache, indent=1, ensure_ascii=False) + "\n")
                    print(key, "agreed" if v["answer"] == q["correctAnswer"] else f"DISPUTE: {v['answer']} ({v['why']})", flush=True)
                report.count("questions blind-checked")
                if v["answer"] == q["correctAnswer"]:
                    report.count("blind reader agreed")
                elif (unit["id"], q["id"], h) in accepted:
                    report.count("disputes accepted")
                else:
                    report.bad(unit["id"], f"{q['id']} [{h}]: the blind reader chose '{v['answer']}', not '{q['correctAnswer']}'. {v['why']}")
    finally:
        LOCK.rmdir()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--blind", action="store_true")
    parser.add_argument("--notes", action="store_true")
    parser.add_argument("--unit", help="only report the units whose id starts with this")
    args = parser.parse_args()
    course, report, before = build.load(), Report(), set()
    chapters = {u["id"]: build.chapter_markdown(course, u) for u in course["units"]}
    for unit in course["units"]:
        before |= set(check_unit(course, unit, chapters[unit["id"]], before, report))
    check_book(course, chapters, report)
    check_taught(course, chapters, report)
    check_lengths(course, report)
    if args.blind:
        blind(course, report)
    if args.unit:
        # A term this unit teaches that an earlier chapter already uses is charged to the
        # earlier unit; the writer of this unit still has to see it.
        mine = {u["order"] for u in course["units"] if u["id"].startswith(args.unit)}
        report.problems = [p for p in report.problems if p.startswith(args.unit)
                           or any(f"before unit {o} teaches it" in p for o in mine)]
        report.notes = [n for n in report.notes if args.unit in n]
    if args.notes:
        print("\n".join("note " + n for n in report.notes))
    print("\n".join("PROBLEM " + p for p in report.problems))
    print(" · ".join(f"{k}: {v}" for k, v in report.counts.items()))
    print(f"{len(report.problems)} problems in {len(course['units'])} units")
    sys.exit(1 if report.problems else 0)


if __name__ == "__main__":
    main()
