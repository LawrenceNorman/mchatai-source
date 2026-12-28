"""python3 -m unittest learning/courses/body-1/tools/test_body.py"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build  # noqa: E402
import calc  # noqa: E402
import figures  # noqa: E402


def problems(line):
    c = calc.Calc()
    c.line(line)
    return c


class Worked(unittest.TestCase):
    def test_right_lines_pass(self):
        for line in ("total = 45 min + 20 min + 10 min = 75 min", "low = 166 × 64% = 106 bpm",
                     "lights out = 6:30 am − 8 h = 10:30 pm", "share = 850 ÷ 2,300 = 37%",
                     "asleep = 6:30 am − 11:15 pm = 7 h 15 min", "floor = 68 kg × 0.8 g = 54 g"):
            c = problems(line)
            self.assertEqual((c.checked, c.problems), (1, []), line)

    def test_wrong_lines_fail(self):
        for line in ("total = 45 min + 20 min = 75 min", "low = 166 × 64% = 107 bpm",
                     "lights out = 6:30 am − 8 h = 10:00 pm", "share = 850 ÷ 2,300 = 38%"):
            self.assertEqual(len(problems(line).problems), 1, line)

    def test_a_line_with_nothing_to_compare_is_listed(self):
        self.assertEqual(len(problems("plan = walk on Tuesday").unchecked), 1)

    def test_matches(self):
        self.assertTrue(calc.matches(calc.clock("6:30 am") - 480, "10:30 pm"))
        self.assertFalse(calc.matches(calc.clock("6:30 am") - 480, "11:30 pm"))
        self.assertTrue(calc.matches(54.4, "54 g"))
        self.assertTrue(calc.matches(0.4, "40%"))


class Files(unittest.TestCase):
    def test_built_files_are_up_to_date(self):
        course = build.load()
        for unit in course["units"]:
            made = (build.COURSE_DIR / "units" / unit["id"] / "chapter.md").read_text()
            self.assertEqual(made, build.chapter_markdown(course, unit), unit["id"])

    def test_every_figure_is_drawn(self):
        for unit in build.load()["units"]:
            for name, spec in unit["figures"].items():
                self.assertTrue(figures.draw(spec).startswith("<svg"), f"{unit['id']} {name}")

    def test_a_habit_is_never_quizzed(self):
        for unit in build.load()["units"]:
            habits = {i["id"] for i in unit["ideas"] if "habit" in i.get("x", {})}
            self.assertFalse(habits & {q["concept"] for q in unit["quiz"]}, unit["id"])


class Audiobook(unittest.TestCase):
    def test_every_sentence_of_the_chapter_is_read(self):
        """The first build left out each unit's habit line, which build.py adds from the ideas."""
        import json, re, audiobook
        flat = lambda s: re.sub(r"\W+", "", s)
        course = json.loads((audiobook.COURSE / "course.json").read_text())
        for unit in course["units"]:
            chapter = (audiobook.COURSE / "units" / unit["id"] / "chapter.md").read_text()
            chapter = chapter[:chapter.index("## Where this comes from")]
            chapter = re.sub(r"!\[.*?\]\(.*?\)|<!--.*?-->|^#.*$|\*\*(What this unit uses|After this).*", "", chapter, flags=re.M)
            said = flat(" ".join(s for para in audiobook.unit_paragraphs(unit) for s in para))
            missing = [s for para in audiobook.blocks(chapter) for s in para if flat(s) not in said]
            self.assertEqual(missing, [], unit["id"])


if __name__ == "__main__":
    unittest.main()
