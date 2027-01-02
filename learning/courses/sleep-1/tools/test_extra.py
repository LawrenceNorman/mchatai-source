import unittest

import extra


class ExtraTest(unittest.TestCase):
    def test_midpoint_across_midnight(self):
        self.assertEqual(extra.midpoint("11:00 pm", "7:00 am"), 180)
        self.assertEqual(extra.midpoint("1:00 am", "9:00 am"), 300)

    def test_caffeine_left(self):
        self.assertAlmostEqual(extra.caffeine_left(200, 5, 5), 100)
        self.assertAlmostEqual(extra.caffeine_left(200, 10, 5), 50)

    def test_share_asleep(self):
        self.assertAlmostEqual(extra.share_asleep(360, 480), 75)

    def test_week_average_leaves_gaps_out(self):
        self.assertEqual(extra.week_average([6, None, 8]), 7)

    def test_days_to_adjust_rounds_up(self):
        self.assertEqual(extra.days_to_adjust(6, 1), 6)
        self.assertEqual(extra.days_to_adjust(5, 2), 3)


if __name__ == "__main__":
    unittest.main()
