#!/usr/bin/env python3
"""Tests for check_course.py: the real course passes, and each rule rejects the mistake it is there for.

    python3 -m unittest learning/tools/test_check_course.py
"""
import copy
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import check_course  # noqa: E402


class CheckCourseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.course = check_course.load("spanish-1")

    def broken(self, change):
        """The problems found after `change` has damaged a copy of the real course."""
        course = copy.deepcopy(self.course)
        change(course)
        return check_course.check(course)

    def assertRejected(self, problems, *fragments):
        self.assertTrue(problems, "the damaged course passed")
        for fragment in fragments:
            self.assertTrue(any(fragment in problem for problem in problems),
                            f"no problem mentions {fragment!r}: {problems}")

    def unit(self, course, unit_id):
        return next(unit for unit in course["units"] if unit["id"] == unit_id)

    def test_the_real_course_has_no_problems(self):
        self.assertEqual(check_course.check(self.course), [])
        self.assertEqual(len(self.course["units"]), 13)

    def test_a_word_in_two_units_is_rejected(self):
        def change(course):
            self.unit(course, "u09-preguntas")["words"].append({"es": "el café", "en": "coffee", "kind": "noun"})
        self.assertRejected(self.broken(change), "u09-preguntas", "'el café' is already taught in u02-cafe")

    def test_the_same_dictionary_form_in_two_units_is_rejected(self):
        # "los cafés" is a different printed word with the same dictionary form.
        def change(course):
            self.unit(course, "u09-preguntas")["words"].append(
                {"es": "los cafés", "en": "cafés", "kind": "noun", "lemma": "café"})
        self.assertRejected(self.broken(change), "dictionary form 'café'", "u02-cafe")

    def test_a_word_already_in_a_recited_set_is_rejected(self):
        def change(course):
            self.unit(course, "u10-megusta")["words"].append({"es": "sábado", "en": "Saturday", "kind": "word"})
        self.assertRejected(self.broken(change), "'sábado' is already taught in u07-vamos")

    def test_a_mission_line_missing_from_say_it_is_rejected(self):
        def change(course):
            unit = self.unit(course, "u03-familia")
            unit["sayIt"] = [{"es": "Quiero un café, por favor.", "en": "I'd like a coffee, please."}]
            unit["mission"]["mustSay"] = ["Quiero un café, por favor.", "La cuenta, por favor."]
        problems = self.broken(change)
        self.assertRejected(problems, "'La cuenta, por favor.' is not one of the unit's say-it lines")
        self.assertFalse(any("Quiero un café" in problem for problem in problems))

    def test_a_mission_line_matches_whatever_its_punctuation(self):
        def change(course):
            unit = self.unit(course, "u03-familia")
            unit["sayIt"] = [{"es": "¿Cuánto es?", "en": "How much is it?"}]
            unit["mission"]["mustSay"] = ["cuánto es"]
            for day in unit.get("days", []):
                day["say"] = []     # the days say the unit's own lines, which this test has replaced
        self.assertEqual(self.broken(change), [])

    def test_a_unit_over_the_word_cap_is_rejected(self):
        def change(course):
            unit = self.unit(course, "u12-noche")
            cap = course["limits"]["wordsPerUnit"]
            unit["words"] += [{"es": f"palabra{n}", "en": f"word {n}", "kind": "word"} for n in range(cap)]
        self.assertRejected(self.broken(change), "u12-noche", "over the cap of 36")

    def test_a_set_over_its_cap_is_rejected(self):
        def change(course):
            course["limits"]["setItemsPerUnit"] = 5
        self.assertRejected(self.broken(change), "its set has 13 items, over the cap of 5")

    def test_a_noun_without_its_article_is_rejected(self):
        def change(course):
            self.unit(course, "u02-cafe")["words"].append({"es": "galleta", "en": "cookie", "kind": "noun"})
        self.assertRejected(self.broken(change), "the noun 'galleta' is listed without el or la")

    def test_a_verb_not_in_its_dictionary_form_is_rejected(self):
        def change(course):
            self.unit(course, "u05-dia")["words"].append({"es": "duermo", "en": "I sleep", "kind": "verb"})
        self.assertRejected(self.broken(change), "the verb 'duermo' is not in its dictionary form")

    def test_a_form_of_a_verb_no_unit_teaches_is_rejected(self):
        def change(course):
            self.unit(course, "u11-ayer")["words"].append(
                {"es": "dormí", "en": "I slept", "kind": "form", "of": "dormir"})
        self.assertRejected(self.broken(change), "'dormí' belongs to 'dormir', which no unit teaches")

    def test_a_day_line_the_unit_does_not_teach_is_rejected(self):
        def change(course):
            self.unit(course, "u02-cafe")["days"][0]["say"].append("Quiero un té.")
        self.assertRejected(self.broken(change), "day 1 asks the learner to say 'Quiero un té.'")

    def test_a_gap_in_the_unit_numbers_is_rejected(self):
        def change(course):
            del course["units"][4]
        self.assertRejected(self.broken(change), "order is 5, expected 4")

    def test_a_missing_field_is_rejected_by_the_schema(self):
        def change(course):
            del self.unit(course, "u03-familia")["canDo"]
        self.assertRejected(self.broken(change), "course.units[3]: missing 'canDo'")

    def test_an_unknown_field_is_rejected_by_the_schema(self):
        def change(course):
            self.unit(course, "u03-familia")["words"][0]["gender"] = "f"
        self.assertRejected(self.broken(change), "unknown field 'gender'")

    def test_a_unit_marked_written_must_have_its_prose(self):
        def change(course):
            # Whatever the unit holds today, take its prose away: every unit is written in the end.
            unit = self.unit(course, "u03-familia")
            unit["status"] = "written"
            for field in ("dialogue", "sayIt", "story", "days", "chapter"):
                unit.pop(field, None)
            unit["mission"] = {"role": unit["mission"]["role"], "setting": unit["mission"]["setting"]}
        self.assertRejected(self.broken(change), "marked written but has no dialogue",
                            "its mission has no mustSay lines")


if __name__ == "__main__":
    unittest.main()
