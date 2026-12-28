"""Tests for check.py: the real course passes, and each rule rejects the mistake it is there for.

    python3 -m unittest discover -s learning/courses/people-1/tools -p 'test_*.py'
"""
import copy
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build  # noqa: E402
import check  # noqa: E402


class CheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.course = build.load()

    def problems(self, change=None):
        course = copy.deepcopy(self.course)
        if change:
            change({u["order"]: u for u in course["units"]})
        return "\n".join(check.run(course)[0].problems)

    def add(self, order, section, text):
        return self.problems(lambda u: u[order]["sections"].update({section: u[order]["sections"][section] + " " + text}))

    def test_the_book_passes(self):
        self.assertEqual(self.problems(), "")

    def test_a_changed_quote_is_caught(self):
        self.assertIn("the quote is not in nia", self.problems(
            lambda u: u[1]["sections"]["from"][1].update(quote="Everyone who lives alone is lonely.")))

    def test_a_fact_missing_from_the_chapter_is_caught(self):
        self.assertIn("is not in the chapter", self.problems(lambda u: u[1]["facts"][0].update(inText="one person in two")))

    def test_a_quizzed_habit_is_caught(self):
        self.assertIn("a habit is never quizzed", self.problems(
            lambda u: u[3]["quiz"][0].update(concept="u03.ten-minutes")))

    def test_a_habit_needs_its_log(self):
        self.assertIn("needs kind skill", self.problems(lambda u: u[2]["ideas"][-1]["x"]["habit"].update(log="email")))

    def test_a_term_before_its_unit_is_caught(self):
        self.assertIn("'follow-up question' is used before unit 5", self.add(2, "today", "Ask a follow-up question."))

    def test_tone_and_claims(self):
        self.assertIn("tone: 'streak'", self.add(2, "today", "Keep your streak."))
        self.assertIn("tone: 'you skipped'", self.add(2, "today", "Last week you skipped Sunday."))
        self.assertIn("claims:", self.add(2, "today", "This protects your brain."))
        self.assertIn("privacy:", self.add(3, "realPerson", "Then write down what they said."))

    def test_a_give_away_key_is_caught(self):
        def longer(u):
            q = u[1]["quiz"][0]
            key = q["correctAnswer"] + " and a great many more words that make it stand out from all of the others here"
            q["options"][q["options"].index(q["correctAnswer"])] = key
            q["correctAnswer"] = key
        self.assertIn("gives it away", self.problems(longer))

    def test_an_idea_out_of_order_is_caught(self):
        self.assertIn("not taught before it", self.problems(lambda u: u[1]["ideas"][0].update(needs=["u05.follow-up"])))

    def test_one_speaker_a_line(self):
        self.assertEqual(build.spoken_lines("> a\n> b\nc"), "> a  \n> b\nc")


if __name__ == "__main__":
    unittest.main()
