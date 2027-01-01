"""Tests of this book's own calculations (tools/extra.py)."""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import calc  # noqa: E402
import extra  # noqa: E402


class Extra(unittest.TestCase):
    def test_paint_for_a_room(self):
        self.assertEqual(extra.wall_area(12, 10, 8), 352)
        self.assertAlmostEqual(extra.paint_gallons(316), 632 / 350)
        self.assertAlmostEqual(extra.paint_gallons(350, coats=1, coverage=350), 1)

    def test_anchors(self):
        self.assertEqual(extra.anchors_plan(80), 20)
        self.assertEqual(extra.anchors_plan(80, 2), 40)
        self.assertEqual(extra.anchors_plan(15, 2), 7.5)

    def test_amps(self):
        self.assertEqual(extra.amps(1500), 12.5)
        self.assertEqual(extra.amps(1800, 120), 15)

    def test_door(self):
        self.assertEqual(extra.hinge_pull(40, 30, 60), 10)
        self.assertAlmostEqual(extra.diagonal(3, 4), 5)

    def test_an_expression_can_call_them(self):
        h = calc.helpers()
        self.assertEqual(h["ceil"](h["paint_gallons"](h["wall_area"](12, 10, 8) - 21 - 15)), 2)
        self.assertEqual(h["amps"](1500) + h["amps"](1500), 25)


if __name__ == "__main__":
    unittest.main()
