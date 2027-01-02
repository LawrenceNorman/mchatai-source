import unittest

import extra


class Food(unittest.TestCase):
    def test_percent_dv(self):
        self.assertEqual(extra.percent_dv(690, 2300), 30)
        self.assertEqual(extra.percent_dv(5, 28), 18)

    def test_teaspoons(self):
        self.assertEqual(extra.teaspoons(12), 3)

    def test_energy(self):
        self.assertEqual(extra.energy(45, 12, 10), 318)

    def test_per_thousand(self):
        self.assertEqual(extra.per_thousand(2), 20)

    def test_relative_change(self):
        self.assertEqual(extra.relative_change(44, 38), 14)
        self.assertEqual(extra.relative_change(2, 1), 50)

    def test_protein_grams(self):
        self.assertEqual(extra.protein_grams(70, 0.8), 56)
        self.assertEqual(extra.protein_grams(70, 1.6), 112)

    def test_unit_price(self):
        self.assertAlmostEqual(extra.unit_price(3.0, 12), 0.25)


if __name__ == "__main__":
    unittest.main()
