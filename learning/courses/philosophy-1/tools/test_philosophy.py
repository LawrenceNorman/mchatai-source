"""Tests: the real book passes, logic.py gets known arguments right, and each rule rejects the mistake it is there for.

    python3 -m unittest discover -s learning/courses/philosophy-1/tools -p 'test_*.py'
"""
import copy
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build  # noqa: E402
import check  # noqa: E402
import figures  # noqa: E402
import logic  # noqa: E402


class LogicTests(unittest.TestCase):
    def test_if_then(self):
        for premises, conclusion, want in (
                (["P -> Q", "P"], "Q", True), (["P -> Q", "~Q"], "~P", True), (["P -> Q", "Q"], "P", False),
                (["P -> Q", "~P"], "~Q", False), (["P -> Q", "Q -> R"], "P -> R", True), (["P | Q", "~P"], "Q", True),
                (["P"], "P", True), (["~(P & Q)", "P"], "~Q", True)):
            self.assertEqual(logic.holds(premises, conclusion), want, (premises, conclusion))

    def test_all_some(self):
        for premises, conclusion, want in (
                (["all A B", "is x A"], "is x B", True), (["all A B", "is x B"], "is x A", False),
                (["all A B", "all B C"], "all A C", True), (["no A B", "is x A"], "isnot x B", True),
                (["some A B"], "some B A", True), (["some A B", "all B C"], "some A C", True),
                (["all A B"], "all B A", False), (["all A B"], "some A B", False), (["somenot A B"], "somenot B A", False)):
            self.assertEqual(logic.holds(premises, conclusion), want, (premises, conclusion))

    def test_nonsense_is_refused(self):
        for bad in ("P -> ", "P Q", "(P", "P + Q"):
            with self.assertRaises((ValueError, IndexError)):
                logic.parse(bad)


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

    def test_a_wrong_verdict_is_caught(self):
        self.assertIn("code disagrees", self.problems(lambda u: u[3]["quiz"][2]["logic"].update(holds=True)))
        self.assertIn("code disagrees", self.problems(lambda u: u[2]["answers"][0]["logic"].update(holds=True)))

    def test_a_wrong_sum_is_caught(self):
        self.assertIn("sums:", self.problems(lambda u: u[9]["calc"][2].update(equals=5265)))

    def test_a_changed_quote_is_caught(self):
        self.assertIn("the quote is not in liberty", self.problems(
            lambda u: u[9]["sections"]["from"][0].update(quote="He who knows his own side knows enough.")))

    def test_a_quizzed_task_is_caught(self):
        self.assertIn("he checks it himself", self.problems(lambda u: u[4]["quiz"][0].update(concept="u04.law")))

    def test_a_term_before_its_unit_is_caught(self):
        self.assertIn("'straw man' is used before unit 5", self.add(3, "today", "That is a straw man."))

    def test_sides_and_tone(self):
        self.assertIn("sides:", self.add(9, "today", "In the end Ruth was right."))
        self.assertIn("tone:", self.add(9, "today", "It trains your brain."))

    def test_a_give_away_key_is_caught(self):
        def longer(u):
            q = u[1]["quiz"][0]
            key = q["correctAnswer"] + " and a great many more words that make it stand out from all of the others here"
            q["options"][q["options"].index(q["correctAnswer"])] = key
            q["correctAnswer"] = key
        self.assertIn("gives it away", self.problems(longer))

    def test_every_drawing_is_drawn(self):
        for u in self.course["units"]:
            for spec in u["figures"].values():
                self.assertTrue(figures.draw(spec).startswith("<svg "))

    def test_the_truth_table_marks_one_line(self):
        row = next(r for r in self.course["units"][2]["logic"] if r["name"] == "backwards")
        self.assertEqual(build.truth_table(row).count("**yes**"), 1)


class Audiobook(unittest.TestCase):
    def test_every_sentence_of_the_chapter_is_read(self):
        """Down to its sources, each chapter is heard whole. Drawings and tables are told in the words of hear.json."""
        import json, re, audiobook
        flat = lambda s: re.sub(r"\W+", "", s)
        course = json.loads((audiobook.COURSE / "course.json").read_text())
        hear = json.loads((audiobook.COURSE / "hear.json").read_text())["units"]
        for unit in course["units"]:
            h = hear[str(unit["order"])]
            chapter = (audiobook.COURSE / "units" / unit["id"] / "chapter.md").read_text()
            chapter = chapter[:chapter.index("## Where this comes from")]
            for old, new in h.get("swap", {}).items():
                chapter = chapter.replace(old, new)
            if "after" in h:
                chapter = re.sub(r"(?s)(## A picture\n).*?(?=\n## )", r"\1", chapter)
            chapter = re.sub(r"!\[.*?\]\(.*?\)|<!--.*?-->|^#.*$|^\|.*$|\*\*(What you need|After this).*", "", chapter, flags=re.M)
            said = flat(" ".join(s for para in audiobook.unit_paragraphs(course, unit, h) for s in para))
            missing = [s for para in audiobook.blocks(chapter) for s in para
                       if flat(s) not in said and flat(re.sub(r"^\d+\. ", "", s)) not in said]
            self.assertEqual(missing, [], unit["id"])


if __name__ == "__main__":
    unittest.main()
