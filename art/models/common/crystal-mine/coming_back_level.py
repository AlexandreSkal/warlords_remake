"""The Crystal Mine of level 3 coming back by itself (T408): what it has more than level 1, and its own hours.

Stone, heap, the violet crystals and their cart come back with the code of coming_back.py. Here: the orange cart, which
lies on its side at the ruin and stands up in one piece; the red one, whose wreck goes into the ground to make room for
the tip of the stone and comes out of it again board by board when the tip has gone up; and the orange and red crystals.
"""
import math

import numpy as np

import coming_back as one
from coming_back import CART, ROOT, UNIT, q_mul, q_turn, up

TIP_OVER = (.428, .492)  # the orange cart stands up
WRECK = (.303, .343)     # the red wreck goes into the ground
BUILD = (.705, .795)     # its boards come out again and join
VIOLET, ORANGE, RED = 0, 1, 2
MIDDLE = {VIOLET: (*CART, 0), ORANGE: (2.90, -3.85, 0), RED: (-2.25, -3.60, 0)}
TURN = {VIOLET: math.radians(-2), ORANGE: math.radians(30), RED: math.radians(-27)}  # as in build_level.py
FULL = {VIOLET: (.822, .897), ORANGE: (.838, .913), RED: (.854, .929)}
FOOT = {VIOLET: ROOT, ORANGE: np.array([2.60, -.85, 0]), RED: np.array([-2.55, -.60, 0])}
GROW = {VIOLET: ((.474, .548), (.905, .980)), ORANGE: ((.462, .536), (.912, .986)), RED: ((.482, .554), (.920, .992))}
STUMP = {ORANGE: (.53, .53, .44), RED: (.50, .50, .36)}  # how small a stump ends, inside the new crystal


def cart_of(g):
    """The cart a board or a wheel belongs to: they were built one cart after the other."""
    n = int(g.partition(".")[2] or 0)
    return n // 4 if g.startswith("wheel") else n // 36


class Return(one.Return):
    COLOURS = VIOLET, ORANGE, RED  # coming_back_level_2.py has two (T458)
    STONE = {**{k: v for k, v in one.STONE.items() if k[1] == 2},  # the barrels stay where stage 2 put them
             ("stone tip", 2): (.318, .392, (-.8, -.4, 2.4), (-.3, -.7, 2.4)), ("stone middle", 2): (.342, .432, (-.6, -.4, 4.2), (-.5, .4, 3.0)),
             ("stone low", 2): (.404, .474, (0, -.5, 2.0), (0, -.4, 1.7)),
             ("stone middle", 3): (.576, .676, (-.5, .2, 5.4), (-.7, -.3, 2.6)), ("stone tip", 3): (.660, .764, (-.8, -.6, 6.4), (-.4, -.4, 1.6))}
    GROW, FULL = GROW[VIOLET], FULL[VIOLET]

    def __init__(self, path):
        self.sunk = None
        super().__init__(path)

    # -------------------------------------------------------- which colour
    def group_of(self, place):
        """The colour of a crystal in the ground, by the nearest foot."""
        return min(self.COLOURS, key=lambda k: np.linalg.norm((place - FOOT[k])[:2]))

    def centre(self, g):
        """Where the crystal or stump of this name has its middle."""
        i = next(k for k, name in enumerate(self.names_) if name == g)
        m = self.matrix[g][max(self.matrix[g])]
        return m[:3, :3] @ self.piece[i][0].mean(0) + m[:3, 3]

    def middle(self, g, kind):
        if kind.startswith("crystal") or kind == "stump":
            return FOOT[self.group_of(self.centre(g))]
        if kind.startswith(("Cube", "wheel")) and cart_of(g) == ORANGE and 1 in self.matrix[g]:
            return MIDDLE[ORANGE]  # one point for all, so that it turns as one piece
        return None

    def side(self, cart, v):
        """A way or a place of a cart, seen along it: x to its side, y to its back."""
        a = TURN[cart]
        return np.array([math.cos(a) * v[0] - math.sin(a) * v[1], math.sin(a) * v[0] + math.cos(a) * v[1], *v[2:]])

    def along(self, cart, c):
        """The place in the world, seen from the middle of the cart: to its side, to its back."""
        x, y = (c - MIDDLE[cart])[:2]
        return math.cos(TURN[cart]) * x + math.sin(TURN[cart]) * y, math.cos(TURN[cart]) * y - math.sin(TURN[cart]) * x

    # -------------------------------------------------------- the ways
    def more(self, part, g, kind, place):
        if kind.startswith("load"):
            self.load(part, {"load": VIOLET, "load-orange": ORANGE, "load-red": RED}[kind], place)
        elif kind == "stump" or kind.startswith("crystal"):
            colour = self.group_of(part.pivot)
            if colour == VIOLET:
                return False
            foot, (first, last) = part.pivot, GROW[colour]
            if kind == "stump":
                part.start, part.end = .175, first[1]
                part.go(.175, .235, (foot, UNIT, (.6, .6, .02)), place[1]).go(*first, place[1], (foot, UNIT, STUMP[colour]))
            else:
                part.start = first[0]
                part.go(*first, (foot, UNIT, .20), place[2]).go(*last, place[2], place[3])
        elif kind.startswith(("Cube", "wheel")) and cart_of(g) != VIOLET:
            (self.orange if cart_of(g) == ORANGE else self.red)(part, g, place)
        elif kind == "barrel.001":  # it stands there from the ruin on
            self.rise(part, place[1], .200, .060)
        else:
            return False
        return True

    def bed(self, part, cart, done):
        """The dark board under the load waits inside the floor and comes up with the load."""
        low = done[0] - up(done[0][2] - .455), done[1], (.90, .90, .8)
        part.start = FULL[cart][0] - .004
        part.go(*FULL[cart], low, done)

    def orange(self, part, g, place):
        if 1 not in place:
            return self.bed(part, ORANGE, place[3])
        a = place[1]
        part.start = .150
        part.go(.150, .235, (a[0] - up(1.8), a[1], 1), a)
        part.go(*TIP_OVER, a, place[2], up(1.5), up(1.1))

    def red(self, part, g, place):
        """The wreck comes and goes in one piece; the new cart from below to above, wheels before sides."""
        r = self.rnd
        done = place[3]
        if 1 not in place:
            return self.bed(part, RED, done)
        a = place[1]
        low = a[0] - up(1.65), a[1], 1
        part.start = .155
        part.go(.155, .235, low, a).go(*WRECK, a, low)
        c = done[0]
        x, y = self.along(RED, c)
        long = .046
        if g.startswith("wheel"):
            t0, out = BUILD[0] + .018 + .003 * (cart_of(g) + int(g[6:]) % 4), (math.copysign(.6, x), 0, .15)
        elif y < -1.3:  # tongue
            t0, out = BUILD[1] - long, (0, -.5, .1)
        else:
            t0 = BUILD[0] + (BUILD[1] - BUILD[0] - long) * min(1, max(0, (c[2] - .33) / .72)) * .94 + .004 * r.random()
            out = (.5 * x, .3 * y, .55 if c[2] > .5 else -.05)
        part.gap = part.segs[-1][1], t0
        # Out of the ground beside the cart, on the side where the piece belongs.
        away = np.array([math.copysign(1.05, x) if abs(x) > abs(y) * .6 else x, math.copysign(1.5, y) if abs(x) <= abs(y) * .6 else y * .8])
        if y < -1.3:
            away = np.array([x, y - .5])
        spot = np.r_[self.side(RED, away) + MIDDLE[RED][:2], 0]
        q = q_mul(one.q_axis((*r.normal(size=2), 0), r.uniform(.2, .5)), done[1])
        part.go(t0, t0 + long, (spot - up(self.reach(part, q) + .12), q, 1), done, up(1.6 + .5 * c[2]), self.side(RED, out))

    def load(self, part, cart, place):
        """As at level 1 in each cart, from both of its sides."""
        r = self.rnd
        a, done, full = place[1], place[3], FULL[cart]
        aboard = cart == RED and self.on_wreck(part, a)
        if aboard:  # these stay in the wreck
            low = a[0] - up(1.65), a[1], 1
            part.start = .155
            part.go(.155, .235, low, a).go(*WRECK, a, low)
        else:
            self.throw(part, r.uniform(.215, .268), a, .25)
        if 2 in place:
            t0 = .507 + .021 * r.random()
            part.go(t0, t0 + .030, a, place[2], up(1.9), up(1.0), True)
            part.go(*full, place[2], done)
            return
        if not aboard:
            self.sink(part, a, r.uniform(.306, .312) if cart == RED else r.uniform(.318, .400), .035)
        x, y = self.along(cart, done[0])
        x = (1 if x > 0 else -1) * r.uniform(1.0, 1.35)
        hole = np.r_[self.side(cart, (x, y)) + MIDDLE[cart][:2], -.25]
        t0 = full[0] + .008 + (full[1] - full[0] - .034) * r.random()
        part.gap = part.segs[-1][1], t0
        part.go(t0, t0 + .032, (hole, a[1], 1), done, up(2.0), up(1.3), True)
        if r.random() < .16:
            self.holes.append((*hole[:2], t0))

    def on_wreck(self, part, a):
        """A crystal that lay in the wreck of the ruin is turned as the cart is."""
        if self.sunk is None:
            i = next(g for g in self.matrix if g.startswith("Cube") and cart_of(g) == RED and 1 in self.matrix[g])
            m = self.matrix[i][1] @ np.linalg.inv(self.matrix[i][3])
            self.sunk = one.q_of(m[:3, :3])
        return abs(a[1] @ self.sunk) > .99999
