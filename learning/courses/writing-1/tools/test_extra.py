"""This book's counting functions, and the measurable rules the book teaches, held against its own chapters.

The rules, on every built chapter:
  1. No sentence of the book's own words is longer than 25 words.
  2. The teaching sections average 18 words a sentence or fewer.
  3. No paragraph of the teaching sections is longer than 120 words.
  4. The unit's `point` sentence is in the first paragraph of "The problem".
  5. No exclamation marks and no em dashes.
  6. Each draft shown in the worked example (a block of > lines) has the counts its unit's `drafts` list gives,
     the word count is stated in the prose, and the last draft has no sentence longer than 25 words.
Drafts (> lines), fenced blocks, tables, headings, the "What this unit uses" line, the quoted sources and any
words inside double quotation marks (examples under study) are not the book's own running prose and are left
out of rules 1 to 3.
"""
import pathlib
import re
import sys
import unittest

TOOLS = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import build  # noqa: E402
import extra  # noqa: E402

LIMIT, AVERAGE, PARAGRAPH = 25, 18, 120
TEACHING = ("problem", "example", "idea", "worked", "yourTurn", "stand", "today", "next")


class Counts(unittest.TestCase):
    def test_words(self):
        self.assertEqual(extra.words("Gus, don't wait - the 6:00 swim costs $40."), 8)
        self.assertEqual(extra.words("> **Hi** Gus,"), 2)

    def test_sentences(self):
        text = "Hi Gus,\n\nThe heater is off. Can you call today? We open at 6 a.m. for Mr. Lee.\n\nNadia"
        self.assertEqual(extra.sentences(text), 3)
        self.assertEqual(extra.words(text), 19)

    def test_longest_sentence(self):
        self.assertEqual(extra.longest_sentence("One two three. One two.\nfour five six seven"), 4)
        self.assertEqual(extra.longest_sentence("We open at 6 a.m. on Monday. Come."), 7)

    def test_speaking_minutes(self):
        self.assertEqual(extra.speaking_minutes(300, 150), 2)
        self.assertEqual(extra.speaking_minutes("one two three", 3), 1)


def plain(markdown):
    return re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", markdown).replace("**", "")


def prose(markdown):
    """The book's own running text: no drafts, fences, tables, headings, pictures or source quotes."""
    text = re.sub(r"(?s)## Where this comes from.*?(?=## Check yourself)", "", markdown)
    text = re.sub(r"(?s)```.*?```|<!--.*?-->", "", text)
    text = re.sub(r"(?m)^(>|\||#|!\[|\*\*What this unit uses:).*$", "", text)
    text = plain(re.sub(r"(?m)^\s*([-*]|\d+\.)\s+", "", text))
    # a sentence quoted for study counts as one word of the sentence that quotes it
    return re.sub(r'"[^"\n]*"', "quoted", text)


def drafts(worked):
    return [block.strip() for block in re.findall(r"(?m)(?:^>.*\n?)+", worked)]


class TheBookObeysItself(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        course = build.load()
        cls.units = [(u, build.chapter_markdown(course, u)) for u in course["units"]]

    def test_no_long_sentence(self):
        for unit, chapter in self.units:
            for paragraph in prose(chapter).split("\n"):
                for stretch, _ in extra._stretches(paragraph):
                    self.assertLessEqual(extra.words(stretch), LIMIT, f"{unit['id']}: {stretch}")

    def test_average_and_paragraphs(self):
        for unit, _ in self.units:
            total = count = 0
            for name in TEACHING:
                for paragraph in re.split(r"\n\s*\n", prose(unit["sections"].get(name, ""))):
                    if not re.search(r"(?m)^\d+\. ", unit["sections"].get(name, "")):
                        self.assertLessEqual(extra.words(paragraph), PARAGRAPH, f"{unit['id']} {name}: {paragraph[:60]}")
                    for stretch, ended in extra._stretches(paragraph.replace("\n", " ")):
                        if ended:
                            total, count = total + extra.words(stretch), count + 1
            self.assertLessEqual(total / count, AVERAGE, unit["id"])

    def test_point_comes_first(self):
        for unit, _ in self.units:
            first = plain(unit["sections"]["problem"].strip().split("\n\n")[0]).replace("\n", " ")
            self.assertIn(unit["point"], first, f"{unit['id']}: the point is not in the first paragraph")

    def test_marks(self):
        for unit, chapter in self.units:
            own = re.sub(r"(?s)<!--.*?-->|!\[|## Where this comes from.*?(?=## Check yourself)", "", chapter)
            self.assertNotIn("!", own, unit["id"])
            self.assertNotIn("\u2014", own, unit["id"])

    def test_drafts(self):
        for unit, _ in self.units:
            worked = unit["sections"]["worked"]
            shown, said = drafts(worked), unit.get("drafts", [])
            self.assertEqual(len(shown), len(said), f"{unit['id']}: `drafts` must list every > block of the worked example")
            around = re.sub(r"(?m)^>.*$", "", worked)
            for n, (text, counts) in enumerate(zip(shown, said), 1):
                got = {"words": extra.words(text), "sentences": extra.sentences(text), "longest": extra.longest_sentence(text)}
                self.assertEqual(got, counts, f"{unit['id']} draft {n}")
                self.assertRegex(around, rf"\b{counts['words']}\b", f"{unit['id']} draft {n}: its word count is not stated")
            if shown:
                self.assertLessEqual(extra.longest_sentence(shown[-1]), LIMIT, f"{unit['id']}: the last draft")


if __name__ == "__main__":
    unittest.main()
