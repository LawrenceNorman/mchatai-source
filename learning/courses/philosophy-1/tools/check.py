#!/usr/bin/env python3
"""The checks of Learning Philosophy, Book 1 (course philosophy-1).

    python3 learning/courses/philosophy-1/tools/check.py                 # every check that needs no model
    python3 learning/courses/philosophy-1/tools/check.py --unit u03-if-then --notes
    uv run --with simplemma==2.0.0 learning/courses/philosophy-1/tools/check.py --blind    # also the local blind reader
                                                                     # (one run at a time: tools/.cache/reader.lock)

  logic    Every argument the book calls holding or failing has a `logic` row. logic.py tries every case and must get
           the same verdict. The same for a quiz question whose key rests on a form, and for a problem in Your turn.
  sums     Every worked number has a `calc` row; Python works it out again, and the chapter must print it.
  facts    Every quote in "Where this comes from", and every `facts` row, is word for word in the saved extract of
           the text it cites (sources/<id>.txt). A fact's words must also be in the chapter.
  concept  The blind reader (another model family, on this Mac) picks an option without seeing the key. The common
           wrong answer is a named option (`wrongIdea`).
  tasks    Each unit ends in one explanation in the learner's own words, with the points to check it against. No score.
  taught   No term of the glossary appears before the unit that teaches it.
  sides    Nothing crowns one side of the town's quarrel, or one of the three ways to weigh. No party, no politics.
  shape    The parts of a unit, 4 to 6 fresh problems with answers, seven day cards, 1,500 to 2,200 words, four
           options and one key, ideas and their needs in order.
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
import logic  # noqa: E402

COURSE_DIR = TOOLS.parent
LEARNING = COURSE_DIR.parents[1]
LOCK = LEARNING / "tools" / ".cache" / "reader.lock"
ACCEPTED = COURSE_DIR / "reader-accepted.json"
KINDS = {"concept", "fact", "procedure"}
LEVELS = {"remember", "understand", "apply", "analyze"}
POINTS_AT_TEXT = re.compile(r"\b(the (text|passage|chapter|worked example)|above|below)\b", re.I)
TONE = re.compile(r"\bstreaks?\b|you (skipped|missed|failed|neglected)|your score|trains? your (brain|mind)|"
                  r"scientifically proven|studies prove|smarter than", re.I)
SIDES = re.compile(r"(Ruth|Ben|Walt|Marcus) (is|was) (right|wrong)\b(?! about)|the (right|correct) (theory|answer) is (outcomes|duties|duty|character)|"
                   r"\b(Republican|Democrat|Labour|Tory|Conservative|abortion|gun control|immigration|Trump|Biden)\b")


def norm(text):
    text = text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", " ", text).strip()


def words(markdown):
    text = re.sub(r"^```.*?^```", " ", markdown, flags=re.M | re.S)
    text = re.sub(r"<!--.*?-->|!\[[^\]]*\]\([^)]*\)|\]\(https?:[^)]*\)", " ", text, flags=re.S)
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’.,%-]*", text))


class Report:
    def __init__(self):
        self.problems, self.notes, self.counts = [], [], {}

    def bad(self, where, message):
        self.problems.append(f"{where}: {message}")

    def count(self, key, n=1):
        self.counts[key] = self.counts.get(key, 0) + n


def check_facts(course, unit, chapter, report):
    where = unit["id"]
    rows = [(r["source"], r["quote"], None) for r in unit["sections"]["from"]]
    rows += [(f["source"], f["quote"], f["inText"]) for f in unit.get("facts", [])]
    for sid, quote, in_text in rows:
        path = COURSE_DIR / "sources" / f"{sid}.txt"
        if sid not in course["sources"] or not path.exists():
            report.bad(where, f"facts: no source {sid}")
            continue
        if norm(quote) not in norm(path.read_text()):
            report.bad(where, f"facts: the quote is not in {sid}: {quote[:80]}")
        else:
            report.count("quotes found in their source")
        if in_text is not None and norm(in_text) not in norm(chapter):
            report.bad(where, f"facts: '{in_text}' is not in the chapter")


def check_logic(unit, chapter, report):
    """Every verdict on a form, worked out again. A row with `inText` must also be printed in the chapter."""
    where = unit["id"]
    rows = [(r["name"], r) for r in unit.get("logic", [])]
    rows += [(q["id"], q["logic"]) for q in unit["quiz"] if q.get("logic")]
    rows += [(f"problem {a['n']}", a["logic"]) for a in unit["answers"] if a.get("logic")]
    for name, r in rows:
        try:
            got = logic.holds(r["premises"], r["conclusion"])
        except (ValueError, KeyError, IndexError) as error:
            report.bad(where, f"logic: {name} cannot be read: {error}")
            continue
        report.count("arguments worked out by code")
        if got != r["holds"]:
            report.bad(where, f"logic: {name}: the book says {'it follows' if r['holds'] else 'it does not follow'}; code disagrees")
        if r.get("inText") and norm(r["inText"]) not in norm(chapter):
            report.bad(where, f"logic: {name}: '{r['inText'][:70]}' is not in the chapter")
    for q in unit["quiz"]:
        if q["kind"] == "procedure" and not q.get("logic"):
            report.bad(where, f"{q['id']}: a procedure question needs a logic row")
    for r in unit.get("calc", []):
        if not re.fullmatch(r"[\d\s.*/+()-]+", r["expr"]):
            report.bad(where, f"sums: {r['expr']} is not plain arithmetic")
        elif abs(eval(r["expr"]) - r["equals"]) > 1e-9 * max(1, abs(r["equals"])):
            report.bad(where, f"sums: {r['expr']} is {eval(r['expr'])}, not {r['equals']}")
        else:
            report.count("sums worked out again")
        if norm(r["inText"]) not in norm(chapter):
            report.bad(where, f"sums: '{r['inText']}' is not in the chapter")
    for name in re.findall(r"\]\(figures/\d\d-(\w+)\.svg\)", chapter):
        report.count("drawings")
    for name in unit["figures"]:
        if f"-{name}.svg)" not in chapter:
            report.bad(where, f"shape: the drawing {name} is in no section")
    if "[[" in chapter:
        report.bad(where, "shape: a [[drawing]] was not filled in")


def check_taught(course, chapters, report):
    for unit in course["units"]:
        for term in unit["terms"]:
            stem = re.escape(term["term"]).replace(r"\ ", r"[\s-]+")
            pattern = re.compile(rf"(?<![\w-]){stem}(?:s|es)?(?![\w-])", re.I)
            for earlier in course["units"]:
                if earlier["order"] >= unit["order"] or earlier["id"] in term.get("allowEarly", []):
                    continue
                m = pattern.search(chapters[earlier["id"]])
                if m:
                    line = chapters[earlier["id"]][max(0, m.start() - 50):m.end() + 50].replace("\n", " ")
                    report.bad(earlier["id"], f"taught: '{term['term']}' is used before unit {unit['order']} teaches it: …{line}…")
        report.count("glossary terms checked", len(unit["terms"]))


def check_shape(course, unit, chapter, before, report):
    where, s = unit["id"], unit["sections"]
    for key in ("problem", "exampleTitle", "example", "idea", "picture", "worked", "yourTurn", "tell", "today", "from", "next"):
        if not s.get(key):
            report.bad(where, f"shape: the unit has no {key}")
    numbers = [int(n) for n in re.findall(r"^\s*(\d+)\.\s", s["yourTurn"], flags=re.M)]
    if not 5 <= len(numbers) <= 7 or numbers != [a["n"] for a in unit["answers"]]:
        report.bad(where, f"shape: problems {numbers}, answers {[a['n'] for a in unit['answers']]} (one guided, 4 to 6 fresh)")
    n = words(chapter)
    report.notes.append(f"{where}: {n} words")
    if not 1500 <= n <= 2200:
        report.bad(where, f"shape: {n} words; a unit runs 1,500 to 2,200")
    if [d["day"] for d in unit["days"]] != list(range(1, 8)) or not all(d[k] for d in unit["days"] for k in ("new", "review", "do")):
        report.bad(where, "shape: seven full day cards, days 1 to 7")
    own, tested, tasks = set(), {q["concept"] for q in unit["quiz"]}, 0
    for idea in unit["ideas"]:
        if not re.fullmatch(rf"u{unit['order']:02d}\.[a-z0-9-]+", idea["id"]):
            report.bad(where, f"shape: idea id {idea['id']}")
        for need in idea["needs"]:
            if need not in before and need not in own:
                report.bad(where, f"shape: {idea['id']} needs {need}, which is not taught before it")
        if norm(idea["quote"]) not in norm(chapter):
            report.bad(where, f"shape: {idea['id']}'s quote is not in the chapter: {idea['quote'][:70]}")
        job = idea.get("x", {}).get("task")
        if job:
            tasks += 1
            report.count("explanations in his own words")
            if idea["kind"] != "skill" or not job.get("does") or not 3 <= len(job.get("points", [])) <= 6:
                report.bad(where, f"tasks: {idea['id']} needs kind skill, does, and three to six points")
            if idea["id"] in tested:
                report.bad(where, f"tasks: {idea['id']} is quizzed; he checks it himself")
        elif idea["id"] not in tested:
            report.bad(where, f"shape: no question tests {idea['id']}")
        own.add(idea["id"])
    if tasks != 1:
        report.bad(where, f"tasks: {tasks} explanations; a unit has one")
    for r in s["from"]:
        for i in r["ideas"]:
            if i not in own:
                report.bad(where, f"shape: a source names idea {i}, which is not this unit's")
    if not 5 <= len(unit["quiz"]) <= 8:
        report.bad(where, f"shape: {len(unit['quiz'])} questions")
    for q in unit["quiz"]:
        qid, opts = q["id"], q["options"]
        if len(set(opts)) != 4 or opts.count(q["correctAnswer"]) != 1:
            report.bad(where, f"{qid}: four distinct options with one key")
        if q["concept"] not in own and q["concept"] not in before:
            report.bad(where, f"{qid}: concept {q['concept']} is not taught yet")
        if q["kind"] not in KINDS or q["level"] not in LEVELS:
            report.bad(where, f"{qid}: kind {q['kind']} / level {q['level']}")
        if q["kind"] in ("concept", "procedure") and (q.get("wrongIdea") not in opts or q["wrongIdea"] == q["correctAnswer"]):
            report.bad(where, f"{qid}: needs its common wrong move as an option")
        if POINTS_AT_TEXT.search(q["question"]):
            report.bad(where, f"{qid}: points at the text; he answers with the chapter closed")
        if norm(q["quote"]) not in norm(chapter):
            report.bad(where, f"{qid}: its quote is not in the chapter: {q['quote'][:70]}")
        others = [len(o) for o in opts if o != q["correctAnswer"]]
        if others and len(q["correctAnswer"]) > 1.6 * max(others):
            report.bad(where, f"{qid}: the key is much longer than every other option, which gives it away")
    report.count("questions", len(unit["quiz"]))
    for name, pattern in (("tone", TONE), ("sides", SIDES)):
        for m in pattern.finditer(chapter):
            report.bad(where, f"{name}: '{m.group(0)}'")
    for line in chapter.splitlines():
        if "mChatAI" in line and not line.startswith("<!--"):
            report.notes.append(f"{where}: names mChatAI: {line.strip()[:220]}")
    return own


def take_lock():
    while True:
        try:
            LOCK.mkdir(parents=True)
            return
        except FileExistsError:
            if time.time() - LOCK.stat().st_mtime > 3 * 3600:
                LOCK.rmdir()
                continue
            print("the reader lock is held by another session; waiting a minute", flush=True)
            time.sleep(60)


def blind(units, report):
    sys.path.insert(0, str(LEARNING / "tools"))
    import check_spanish        # the shared reader call (_ask): retries, timeouts, a different model family
    reader = check_spanish.CONFIG["blindReader"]
    if reader["family"] == check_spanish.CONFIG["writerFamily"]:
        sys.exit("learning/local-checks.json: the blind reader must not be the writer's model family")
    cache = json.loads(build.BLIND_CACHE.read_text()) if build.BLIND_CACHE.exists() else {}
    accepted = {(a["unit"], a["question"], a["hash"]): a for a in
                (json.loads(ACCEPTED.read_text())["accepted"] if ACCEPTED.exists() else [])}
    take_lock()
    try:
        for unit in units:
            for q in unit["quiz"]:
                key, h = f"{unit['id']}/{q['id']}", build.question_hash(q)
                v = cache.get(key)
                if not v or v.get("hash") != h or v.get("model") != reader["model"]:
                    opts = build.arranged(q)
                    prompt = ("A quiz question from a course for adults on clear thinking: arguments, logic, "
                              "evidence and ethics. Pick the one correct option, copied exactly. Answer from what you know; "
                              f"there is no text to read.\n\nQuestion: {q['question']}\nOptions:\n"
                              + "\n".join(f"- {o}" for o in opts)
                              + '\n\nAnswer with JSON only: {"answer": "<the option>", "why": "<one sentence>"}')
                    schema = {"type": "object", "required": ["answer", "why"],
                              "properties": {"answer": {"type": "string", "enum": opts}, "why": {"type": "string"}}}
                    try:
                        answer = check_spanish._ask(prompt, schema)
                    except check_spanish.ReaderSilent as silent:
                        report.bad(unit["id"], f"{q['id']}: the blind reader gave no answer ({silent}); run --blind again")
                        continue
                    v = {"hash": h, "answer": answer["answer"], "why": answer.get("why", ""), "model": reader["model"],
                         "date": datetime.date.today().isoformat(), **({"think": answer["think"]} if "think" in answer else {})}
                    cache[key] = v
                    build.BLIND_CACHE.write_text(json.dumps(cache, indent=1, ensure_ascii=False) + "\n")
                    report.count("blind reader calls")
                    print(f"{key}: {'agrees' if v['answer'] == q['correctAnswer'] else 'DISPUTES'}", flush=True)
                report.count("questions blind-checked")
                if v["answer"] == q["correctAnswer"]:
                    report.count("blind reader agreed")
                elif (unit["id"], q["id"], h) in accepted:
                    report.count("disputes accepted (reader-accepted.json)")
                else:
                    wrong = " (the named wrong move)" if v["answer"] == q.get("wrongIdea") else ""
                    report.bad(unit["id"], f"{q['id']}: the blind reader chose '{v['answer']}'{wrong}, not "
                               f"'{q['correctAnswer']}'. Its reason: {v.get('why', '')}")
    finally:
        LOCK.rmdir()


def run(course, only=None):
    report, before, units = Report(), set(), []
    chapters = {u["id"]: build.chapter_markdown(course, u) for u in course["units"]}
    for unit in course["units"]:
        own = {i["id"] for i in unit["ideas"]}
        if only in (None, unit["id"]):
            units.append(unit)
            check_shape(course, unit, chapters[unit["id"]], before, report)
            check_facts(course, unit, chapters[unit["id"]], report)
            check_logic(unit, chapters[unit["id"]], report)
        before |= own
    check_taught(course, chapters, report)
    if only:
        report.problems = [p for p in report.problems if p.startswith(only)]
    return report, units


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--unit")
    parser.add_argument("--blind", action="store_true")
    parser.add_argument("--notes", action="store_true", help="also list word counts and every line that names mChatAI")
    args = parser.parse_args()
    report, units = run(build.load(), args.unit)
    if args.blind:
        blind(units, report)
    for p in report.problems:
        print("PROBLEM", p)
    for n in (report.notes if args.notes else []):
        print("note", n)
    print(" · ".join(f"{k}: {v}" for k, v in report.counts.items()))
    print(f"{len(report.problems)} problems in {len(units)} units")
    sys.exit(1 if report.problems else 0)


if __name__ == "__main__":
    main()
