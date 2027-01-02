#!/usr/bin/env python3
"""Tests for the course tools in French and Portuguese that need plain python3 only: the course file's rules, how a
line is cut into words, the verb forms and the rules two words side by side break.

    python3 -m unittest learning/tools/test_check_course_languages.py
"""
import copy
import pathlib
import sys
import unittest

TOOLS = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import check_course  # noqa: E402
import french_verbs  # noqa: E402
import language  # noqa: E402
import portuguese_verbs  # noqa: E402

FIXTURES = TOOLS / "fixtures"


def fixture(name):
    return check_course.load(str(FIXTURES / f"{name}-course.json"))


class CourseFileTests(unittest.TestCase):
    def broken(self, name, change):
        course = copy.deepcopy(fixture(name))
        change(course)
        return check_course.check(course)

    def assertRejected(self, problems, fragment):
        self.assertTrue(any(fragment in p for p in problems), f"no problem mentions {fragment!r}: {problems}")

    def word(self, course, code, text):
        return next(w for u in course["units"] for w in u["words"] if w[code] == text)

    def test_both_fixture_courses_hold_together(self):
        for name in ("french", "portuguese"):
            self.assertEqual(check_course.check(fixture(name)), [], name)

    def test_a_pair_keyed_with_another_language_is_refused(self):
        def change(course):
            line = course["units"][1]["sayIt"][0]
            line["es"] = line.pop("fr")
        problems = self.broken("french", change)
        self.assertRejected(problems, "sayIt[0]: missing 'fr'")
        self.assertRejected(problems, "sayIt[0]: unknown field 'es'")

    def test_a_spanish_course_has_no_gender_field(self):
        def change(course):
            course["units"][2]["words"][0]["gender"] = "m"
        self.assertRejected(self.broken_spanish(change), "unknown field 'gender'")

    def broken_spanish(self, change):
        course = copy.deepcopy(check_course.load("spanish-1"))
        change(course)
        return check_course.check(course)

    def test_a_french_noun_behind_l_must_say_its_gender(self):
        def change(course):
            del self.word(course, "fr", "l'eau")["gender"]
        self.assertRejected(self.broken("french", change), "l' hides the gender")

    def test_a_noun_without_its_article_is_refused(self):
        def change(course):
            self.word(course, "pt", "o chá")["pt"] = "chá"
        self.assertRejected(self.broken("portuguese", change), "listed without its article")

    def test_a_grammar_key_the_language_does_not_have_is_refused(self):
        def change(course):
            course["units"][1]["words"].append({"fr": "être", "en": "to be", "kind": "verb"})
            course["units"][1]["grammar"] = ["present:etre", "present:être", "present:regular-er", "past:je"]
        problems = self.broken("french", change)
        self.assertEqual(problems, ["u01-cafe: 'present:etre' is no French grammar key"])

    def test_a_voice_that_is_not_installed_or_speaks_another_language_is_refused(self):
        if check_course.installed_voices() is None:
            self.skipTest("no `say` here")
        def change(course):
            course["units"][1]["audio"]["chloe"]["voice"] = "Nobody"
            course["voices"]["narrator"]["voice"] = "Luciana"
        problems = self.broken("french", change)
        self.assertRejected(problems, "'Nobody' is not a voice")
        self.assertRejected(problems, "'Luciana' is not a French voice")

    def test_a_course_needs_its_cover_and_its_own_forms_of_you(self):
        def change(course):
            del course["cover"]
            course["story"]["people"][1]["address"] = "usted"
        problems = self.broken("portuguese", change)
        self.assertRejected(problems, "missing 'cover'")
        self.assertRejected(problems, "address 'usted'")


class WordsAndVerbsTests(unittest.TestCase):
    def test_french_lines_come_apart(self):
        fr = language.get("fr")
        self.assertEqual(fr.tokens("J’ai l’addition, qu'est-ce que c'est ?"),
                         ["j'", "ai", "l'", "addition", "qu'", "est", "ce", "que", "c'", "est"])
        self.assertEqual(fr.tokens("Y a-t-il des après-midi à quatre-vingt-dix ?"),
                         ["y", "a", "il", "des", "après-midi", "à", "quatre", "vingt", "dix"])
        self.assertEqual(fr.tokens("Voulez-vous, aujourd'hui ?"), ["voulez", "vous", "aujourd'hui"])
        self.assertEqual(language.get("pt").tokens("Chamar-se na segunda-feira"), ["chamar", "se", "na", "segunda-feira"])

    def test_french_forms(self):
        forms = french_verbs.forms
        for verb, expected in (("manger", "mangeons"), ("commencer", "commençons"), ("acheter", "achète"),
                               ("préférer", "préfèrent"), ("s'appeler", "appelle"), ("finir", "finissez"),
                               ("vendre", "vend"), ("prendre", "prennent")):
            self.assertIn(expected, forms(verb), verb)
        self.assertIn("allée", forms("aller"))
        self.assertNotIn("mangée", forms("manger"))
        self.assertNotIn("mangeais", forms("manger"))

    def test_portuguese_forms_have_no_tu(self):
        forms = portuguese_verbs.forms
        self.assertEqual(set(forms("falar")), {"falar", "falo", "fala", "falamos", "falam", "falei"})
        self.assertIn("conheço", forms("conhecer"))
        self.assertIn("fiquei", forms("ficar"))
        self.assertIn("fui", forms("ir"))
        self.assertNotIn("estás", forms("estar"))

    def test_french_side_by_side_rules(self):
        problems = french_verbs.line_problems
        for bad in ("Je ai un frère.", "Un verre de eau.", "La addition.", "Ce homme.", "si il vient", "Je vais à le musée."):
            self.assertEqual(len(problems(bad)), 1, bad)
        for good in ("J'ai un frère.", "Le onze mai.", "Est-ce à vous ?", "Dites-le à Paul.", "La harpe.", "Tu viens de Lyon ?"):
            self.assertEqual(problems(good), [], good)

    def test_portuguese_side_by_side_rules(self):
        problems = portuguese_verbs.line_problems
        for bad in ("Eu moro em o Rio.", "Perto de a praia.", "Vou a o mercado.", "Passo por o parque."):
            self.assertEqual(len(problems(bad)), 1, bad)
        for good in ("Eu moro no Rio.", "Antes de a gente sair.", "Vou a pé.", "Moro em um prédio.", "Gosto de ele cantar."):
            self.assertEqual(problems(good), [], good)


if __name__ == "__main__":
    unittest.main()
