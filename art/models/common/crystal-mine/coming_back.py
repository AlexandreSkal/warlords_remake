"""The Crystal Mine coming back by itself (T374): every piece and its way. Plain numpy, no Blender.

One number drives everything: progress p, 0 (empty ground) to 1 (finished). Stage 1, the ruin, is p = 0.30 and stage 2,
half restored, is p = 0.56: the approved stages, piece by piece. Nothing remembers the past, so it can stop at any
moment or run backwards. No builders, scaffolding or crane: the broken stone lifts itself and closes, the cart joins
its boards, and the crystals grow out of their stumps, last of all.

    back = Return("pieces.npz")     pieces.npz: make_mine.py <work> <out> pieces
    co = back.at(p)                 all corners at that progress; what is away lies DEEP under the ground

Ways, turns and hours work as in ../gold-mine/coming_back.py, whose engine is used here. Every piece is rigid; crystals
only change their size.
"""
import importlib.util
import math
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("gold_return", Path(__file__).resolve().parents[1] / "gold-mine/coming_back.py")
gold = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gold)
smooth, q_mul, q_axis, q_of, q_turn, Part, UNIT, STAGES, DEEP = (getattr(gold, n) for n in "smooth q_mul q_axis q_of q_turn Part UNIT STAGES DEEP".split())

ROOT = np.array([-.05, -2.35, 0])  # the crystals grow from here: stages.py
CART = np.array([.22, -4.55])
up = lambda z: np.array([0, 0, float(z)])
# The big pieces, from stage to stage: start, end, arrow of leaving, arrow of arriving (from the end, so up is from above).
STONE = {("stone tip", 2): (.312, .378, (-.8, -.6, 3.0), (-.5, -1.0, 2.6)), ("stone middle", 2): (.334, .414, (.9, -.8, 3.4), (.7, -.7, 2.6)),
         ("stone low", 2): (.392, .468, (0, -.5, 2.0), (0, -.4, 1.7)),
         ("stone middle", 3): (.576, .672, (.5, -.6, 5.0), (.3, -.5, 2.4)), ("stone tip", 3): (.664, .764, (-.8, -.8, 7.0), (-.3, -.5, 2.6)),
         ("barrel", 2): (.306, .350, (.3, 0, .9), (0, 0, .7)), ("barrel.001", 2): (.312, .352, (.2, 0, .7), (0, 0, .5)),
         ("barrel", 3): (.700, .742, (0, 0, .8), (0, 0, .5)), ("barrel.001", 3): (.744, .786, (0, 0, .8), (0, 0, .5))}
LEVEL = (.786, .826)    # the cart stands level again, when its fourth wheel is on
FULL = (.832, .915)     # the load rises to the rim
GROW = ((.474, .548), (.905, .988))  # crystals: out of the stumps, and to their full size


class Return(gold.Return):
    STONE, GROW, FULL, EVERY = STONE, GROW, FULL, 3  # another level has its own; EVERY: one burst for so many of the load

    def __init__(self, path):
        d = np.load(path)
        self.rnd = np.random.default_rng(374)
        cut = lambda a, n: np.split(a, np.cumsum(n)[:-1])
        loops = [int(s.sum()) for s in cut(d["sizes"], d["faces"])]
        self.piece = list(zip(cut(d["co"], d["verts"]), cut(d["sizes"], d["faces"]), cut(d["corner"], loops), cut(d["uv"], loops), cut(d["normal"], loops), d["team"]))
        self.parts, self.bits, self.normals, self.holes, self.lies = [], [], [], [], {}
        self.names_ = d["name"].tolist()
        groups = {}
        for i, name in enumerate(d["name"]):
            groups.setdefault(str(name), []).append(i)
        self.matrix = {g: {s: d["matrix"][rows[0]][s - 1] for s in (1, 2, 3) if np.isfinite(d["matrix"][rows[0]][s - 1]).all()} for g, rows in groups.items()}
        n = 0
        for g, rows in groups.items():
            kind = g.split()[0] if g[0] != "1" else "stump" if "point" not in g else "point"
            part, place = self.solid(g, rows, self.middle(g, kind))
            if self.more(part, g, kind, place):
                continue
            if kind in ("chip", "fresh"):
                self.chip(part, place)
            elif kind == "load":
                self.crystal_of_the_load(part, place, n)
                n += 1
            elif kind == "stump":
                self.stump(part, place[1])
            elif kind == "point":
                self.rise(part, place[1], .170 + .05 * self.rnd.random(), .07)
                self.sink(part, place[1], .318 + .05 * self.rnd.random(), .05)
                part.end = part.segs[-1][1]
            elif kind.startswith("crystal"):
                small = (ROOT, UNIT, .20)
                part.start = self.GROW[0][0]
                part.go(*self.GROW[0], small, place[2]).go(*self.GROW[1], place[2], place[3])
            elif kind.startswith(("Cube", "wheel")):
                self.cart(part, g, place)
            else:
                self.stone(part, g, place)
        self.bursts()
        self.close()

    def middle(self, g, kind):
        """The point a part turns and grows about; None is its own middle."""
        return ROOT if kind.startswith("crystal") or kind == "stump" else None

    def more(self, part, g, kind, place):
        """What only a larger mine has: True when the part got its ways here."""
        return False

    # -------------------------------------------------------- building the list
    def solid(self, g, rows, pivot=None):
        """One part of the pieces of a name, as they stand in their last stage, and its place in every stage."""
        where = self.matrix[g]
        last = where[max(where)]
        a, turn = last[:3, :3], np.linalg.inv(last[:3, :3]).T
        co = [self.piece[i][0] @ a.T + last[:3, 3] for i in rows]
        all_ = np.concatenate(co)
        part = Part(g, all_, (all_.min(0) + all_.max(0)) / 2 if pivot is None else pivot, max(where))
        self.parts.append(part)
        for i, c in zip(rows, co):
            self.draw(part, i, c, turn)
        place = {}
        for s, m in where.items():
            m = m @ np.linalg.inv(last)
            size = np.linalg.norm(m[:3, :3], axis=0)
            size = np.where(abs(size - 1) < 1e-4, 1, size)
            r = m[:3, :3] / size
            assert abs(r @ r.T - np.eye(3)).max() < 1e-4 and ((size == 1).all() or abs(r - np.eye(3)).max() < 1e-4), g
            place[s] = m[:3, :3] @ part.pivot + m[:3, 3], UNIT if abs(r - np.eye(3)).max() < 1e-6 else q_of(r), size
        return part, place

    def draw(self, part, i, co, turn):
        _, sizes, corner, uv, normal, team = self.piece[i]
        self.bits.append((part, co, sizes, corner, uv, bool(team)))
        normal = normal @ turn.T
        if part.name.startswith("1 ") and "point" not in part.name:  # the flat cut of a stump mirrors the sun as a white spot
            normal = normal / np.linalg.norm(normal, axis=1, keepdims=True) + up(.7) * (normal[:, 2:] > 0)
        self.normals.append(normal / np.linalg.norm(normal, axis=1, keepdims=True))

    def reach(self, part, q):
        """How far the part reaches above its middle when turned so."""
        return q_turn(np.asarray(q)[None], part.co - part.pivot)[:, 2].max()

    def under(self, part, a):
        return a[0] * (1, 1, 0) - up(self.reach(part, a[1]) + .12), a[1], a[2]

    def rise(self, part, b, t0, long):
        part.start = t0
        part.go(t0, t0 + long, self.under(part, b), b)

    def sink(self, part, a, t0, long):
        part.go(t0, t0 + long, a, self.under(part, a))

    # -------------------------------------------------------- the ways
    def stone(self, part, g, place):
        """Foot, earth and heap come up and stay; the pieces of the standing stone lift themselves."""
        c, first = place[1][0], {"earth": (.008, .090), "foot": (.022, .130), "foot top": (.022, .130), "stone low": (.085, .125), "stone middle": (.110, .115), "stone tip": (.140, .100), "barrel": (.215, .050), "barrel.001": (.200, .060)}
        if g in first:
            t0, long = first[g]
            if g == "foot top":  # it closes the foot, so it moves as the foot does
                foot = next(p for p in self.parts if p.name == "foot")
                part.start = t0
                part.go(t0, t0 + long, (c + foot.segs[0][2] - foot.segs[0][5], UNIT, 1), place[1])
                part.end = self.STONE["stone low", 2][1]
            else:
                self.rise(part, place[1], t0, long)
        else:  # the heap, from the foot outwards
            far = math.hypot(c[0], c[1])
            self.rise(part, place[1], .035 + .030 * far + .02 * self.rnd.random(), .055 + .012 * c[2])
        for s in (2, 3):
            if (g, s) in self.STONE:
                t0, t1, leave, arrive = self.STONE[g, s]
                part.go(t0, t1, place[s - 1], place[s], leave, arrive)

    def cart(self, part, g, place):
        """Boards from the ground to the cart: beams and axles, floor, sides, rim, tongue; wheels; the load floor."""
        c = place[3][0]
        r = self.rnd
        if g.startswith("wheel"):
            n = int(g[6:] or 0)
            self.rise(part, place[1], .175 + .015 * n, .055)
            if n == 3:  # it waits on the ground beside the cart
                part.go(.350, .392, place[1], place[2], up(.9), up(.6))
                part.go(.770, .822, place[2], place[3], (1.0, -.2, .7), (.55, 0, .2))
                return
            out = np.array([math.copysign(.6, c[0] - CART[0]), 0, .15])
            part.go(.426 + .010 * n, .474 + .010 * n, place[1], place[2], up(1.0), out)
        elif 1 not in place:  # the dark floor under the load comes up between the sides
            low = place[2][0] - up(.18), place[2][1], (.94, .94, 1)
            part.start = .478
            part.go(.478, .506, low, place[2])
            part.go(*self.FULL, place[2], place[3])
            return
        else:
            self.rise(part, place[1], .150 + .07 * r.random(), .06)
            tongue = c[1] < -5.9
            t0 = .476 if tongue else .402 + .085 * min(1, max(0, (c[2] - .33) / .72)) + .006 * r.random()
            out = np.array([0, -.5, .1]) if tongue else np.array([*((c[:2] - CART) * (.5, .3)), .55 if c[2] > .5 else -.05])
            part.go(t0, t0 + .044, place[1], place[2], up(.5 + .5 * c[2]), out)
        part.go(*LEVEL, place[2], place[3])

    def crystal_of_the_load(self, part, place, n):
        """Small crystals: spilt round the cart; some jump in while it is made, the others at the end."""
        r = self.rnd
        self.throw(part, r.uniform(.215, .268), place[1], .25)
        if 2 in place:
            t0 = .507 + .021 * r.random()
            part.go(t0, t0 + .030, place[1], place[2], up(1.7), up(1.0), True)
            part.go(*self.FULL, place[2], place[3])
            return
        self.sink(part, place[1], r.uniform(.318, .400), .035)
        c, side = place[1][0], 1 if place[1][0][0] > CART[0] else -1
        hole = np.array([CART[0] + side * max(abs(c[0] - CART[0]), r.uniform(1.0, 1.5)), c[1], -.25])
        t0 = self.FULL[0] + .008 + (self.FULL[1] - self.FULL[0] - .034) * r.random()
        part.gap = part.segs[-1][1], t0
        part.go(t0, t0 + .032, (hole, place[1][1], 1), place[3], up(2.0), up(1.3), True)
        if n % self.EVERY == 0:
            self.holes.append((*hole[:2], t0))

    def stump(self, part, b):
        """What is left of a crystal in the ground; the new one grows out of it and takes it in."""
        size = lambda *s: (ROOT, UNIT, s)
        part.start, part.end = .175, self.GROW[0][1]
        part.go(.175, .235, size(.6, .6, .02), b)
        part.go(*self.GROW[0], b, size(.57, .57, .49))

    def throw(self, part, t0, b, reach=.6, long=.030):
        """Out of the ground in a bow, to lie at b."""
        a = b[0] * (1, 1, 0) + (*self.rnd.normal(0, reach, 2), -.2)
        high = self.rnd.uniform(.5, 1.3)
        part.start = t0
        part.go(t0, t0 + long, (a, q_mul(q_axis(self.rnd.normal(size=3), self.rnd.uniform(1.5, 3)), b[1]), 1), b, up(high), up(high), True)

    def chip(self, part, place):
        """Broken bits: thrown out, later taken back by the ground."""
        (s, lies), = place.items()
        r = self.rnd
        self.throw(part, r.uniform(.12, .265) if s == 1 else r.uniform(.385, .525), lies)
        self.sink(part, lies, r.uniform(.312, .500) if s == 1 else r.uniform(.580, .860), .03)
        part.end = part.segs[-1][1]

    def bursts(self):
        """Bits of earth that jump where the big pieces and the crystals leave the ground, and fall back into it."""
        chips = [g for g in self.matrix if g.startswith("chip 1")]
        rows = {str(p.name): p for p in self.parts}
        spots = [(x, y, t, 1, .25) for x, y, t in self.holes]
        for g, s in (("stone tip", 2), ("stone middle", 2), ("stone middle", 3), ("stone tip", 3)):
            t0 = self.STONE[g, s][0]
            c = next(q for q in rows[g].segs if q[0] == t0)[2]
            spots.append((c[0], c[1], t0, 14, .75))
        bit = {id(b[0]): k for k, b in enumerate(self.bits)}
        for x, y, t0, count, wide in spots:
            for _ in range(count):
                k = bit[id(rows[chips[self.rnd.integers(len(chips))]])]
                _, co, sizes, corner, uv, team = self.bits[k]
                b = Part("burst", co, stage=0)
                self.parts.append(b)
                self.bits.append((b, co, sizes, corner, uv, team))
                self.normals.append(self.normals[k])
                a = np.array([x, y, -.2]) + (*self.rnd.normal(0, wide, 2), 0)
                z, high, t = a + (*self.rnd.normal(0, .4, 2), 0), self.rnd.uniform(.6, 1.4), t0 + self.rnd.uniform(.002, .014)
                b.start, b.end = t, t + .022
                b.go(t, t + .022, (a, UNIT, 1), (z, q_axis(self.rnd.normal(size=3), 2.5), 1), up(high), up(high), True)

    # -------------------------------------------------------- arrays
    def close(self):
        self.skin_part = self.parts[0]
        super().close()
        self.normal = np.concatenate(self.normals)

    def at(self, p, normals=False):
        c, q, s = self.pose(p)
        o = self.owner
        co = c[o] + q_turn(q[o], self.local * s[o])
        co[~self.there(p)[o], 2] -= DEEP
        return (co, q_turn(q[o[self.corner]], self.normal)) if normals else co
