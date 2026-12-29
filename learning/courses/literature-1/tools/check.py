#!/usr/bin/env python3
"""The checks of Learning Literature, Book 1 (course literature-1).

    python3 learning/courses/literature-1/tools/check.py                 # every check that needs no model
    python3 learning/courses/literature-1/tools/check.py --unit u03-people --notes
    uv run --with simplemma==2.0.0 learning/courses/literature-1/tools/check.py --blind    # also the local blind reader
                                                                     # (one run at a time: tools/.cache/reader.lock)

  quotes   The hard gate. Every string in quotation marks, in a chapter or a drawing, is letter for letter in a saved
           text of that unit (sources/<id>.txt), or it is listed in the unit's `ownWords`: sentences that the book made
           up. Nothing between quotation marks goes unaccounted for. Passages are printed from the saved text.
  rights   Every literary text was published in 1930 or earlier, translations by their own date, and says where it is from.
  lines    Every line number that a chapter names has a row, and that line of the saved text says what the row says.
  counts   Words, lines and rhymes that the book counts are counted again. Sums are worked out again.
  beats    Every marked line is the saved line, and agrees with the CMU Pronouncing Dictionary on the syllables of each
           word and on the strong part of a long one. Which short words are strong stays a judgment.
  concept  The blind reader (another model family, on this Mac) picks an option without seeing the key. The common
           wrong answer is a named option (`wrongIdea`).
  tasks    Each unit ends in one reading in the learner's own words, with the points to check it against. No score.
  taught   No term of the glossary appears before the unit that teaches it.
  sides    The book never says what an author meant or felt, and never calls a reading the only right one.
  shape    The parts of a unit, 4 to 6 fresh problems with answers, seven day cards, 1,500 to 2,200 words of the book's
           own (printed passages are not counted), four options and one key, ideas and their needs in order. The key is
           the longest option no more often than chance would have it.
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
import figures  # noqa: E402
import texts  # noqa: E402

COURSE_DIR = TOOLS.parent
LEARNING = COURSE_DIR.parents[1]
LOCK = LEARNING / "tools" / ".cache" / "reader.lock"
ACCEPTED = COURSE_DIR / "reader-accepted.json"
KINDS = {"concept", "fact", "procedure"}
LEVELS = {"remember", "understand", "apply", "analyze"}
POINTS_AT_TEXT = re.compile(r"\b(the (text|passage|chapter|worked example)|above|below)\b", re.I)
TONE = re.compile(r"\bstreaks?\b|you (skipped|missed|failed|neglected)|your score|trains? your (brain|mind)|"
                  r"scientifically proven|studies prove|smarter than", re.I)
SIDES = re.compile(r"the poet (wants us|meant|is trying) to|the author('s)? (meant|intended|message)|the (hidden|real|true) meaning (is|of)|"
                   r"\b(Republican|Democrat|Labour Party|Tory|Trump|Biden)\b", re.I)
QUOTED = re.compile(r"“([^“”]+)”|\"([^\"]+)\"")


def norm(text):
    return texts.plain(text)


def words(markdown):
    """The book's own words: no passages, drawings, links or code."""
    text = re.sub(r"^>.*$", " ", markdown, flags=re.M)
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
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


def loose(text):
    return re.sub(r"[.,;:!?]+$", "", texts.plain(text))


def quoted(unit, chapter):
    """Every quoted string of the chapter outside the printed passages, and of the drawings."""
    body = "\n".join(row for row in chapter.split("\n") if not row.startswith(">") and not row.startswith("<!--"))
    body += "\n" + "\n".join(figures.words_in(spec) for spec in unit["figures"].values())
    for paragraph in re.split(r"\n+", body):
        for m in QUOTED.finditer(paragraph):
            yield m.group(1) or m.group(2)


def check_quotes(course, unit, chapter, report):
    where = unit["id"]
    own = {texts.plain(w) for w in unit["ownWords"]}
    names = {loose(src["title"]) for src in course["sources"].values()} | {loose(unit["sections"]["exampleTitle"])}
    cited = list(dict.fromkeys(unit["texts"] + [r["source"] for r in unit["sections"]["from"]]))
    for sid in cited:
        if sid not in course["sources"] or not (texts.SOURCES / f"{sid}.txt").exists():
            report.bad(where, f"quotes: no saved text {sid}")
            return
        src = course["sources"][sid]
        years = [int(y) for y in re.findall(r"\b1[5-9]\d\d\b", src["x"]["published"])]
        if src["x"]["kind"] == "text" and not ("century" in src["x"]["published"] or years and max(years) <= 1930):
            report.bad(where, f"rights: {sid} is dated {src['x']['published']}")
    used = set()
    for q in quoted(unit, chapter):
        plain = texts.plain(q)
        if any(texts.has(sid, q) for sid in cited):
            report.count("quoted lines found letter for letter")
        elif plain in own:
            used.add(plain)
        elif loose(q) not in names:
            report.bad(where, f"quotes: in no saved text of this unit, and not in ownWords: {q[:110]}")
    marks = {texts.plain(r["marked"]) for r in unit["scan"]}
    for row in chapter.split("\n"):       # a quoted block, typed or printed, is a saved line or a marked one
        if row.startswith("> ") and texts.plain(row[2:]) not in marks and not any(texts.has(sid, row[2:].strip()) for sid in cited):
            report.bad(where, f"quotes: a quoted block is in no saved text: {row[:100]}")
    for left in own - used:
        report.bad(where, f"quotes: ownWords has a string that the chapter does not use: {left[:80]}")
    report.count("sentences the book made up (ownWords)", len(own))
    for sid in re.findall(r"\[\[text:([\w-]+)\]\]", json.dumps(unit["sections"])):
        report.count("passages printed from the saved text")
        size = len(texts.printed(sid).split())
        if size > 400:
            report.bad(where, f"shape: the passage {sid} runs to {size} words; the wrong cut?")


def check_numbers(unit, chapter, report, sounds):
    where = unit["id"]
    rows = {}
    for r in unit["lines"]:
        rows.setdefault(r["line"], []).append(r)
        got = texts.lines(r["text"])[r["line"] - 1]
        if texts.plain(r["has"]) not in texts.plain(got):
            report.bad(where, f"lines: line {r['line']} of {r['text']} is: {got}")
        else:
            report.count("line numbers looked up")
    prose = "\n".join(r for r in chapter.split("\n") if not r.startswith(("<!--", ">")))
    marked = {r["line"] for r in unit["scan"]}
    for m in re.finditer(r"\b[Ll]ines? (\d+)(?:(?:,| to| and| or) (\d+))?", prose):
        for n in filter(None, m.groups()):
            if int(n) not in rows and int(n) not in marked:
                report.bad(where, f"lines: the chapter names line {n} and no row checks it: {prose[max(0, m.start() - 30):m.end() + 50]!r}")
    for r in unit["counts"]:
        if r["what"] == "word":
            got = texts.count(r["text"], r["word"])
        elif r["what"] == "lines":
            got = len(texts.lines(r["text"]))
        elif r["what"] == "own":
            got = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’-]*", r["of"]))
            if norm(r["of"]) not in norm(chapter):
                report.bad(where, f"counts: '{r['of'][:50]}' is not in the chapter")
        else:
            ends = [re.sub(r"[^a-z]", "", row.split()[-1].lower()) for row in texts.lines(r["text"])]
            seen, letters = [], ""
            for end in ends:
                hit = next((i for i, other in enumerate(seen) if rhymes(end, other, sounds)), None)
                if hit is None:
                    seen.append(end)
                    hit = len(seen) - 1
                letters += "ABCDEFGHIJKLMN"[hit]
            if letters != r["pattern"]:
                report.bad(where, f"counts: the rhymes of {r['text']} come out as {letters}, not {r['pattern']}")
            report.count("rhyme patterns worked out")
            continue
        if got != r["count"]:
            report.bad(where, f"counts: {r['what']} in {r.get('text', 'own words')}: {got}, not {r['count']}")
        else:
            report.count("counts made again")
        if norm(r["inText"]) not in norm(chapter):
            report.bad(where, f"counts: '{r['inText']}' is not in the chapter")
    for r in unit["scan"]:
        bad = texts.scan_problems(r, sounds)
        for b in bad:
            report.bad(where, f"beats: {r['name']}: {b}")
        report.count("marked lines checked against the dictionary", not bad)
    for r in unit["calc"]:
        if not re.fullmatch(r"[\d\s.*/+()-]+", r["expr"]) or abs(eval(r["expr"]) - r["equals"]) > 1e-9:
            report.bad(where, f"sums: {r['expr']} is not {r['equals']}")
        else:
            report.count("sums worked out again")
        if norm(r["inText"]) not in norm(chapter):
            report.bad(where, f"sums: '{r['inText']}' is not in the chapter")
    for name in unit["figures"]:
        report.count("drawings")
        if f"-{name}.svg)" not in chapter:
            report.bad(where, f"shape: the drawing {name} is in no section")
    if re.search(r"\[\[\w", chapter):
        report.bad(where, "shape: a [[mark]] was not filled in")


def rhymes(a, b, sounds):
    """Same sounds from the last strong vowel on, by the dictionary's own spelling of them (texts.endings)."""
    return a == b or bool(texts.endings(a) & texts.endings(b))


def check_taught(course, chapters, report):
    for unit in course["units"]:
        for term in unit["terms"]:
            stem = re.escape(term["term"]).replace(r"\ ", r"[\s-]+")
            pattern = re.compile(rf"(?<![\w-]){stem}(?:s|es)?(?![\w-])", re.I)
            for earlier in course["units"]:
                if earlier["order"] >= unit["order"] or earlier["id"] in term.get("allowEarly", []):
                    continue
                prose = re.sub(r"^>.*$", "", chapters[earlier["id"]], flags=re.M)
                m = pattern.search(prose)
                if m:
                    line = prose[max(0, m.start() - 50):m.end() + 50].replace("\n", " ")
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
            report.count("readings in his own words")
            if idea["kind"] != "skill" or not job.get("does") or not 3 <= len(job.get("points", [])) <= 6:
                report.bad(where, f"tasks: {idea['id']} needs kind skill, does, and three to six points")
            if idea["id"] in tested:
                report.bad(where, f"tasks: {idea['id']} is quizzed; he checks it himself")
        elif idea["id"] not in tested:
            report.bad(where, f"shape: no question tests {idea['id']}")
        own.add(idea["id"])
    if tasks != 1:
        report.bad(where, f"tasks: {tasks} readings; a unit has one")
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
        for m in pattern.finditer(re.sub(r'^>.*$', '', chapter, flags=re.M)):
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
                    prompt = ("A quiz question from a course for adults on how to read poems, stories and plays "
                              "closely. Pick the one correct option, copied exactly. Answer from what you know; "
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
    sounds = texts.pronunciations()
    chapters = {u["id"]: build.chapter_markdown(course, u) for u in course["units"]}
    for unit in course["units"]:
        own = {i["id"] for i in unit["ideas"]}
        if only in (None, unit["id"]):
            units.append(unit)
            check_shape(course, unit, chapters[unit["id"]], before, report)
            check_facts(course, unit, chapters[unit["id"]], report)
            check_quotes(course, unit, chapters[unit["id"]], report)
            check_numbers(unit, chapters[unit["id"]], report, sounds)
        before |= own
    check_taught(course, chapters, report)
    asked = [q for u in units for q in u["quiz"]]
    longest = [q["id"] for q in asked if len(q["correctAnswer"]) > max(len(o) for o in q["options"] if o != q["correctAnswer"])]
    report.notes.append(f"the key is the longest option in {len(longest)} of {len(asked)} questions")
    if len(asked) > 20 and len(longest) > 0.35 * len(asked):
        report.bad("quiz", f"shape: the key is the longest option in {len(longest)} of {len(asked)} questions")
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
