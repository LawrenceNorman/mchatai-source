#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["simplemma==2.0.0"]
# ///
"""The language checks of a course (Phase LE, plan §5, checks 1 to 3), for any language in learning/languages/.
Every line a unit prints or speaks in the language it teaches must pass all three before the unit is "checked".

    uv run learning/tools/check_language.py french-1                 # every unit that has prose
    uv run learning/tools/check_language.py french-1 --unit u02-cafe
    uv run learning/tools/check_language.py french-1 --no-reader     # checks 1 and 2 only (no model)
    uv run learning/tools/check_language.py --fixture learning/tools/fixtures/french-checks.json
    uv run learning/tools/check_spanish.py spanish-1                 # the same tool under its first name

1. Taught before used. Every word is taught in this unit or an earlier one: as printed, or by its dictionary form
   (mesas → mesa). A taught phrase covers its words where it stands. Names of the story's people and places,
   numbers in digits, and a line's own `gloss` are allowed.
2. Grammar in scope. A verb form is allowed when the unit, or an earlier one, opens its tense (the unit's
   `grammar` keys) or lists the form itself. A form the language's module does not make is refused. French and
   Portuguese also refuse two words that must be written as one (à le, em o) and a missing French elision.
3. The blind reader. A model from a different family than the writer (learning/local-checks.json; free, on this
   Mac) sees only the line, translates it and judges it. A line it calls wrong or stiff fails, and so does a
   line whose translation does not mean what the course's English says (judged in a separate call that sees
   only the two English sentences).

A failed line is rewritten or cut. It never ships on a split vote. Check 5 of the plan, a fluent person reading a
sample of every unit, stands behind all of this.
"""
import argparse
import hashlib
import json
import os
import pathlib
import re
import sys
import urllib.request

import check_course
import language

ROOT = pathlib.Path(__file__).resolve().parents[2]
CONFIG = json.loads((ROOT / "learning/local-checks.json").read_text())
READER_CACHE = pathlib.Path(__file__).resolve().parent / ".cache" / "blind-reader.json"
CLITICS = ("nos", "los", "las", "les", "me", "te", "se", "lo", "la", "le")     # Spanish: on an infinitive
ITALICS = re.compile(r"(?<![*\w])\*([^*\n]+)\*(?![*\w])")
ALWAYS = -1   # known before unit 0: names, places, a line's own gloss
REFLEXIVE_PRONOUNS = {"fr": ("me", "te", "se", "nous", "vous"), "pt": ("me", "te", "se", "nos")}


def code_of(entry):
    """The language a pair is in: the key beside `en`."""
    return next(key for key in entry if key != "en")


class Knowledge:
    """What a learner knows after each unit, and where each thing is first taught."""

    def __init__(self, course):
        self.units = course["units"]
        self.code = course["teaches"]
        self.lang = language.get(self.code)
        self.printed, self.lemmas, self.verbs, self.grammar = {}, {}, {}, {}
        self.adjectives = {}    # printed form → first unit: a participle taught as a describing word
        self.listed = {}        # verb without its pronoun → as the course lists it (se lever)
        self.form_of = set()    # verbs met only through one of their forms (soy → ser) so far
        self.phrases = {}       # token tuple → first unit
        for person in course["story"]["people"]:
            self._phrase(person["name"], ALWAYS)
            self._phrase(person["name"].split()[-1], ALWAYS)
        for place in course["story"].get("places", []):
            self._phrase(place, ALWAYS)
        for unit in self.units:
            n = unit["order"]
            for key in unit.get("grammar", []):
                self.grammar.setdefault(key, n)
            for word in check_course.taught(unit):
                self._learn(word, n)
        self.verb_forms = {}    # printed form → {(verb, tense, person)}
        for verb in set(self.verbs) | self.form_of:
            for form, tags in self.lang.grammar.forms(self.listed.get(verb, verb)).items():
                self.verb_forms.setdefault(form, set()).update((verb, *tag) for tag in tags)

    def tokens(self, text):
        """The words of a line as they are compared: an elided word is its whole self (j' → je), except l',
        which hides whether it is le or la."""
        words = self.lang.tokens(text)
        if self.code == "es":
            return words
        out = []
        for index, word in enumerate(words):
            full = self.lang.elisions.get(word, word) if word != "l'" else word
            if word == "s'" and index + 1 < len(words) and words[index + 1] in ("il", "ils"):
                full = "si"
            out.append(full)
        return out

    def expand(self, words):
        """(words, what each was printed as). al → a el, du → de le, na → em a: "enfrente del banco" is the
        taught "enfrente de" plus el banco."""
        out, origin = [], []
        for word in words:
            for part in self.lang.contractions.get(word, (word,)):
                out.append(part)
                origin.append(word)
        return out, origin

    def _phrase(self, text, n):
        self._keep(tuple(self.tokens(text)), n)

    def _keep(self, key, n):
        if key:
            self.phrases.setdefault(key, n)

    def _learn(self, word, n):
        kind, spanish = word["kind"], self.code == "es"
        for text in [word[self.code]] + word.get("also", []):
            words = self.tokens(check_course.printed(text))
            if not spanish and kind == "verb":
                listed = check_course.printed(text)
                verb = self.lang.grammar.base(listed)
                if " " not in verb:
                    self.printed.setdefault(verb, n)
                    self.verbs.setdefault(verb, n)
                    self.listed.setdefault(verb, listed)
                    if self.lang.grammar.is_reflexive(listed):        # its pronouns come with it
                        for pronoun in REFLEXIVE_PRONOUNS.get(self.code, ()):
                            self.printed.setdefault(pronoun, n)
                    continue
            if kind == "phrase" or (len(words) > 1 and kind != "noun"):
                self._phrase(text, n)
                continue
            if kind == "noun" and len(words) > 1:
                if spanish:
                    for article in words[:-1]:              # "el café": the learner meets el with it
                        self.printed.setdefault(article, n)
                else:
                    if words[0] in self.lang.articles:
                        self.printed.setdefault(words[0], n)
                        words = words[1:]
                    if len(words) > 1:                      # la salle de bain
                        self._keep(tuple(words), n)
                        continue
            bare = words[-1]
            self.printed.setdefault(bare, n)
            if kind == "adjective":
                self.adjectives.setdefault(bare, n)
            if kind == "verb":
                self.verbs.setdefault(bare, n)
            elif kind != "form":
                self.lemmas.setdefault(self.lang.lemma(bare), n)
        if kind in ("noun", "adjective", "word"):
            self.lemmas.setdefault(check_course.dictionary_form(word, self.code), n)
        if kind == "form" and word.get("of"):                  # known to the paradigm, not taught as a whole
            of = word["of"]
            if not spanish:
                listed = check_course.printed(of)
                of = self.lang.grammar.base(listed)
                self.listed.setdefault(of, listed)
            self.form_of.add(of)

    def first(self, *places):
        found = [table[key] for table, key in places if key in table]
        return min(found) if found else None

    def opens(self, verb, tense, person):
        """The first unit at which this verb form is allowed, or None if the course never opens it."""
        taught = self.verbs.get(verb)
        if taught is None:
            return None
        if tense == "infinitive":
            return taught
        scope = self.lang.grammar.scope_keys(verb, tense, person)
        keys = [self.grammar[key] for key in scope if key in self.grammar]
        return max(taught, min(keys)) if keys else None

    def problems(self, text, n, gloss=()):
        """(check number, message) for each word of `text` a learner at unit n has not been taught."""
        words, origin = self.expand(self.tokens(text))
        covered = [False] * len(words)
        phrases = dict(self.phrases)
        for item in gloss:
            phrases.setdefault(tuple(self.tokens(item[self.code])), ALWAYS)
        phrases = {tuple(self.expand(phrase)[0]): first for phrase, first in phrases.items()}
        if self.code == "fr":       # il y a, asked: y a-t-il
            for phrase, first in list(phrases.items()):
                for start in range(len(phrase) - 2):
                    if phrase[start:start + 3] == ("il", "y", "a"):
                        phrases.setdefault(phrase[:start] + ("y", "a", "il") + phrase[start + 3:], first)
        for phrase, first in sorted(phrases.items(), key=lambda item: -len(item[0])):
            if first > n:
                continue
            size = len(phrase)
            for start in range(len(words) - size + 1):
                if tuple(words[start:start + size]) == phrase and not any(covered[start:start + size]):
                    covered[start:start + size] = [True] * size
        found = []
        line_rules = getattr(self.lang.grammar, "line_problems", None)
        if line_rules:
            found += [(2, message) for message in line_rules(text, set(self.verbs))]
        for index, (word, done) in enumerate(zip(words, covered)):
            if done:
                continue
            if self.code != "es":
                # A contraction taught as a word of its own stands as it is.
                if origin[index] != word and self.printed.get(origin[index], 10 ** 6) <= n:
                    continue
                # vingt et un, vinte e cinco: the joining word of a number said in pieces.
                numbers = self.lang.number_words
                if (word == self.lang.data.get("numberJoiner") and 0 < index < len(words) - 1
                        and words[index - 1] in numbers and words[index + 1] in numbers):
                    continue
                standing, past = self._past(words, index, n)
                if standing:
                    found += past
                    continue
            found += self._word(word, n)
        return found

    def _past(self, words, index, n):
        """A French participle after avoir or être is a passé composé, whatever else the word could be."""
        rule = getattr(self.lang.grammar, "past_problem", None)
        word = words[index]
        verbs = {(verb, self.lang.grammar.is_reflexive(self.listed.get(verb, verb)))
                 for verb, tense, _ in self.verb_forms.get(word, ()) if tense == "past"}
        if not rule or not verbs:
            return False, []
        if self.adjectives.get(word, 10 ** 6) <= n and index and words[index - 1] not in self.lang.grammar.AVOIR:
            return False, []                    # c'est fermé, taught as a describing word
        standing, message = rule(words, index, verbs)
        if not standing:
            only_past = all(tense == "past" for _, tense, _ in self.verb_forms[word])
            if only_past and index and words[index - 1] == "je" and self.printed.get(word, 10 ** 6) > n:
                return True, [(2, f"'je {word}' needs j'ai or je suis")]
            return False, []
        if message:
            return True, [(2, message)]
        opened = [self.opens(verb, "past", "je") for verb, _ in verbs]
        if any(first is not None and first <= n for first in opened):
            return True, []
        later = [first for first in opened if first is not None]
        verb = sorted(verbs)[0][0]
        if not later and self.verbs.get(verb, 10 ** 6) > n:
            return True, [(1, f"'{word}' is a form of {verb}, not taught by unit {n}")]
        return True, [(2, f"'{word}' is the past of {verb}, which opens in unit {min(later)}" if later
                       else f"'{word}' is the past of {verb}, which this course does not teach")]

    def _word(self, word, n):
        lang = self.lang
        if word in lang.interjections or self.printed.get(word, 10 ** 6) <= n:
            return []
        if word == "l'" and min(self.printed.get(w, 10 ** 6) for w in ("le", "la")) <= n:
            return []
        if word in lang.contractions:
            return [problem for part in lang.contractions[word] for problem in self._word(part, n)]
        lemma = lang.lemma(word)
        if self.lemmas.get(lemma, 10 ** 6) <= n:
            return []        # a noun's plural, an adjective's other endings
        tags = self.verb_forms.get(word, set())
        if self.code == "es":
            for base in [word[:-len(c)] for c in CLITICS if word.endswith(c) and len(word) > len(c) + 2]:
                tags |= {tag for tag in self.verb_forms.get(base, set()) if tag[1] == "infinitive"}
        if tags:
            opened = [(self.opens(*tag), tag) for tag in tags]
            if any(first is not None and first <= n for first, _ in opened):
                return []
            verb, tense, person = sorted(tags)[0]
            if self.verbs.get(verb, 10 ** 6) > n:
                taught = self.verbs.get(verb)
                where = f"taught in unit {taught}" if taught is not None else "not taught as a verb"
                return [(1, f"'{word}' is a form of {verb}, {where}")]
            later = [first for first, _ in opened if first is not None]
            what = "the infinitive" if tense == "infinitive" else f"the {tense} ({person})"
            return [(2, f"'{word}' is {what} of {verb}, which opens in unit {min(later)}" if later
                     else f"'{word}' is {what} of {verb}, which this course does not teach")]
        if lemma in self.verbs:
            which = ("the present and the preterite only" if self.code == "es"
                     else "the present, and the past for one person only")
            return [(2, f"'{word}' is a form of {lemma} this course does not teach (it teaches {which})")]
        later = self.first((self.printed, word), (self.lemmas, lemma))
        return [(1, f"'{word}' is not taught by unit {n}" + (f" (unit {later} teaches it)" if later is not None else ""))]


# ── check 3: the blind reader ─────────────────────────────────────────────────

def _ask(prompt, schema):
    reader = CONFIG["blindReader"]
    # A thinking model sometimes runs on until the timeout, or answers with nothing: ask again, twice.
    # At temperature 0 the same question runs on the same way every time (seven lines of units 0, 3 and 4
    # stayed unread through two runs, 2026-12-26), so each retry changes what the config's `retries` says:
    # other options, or thinking off. The first try is always the configured reader.
    tries = [{}] + reader.get("retries", [{}, {}])
    silences = []
    for change in tries:
        think = change["think"] if "think" in change else reader.get("think")
        body = json.dumps({"model": reader["model"], "stream": False, "format": schema,
                           "options": {**reader["options"], **change.get("options", {})},
                           **({"think": think} if think is not None else {}),
                           "messages": [{"role": "user", "content": prompt}]}).encode()
        request = urllib.request.Request(f"{reader['base']}/api/chat", data=body,
                                         headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=reader["timeoutSeconds"]) as response:
                answer = json.loads(json.loads(response.read())["message"]["content"])
            if "think" in change:
                answer["think"] = change["think"]       # a verdict given without thinking says so
            return answer
        except (TimeoutError, OSError, ValueError, KeyError) as error:
            # Say which: a reader that thinks past the time limit needs a different cure than one that answers with nothing.
            silences.append("timed out" if "timed out" in str(error) else "no usable answer")
    raise ReaderSilent(", ".join(silences))


class ReaderSilent(Exception):
    """The blind reader gave no usable answer in three tries."""


READER_SCHEMA = {"type": "object", "required": ["translation", "verdict", "problem"], "properties": {
    "translation": {"type": "string"}, "verdict": {"type": "string", "enum": ["ok", "wrong", "stiff"]},
    "problem": {"type": "string"}}}
MEANING_SCHEMA = {"type": "object", "required": ["same", "why"], "properties": {
    "same": {"type": "boolean"}, "why": {"type": "string"}}}


class BlindReader:
    def __init__(self, code="es"):
        reader = CONFIG["blindReader"]
        if reader["family"] == CONFIG["writerFamily"]:
            sys.exit("learning/local-checks.json: the blind reader must not be the writer's model family")
        # Spanish's prompts are the reader's own entry; another language names its three under `languages`,
        # and keeps its verdicts in its own file under its own tag.
        prompts = reader if code == "es" else CONFIG.get("languages", {}).get(code)
        if not prompts:
            sys.exit(f"learning/local-checks.json names no reader prompts for {code!r}")
        self.cache_file = READER_CACHE if code == "es" else READER_CACHE.with_name(f"blind-reader-{code}.json")
        self.prompt = (ROOT / prompts["prompt"]).read_text()
        self.meaning = (ROOT / prompts["meaningPrompt"]).read_text()
        self.in_scene = (ROOT / prompts["contextPrompt"]).read_text()
        think = f"|think={reader['think']}" if "think" in reader else ""     # unset = the model's default
        self.tag = hashlib.sha1((reader["model"] + think + self.prompt + self.meaning).encode()).hexdigest()[:12]
        # The second look has its own tag, so changing its prompt leaves the single-line verdicts cached.
        self.scene_tag = hashlib.sha1((reader["model"] + think + self.in_scene + self.meaning).encode()).hexdigest()[:12]
        self.cache = json.loads(self.cache_file.read_text()) if self.cache_file.exists() else {}
        self.calls = 0
        self.unthought = 0      # lines whose verdict came from a retry with thinking off

    def judge(self, es, en=None, before=()):
        """(passed, the reader's answer). Cached by model, prompts and line.
        A line of a scene the reader understood differently alone gets a second look with the lines before it
        (`before`), as a listener hears it: a dropped or unnamed "she", "you" or "it" is settled by the scene.
        Only a meaning dispute gets it; a line the reader calls wrong or stiff alone stays a problem."""
        passed, answer = self._judge(self.tag, self.prompt.replace("{{line}}", es), es, en)
        if passed or not before or answer["verdict"] != "ok":
            return passed, answer
        scene = "\n".join(before)
        second_passed, second = self._judge(self.scene_tag, self.in_scene.replace("{{before}}", scene).replace(
            "{{line}}", es), es, en, scene)
        if second["verdict"] == "unread":
            return False, second
        return second_passed, {**second, "inScene": True}

    def _judge(self, tag, prompt, es, en, scene=""):
        key = hashlib.sha1(f"{tag}|{scene + '|' if scene else ''}{es}|{en or ''}".encode()).hexdigest()
        if key not in self.cache:
            try:
                answer = _ask(prompt, READER_SCHEMA)
                self.calls += 1
                if en and answer["verdict"] == "ok":
                    match = _ask(self.meaning.replace("{{a}}", en).replace("{{b}}", answer["translation"]), MEANING_SCHEMA)
                    self.calls += 1
                    answer["same"], answer["why"] = match["same"], match["why"]
                    if "think" in match:
                        answer["think"] = match["think"]
            except ReaderSilent as silent:
                # Not cached: the next run asks again. The line counts as not passed until it is read.
                return False, {"verdict": "unread",
                               "problem": f"the reader gave no answer in three tries ({silent}); run the check again"}
            # Another run may have saved verdicts since this one started: keep theirs too.
            if self.cache_file.exists():
                self.cache = {**json.loads(self.cache_file.read_text()), **self.cache}
            self.cache[key] = answer
            self.cache_file.parent.mkdir(exist_ok=True)
            scratch = self.cache_file.with_suffix(f".{os.getpid()}.tmp")     # never leave half a cache
            scratch.write_text(json.dumps(self.cache, ensure_ascii=False, indent=1))
            scratch.replace(self.cache_file)
        answer = self.cache[key]
        self.unthought += answer.get("think") is False
        return answer["verdict"] == "ok" and answer.get("same", True), answer

    @staticmethod
    def describe(answer):
        scene = ", even with the lines before it" if answer.get("inScene") else ""
        scene += " (answered without thinking)" if answer.get("think") is False else ""
        if answer["verdict"] != "ok":
            return f"the reader says {answer['verdict']}{scene}: {answer['problem']}"
        return f"the reader understood something else{scene}: \"{answer['translation']}\" ({answer.get('why', '')})"


def accepted_lines(course_id, code="es"):
    """(the line, English) → why, for disputes a person looked at and accepted: courses/<id>/reader-accepted.json.
    Keyed by the exact line, so a line edited after it was accepted is judged again."""
    path = ROOT / "learning/courses" / course_id / "reader-accepted.json"
    if not path.exists():
        return {}
    return {(row[code], row.get("en")): row["why"] for row in json.loads(path.read_text())["accepted"]}


# ── what a unit says ──────────────────────────────────────────────────────────

SCENE_LINES = 3      # how many lines before a dialogue or story line the reader's second look sees


def unit_lines(unit):
    """(where, the line, English or None, gloss, whole line?, the scene's lines before it) for everything a unit
    prints or speaks in the language it teaches. Only dialogue and story lines have a scene; the rest stand alone.
    Italics inside the chapter's English prose is checked word by word (checks 1 and 2), not read."""
    lines = []
    code = code_of(unit["title"])
    dialogue = unit.get("dialogue", [])
    said = [f"{line['speaker']}: {line[code]}" if line.get("speaker") else line[code] for line in dialogue]
    for index, line in enumerate(dialogue):
        lines.append((f"dialogue {index + 1}", line[code], line["en"], line.get("gloss", []), True,
                      said[max(0, index - SCENE_LINES):index]))
    for index, line in enumerate(unit.get("sayIt", [])):
        lines.append((f"say it {index + 1}", line[code], line["en"], line.get("gloss", []), True, []))
    story = unit.get("story")
    if story:
        lines.append(("story title", story["title"][code], story["title"]["en"], [], True, []))
        told = [line[code] for line in story["sentences"]]
        for index, line in enumerate(story["sentences"]):
            lines.append((f"story {index + 1}", line[code], line["en"], line.get("gloss", []), True,
                          told[max(0, index - SCENE_LINES):index]))
    if unit["mission"].get("opening"):
        lines.append(("mission opening", unit["mission"]["opening"], None, [], True, []))
    for index, line in enumerate(unit["mission"].get("fallbackLines", [])):
        lines.append((f"mission line {index + 1}", line, None, [], True, []))
    chapter = unit.get("chapter")
    if chapter:
        gloss = chapter.get("gloss", [])
        for index, line in enumerate(chapter["examples"]):
            lines.append((f"example {index + 1}", line[code], line["en"], line.get("gloss", []), True, []))
        for field in ("opening", "howItWorks", "wordsIntro", "inTheWild", "storyIntro", "closing"):
            for match in ITALICS.finditer(chapter.get(field, "")):
                lines.append((f"chapter {field}", match.group(1), None, gloss, False, []))
        for index, item in enumerate(chapter["checkYourself"]):
            for part in ("question", "answer"):
                for match in ITALICS.finditer(item[part]):
                    lines.append((f"check yourself {index + 1}", match.group(1), None, gloss, False, []))
    return lines


def check_unit(knowledge, reader, unit, accepted=None):
    """(problems, accepted disputes). A dispute on a line in reader-accepted.json is listed, not counted."""
    problems, kept = [], []
    seen = set()
    for where, es, en, gloss, whole, before in unit_lines(unit):
        for number, message in knowledge.problems(es, unit["order"], gloss):
            problems.append((number, where, es, message))
        if reader and whole and (es, en) not in seen:
            seen.add((es, en))
            passed, answer = reader.judge(es, en, before)
            if passed:
                continue
            if answer["verdict"] != "unread" and (es, en) in (accepted or {}):
                kept.append((where, es, reader.describe(answer), accepted[(es, en)]))
            else:
                problems.append((3, where, es, reader.describe(answer)))
    return problems, kept


def run_course(args):
    course = check_course.load(args.course)
    shape = check_course.check(course)
    if shape:
        sys.exit("The course file has problems; run check_course.py first:\n  " + "\n  ".join(shape))
    knowledge = Knowledge(course)
    reader = None if args.no_reader else BlindReader(course["teaches"])
    units = [u for u in course["units"] if (args.unit is None or u["id"] == args.unit)
             and (args.unit is not None or u["status"] != "outline")]
    if not units:
        sys.exit(f"No unit to check: {args.unit or 'every unit is still an outline'}")
    accepted = accepted_lines(args.course, course["teaches"])
    total = 0
    for unit in units:
        problems, kept = check_unit(knowledge, reader, unit, accepted)
        total += len(problems)
        lines = len(unit_lines(unit))
        print(f"{unit['id']}: {lines} {knowledge.lang.name} lines · {len(problems)} problems"
              + (f" · {len(kept)} reader disputes accepted" if kept else ""))
        for number, where, es, message in problems:
            print(f"  check {number} · {where} · {es}\n      {message}")
        for where, es, message, why in kept:
            print(f"  accepted · {where} · {es}\n      {message}\n      accepted: {why}")
    if reader:
        unthought = f" · {reader.unthought} verdicts given without thinking" if reader.unthought else ""
        print(f"\nblind reader: {CONFIG['blindReader']['model']} ({reader.calls} new calls, the rest cached){unthought}")
    print(f"{len(units)} units · {total} problems")
    sys.exit(1 if total else 0)


def run_fixture(args):
    fixture = json.loads(pathlib.Path(args.fixture).read_text())
    # `course` is a course id, a path to a course.json, or the few fields Knowledge reads, written in the fixture.
    course = fixture["course"]
    knowledge = Knowledge(course if isinstance(course, dict) else check_course.load(
        str(ROOT / course) if course.endswith(".json") else course))
    code = knowledge.code
    reader = None if args.no_reader else BlindReader(code)
    wrong = 0
    for case in fixture["cases"]:
        found = [f"check {number}: {message}" for number, message in knowledge.problems(case[code], case["unit"],
                                                                                        case.get("gloss", []))]
        if reader:
            passed, answer = reader.judge(case[code], case["en"])
            if not passed:
                found.append("check 3: " + BlindReader.describe(answer))
        got = "reject" if found else "pass"
        ok = got == case["expect"]
        wrong += not ok
        mark = "  " if ok else "✗ "
        print(f"{mark}{case['expect']:>6} → {got:6}  unit {case['unit']:>2}  {case[code]}")
        if found and (not ok or args.verbose):
            for line in found:
                print(f"            {line}")
        elif not ok:
            print(f"            expected to fail: {case.get('why', '')}")
    bad = [c for c in fixture["cases"] if c["expect"] == "reject"]
    good = [c for c in fixture["cases"] if c["expect"] == "pass"]
    print(f"\n{len(bad)} bad sentences, {len(good)} good · {wrong} judged wrongly")
    sys.exit(1 if wrong else 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("course", nargs="?", help="a course id (spanish-1)")
    parser.add_argument("--unit", help="check one unit, by id, even an outline")
    parser.add_argument("--fixture", help="run a fixture of known good and bad sentences instead")
    parser.add_argument("--no-reader", action="store_true", help="skip check 3 (no model call)")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()
    if args.fixture:
        run_fixture(args)
    elif args.course:
        run_course(args)
    else:
        parser.error("give a course id or --fixture")


if __name__ == "__main__":
    main()
