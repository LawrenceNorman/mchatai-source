"""python3 -m unittest learning/courses/bio-1/tools/test_bio.py. Each test plants the mistake a check exists for."""
import copy
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build  # noqa: E402
import calc  # noqa: E402
import check  # noqa: E402
import figures  # noqa: E402


def line(text):
    c = calc.Calc()
    c.line(text)
    return c


def problems(change):
    """The problems check_unit finds in unit 2 after `change` has spoiled a copy of it."""
    course = copy.deepcopy(build.load())
    unit = course["units"][1]
    change(unit)
    report = check.Report()
    check.check_unit(course, unit, build.chapter_markdown(course, unit), {i["id"] for i in course["units"][0]["ideas"]}, report)
    return report.problems


class Arithmetic(unittest.TestCase):
    def test_right_lines_pass(self):
        for text in ("surface = 6 × 10 × 10 = 600 square µm", "bacteria = 100 × 2^12 = 409,600", "none of four = 75% × 75% × 75% × 75% = 32%",
                     "leaves the stomach = 7:00 am + 3 h 30 min = 10:30 am", "useful air = (400 − 120) × 15 = 4,200 mL a minute"):
            self.assertEqual((line(text).checked, line(text).problems), (1, []), text)

    def test_wrong_lines_fail(self):
        for text in ("surface = 6 × 10 × 10 = 660 square µm", "bacteria = 100 × 2^12 = 204,800", "useful air = (400 − 120) × 15 = 6,000 mL"):
            self.assertEqual(len(line(text).problems), 1, text)

    def test_one_in_n(self):
        self.assertTrue(calc.matches(1 / 16, "1 in 16"))
        self.assertFalse(calc.matches(1 / 16, "1 in 8"))


class Genes(unittest.TestCase):
    def test_the_code_has_61_amino_acids_and_3_stops(self):
        self.assertEqual((len(calc.CODE), list(calc.CODE.values()).count("stop"), len(set(calc.CODE.values()))), (64, 3, 21))

    def test_known_codons(self):
        for three, means in (("AUG", "Met"), ("UGG", "Trp"), ("GAG", "Glu"), ("GUG", "Val"), ("AAA", "Lys"), ("CGA", "Arg"), ("UGA", "stop")):
            self.assertEqual(calc.codon(three), means)

    def test_copy_read_and_cross(self):
        self.assertEqual(calc.protein(calc.copy("TAC ACT AGA")), "Met-stop")
        self.assertEqual(calc.cross("AO", "BO", lambda g: g == "AB"), 0.25)


class Checks(unittest.TestCase):
    def test_the_unit_as_it_stands_is_clean(self):
        self.assertEqual(problems(lambda u: None), [])

    def test_a_wrong_codon_in_the_table(self):
        self.assertTrue(problems(lambda u: u["sections"].update(idea=u["sections"]["idea"].replace("| UCU | Ser |", "| UCU | Leu |"))))

    def test_a_chain_nothing_computes(self):
        self.assertTrue(problems(lambda u: u["sections"].update(worked=u["sections"]["worked"].replace("Met-Cys-Phe-Lys-stop", "Met-Cys-Leu-Lys-stop"))))

    def test_a_source_quote_that_is_not_there(self):
        self.assertTrue(problems(lambda u: u["cites"][0].update(quote="Human DNA consists of about 4 billion bases")))

    def test_a_claim_the_book_must_not_make(self):
        self.assertTrue(problems(lambda u: u["sections"].update(today=u["sections"]["today"] + " It boosts your immune system.")))


class Files(unittest.TestCase):
    def test_built_files_are_up_to_date(self):
        course = build.load()
        for unit in course["units"]:
            folder = build.COURSE_DIR / "units" / unit["id"]
            self.assertEqual((folder / "chapter.md").read_text(), build.chapter_markdown(course, unit), unit["id"])
            for name, spec in unit["figures"].items():
                self.assertEqual((folder / "figures" / f"{unit['order']:02d}-{name}.svg").read_text(), figures.draw(spec))

    def test_steps_are_never_printed_in_order(self):
        for unit in build.load()["units"]:
            self.assertNotEqual(build.shuffled(unit["sequence"]["steps"]), unit["sequence"]["steps"], unit["id"])


class Audiobook(unittest.TestCase):
    """body-1's first audiobook left out a line in every unit and no check of the audio noticed."""

    def test_every_sentence_of_the_chapter_is_read(self):
        import re
        import audiobook
        flat = lambda s: re.sub(r"\W+", "", re.sub(r"\]\([^)]*\)", "", s))
        for unit in build.load()["units"]:
            chapter = audiobook.chapter(unit)
            read, rest = chapter.split("## Where this comes from")
            read += rest.split("\n## Next")[1].split("\n## ")[0]
            read = re.sub(r"<!--.*?-->|^# .*$|^\*\*What this unit uses.*$|^```.*$|←.*$", "", read, flags=re.M)
            said = flat(" ".join(s for para in audiobook.script(chapter) for s in para))
            missing = [x for line in read.split("\n") if not line.startswith("|")
                       for x in re.split(r"(?<=[.!?])\s+", line.lstrip("-#!0123456789. ")) if flat(x) not in said]
            missing += [c for line in read.split("\n") if line.startswith("|") and "---" not in line
                        for c in line.strip("|").split("|") if flat(c).lower() not in said.lower()]
            self.assertEqual(missing, [], unit["id"])

    def test_the_voice(self):
        import audiobook
        for text, said in {
                "volume = 10 × 10 × 10 = 1,000 cubic µm": "volume: ten times ten times ten is one thousand cubic micrometers.",
                "red cells = 30 trillion × 84% = 25.2 trillion": "red cells: thirty trillion times eighty-four percent is twenty-five point two trillion.",
                "TAC ACA AGA": "T Ay C; Ay C Ay; Ay G Ay.", "Met-Lys-stop": "me-thigh-a-neen, lye-seen, stop.",
                "The cross, AO with OO.": "The cross, Ay O with O O.", "It took 0.31 s.": "It took zero point three one seconds.",
                "A 4 kg parcel, 30 cm out, for 1 s.": "A four kilogram parcel, thirty centimeters out, for one second.",
                "90 mg/dL": "ninety milligrams per deciliter.", "A cell grows.": "A cell grows."}.items():
            self.assertEqual(audiobook.voice(text), said)


if __name__ == "__main__":
    unittest.main()
