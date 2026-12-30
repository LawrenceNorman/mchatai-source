"""Tests: the real book passes, and each rule rejects the mistake it is there for.

    python3 -m unittest discover -s learning/courses/literature-1/tools -p 'test_*.py'
"""
import copy
import pathlib
import re
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import audiobook  # noqa: E402
import build  # noqa: E402
import check  # noqa: E402
import figures  # noqa: E402
import texts  # noqa: E402


class TextTests(unittest.TestCase):
    def test_a_quote_is_letter_for_letter(self):
        self.assertTrue(texts.has("hardy", "But ranged as infantry, / And staring face to face"))
        self.assertTrue(texts.has("hardy", "Because he was my foe"))
        self.assertFalse(texts.has("hardy", "because he was my foe"))
        self.assertFalse(texts.has("hardy", "Because he was my enemy"))

    def test_beats(self):
        sounds = texts.pronunciations()
        row = {"text": "carriage", "line": 6, "syllables": 7, "beats": 4, "marked": "FLY as THICK as DRIV-ing RAIN"}
        self.assertEqual(texts.scan_problems(row, sounds), [])
        for wrong in ({"marked": "FLY as THICK as driv-ING RAIN"}, {"beats": 5}, {"line": 5}):
            self.assertTrue(texts.scan_problems({**row, **wrong}, sounds), wrong)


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

    def test_a_misquote_is_caught(self):
        self.assertIn("in no saved text", self.add(1, "worked", "He says “I shot him because he was my foe”."))
        self.assertIn("in no saved text", self.add(1, "worked", 'He says "I shot him because he was my foe".'))
        self.assertIn("a quoted block is in no saved text", self.add(1, "worked", "\n\n> I shot him, for he was my foe"))

    def test_a_late_text_is_caught(self):
        course = copy.deepcopy(self.course)
        course["sources"]["symphony"]["x"]["published"] = "1936"
        self.assertIn("rights: symphony", "\n".join(check.run(course)[0].problems))

    def test_numbers_are_caught(self):
        self.assertIn("no row checks it", self.add(1, "worked", "Look at line 19."))
        self.assertIn("lines: line 9 of hardy", self.problems(lambda u: u[1]["lines"][1].update(has="although")))
        self.assertIn("counts:", self.problems(lambda u: u[4]["counts"][0].update(count=12)))
        self.assertIn("the rhymes of sonnet73", self.problems(lambda u: u[8]["counts"][0].update(pattern="ABBACDDCEFFEGG")))
        self.assertIn("sums:", self.problems(lambda u: u[13]["calc"][0].update(equals=40)))

    def test_a_quizzed_reading_is_caught(self):
        self.assertIn("he checks it himself", self.problems(lambda u: u[1]["quiz"][0].update(concept="u01.poe-reading")))

    def test_a_term_before_its_unit_is_caught(self):
        self.assertIn("'metaphor' is used before unit 5", self.add(3, "today", "That is a metaphor."))

    def test_mind_reading_an_author_is_caught(self):
        self.assertIn("sides:", self.add(9, "today", "The hidden meaning is sorrow."))

    def test_every_drawing_is_drawn(self):
        for u in self.course["units"]:
            for spec in u["figures"].values():
                self.assertTrue(figures.draw(build.figure_spec(u, spec)).startswith("<svg "))


class Audiobook(unittest.TestCase):
    ROWS, _ = audiobook.book(build.load())

    def test_every_sentence_of_the_chapter_is_read(self):
        flat = lambda t: re.sub(r"[\W_]+|Problem (?=\d)", "", t)
        for unit in build.load()["units"]:
            chapter = audiobook.chapter(unit).split("## Where this comes from")[0]
            chapter = re.sub(r"!\[.*?\]\(.*?\)|<!--.*?-->|^#.*$|^[|:-]*$", "", chapter, flags=re.M)
            read = flat(" ".join(re.sub(r"^Problem ", "", r) for p in audiobook.script(unit, audiobook.chapter(unit)) for r in p))
            missing = [l for l in chapter.split("\n") if flat(audiobook.plain(l.lstrip("> "))) not in read]
            self.assertEqual(missing, [], unit["id"])

    def test_the_voice_meets_no_symbol(self):
        for row in self.ROWS:
            if "speaker" not in row:
                self.assertIsNone(audiobook.SYMBOL.search(audiobook.voice(row["english"])), row)

    def test_a_poem_keeps_its_words(self):
        """The voice may drop marks and change spelling, never swap a word: the first build said "It was mercy"."""
        for page, said in (("'TWAS mercy brought me from my Pagan land, / Taught my benighted soul", "Twas mercy brought me from my Pagan land, taught my benighted soul."),
                           ("“I shot him dead because— / Because he was my foe,", "I shot him dead because... because he was my foe,"),
                           ("In me thou see’st the twilight of such day / As after sunset fadeth in the west;", "In me thou seest the twilight of such day as after sunset fay-deth in the west;")):
            self.assertEqual(audiobook.voice(page), said)


if __name__ == "__main__":
    unittest.main()
