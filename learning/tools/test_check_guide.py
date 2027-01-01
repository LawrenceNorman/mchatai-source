#!/usr/bin/env python3
"""python3 -m unittest learning/tools/test_check_guide.py

A two-unit guide that passes, then one mistake at a time: each must be named by check_guide.check().
"""
import copy
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import check_guide  # noqa: E402


def day(n, material="u00.chapter"):
    return {"day": n, "new": {"text": "Read the chapter", "material": material},
            "review": {"mode": "due", "text": "Cards due today"}, "do": None}


def good():
    guide = {"schema": "mchatai.guide/1", "id": "maths", "course": "maths-1", "title": "Maths", "ideas": [
        {"id": "u00.ratio", "kind": "procedure", "title": "A ratio", "canDo": "Scale a recipe", "needs": [],
         "taughtIn": [{"book": "maths-1", "chapter": "u00-ratio", "quote": "A ratio compares two amounts."}],
         "checks": ["maths-1-u00/q1"]},
        {"id": "u01.slope", "kind": "concept", "title": "Slope", "canDo": "Say what a slope of 2 means",
         "needs": ["u00.ratio"], "alsoRecordedAs": ["rise over run"],
         "taughtIn": [{"book": "maths-1", "chapter": "u01-slope", "quote": "Slope is rise over run."},
                      {"book": "A Pivotal History of Mathematics", "chapter": "The calculus", "quote": "Any line."}],
         "checks": ["maths-1-u01/q1"]},
    ]}
    materials = {"schema": "mchatai.materials/1", "guide": "maths", "materials": [
        {"id": "u00.chapter", "kind": "book", "where": "source:learning/courses/maths-1/units/u00-ratio/chapter.md",
         "covers": ["u00.ratio"], "role": "teaches", "level": "school", "minutes": 8},
        {"id": "u01.quiz", "kind": "quiz", "where": "source:learning/courses/maths-1/units/u01-slope/quiz.json",
         "covers": ["u01.slope"], "role": "tests", "level": "school", "x": {"set": "maths-1-u01"}},
        {"id": "u00.quiz", "kind": "quiz", "where": "source:learning/courses/maths-1/units/u00-ratio/quiz.json",
         "covers": ["u00.ratio"], "role": "tests", "level": "school", "x": {"set": "maths-1-u00"}},
    ]}
    program = {"schema": "mchatai.program/1", "id": "maths", "course": "maths-1", "title": "Maths", "units": [
        {"id": "u00-ratio", "order": 0, "title": "Ratio", "canDo": "Scale a recipe", "idea": "u00.ratio",
         "quizSet": "maths-1-u00", "days": [day(n) for n in range(1, 8)]},
        {"id": "u01-slope", "order": 1, "title": "Slope", "canDo": "Read a slope", "idea": "u01.slope",
         "quizSet": "maths-1-u01", "days": [day(n, "u01.quiz") for n in range(1, 8)]},
    ]}
    chapters = {"u00-ratio": "A ratio compares two\namounts. More follows.", "u01-slope": "Slope is rise over run."}
    quizzes = {"maths-1-u00": {"id": "maths-1-u00", "questions": [{"id": "q1", "concept": "u00.ratio"}]},
               "maths-1-u01": {"id": "maths-1-u01", "questions": [{"id": "q1", "concept": "rise over run"}]}}
    index = {"schema": "mchatai.guides/1", "guides": [{"id": "maths", "course": "maths-1", "units": 2}]}
    files = {"learning/courses/maths-1/units/u00-ratio/chapter.md", "learning/courses/maths-1/units/u01-slope/quiz.json",
             "learning/courses/maths-1/units/u00-ratio/quiz.json"}
    return guide, materials, program, chapters, quizzes, index, files


class CheckGuideTests(unittest.TestCase):
    def problems(self, change):
        parts = list(copy.deepcopy(good()))
        change(*parts)
        return check_guide.check(*parts)

    def assertNamed(self, change, words):
        found = self.problems(change)
        self.assertTrue(any(words in line for line in found), f"wanted {words!r} in {found}")

    def test_the_good_guide_passes(self):
        self.assertEqual(check_guide.check(*good()), [])

    def test_a_quote_may_wrap_across_lines(self):
        guide, *rest = good()
        self.assertIn("compares two\namounts", rest[2]["u00-ratio"])        # the chapter wraps; the quote does not
        self.assertEqual(check_guide.check(guide, *rest), [])

    def test_each_mistake_is_named(self):
        def idea(n):
            return lambda g, *_: g["ideas"][n]
        cases = [
            (lambda g, *_: g["ideas"][0].update(id="Ratio"), "an id is uNN.slug"),
            (lambda g, *_: g["ideas"][1].update(id="u00.ratio"), "used twice"),
            (lambda g, *_: g["ideas"][0].update(kind="word"), "kind must be one of"),
            (lambda g, *_: g["ideas"][0].update(canDo=" "), "needs canDo"),
            (lambda g, *_: g["ideas"][0].update(canDo=["Scale a recipe", "Share a bill"]), "needs canDo, in words"),
            (lambda g, m, p, *_: p["units"][0].update(canDo=["Scale a recipe"]), "needs canDo, in words"),
            (lambda g, *_: g["ideas"][0].update(needs=["u01.slope"]), "taught no earlier"),
            (lambda g, *_: g["ideas"][1].update(needs=["u00.missing"]), "not on the map"),
            (lambda g, *_: g["ideas"][0]["taughtIn"][0].update(quote="A ratio divides."), "its quote is not in chapter"),
            (lambda g, *_: g["ideas"][0]["taughtIn"][0].update(book="another"), "its first taughtIn must be this course"),
            (lambda g, *_: g["ideas"][0]["taughtIn"][0].update(chapter="u09-none"), "the course has no chapter"),
            (lambda g, *_: g["ideas"][0].update(checks=["maths-1-u00/q9"]), "is no question in the course's quiz sets"),
            (lambda g, *_: g["ideas"][0].update(checks=[]), "no idea on the map has it as a check"),
            (lambda g, *_: g["ideas"][0].update(alsoRecordedAs=["rise over run"]), "is already how"),
            (lambda g, m, p, c, q, *_: q["maths-1-u01"]["questions"][0].update(concept="gradient"), "does not name u01.slope"),
            (lambda g, m, *_: m["materials"][0].update(covers=["u05.none"]), "covers u05.none"),
            (lambda g, m, *_: m["materials"][0].update(role="explains"), "role must be one of"),
            (lambda g, m, *_: m["materials"][0].update(where="chapter.md"), "where must start with"),
            (lambda g, m, *_: m["materials"][0].update(where="source:learning/gone.md"), "does not exist"),
            (lambda g, m, *_: m["materials"][1].pop("x"), "no quiz material names its set maths-1-u01"),
            (lambda g, m, p, *_: p["units"][0]["days"].pop(), "needs day cards 1 to 7"),
            (lambda g, m, p, *_: p["units"][0]["days"][2]["new"].update(material="u00.video"), "which is not in the materials list"),
            (lambda g, m, p, *_: p["units"][0]["days"][2]["review"].update(mode="later"), "review mode must be one of"),
            (lambda g, m, p, *_: p["units"][0]["days"][2]["review"].update(material="u00.chapter"), "must have the mode unitCheck"),
            (lambda g, m, p, *_: p["units"][0]["days"][2].update(new=None, review=None), "an empty card"),
            (lambda g, m, p, *_: p["units"].reverse(), "in the book's order"),
            (lambda g, m, p, c, q, i, *_: i["guides"].clear(), "does not list this guide"),
            (lambda g, m, p, c, q, i, *_: i["guides"][0].update(units=5), "out of date"),
        ]
        for change, words in cases:
            with self.subTest(words=words):
                self.assertNamed(change, words)

    def test_a_quiz_never_asks_about_a_later_unit(self):
        def ahead(guide, materials, program, chapters, quizzes, *_):
            quizzes["maths-1-u00"]["questions"].append({"id": "q2", "concept": "u01.slope"})
            guide["ideas"][1]["checks"].append("maths-1-u00/q2")
        self.assertNamed(ahead, "unit 0 asks about u01.slope, which unit 1 teaches")

    def test_a_loop_in_needs_is_found(self):
        def loop(guide, *_):
            guide["ideas"].append({"id": "u01.rate", "kind": "concept", "title": "Rate", "canDo": "Find a rate",
                                   "needs": ["u01.slope"], "checks": [],
                                   "taughtIn": [{"book": "maths-1", "chapter": "u01-slope", "quote": "Slope is rise over run."}]})
            guide["ideas"][1]["needs"] = ["u01.rate"]
        self.assertNamed(loop, "needs loop")


if __name__ == "__main__":
    unittest.main()
