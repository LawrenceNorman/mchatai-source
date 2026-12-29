"""uv run --with jsonschema python3 learning/courses/photo-1/tools/test_photo.py. Most tests plant the mistake a check exists for."""
import copy
import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import audiobook  # noqa: E402
import build  # noqa: E402
import check  # noqa: E402
import figures  # noqa: E402
import photo  # noqa: E402


def problems(change, order=3):
    course = copy.deepcopy(build.load())
    unit = course["units"][order - 1]
    change(unit)
    before = {i["id"] for u in course["units"][:order - 1] for i in u["ideas"]}
    report = check.Report()
    check.check_unit(course, unit, build.chapter_markdown(course, unit), before, report)
    return report.problems


def swap(section, old, new):
    def change(unit):
        assert old in unit["sections"][section]
        unit["sections"][section] = unit["sections"][section].replace(old, new)
    return change


class Camera(unittest.TestCase):
    def test_every_step_of_each_scale_is_one_stop(self):
        for a, b in zip(photo.TIMES, photo.TIMES[1:]):
            self.assertEqual(photo.compare(f"{a} s, f/2, ISO 100", f"{b} s, f/2, ISO 100"), "1 stop brighter")
        for a, b in zip(photo.OPENINGS, photo.OPENINGS[1:]):
            self.assertEqual(photo.compare(f"1/60 s, f/{a}, ISO 100", f"1/60 s, f/{b}, ISO 100"), "1 stop darker")

    def test_equal_and_unequal(self):
        self.assertEqual(photo.compare("1/60 s, f/4, ISO 400", "1/500 s, f/2.8, ISO 1600"), "the same")
        self.assertEqual(photo.compare("1/60 s, f/4, ISO 400", "1/500 s, f/4, ISO 1600"), "1 stop darker")

    def test_hand_disc_shadow(self):
        self.assertEqual([photo.slowest(f) for f in (24, 50, 77, 100)], ["1/30 s", "1/60 s", "1/125 s", "1/125 s"])
        self.assertAlmostEqual(photo.disc(25, 1, 4), 20)
        self.assertAlmostEqual(photo.shadow(2, 45), 2)

    def test_a_disc_from_the_thin_lens_agrees(self):
        """The same blur worked out behind the lens: spot on the sensor over the size of the subject's image."""
        f, n, s, far = 50.0, 2.0, 1000.0, 5000.0
        image = lambda d: 1 / (1 / f - 1 / d)
        spot = f / n * (image(s) - image(far)) / image(far)
        self.assertAlmostEqual(spot / (image(s) / s), photo.disc(25, 1, 4), places=6)


class Checks(unittest.TestCase):
    def test_the_units_as_they_stand_are_clean(self):
        for order in range(1, 14):
            self.assertEqual(problems(lambda u: None, order), [])

    def test_a_wrong_row_of_settings(self):
        self.assertTrue(problems(swap("worked", "| 1/4 s | f/8 | 100 |", "| 1/4 s | f/5.6 | 100 |")))

    def test_a_wrong_line_of_arithmetic(self):
        self.assertTrue(problems(swap("worked", "= 4 times less", "= 2 times less")))

    def test_an_assignment_without_a_result(self):
        self.assertTrue(problems(lambda u: u["assignment"].update(result="")))

    def test_a_quote_that_is_not_in_its_source(self):
        self.assertTrue(problems(lambda u: u["cites"][0].update(quote="will let twice as much light in")))

    def test_a_claim_the_book_must_not_make(self):
        self.assertTrue(problems(swap("today", "No wall needed.", "Shoot like a pro.")))

    def test_a_photograph_with_no_open_licence(self):
        course = copy.deepcopy(build.load())
        course["photos"]["lantern"]["rights"] = "Rights status not evaluated"
        report = check.Report()
        check.check_assignment(course, course["units"][2], "u03", report)
        self.assertTrue(report.problems)

    def test_no_assignment_claims_a_test_nobody_did(self):
        guide = json.loads((build.GUIDE_DIR / "guide.json").read_text())
        marks = [i["x"]["assignment"]["tested"] for i in guide["ideas"] if i["kind"] == "skill"]
        self.assertEqual(marks, [u["assignment"]["tested"] for u in build.load()["units"]])


class Audio(unittest.TestCase):
    def test_camera_settings_are_said_as_words(self):
        for shown, said in (
                ("1/500 s, f/2.8, ISO 1600", "A five-hundredth of a second, f two point eight, I S O sixteen hundred."),
                ("A 24 mm lens at 1/125", "A twenty-four millimeter lens at a hundred and twenty-fifth."),
                ("less light = 500 ÷ 60 = 8.3 times", "Less light: five hundred divided by sixty is eight point three times."),
                ("f 8 beside f 4 = (8 ÷ 4)^2 = 4 times less",
                 "F eight beside f four: eight divided by four, squared is four times less.")):
            self.assertEqual(audiobook.voice(shown), said)

    def test_every_paragraph_down_to_next_is_read(self):
        """Nothing before the sources is lost but the drawings' links, the credit lines and the table headings."""
        for unit in build.load()["units"]:
            markdown = audiobook.chapter(unit)
            read = " ".join(row for para in audiobook.script(markdown) for row in para)
            for line in markdown.split("## Where this comes from")[0].splitlines()[2:]:
                if not line.strip() or line.startswith(("#", "|", "```", "![", "<!--", "**What this unit uses")) or "**[" in line:
                    continue
                for piece in audiobook.sentences(audiobook.plain(line.split("- ", 1)[-1] if line.startswith("- ") else line)):
                    self.assertIn(piece, read, unit["id"])


class Files(unittest.TestCase):
    def test_the_course_fits_its_schema(self):
        try:
            import jsonschema
        except ImportError:
            self.skipTest("needs jsonschema")
        jsonschema.validate(build.load(), json.loads((build.COURSE_DIR / "schema.json").read_text()))

    def test_built_files_are_up_to_date(self):
        course = build.load()
        for unit in course["units"]:
            folder = build.COURSE_DIR / "units" / unit["id"]
            self.assertEqual((folder / "chapter.md").read_text(), build.chapter_markdown(course, unit), unit["id"])
            for name, spec in unit["figures"].items():
                self.assertEqual((folder / "figures" / f"{unit['order']:02d}-{name}.svg").read_text(), figures.draw(spec))

    def test_no_photograph_is_kept_here(self):
        self.assertEqual([p for p in build.COURSE_DIR.rglob("*") if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".tif")], [])


if __name__ == "__main__":
    unittest.main()
