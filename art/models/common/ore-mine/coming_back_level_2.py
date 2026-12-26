"""The Ore Mine of level 2 coming back by itself (T454): its own hours and places, on the code of level 3.

Low, wide hoods, two carts, no bench, and nothing on the track. The left cart keeps its own ore: a layer of its heap
jumps back in, and the top follows at the end. The right cart sinks and comes back when the blocks that wait on its
place in the half restored mine are gone.
"""
import math

import numpy as np

import coming_back_level as three
from coming_back_level import K, one  # one: the rules of level 1, which export_mine.py asks for

SWAP = {"cart-3": "cart-2"}  # the right cart takes the hours of the right cart of level 3


class Return(three.Return):
    CARTS, KEEPS = 2, 1
    FILLED = {1: (None, .672, .715), 2: (.778, .868, .900)}
    # Free ground: clear of tub, carts, and the slabs, frame, hood and roller that lie ready in stage 2.
    GROUND = np.array([(4.3, -2.2), (4.6, -1.5), (4.4, 1.0), (4.0, 2.2), (4.0, -5.2), (4.9, -4.0), (-1.2, -5.7), (-4.6, -2.7), (-5.2, -3.3), (-4.0, 5.2), (0, 5.9), (1.2, 6.0), (-1.2, 6.0)])
    SPOTS = {"cart-2": (4.7, -4.3)}
    WAY = {s: [(SWAP.get(r[0], r[0]), *r[1:]) for r in rows if "bench" not in r[0] and r[0] != "cart-2"] for s, rows in three.Return.WAY.items()}
    FIRES = [(x, 5.55, z, wide, high, 5) for x in (2.55, -2.55) for z, wide, high in ((2.75 - .85, .86 * .72, 1.45), (1.06, .55, .75))]  # as in look.py

    def beside(self, x, y):
        a = math.radians(-38)  # the left cart stands turned, as in build_level.py
        return np.array([-3.1 * K + x * math.cos(a) - y * math.sin(a), -4.8 * K + x * math.sin(a) + y * math.cos(a), 0])
