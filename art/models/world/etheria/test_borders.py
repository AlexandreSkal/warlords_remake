# /// script
# dependencies = ["numpy", "scipy"]
# ///
"""uv run test_borders.py"""
import unittest

import numpy as np

from borders import NONE, trace


def area(path):
    """Area inside a path of the form M x y L x y ... Z, holes taken away."""
    total = 0
    for loop in path.split("M")[1:]:
        points = np.array(loop.replace("L", " ").replace("Z", " ").split(), float).reshape(-1, 2)
        x, y = points.T
        total += (x * np.roll(y, -1) - np.roll(x, -1) * y).sum() / 2
    return total


class Trace(unittest.TestCase):
    def setUp(self):
        self.map = np.full((60, 80), NONE)
        self.map[10:50, 10:40] = 1
        self.map[10:50, 40:70] = 2
        self.map[25:35, 20:30] = 3                                         # inside 1
        self.shapes, self.lines = trace(self.map, scale=1)

    def test_every_province_has_a_shape_of_its_size(self):
        self.assertEqual(set(self.shapes), {1, 2, 3})
        for number, size in ((1, 1100), (2, 1200), (3, 100)):
            self.assertAlmostEqual(area(self.shapes[number]), size, delta=size * 0.12)

    def test_each_border_is_drawn_once_and_knows_both_sides(self):
        self.assertEqual(sorted((a, b) for a, b, _ in self.lines), [(1, 2), (1, 3), (1, NONE), (2, NONE)])

    def test_two_provinces_share_the_same_line(self):
        line = next(d for a, b, d in self.lines if (a, b) == (1, 2))
        points = line[1:].split("L")
        for number in (1, 2):
            loop = self.shapes[number].replace("M", " ").replace("L", " ").replace("Z", " ").split()
            pairs = {f"{x} {y}" for x, y in zip(loop[::2], loop[1::2])}
            self.assertTrue(set(points) <= pairs)


if __name__ == "__main__":
    unittest.main()
