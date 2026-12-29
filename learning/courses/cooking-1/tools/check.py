#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["simplemma==2.0.0"]
# ///
"""The checks of Learning Cooking, Book 1 (course cooking-1). None of them is the writer.

    python3 learning/courses/cooking-1/tools/check.py              # every check that needs no model
    python3 learning/courses/cooking-1/tools/check.py --notes      # also the word counts and the lines a person should read
    python3 learning/courses/cooking-1/tools/check.py --blind      # also the local blind reader, one run at a time across
                                                                # sessions (learning/tools/.cache/reader.lock)

  worked   every line of arithmetic in a chapter's plain ``` blocks is recomputed (calc.py)
  answers  each "Your turn" answer with a `check` expression is recomputed, and its value is in its text
  keys     each procedure question's `compute` gives its key, and no other option
  quotes   each quote under "Where this comes from" is in the saved extract of that source (sources/<key>.txt),
           and each idea's and question's quote is in the chapter
  taught   a glossary term is not used before the unit that teaches it (allowEarly lists reasons)
  claims   none of the claims the book must not make; no score, streak or guilt line on a day card
  safety   every unit has "Before you start"
  habits   every unit has one, with its log; none is quizzed
  evidence every wellness fact has a level (settled, promising, notShown) and a source quote, and is printed under that level
  recipes  the facts line, good-source words, note, diet and allergens are computed again from the ingredients; grams agree
           with the household measure; the safe temperature is in the method; dried beans are boiled hard for 30 minutes;
           rice water is in the range the book teaches; every ingredient is used; a way down does what it says; the notes
           stay small and on a third of the recipes at most
  usda     the food values a chapter prints are the ones in sources/fdc/foods.json
  blind    the local reader (another model family) answers each concept and fact question without the key; a dispute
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
import nutrition  # noqa: E402
import recipes  # noqa: E402

LEARNING = build.LEARNING
LOCK = LEARNING / "tools" / ".cache" / "reader.lock"
ACCEPTED = build.COURSE_DIR / "reader-accepted.json"
LOGS = re.compile(r"^self$")
CLAIMS = re.compile(r"trains? your brain|(protects?|boosts?) (your|the) (brain|memory)|(boosts?|strengthens?) (your |the )?immun|adds? years|burns? fat|lose weight|weight loss|"
                    r"detox|cleans(e|ing)\b|super-?food|anti-inflammatory|fights? cancer|prevents? cancer|proven to|guarantee|miracle|cures?\b|superpower", re.I)
SCOLD = re.compile(r"!|warning|caution|unhealthy|bad for|too much|danger|⚠|avoid|careful|limit", re.I)
LEVELS = ("settled", "promising", "notShown")
COOKED_TO = {"chicken-thigh": 165, "beef-chuck": 145, "salmon": 145, "cod": 145, "egg": 160}
RICE = {"white-rice": (1.5, 2.0), "brown-rice": (2.0, 2.5)}
SAID = {"canola-oil": "oil", "olive-oil": "oil", "chicken-thigh": "chicken", "chicken-broth": "broth", "canned-tomato": "tomato", "beef-chuck": "beef|meat",
        "whole-wheat-bread": "bread|toast", "italian-bread": "bread|toast", "black-pepper": "pepper", "red-pepper": "pepper", "green-pepper": "pepper|vegetables",
        "cumin-seed": "cumin", "coriander-seed": "coriander", "cayenne": "cayenne|chile", "lemon-juice": "lemon", "lime-juice": "lime", "red-wine-vinegar": "vinegar",
        "cider-vinegar": "vinegar", "whole-wheat-pasta": "pasta", "white-rice": "rice", "brown-rice": "rice", "risotto-rice": "rice", "red-lentils": "lentils",
        "pinto-beans": "beans", "kidney-beans": "beans", "white-beans": "beans", "green-beans": "beans", "parmesan": "cheese", "cheddar": "cheese",
        "greek-yogurt": "yogurt", "whole-wheat-flour": "flour", "jalapeno": "chile", "ancho": "chile", "popcorn": "kernels|popcorn", "bok-choy": "bok choy",
        "sweet-potato": "sweet potato", "sesame-seeds": "seeds", "scallion": "scallion|green", "blueberries": "berries", "maple-syrup": "syrup", "romaine": "leaves",
        "tomato-paste": "tomato paste", "soy-sauce": "soy sauce", "chili-powder": "chili powder", "baking-powder": "baking powder", "sesame-oil": "sesame oil",
        "almonds": "almonds", "cucumber": "cucumber|vegetables", "carrot": "carrot|vegetables", "parsley": "parsley|herbs", "chives": "chives|herbs", "thyme": "thyme"}
GUILT = re.compile(r"\bstreaks?\b|you missed|you skipped|catch up|make up for|don't break|failed", re.I)
POINTS = re.compile(r"\b(the (text|passage|chapter|worked example)|above|below)\b", re.I)


def norm(t):
    for a, b in (("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"')):
        t = t.replace(a, b)
    return re.sub(r"\s+", " ", t).strip()


def words(markdown):
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’.,%-]*", re.sub(r"<!--.*?-->|```.*?```", " ", markdown, flags=re.S)))


def compute(expression):
    return eval(expression, {"__builtins__": {}, "clock": calc.clock})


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
    for part in ("example", "idea", "worked", "yourTurn", "habit", "story", "today"):
        c.markdown(s[part], f"{where} {part}")
    report.count("worked lines recomputed", c.checked)
    report.problems += c.problems
    report.notes += [f"not computable: {u}" for u in c.unchecked]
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
    # ideas, habits, questions
    own, habits = [], set()
    for i in unit["ideas"]:
        if not i["id"].startswith(f"u{unit['order']:02d}."):
            report.bad(where, f"idea {i['id']} is not named for its unit")
        for n in i["needs"]:
            if n not in before and n not in own:
                report.bad(where, f"idea {i['id']} needs {n}, not taught before it")
        if norm(i["quote"]) not in norm(chapter):
            report.bad(where, f"idea {i['id']}: its quote is not in the chapter")
        own.append(i["id"])
        if i["kind"] == "skill":
            habits.add(i["id"])
        if "habit" in i.get("x", {}):
            report.count("habits")
            if not LOGS.match(i["x"]["habit"]["log"]):
                report.bad(where, f"{i['id']}: log {i['x']['habit']['log']}")
    if not any("habit" in i.get("x", {}) for i in unit["ideas"]):
        report.bad(where, "no habit")
    tested = {q["concept"] for q in unit["quiz"]}
    for i in own:
        kind = next(x for x in unit["ideas"] if x["id"] == i)
        if i not in habits and i not in tested:
            (report.notes.append if kind["kind"] == "fact" else lambda m: report.bad(where, m))(f"{where}: no question tests {i}")
    check_evidence(unit, where, report)
    check_numbers(unit, chapter, where, report)
    if not 5 <= len(unit["quiz"]) <= 10:
        report.bad(where, f"{len(unit['quiz'])} questions")
    for q in unit["quiz"]:
        o = q["options"]
        if len(set(o)) != 4 or q["correctAnswer"] not in o:
            report.bad(where, f"{q['id']}: four different options with the key among them")
        if q["concept"] not in own and q["concept"] not in before:
            report.bad(where, f"{q['id']}: {q['concept']} is not an idea of the book so far")
        if any("habit" in i.get("x", {}) and i["id"] == q["concept"] for i in unit["ideas"]):
            report.bad(where, f"{q['id']}: it quizzes a habit")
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
    # days, claims, length, safety
    if [d["day"] for d in unit["days"]] != list(range(1, 8)) or not all(d["new"] and d["review"] and d["do"] for d in unit["days"]):
        report.bad(where, "seven full day cards")
    for d in unit["days"]:
        if GUILT.search(json.dumps(d)):
            report.bad(where, f"day {d['day']}: a score or guilt line")
    told = re.sub(r"^   - \*\*[A-D]\.\*\* .*$", "", chapter, flags=re.M)         # a quiz's wrong options are not claims
    for m in CLAIMS.finditer(told + "\n".join(q["correctAnswer"] for q in unit["quiz"])):
        report.bad(where, f"claim: '{m.group(0)}'")
    n = words(chapter)
    report.notes.append(f"{where}: {n} words")
    if not 1500 <= n <= 2900:
        report.bad(where, f"{n} words")
    if not s["safety"]:
        report.bad(where, "no 'Before you start'")
    for l in chapter.splitlines():
        if "mChatAI" in l and not l.startswith("<!--"):
            report.notes.append(f"{where}: names mChatAI: {l[:200]}")
    return own


def check_evidence(unit, where, report):
    ideas = {i["id"]: i for i in unit["ideas"]}
    printed = {}
    for w in unit["forYou"]:
        for i in w.get("ideas", []):
            printed[i] = w
        if w["level"] is not None and (w["level"] not in LEVELS or not w.get("ideas")):
            report.bad(where, f"a wellness line needs a level and an idea: {w['text'][:60]}")
    cited = {i for c in unit["cites"] for i in c["ideas"]}
    for i, idea in ideas.items():
        level = idea.get("x", {}).get("evidence")
        if level is None:
            if i in printed:
                report.bad(where, f"{i} is printed as wellness and has no evidence level")
            if idea["kind"] == "fact" and i not in cited:
                report.bad(where, f"{i} is a fact with no source")
            continue
        report.count("wellness facts")
        if level not in LEVELS:
            report.bad(where, f"{i}: evidence {level}")
        if i not in cited:
            report.bad(where, f"{i} is a wellness fact with no source quote")
        w = printed.get(i)
        if w is not None:
            if w["level"] != level:
                report.bad(where, f"{i} is {level} and printed under {w['level']}")
        elif norm(idea["quote"]) not in norm(unit["sections"]["safety"]):
            report.bad(where, f"{i} is a wellness fact printed without its level")


def check_numbers(unit, chapter, where, report):
    """The USDA values and the recipe facts a chapter prints, computed again."""
    for u in unit["usda"]:
        v = nutrition.FOODS[u["food"]]["per100g"].get(u["nutrient"], 0) * u["grams"] / 100
        shown = u["prints"]
        if u.get("dv"):
            v = v / nutrition.DV[u["nutrient"]]
        elif shown.endswith("%"):
            v = v / u["grams"]
        report.count("food values checked")
        step = 10 if u["prints"] == "70" else None
        if (step and round(v / step) * step != float(shown)) or (not step and not calc.matches(v, shown)) or shown not in chapter:
            report.bad(where, f"{u['food']} {u['nutrient']}: {v:.4g}, printed {shown}")
    for f in unit["recipeFacts"]:
        v = nutrition.compute(recipes.load(f["recipe"]))["nutrition"][f["nutrient"]]
        n = float(re.search(r"[\d.]+", f["prints"]).group(0))
        report.count("recipe facts quoted in a chapter")
        if abs(v - n) > (5 if f["nutrient"] in ("sodium", "calories") else 0.5) or f["prints"] not in chapter:
            report.bad(where, f"{f['recipe']} {f['nutrient']}: {v:.4g}, printed {f['prints']}")


def check_recipe(r, course, report):
    where, steps = r["id"], " ".join(r["steps"])
    unit = next(u for u in course["units"] if u["order"] == r["unit"])
    report.count("recipes")
    x = nutrition.compute(r)
    for k, v in x.items():
        if r["x"].get(k) != v:
            report.bad(where, f"{k} is not what its ingredients give: {r['x'].get(k)} / {v}")
    if r["technique"] not in {i["id"] for i in unit["ideas"]}:
        report.bad(where, f"technique {r['technique']} is not an idea of unit {r['unit']}")
    if r["tested"] is not False:
        report.bad(where, "says it was cooked")
    if r["handsOn"] > r["minutes"]:
        report.bad(where, "more minutes at the stove than in all")
    for i in r["ingredients"]:
        food = nutrition.FOODS[i["food"]]
        want = i["qty"] * food["units"].get(i["unit"], float("nan"))
        report.count("ingredient weights")
        if not abs(i["grams"] - want) <= max(0.03 * want, 0.6):
            report.bad(where, f"{i['food']}: {i['qty']} {i['unit']} is {want:.0f} g, printed {i['grams']}")
        said = SAID.get(i["food"], i["food"].replace("-", " "))
        words = said + ("|vegetables" if food["animal"] == "" else "") + "|everything"
        if not re.search(rf"\b({words})", steps, re.I) and not re.search(rf"\b({said}\w*)", i.get("called", "zzz") + " ", re.I):
            report.bad(where, f"{i['food']} is never used in the method")
        need = COOKED_TO.get(i["food"])
        if need and need not in r.get("safeTemp", []):
            report.bad(where, f"{i['food']} needs {need}°F in safeTemp")
    for t in r.get("safeTemp", []):
        done = f"{t}°F" in steps or (t == 160 and re.search(r"\bset\b", steps)) or (t == 145 and "fork" in steps)
        report.count("safe temperatures")
        if not done:
            report.bad(where, f"{t}°F, or how to see it, is not in the method")
    if any(i["food"] in ("kidney-beans", "pinto-beans", "white-beans") for i in r["ingredients"]):
        report.count("bean rule")
        whole = steps + " ".join(i.get("prep", "") for i in r["ingredients"])
        if not (re.search(r"boil(ed)? (hard )?(for )?(thirty|30) minutes", whole) and "soak" in whole):
            report.bad(where, "dried beans without the soak and the hard 30-minute boil")
    if re.search(r"(?<!Never start dried kidney beans in a )slow cooker", steps):
        report.bad(where, "slow cooker")
    for grain, (low, high) in RICE.items():
        for i in r["ingredients"]:
            if i["food"] == grain:
                cups = lambda y: y["qty"] / {"cup": 1, "tbsp": 16}[y["unit"]]
                water = [y for y in r["ingredients"] if y["food"] == "water"]
                ratio = cups(water[0]) / cups(i)
                report.count("rice and water")
                if not low <= ratio <= high:
                    report.bad(where, f"{ratio:.2f} cups of water to one of {grain}")
    salt = 100 * sum(i["grams"] * i.get("kept", 1) for i in r["ingredients"] if i["food"] == "salt") / x["foodGrams"]
    if salt > 1.2:
        report.bad(where, f"salt is {salt:.1f}% of the food")
    # the little note
    for k in x["higherIn"]:
        way = r.get("wayDown", {}).get(k)
        if not way:
            report.bad(where, f"no way down for {k}")
            continue
        after, before = (sum(nutrition.counted(i, k) for i in y["ingredients"]) for y in (nutrition.changed(r, way["change"]), r))
        drop = 100 * (1 - after / before)
        report.count("ways down computed")
        if abs(drop - way["drop"]) > 5:
            report.bad(where, f"way down for {k}: {drop:.0f}%, not {way['drop']}%")
    if SCOLD.search(x["note"]) or CLAIMS.search(json.dumps(r, ensure_ascii=False)):
        report.bad(where, "a scolding or claiming word")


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
                    prompt = ("A quiz question from a course for adults on home cooking, food safety, food history and what studies say about food. "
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
    every = recipes.everything()
    for r in every:
        check_recipe(r, course, report)
    for unit in course["units"]:
        own = [r["id"] for r in every if r["unit"] == unit["order"]]
        if len(own) != 3 or unit["dish"] not in own:
            report.bad(unit["id"], f"three recipes with its dish among them: {own}")
    noted = [r["id"] for r in every if r["x"]["note"]]
    report.counts["recipes with a note"] = len(noted)
    if len(noted) > len(every) / 3:
        report.bad("recipes", f"{len(noted)} of {len(every)} carry a note: the food should change, not the note")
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
