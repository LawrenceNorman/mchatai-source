#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["simplemma==2.0.0"]
# ///
"""The checks of Learning Biology, Book 1 (course bio-1). None of them is the writer.

    python3 learning/courses/bio-1/tools/check.py              # every check that needs no model
    python3 learning/courses/bio-1/tools/check.py --notes      # also the word counts and the lines a person should read
    python3 learning/courses/bio-1/tools/check.py --blind      # also the local blind reader, one run at a time across
                                                                # sessions (learning/tools/.cache/reader.lock)

  worked   every line of arithmetic in a chapter's plain ``` blocks is recomputed (calc.py); any other line in such a block
           (DNA, a message, a chain) must be one that a unit's `verify` entry computes
  verify   each `verify` expression gives what the chapter prints; the codon table is read against the whole genetic code
  answers  each "Your turn" answer with a `check` expression is recomputed, and its value is in its text
  keys     each procedure question's `compute` gives its key, and no other option
  quotes   each quote under "Where this comes from" is in the saved extract of that source (sources/<key>.txt),
           each idea's and question's quote is in the chapter, and every fact idea has a source
  taught   a glossary term is not used before the unit that teaches it (allowEarly lists reasons)
  claims   none of the claims the book must not make; no score, streak or guilt line on a day card
  doctor   every line that sends the reader to a doctor is listed by --notes, for a person to read
  blind    the local reader (another model family) answers each concept and fact question without the key, and puts each
           unit's steps in order; a dispute is fixed, or accepted in reader-accepted.json with its reason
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
CLAIMS = re.compile(r"trains? your brain|protects? your brain|(boosts?|strengthens?) (your |the )?immun|adds? years|burns? fat|lose weight|weight loss|"
                    r"detox|cleans(e|ing)\b|super-?food|proven to|guarantee|miracle|cures?\b(?<!can't cure)|supplements?\b", re.I)
DOCTOR = re.compile(r"\bdoctors?\b|call for help|\b911\b", re.I)
GUILT = re.compile(r"\bstreaks?\b|you missed|you skipped|catch up|make up for|don't break|failed", re.I)
POINTS = re.compile(r"\b(the (text|passage|chapter|worked example)|above|below)\b", re.I)


def norm(t):
    for a, b in (("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"')):
        t = t.replace(a, b)
    return re.sub(r"\s+", " ", t).strip()


def words(markdown):
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’.,%-]*", re.sub(r"<!--.*?-->|```.*?```", " ", markdown, flags=re.S)))


compute = calc.compute


class Report:
    def __init__(self):
        self.problems, self.notes, self.counts = [], [], {}

    def bad(self, where, message):
        self.problems.append(f"{where}: {message}")

    def count(self, key, n=1):
        self.counts[key] = self.counts.get(key, 0) + n


def check_unit(course, unit, chapter, before, report):
    where, s = unit["id"], unit["sections"]
    c = calc.Calc()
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
        if not calc.matches(got, a["value"]) or a["value"] not in a["text"]:
            report.bad(where, f"answer {a['n']}: computed {got}, printed {a['value']}")
    if len(re.findall(r"^\d+\. ", s["yourTurn"], flags=re.M)) != len(unit["answers"]):
        report.bad(where, "the answers do not match the numbered problems")
    steps = unit["sequence"]["steps"]
    if not (5 <= len(steps) <= 8 and len(set(steps)) == len(steps)):
        report.bad(where, "five to eight different steps in the sequence")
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
    for i in own:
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
            hits = [x for x in o if calc.matches(got, x)]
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
        for sentence in re.split(r"(?<=[.!?]) ", l):
            if DOCTOR.search(sentence):
                report.notes.append(f"{where}: doctor: {sentence}")
    return own


def check_verify(unit, chapter, where, report):
    """What `verify` computes is what the chapter prints, and every line of a plain block that is not arithmetic is covered."""
    for v in unit["verify"]:
        report.count("genes, crosses and powers recomputed")
        if not calc.matches(compute(v["expr"]), v["prints"]) or v["prints"] not in chapter:
            report.bad(where, f"verify {v['expr']}: {compute(v['expr'])}, printed {v['prints']}")
    covered = {v["prints"] for v in unit["verify"]}
    for body in calc.calc_blocks(chapter):
        for row in body.splitlines():
            if row.strip() and "=" not in row and row.strip() not in covered:
                report.bad(where, f"nothing checks this line: {row}")
    for cells in re.findall(r"^\|(.+)\|$", chapter, flags=re.M):
        cells = [c.strip() for c in cells.split("|")]
        for codons, means in zip(cells[0::2], cells[1::2]):
            for three in re.findall(r"\b[ACGU]{3}\b", codons):
                report.count("codons checked")
                if not means.startswith(calc.codon(three)):
                    report.bad(where, f"{three} is {calc.codon(three)}, printed {means}")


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
                    prompt = ("A quiz question from a biology course for adults (cells, the human body, microbes, genes, evolution). "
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
            steps, mixed = unit["sequence"]["steps"], build.shuffled(unit["sequence"]["steps"])
            key, h = f"{unit['id']}/sequence", build.sequence_hash(unit)
            v = cache.get(key)
            if not v or v["hash"] != h or v["model"] != reader["model"]:
                prompt = ("From a biology course for adults. Put these in the right order, first to last. Answer from what you know.\n\n"
                          f"Title: {unit['sequence']['title']}\n" + "\n".join(f"{'ABCDEFGH'[i]}. {x}" for i, x in enumerate(mixed))
                          + '\n\nAnswer with JSON only: {"order": ["<letter>", ...], "why": "<one sentence>"}')
                schema = {"type": "object", "required": ["order", "why"], "properties": {"why": {"type": "string"}, "order": {
                    "type": "array", "minItems": len(mixed), "maxItems": len(mixed), "items": {"type": "string", "enum": list("ABCDEFGH"[:len(mixed)])}}}}
                try:
                    a = check_spanish._ask(prompt, schema)
                except check_spanish.ReaderSilent as silent:
                    report.bad(unit["id"], f"sequence: the blind reader gave no answer ({silent}); run --blind again")
                    continue
                v = cache[key] = {"hash": h, "answer": [mixed["ABCDEFGH".index(x)] for x in a["order"]], "why": a.get("why", ""), "model": reader["model"],
                                  "date": datetime.date.today().isoformat(), **({"think": a["think"]} if "think" in a else {})}
                build.BLIND_CACHE.write_text(json.dumps(cache, indent=1, ensure_ascii=False) + "\n")
                print(key, "agreed" if v["answer"] == steps else f"DISPUTE: {v['answer']} ({v['why']})", flush=True)
            report.count("sequences blind-checked")
            if v["answer"] == steps:
                report.count("sequences agreed")
            elif (unit["id"], "sequence", h) in accepted:
                report.count("disputes accepted")
            else:
                report.bad(unit["id"], f"sequence: the blind reader's order was {v['answer']}. {v['why']}")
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
