"""Tests of this book's own sums (tools/extra.py)."""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import calc  # noqa: E402
import extra  # noqa: E402


class Spans(unittest.TestCase):
    def test_no_year_zero(self):
        self.assertEqual(extra.span(-1, 1), 1)             # 1 BCE to 1 CE is one year
        self.assertEqual(extra.span(-206, 220), 425)       # the Han dynasty
        self.assertEqual(extra.span(-27, 476), 502)
        self.assertEqual(extra.span(1, -1), -1)

    def test_one_side_of_the_line(self):
        self.assertEqual(extra.span(-550, -330), 220)      # both before the common era
        self.assertEqual(extra.span(1492, 2026), 534)
        with self.assertRaises(ValueError):
            extra.span(0, 10)

    def test_years_ago(self):
        self.assertEqual(extra.years_ago(-3200), 5225)
        self.assertEqual(extra.years_ago(1492), 534)
        self.assertEqual(extra.years_ago(868, now=1900), 1032)

    def test_on_wall(self):
        self.assertAlmostEqual(extra.on_wall(65000, 65000, 26), 26)
        self.assertAlmostEqual(extra.on_wall(11500, 65000, 26), 4.6)

    def test_an_expression_can_call_them(self):
        h = calc.helpers()
        self.assertEqual(h["span"](-44, 14), 57)
        self.assertEqual(h["years_ago"](1914), 112)


if __name__ == "__main__":
    unittest.main()
