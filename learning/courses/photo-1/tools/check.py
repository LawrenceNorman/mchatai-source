#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["simplemma==2.0.0"]
# ///
"""The checks of Learning Photography, Book 1 (course photo-1). None of them is the writer.

    python3 learning/courses/photo-1/tools/check.py              # every check that needs no model
    python3 learning/courses/photo-1/tools/check.py --notes      # also the word counts and the lines a person should read
    python3 learning/courses/photo-1/tools/check.py --blind      # also the local blind reader, one run at a time across
                                                                # sessions (learning/tools/.cache/reader.lock)

  worked   every line of arithmetic in a chapter's plain ``` blocks is recomputed (photo.py); any other line in such a block
           must be one that a unit's `verify` entry computes
  settings every table of camera settings is recomputed: each row against the table's first
  verify   each `verify` expression gives what the chapter prints
  answers  each "Your turn" answer with a `check` expression is recomputed, and its value is in its text
  keys     each procedure question's `compute` gives its key, and no other option
  quotes   each quote under "Where this comes from" is in the saved extract of that source (sources/<key>.txt),
           each idea's and question's quote is in the chapter, and every fact idea has a source
  taught   a glossary term is not used before the unit that teaches it (allowEarly lists reasons)
  claims   none of the claims the book must not make; no score, streak or guilt line on a day card
  photos   each linked photograph is in an open collection, and its credit and licence are in its saved extract
  assign   each assignment has steps, a list of three to six things to look for, a stated result, and a `tested` mark
  lengths  the key is not the longest, or the shortest, option too often, so length does not give it away
  leans    a unit of another book that is linked exists
  blind    the local reader (another model family) answers each concept and fact question without the key; a dispute is fixed, or accepted in reader-accepted.json with its reason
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
import photo  # noqa: E402

LEARNING = build.LEARNING
LOCK = LEARNING / "tools" / ".cache" / "reader.lock"
ACCEPTED = build.COURSE_DIR / "reader-accepted.json"
CLAIMS = re.compile(r"trains? your brain|proven to|guarantee|miracle|professional-quality|like a pro\b|stunning|perfect (photo|picture|shot)|"
                    r"(app|mChatAI\+?) (grades|scores|rates)|you (must|need to) buy", re.I)
GUILT = re.compile(r"\bstreaks?\b|you missed|you skipped|catch up|make up for|don't break|failed", re.I)
POINTS = re.compile(r"\b(the (text|passage|chapter|worked example)|above|below)\b", re.I)


def norm(t):
    for a, b in (("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"')):
        t = t.replace(a, b)
    return re.sub(r"\s+", " ", t).strip()


def words(markdown):
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’.,%-]*", re.sub(r"<!--.*?-->|```.*?```", " ", markdown, flags=re.S)))


compute = photo.compute


class Report:
    def __init__(self):
        self.problems, self.notes, self.counts = [], [], {}

    def bad(self, where, message):
        self.problems.append(f"{where}: {message}")

    def count(self, key, n=1):
        self.counts[key] = self.counts.get(key, 0) + n


def check_unit(course, unit, chapter, before, report):
    where, s = unit["id"], unit["sections"]
    c = photo.Calc()
    for part in ("example", "idea", "worked", "yourTurn", "today"):
        c.markdown(s[part], f"{where} {part}")
    report.count("worked lines recomputed", c.checked)
    report.problems += c.problems
    report.notes += [f"not computable: {u}" for u in c.unchecked]
    check_verify(unit, chapter, where, report)
    for a in unit["answers"]:
        if "check" not in a:
            report.notes.append(f"{where}: answer {a['n']} has no arithmetic, a person reads it")
            continue
        got = compute(a["check"])
        report.count("answers recomputed")
        if not photo.matches(got, a["value"]) or a["value"] not in a["text"]:
            report.bad(where, f"answer {a['n']}: computed {got}, printed {a['value']}")
    if len(re.findall(r"^\d+\. ", s["yourTurn"], flags=re.M)) != len(unit["answers"]):
        report.bad(where, "the answers do not match the numbered problems")
    n, wrong = photo.table_rows(chapter)
    report.count("rows of settings recomputed", n)
    for w in wrong:
        report.bad(where, w)
    check_assignment(course, unit, where, report)
    # ideas and questions
    own, sourced = [], {i for r in unit["cites"] for i in r["ideas"]}
    for i in unit["ideas"]:
        if not i["id"].startswith(f"u{unit['order']:02d}."):
            report.bad(where, f"idea {i['id']} is not named for its unit")
        for n in i["needs"]:
            if n not in before and n not in own:
                report.bad(where, f"idea {i['id']} needs {n}, not taught before it")
        if norm(i["quote"]) not in norm(chapter):
            report.bad(where, f"idea {i['id']}: its quote is not in the chapter")
        own.append(i["id"])
        if i["kind"] == "fact" and i["id"] not in sourced:
            report.bad(where, f"{i['id']} is a fact with no source")
    tested = {q["concept"] for q in unit["quiz"]}
    if [i["kind"] for i in unit["ideas"]].count("skill") != 1:
        report.bad(where, "one skill idea: the photograph")
    for i in [i["id"] for i in unit["ideas"] if i["kind"] != "skill"]:
        if i not in tested:
            report.bad(where, f"no question tests {i}")
    if not 5 <= len(unit["quiz"]) <= 10:
        report.bad(where, f"{len(unit['quiz'])} questions")
    for q in unit["quiz"]:
        o = q["options"]
        if len(set(o)) != 4 or q["correctAnswer"] not in o:
            report.bad(where, f"{q['id']}: four different options with the key among them")
        if q["concept"] not in own and q["concept"] not in before:
            report.bad(where, f"{q['id']}: {q['concept']} is not an idea of the book so far")
        if norm(q["quote"]) not in norm(chapter):
            report.bad(where, f"{q['id']}: its quote is not in the chapter")
        if POINTS.search(q["question"]):
            report.bad(where, f"{q['id']}: it points at the text")
        if q["kind"] == "concept" and (q.get("wrongIdea") not in o or q.get("wrongIdea") == q["correctAnswer"]):
            report.bad(where, f"{q['id']}: no named wrong idea among the options")
        if q["kind"] == "procedure":
            got = compute(q["compute"])
            report.count("quiz keys recomputed")
            hits = [x for x in o if photo.matches(got, x)]
            if hits != [q["correctAnswer"]]:
                report.bad(where, f"{q['id']}: computed {got}, options that match: {hits}")
    report.count("questions", len(unit["quiz"]))
    # sources
    for r in unit["cites"]:
        saved = build.COURSE_DIR / "sources" / f"{r['source']}.txt"
        report.count("source quotes found")
        if norm(r["quote"]) not in norm(saved.read_text()):
            report.bad(where, f"quote not in {saved.name}: {r['quote'][:70]}")
        for i in r["ideas"]:
            if i not in own:
                report.bad(where, f"source {r['source']} names {i}, not this unit's")
    # days, claims, length
    if [d["day"] for d in unit["days"]] != list(range(1, 8)) or not all(d["new"] and d["review"] and d["do"] for d in unit["days"]):
        report.bad(where, "seven full day cards")
    for d in unit["days"]:
        if GUILT.search(json.dumps(d)):
            report.bad(where, f"day {d['day']}: a score or guilt line")
    for m in CLAIMS.finditer(chapter):
        report.bad(where, f"claim: '{m.group(0)}'")
    n = words(chapter)
    report.notes.append(f"{where}: {n} words")
    if not 1500 <= n <= 2700:
        report.bad(where, f"{n} words")
    for l in chapter.splitlines():
        if "mChatAI" in l and not l.startswith("<!--"):
            report.notes.append(f"{where}: names mChatAI: {l[:200]}")
    return own


def check_verify(unit, chapter, where, report):
    """What `verify` computes is what the chapter prints, and every line of a plain block that is not arithmetic is covered."""
    for v in unit["verify"]:
        report.count("other numbers recomputed")
        if not photo.matches(compute(v["expr"]), v["prints"]) or v["prints"] not in chapter:
            report.bad(where, f"verify {v['expr']}: {compute(v['expr'])}, printed {v['prints']}")
    covered = {v["prints"] for v in unit["verify"]}
    for body in photo.calc_blocks(chapter):
        for row in body.splitlines():
            if row.strip() and "=" not in row and row.strip() not in covered:
                report.bad(where, f"nothing checks this line: {row}")


def check_assignment(course, unit, where, report):
    a = unit["assignment"]
    report.count("assignments")
    if a["tested"] is not True:
        report.count("assignments no person has tried")
    if not (3 <= len(a["steps"]) <= 8 and 3 <= len(a["list"]) <= 6 and a["result"]):
        report.bad(where, "an assignment has three to eight steps, three to six things to look for, and a result")
    for key in unit["look"]["photos"]:
        p, saved = course["photos"][key], norm((build.COURSE_DIR / "sources" / f"photo-{key}.txt").read_text())
        report.count("photograph credits found")
        for field in ("title", "url", "credit", "rights"):
            if norm(p[field]) not in saved:
                report.bad(where, f"photograph {key}: its {field} is not in the saved extract")
        if not re.search(r"public domain|No known restrictions|CC0|not subject to copyright", p["rights"]):
            report.bad(where, f"photograph {key}: not an open licence")


def check_course(course, report):
    written = [q for u in course["units"] for q in u["quiz"] if q["kind"] != "procedure"]
    longest = sum(len(q["correctAnswer"]) == max(map(len, q["options"])) for q in written)
    report.count("written questions whose key is the longest option", longest)
    if longest > 0.4 * len(written):
        report.bad("course", f"the key is the longest option in {longest} of {len(written)} written questions, so length gives it away")
    shortest = sum(len(q["correctAnswer"]) == min(map(len, q["options"])) for q in written)
    report.count("written questions whose key is the shortest option", shortest)
    if shortest > 0.4 * len(written):
        report.bad("course", f"the key is the shortest option in {shortest} of {len(written)} written questions, so length gives it away")
    for m in course["materials"]:
        report.count("units of other books linked")
        if not (LEARNING.parent / m["where"].removeprefix("source:")).exists():
            report.bad("course", f"{m['id']}: no such file")
    keys = {k for u in course["units"] for k in u["look"]["photos"]}
    for k in set(course["photos"]) - keys:
        report.bad("course", f"photograph {k} is not used")
    for k in set(course["sources"]) - {c["source"] for u in course["units"] for c in u["cites"]}:
        report.bad("course", f"source {k} is not used")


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


def blind(course, report):
    sys.path.insert(0, str(LEARNING / "tools"))
    import check_spanish        # the shared reader call: retries, timeouts, another model family
    reader = check_spanish.CONFIG["blindReader"]
    if reader["family"] == check_spanish.CONFIG["writerFamily"]:
        sys.exit("the blind reader must not be the writer's model family")
    cache = json.loads(build.BLIND_CACHE.read_text()) if build.BLIND_CACHE.exists() else {}
    accepted = {(a["unit"], a["question"], a["hash"]): a for a in json.loads(ACCEPTED.read_text())["accepted"]} if ACCEPTED.exists() else {}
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
                    prompt = ("A quiz question from a beginner's photography course for adults (phones and cameras). "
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
                    report.bad(unit["id"], f"{q['id']}: the blind reader chose '{v['answer']}', not '{q['correctAnswer']}'. {v['why']}")
    finally:
        LOCK.rmdir()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--blind", action="store_true")
    parser.add_argument("--notes", action="store_true")
    args = parser.parse_args()
    course, report, before = build.load(), Report(), set()
    chapters = {u["id"]: build.chapter_markdown(course, u) for u in course["units"]}
    for unit in course["units"]:
        before |= set(check_unit(course, unit, chapters[unit["id"]], before, report))
    check_taught(course, chapters, report)
    check_course(course, report)
    if args.blind:
        blind(course, report)
    if args.notes:
        print("\n".join("note " + n for n in report.notes))
    print("\n".join("PROBLEM " + p for p in report.problems))
    print(" · ".join(f"{k}: {v}" for k, v in report.counts.items()))
    print(f"{len(report.problems)} problems in {len(course['units'])} units")
    sys.exit(1 if report.problems else 0)


if __name__ == "__main__":
    main()
