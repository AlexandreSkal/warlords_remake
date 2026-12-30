#!/usr/bin/env python3
"""What a match needs of L_Terrains (T663). Run: python3 test_make_terrains.py"""
import math
import unittest

import numpy as np

import make_terrains as t


class Terrains(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = t.build(7)
        cls.inst, cls.air, cls.blocked = t.scatter(np.random.default_rng(8), cls.m)

    def at(self, name, place):
        x, y = t.world(*place)
        return self.m[name][int(round((y + t.HALF) / t.STEP)), int(round((x + t.HALF) / t.STEP))]

    def test_every_land_has_its_ground(self):
        total = sum(self.m["w"][k] for k in t.LAYERS)
        self.assertLess(np.abs(total - 1).max(), 1e-6)
        self.assertGreater(min(self.m["w"][k].min() for k in t.LAYERS), -1e-6)
        near = np.hypot(self.m["R"], self.m["U"]) < t.RIM
        for name, land in self.m["land"].items():
            self.assertGreater((land[near] > 0.9).mean(), 0.06, name)

    def test_both_sides_have_the_same_places(self):
        self.assertEqual(t.starts()[0], t.mirror(t.starts()[1]))
        for kind, level, place in t.all_mines():
            self.assertIn((kind, level, t.mirror(place)), t.all_mines())

    def test_nothing_stands_in_a_base_on_a_mine_or_in_a_way(self):
        for x, y, _, post in self.blocked:
            place = t.screen(x / 100, y / 100)
            for start in t.starts():
                self.assertGreater(math.dist(place, start), t.FIELD - 3)
            for _, _, mine in t.all_mines():
                self.assertGreater(math.dist(place, mine), t.OPEN_MINE - 2)
            self.assertGreater(self.at("way", place), 0)

    def test_lava_burns_only_in_its_land_above_the_water(self):
        lava = self.m["lava"] > 0.3
        self.assertTrue(lava.any())
        self.assertGreater(self.m["land"]["Burning"][lava].min(), 0.6)
        self.assertGreater(self.m["h"][self.m["land"]["Swamp"] < 0.02].min(), t.WATER)

    def test_golden_trees_stand_between_green_ones(self):
        count = {k: len(v) for k, v in self.inst.items()}
        gold = sum(v for k, v in count.items() if k.startswith("Leaf") and k.endswith(":gold"))
        self.assertGreater(gold, 200)
        self.assertGreater(sum(v for k, v in count.items() if k.startswith("Dead") and k.endswith(":grey")), 400)
        self.assertEqual(set(self.air), {"fire", "smoke", "mist", "sparks"})


if __name__ == "__main__":
    unittest.main()
