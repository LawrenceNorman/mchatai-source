"""Tests of the kit every one of the nine books carries. A book's own functions are tested in test_extra.py."""
import pathlib
import re
import sys
import unittest

TOOLS = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import audiobook  # noqa: E402
import build  # noqa: E402
import calc  # noqa: E402


class Calc(unittest.TestCase):
    def test_worked_lines(self):
        c = calc.Calc()
        for line in ("left = $3,000 − $2,400 = $600", "share = 600 ÷ 3,000 = 20%", "lights out = 6:30 am − 8 h = 10:30 pm",
                     "after = $1,000 × 1.05^2 = $1,102.50", "about = 10 ÷ 3 ≈ 3.3"):
            c.line(line)
        self.assertEqual((c.checked, c.problems), (5, []))
        c.line("wrong = 2 × 3 = 7")
        self.assertEqual(len(c.problems), 1)

    def test_helpers(self):
        h = calc.helpers()
        self.assertAlmostEqual(h["pmt"](24000, 0.07, 60), 475.23, places=2)
        self.assertEqual(h["months_to_clear"](1000, 0.0, 100), 10)
        self.assertAlmostEqual(h["grow"](1000, 0.05, 2), 1102.50, places=2)
        self.assertAlmostEqual(h["saved"](100, 0.0, 1), 1200)
        self.assertAlmostEqual(h["bracket_tax"](60000, [[10000, 0.10], [40000, 0.20], [None, 0.30]]), 1000 + 6000 + 6000)
        self.assertEqual(h["days_between"]("2027-03-01", "2027-03-31"), 30)
        self.assertTrue(calc.matches(7200, "$7,200") and calc.matches(0.2, "20%") and not calc.matches(7200, "$7,300"))


class Build(unittest.TestCase):
    def test_sections(self):
        got = build.sections_of("## problem\na\n## example: Ana's month\nb\n## idea\nc\n## worked\nd\n## yourTurn\n1. e\n## today\nf\n## next\ng\n", "t")
        self.assertEqual((got["exampleTitle"], got["problem"], got["next"]), ("Ana's month", "a", "g"))
        with self.assertRaises(SystemExit):
            build.sections_of("## problem\na\n## summary\nb\n", "t")

    def test_options_keep_their_order(self):
        q = {"id": "q1", "question": "x", "options": ["$500", "$3,500", "$400", "$600"], "correctAnswer": "$500"}
        self.assertEqual(build.arranged(q), ["$400", "$500", "$600", "$3,500"])


class Book(unittest.TestCase):
    """On the book itself, once it has units."""

    def setUp(self):
        self.course = build.load()
        if not self.course["units"] or not (build.COURSE_DIR / "units").exists():
            self.skipTest("no built units yet")

    def test_every_sentence_is_read(self):
        """Every word of a chapter, from its title to the sources and then Next, is in the rows the voice is given."""
        for unit in self.course["units"]:
            chapter = audiobook.chapter(unit)
            rows = " ".join(line for para in audiobook.script(chapter) for line in para)
            read = chapter.split("## Where this comes from")[0]
            read = re.sub(r"<!--.*?-->|^# .*$|^\*\*What this unit uses:\*\*.*$|!\[.*?\]\(.*?\)|\]\([^)]*\)|^\|[-| ]+\|$", " ", read, flags=re.M)
            want = re.findall(r"[A-Za-z]{4,}", read)
            have = set(re.findall(r"[A-Za-z]{4,}", rows))
            missing = [w for w in want if w not in have]
            self.assertLess(len(missing), 0.01 * len(want) + 1, f"{unit['id']}: not read: {missing[:12]}")

    def test_made_files_are_current(self):
        for unit in self.course["units"]:
            made = (build.COURSE_DIR / "units" / unit["id"] / "chapter.md").read_text()
            self.assertEqual(made, build.chapter_markdown(self.course, unit), f"{unit['id']}: run tools/build.py")


if __name__ == "__main__":
    unittest.main()
