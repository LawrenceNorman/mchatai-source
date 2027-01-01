"""The safety gate of this book: a line quoted from a safety source is in the chapter word for word, in quotation
marks, and its paragraph carries a year."""
import json
import pathlib
import re
import unittest

COURSE = pathlib.Path(__file__).resolve().parents[1]
# sources that speak of safe sleep, choking, car seats, driving, water, medicine, fever, crying or a crisis. Add a key here when a unit cites one.
SAFETY = {"aap-safe-sleep", "aap-choking", "aap-botulism", "medlineplus-feeding", "medlineplus-tantrums", "who-screens",
          "aap-driving", "nimh-ask", "aap-calming", "nimh-perinatal", "aap-fever", "medlineplus-fever", "aap-car-seats", "aap-water",
          "aap-medicine"}
YEAR = re.compile(r"\b20\d\d\b")


def norm(t):
    for a, b in (("’", "'"), ("“", '"'), ("”", '"')):
        t = t.replace(a, b)
    return re.sub(r"\s+", " ", t)


class SafetyLines(unittest.TestCase):
    def test_quoted_exactly_with_the_year(self):
        for path in sorted((COURSE / "course").glob("u*.json")):
            unit = json.loads(path.read_text())
            paragraphs = [norm(p) for p in path.with_suffix(".md").read_text().split("\n\n")]
            for cite in unit["cites"]:
                if cite["source"] not in SAFETY:
                    continue
                with self.subTest(unit=unit["id"], source=cite["source"]):
                    quote = '"' + norm(cite["quote"]).rstrip(".")
                    home = [p for p in paragraphs if quote in p]
                    self.assertTrue(home, "the safety line is not quoted in the chapter: " + cite["quote"])
                    self.assertTrue(YEAR.search(home[0]), "no year in the paragraph of: " + cite["quote"])
                    self.assertIn("year", cite)


if __name__ == "__main__":
    unittest.main()
