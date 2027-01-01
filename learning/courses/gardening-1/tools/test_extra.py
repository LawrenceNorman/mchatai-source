"""Tests of Learning Gardening's own arithmetic (tools/extra.py)."""
import pathlib
import sys
import unittest

TOOLS = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import calc  # noqa: E402
import extra  # noqa: E402


class Extra(unittest.TestCase):
    def test_pot(self):
        self.assertAlmostEqual(extra.pot_cubic_inches(7, 6), 230.9, places=1)
        self.assertAlmostEqual(extra.pot_quarts(7, 6), 3.44, places=2)
        self.assertAlmostEqual(extra.box_quarts(24, 8, 7), 20.0, places=1)

    def test_bed_and_water(self):
        self.assertAlmostEqual(extra.bed_cubic_feet(8, 4, 2), 5.333, places=3)
        self.assertAlmostEqual(extra.water_gallons(1), 0.623, places=3)
        self.assertAlmostEqual(extra.water_gallons(32, 1), 19.95, places=2)
        self.assertAlmostEqual(extra.water_gallons(32, 0.5), 9.97, places=2)

    def test_plants(self):
        self.assertEqual(extra.plants_in_row(96, 8), 12)
        self.assertEqual(extra.plants_in_row(96, 36), 2)
        self.assertEqual(extra.plants_in_bed(96, 48, 12), 32)

    def test_feed(self):
        self.assertEqual(extra.feed(1, 2), 2)
        self.assertEqual(extra.feed(1, 2, 0.5), 1)
        self.assertAlmostEqual(extra.nutrient_pounds(4, 5), 0.2)
        self.assertAlmostEqual(extra.percent(8, 10), 0.8)

    def test_dates(self):
        self.assertEqual(extra.date_after("2027-05-10", -42), "2027-03-29")
        self.assertEqual(extra.day_after("2027-05-10", -42), 29)
        self.assertEqual(extra.date_after("2027-10-04", -69), "2027-07-27")
        self.assertEqual(calc.days_between("2027-05-10", "2027-10-04"), 147)

    def test_shadow(self):
        self.assertAlmostEqual(extra.shadow_feet(6, 25.5), 12.6, places=1)
        self.assertAlmostEqual(extra.shadow_feet(6, 49), 5.2, places=1)
        self.assertAlmostEqual(extra.shadow_feet(6, 72.5), 1.9, places=1)

    def test_expressions_can_call_them(self):
        h = calc.helpers()
        self.assertIn("pot_quarts", h)
        self.assertEqual(eval("plants_in_row(96, 8)", {"__builtins__": {}, **h}), 12)


if __name__ == "__main__":
    unittest.main()
