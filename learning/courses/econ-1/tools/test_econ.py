"""python3 learning/courses/econ-1/tools/test_econ.py   Each test plants the mistake a check exists for."""
import copy
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import audiobook  # noqa: E402
import build  # noqa: E402
import calc  # noqa: E402
import check  # noqa: E402
import figures  # noqa: E402

COURSE = build.load()


def problems(uid, change):
    """The problems check_unit reports for one unit after `change` has planted a mistake in it."""
    course, before, report = copy.deepcopy(COURSE), set(), check.Report()
    for unit in course["units"]:
        if unit["id"] == uid:
            change(unit)
            check.check_unit(course, unit, build.chapter_markdown(course, unit), before, report)
            return " | ".join(report.problems)
        before |= {i["id"] for i in unit["ideas"]}


def swap(section, old, new):
    def change(unit):
        assert old in unit["sections"][section], old
        unit["sections"][section] = unit["sections"][section].replace(old, new)
    return change


class Worked(unittest.TestCase):
    def test_lines(self):
        for text, bad in (("break-even = $7,000 ÷ $3.50 = 2,000", 0), ("break-even = $7,000 ÷ $3.50 = 2,100", 1),
                          ("left = $87.50 − $144.00 = −$56.50", 0), ("left = $87.50 − $144.00 = $56.50", 1),
                          ("ten years at 1.8% = (1 + 1.8%)^10 − 1 = 19.5%", 0), ("ten years at 1.8% = (1 + 1.8%)^10 − 1 = 18%", 1),
                          ("inflation = (336.040 − 324.122) ÷ 324.122 = 3.7%", 0), ("inflation = (336.040 − 324.122) ÷ 324.122 = 3.6%", 1)):
            c = calc.Calc()
            c.line(text)
            self.assertEqual((c.checked, len(c.problems)), (1, bad), text)


class Checks(unittest.TestCase):
    def test_the_book_as_it_stands(self):
        for unit in COURSE["units"]:
            self.assertEqual(problems(unit["id"], lambda u: None), "", unit["id"])

    def test_a_wrong_line_is_found(self):
        self.assertIn("is 157.5", problems("u05-wages", swap("worked", "45 × $3.50 = $157.50", "45 × $3.50 = $175.50")))

    def test_a_wrong_answer_is_found(self):
        self.assertIn("answer 1", problems("u04-profit", lambda u: u["answers"][0].update(check="900/(9-3)")))

    def test_a_figure_the_source_does_not_have_is_found(self):
        self.assertIn("38.11", problems("u06-inflation", lambda u: u["cites"][2]["shown"].append("38.11")))

    def test_a_changed_quote_is_found(self):
        self.assertIn("quote not in soda.txt", problems("u11-public", lambda u: u["cites"][0].update(quote="retailers pass half the tax through")))

    def test_advice_and_politicians_are_refused(self):
        self.assertIn("claim", problems("u08-interest", swap("today", "The next time", "You should refinance. The next time")))
        self.assertIn("claim", problems("u12-trade", swap("today", "In 2018", "Republicans say that in 2018")))

    def test_an_explanation_is_never_quizzed(self):
        self.assertIn("quizzes the explanation", problems("u09-gdp", lambda u: u["quiz"][0].update(concept="u09.explain")))

    def test_a_key_that_is_always_the_longest_is_found(self):
        course, report = copy.deepcopy(COURSE), check.Report()
        check.check_lengths(course, report)
        self.assertEqual(report.problems, [])
        for q in (q for u in course["units"] for q in u["quiz"]):
            longer = q["correctAnswer"] + ", " + max(q["options"], key=len)
            q["options"] = [longer if o == q["correctAnswer"] else o for o in q["options"]]
            q["correctAnswer"] = longer
        check.check_lengths(course, report)
        self.assertIn("length gives it away", " | ".join(report.problems))


class Heard(unittest.TestCase):
    def test_money_is_said_in_words(self):
        for text, said in (("left = $87.50 − $144.00 = −$56.50", "Left: eighty-seven dollars and fifty cents minus one hundred "
                            "and forty-four dollars is minus fifty-six dollars and fifty cents."),
                           ("rolls $54, buns $72", "rolls fifty-four dollars, buns seventy-two dollars."),
                           ("A $24,000 loan.", "A twenty-four thousand dollar loan."),
                           ("It was $30.77 trillion.", "It was thirty point seven seven trillion dollars.")):
            self.assertEqual(audiobook.voice(text), said)

    def test_the_voice_meets_no_symbol(self):
        for unit in COURSE["units"]:
            for row in (r for para in audiobook.script(audiobook.chapter(unit)) for r in para):
                self.assertIsNone(audiobook.SYMBOL.search(audiobook.voice(row)), row)


class Files(unittest.TestCase):
    def test_built_files_are_up_to_date(self):
        for unit in COURSE["units"]:
            made = (build.COURSE_DIR / "units" / unit["id"] / "chapter.md").read_text()
            self.assertEqual(made, build.chapter_markdown(COURSE, unit), unit["id"])

    def test_every_figure_is_drawn_and_used(self):
        for unit in COURSE["units"]:
            text = " ".join(unit["sections"].values())
            for name, spec in unit["figures"].items():
                self.assertTrue(figures.draw(spec).startswith("<svg"), f"{unit['id']} {name}")
                self.assertIn(f"[[{name}]]", text, unit["id"])


if __name__ == "__main__":
    unittest.main()
