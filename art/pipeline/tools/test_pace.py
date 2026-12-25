"""python3 -m unittest art/pipeline/tools/test_pace.py"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pace


class Pace(unittest.TestCase):
    def test_the_speeds_of_the_match(self):
        self.assertEqual([round(pace.walk(points)) for points in (0, 3, 4, 4.5, 8, 10, 30, 99)],
                         [167, 286, 333, 348, 421, 465, 851, 851])

    def test_a_unit_walks_at_its_balance_speed(self):
        self.assertEqual(round(pace.of_unit("runelord")), 286)

    def test_the_nearest_clip_must_fit(self):
        self.assertFalse(pace.fitting({"Walk": 80, "Jog": 208}, 333)[0])
        ok, text = pace.fitting({"Walk": 80, "Jog": 208, "Sprint": 360}, 333)
        self.assertTrue(ok)
        self.assertIn("Sprint plays at 0.93", text)

    def test_one_way_to_move_is_not_enough(self):
        self.assertFalse(pace.fitting({"Sprint": 333}, 333)[0])


if __name__ == "__main__":
    unittest.main()
