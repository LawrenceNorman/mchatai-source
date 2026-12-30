"""python3 learning/courses/geography-1/tools/test_geography.py   Each test plants the mistake a check exists for."""
import copy
import pathlib
import re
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
        for text, bad in (("one degree at London = 111 × cos(51.5°) = 69 km", 0), ("one degree at London = 111 × cos(51.5°) = 79 km", 1),
                          ("Quito time = 9:30 pm − 5 h = 4:30 pm", 0), ("Quito time = 9:30 pm − 5 h = 5:30 pm", 1),
                          ("Kathmandu = 12:00 pm + 5 h 45 min = 5:45 pm", 0), ("Tokyo = 1:00 am − 14 h = 11:00 am", 0),
                          ("Tromsø noon sun = 90° − 93.0° = −3.0°", 0), ("Tromsø noon sun = 90° − 93.0° = 3.0°", 1),
                          ("area = π × 370.4 × 370.4 = 431,014 square kilometers", 0)):
            c = calc.Calc()
            c.line(text)
            self.assertEqual((c.checked, len(c.problems)), (1, bad), text)


class Maps(unittest.TestCase):
    def test_distances_against_known_ones(self):
        self.assertAlmostEqual(check.distance([0, 0], [0, 180]), 20015, delta=1)
        self.assertAlmostEqual(check.distance([0, 0], [1, 0]), 111.195, delta=0.01)
        self.assertAlmostEqual(check.distance([0, 179], [0, -179]), 2 * 111.195, delta=0.01)      # over the date line

    def test_the_census_adds_up_to_the_official_total(self):
        self.assertEqual(sum(s["pop"] for s in figures.data("mexico")["states"]), 126014024)

    def test_the_north_pole_leans_away_in_december(self):
        spec = lambda sun: {"sun": sun, "circles": [], "date": ""}
        pole = lambda sun: float(next(p for p in figures.tilt(spec(sun))[1] if "North Pole" in p).split('x="')[1].split('"')[0])
        self.assertLess(pole(-23.4), 250)            # the sunlight comes from the right
        self.assertGreater(pole(23.4), 250)


class Checks(unittest.TestCase):
    def test_the_book_as_it_stands(self):
        for unit in COURSE["units"]:
            self.assertEqual(problems(unit["id"], lambda u: None), "", unit["id"])

    def test_a_wrong_line_is_found(self):
        self.assertIn("is 41", problems("u11-water-food", swap("worked", "1,050 − 429 = 621", "470 − 429 = 621")))

    def test_a_wrong_answer_is_found(self):
        self.assertIn("answer 1", problems("u01-where", lambda u: u["answers"][0].update(check="1.3*100")))

    def test_a_wrong_measurement_is_found(self):
        self.assertIn("measured", problems("u12-borders", lambda u: u["measured"][0].update(value="1,137 km")))

    def test_a_figure_the_source_does_not_have_is_found(self):
        self.assertIn("219.5", problems("u06-climate", lambda u: next(c for c in u["cites"] if c["source"] == "wmo")["shown"].append("219.5")))

    def test_a_changed_quote_is_found(self):
        self.assertIn("quote not in unclos.txt", problems("u12-borders", lambda u: u["cites"][0].update(quote="shall extend beyond 200 nautical miles")))

    def test_a_verdict_on_a_border_is_refused(self):
        self.assertIn("claim", problems("u12-borders", swap("stand", "Here are four", "The island rightfully belongs to one side. Here are four")))

    def test_an_explanation_is_never_quizzed(self):
        self.assertIn("quizzes the explanation", problems("u09-cities", lambda u: u["quiz"][0].update(concept="u09.explain")))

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
    def test_numbers_are_said_in_words(self):
        for text, said in (("UTC = 7:00 am + 5 h = 12:00 pm", "U T C: seven AM plus five hours is twelve PM."),
                           ("Nepal keeps UTC+5:45.", "Nepal keeps U T C plus five forty-five."),
                           ("Quito is at 0.2° south.", "Keeto is at zero point two degrees south."),
                           ("The Earth warmed by about 1 °C.", "The Earth warmed by about one degree Celsius."),
                           ("Plates (7): the coast.", "Plates, unit seven: the coast.")):
            self.assertEqual(audiobook.voice(text), said)

    def test_the_voice_meets_no_symbol(self):
        for unit in COURSE["units"]:
            for row in (r for para in audiobook.script(audiobook.chapter(unit)) for r in para):
                self.assertIsNone(audiobook.SYMBOL.search(audiobook.voice(row)), row)

    def test_every_sentence_of_a_section_is_read(self):
        flat = lambda s: re.sub(r"\W+|_", "", audiobook.plain(s))
        for unit in COURSE["units"]:
            said = flat(" ".join(r for para in audiobook.script(audiobook.chapter(unit)) for r in para))
            for name, body in unit["sections"].items():
                for line in body.split("\n"):
                    line = re.sub(r"^\s*(>|-|\d+\.)\s", "", line)
                    if line and not line.startswith(("```", "[[")):
                        for s in audiobook.sentences(line):
                            self.assertIn(flat(s), said, f"{unit['id']} {name}")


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

    def test_no_two_drawings_share_a_clip(self):
        names = [n for u in COURSE["units"] for s in u["figures"].values() for n in re.findall(r'clipPath id="(\w+)"', figures.draw(s))]
        self.assertEqual(len(names), len(set(names)))


if __name__ == "__main__":
    unittest.main()
