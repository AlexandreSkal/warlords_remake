"""The clay Citadel raised from level to level (T413): from the finished level n - 1 at p = 0 to the finished level n at
p = 1, on the same plot. Plain numpy, on raising.py. What a level keeps stands all the time; scaffolds and the crane come
only where it changes. Old walls get their new shape layer by layer, then new clay is laid on top; iron comes in plates.

    works = everything(<dir with places-N.pickle>, n)
    works.men                                           the Smiths and their jobs, for smiths.py
"""
import math
import pickle
from pathlib import Path

import numpy as np

import raising as r
from raising import AFTER, BEFORE, MAIN, NEW, OLD, SITE, chart, dome, middle, rise, sequence
from smiths import wheel

FIRST, CYCLE = .10, .155          # four loads of the crane: set down at .202, .357, .512 and .667
SWAP = .5                         # what stays changes to the pictures of the new level here; it looks the same
WAITS = ((-12.2, 3.4), (-12.2, 7.6), (-10.9, .8), (-14.9, 5.6))  # where new domes are fitted together


class Upgrade:
    def __init__(self, folder, level):
        load = lambda n: pickle.load(open(Path(folder) / f"places-{n}.pickle", "rb"))  # noqa: E731
        one = load(1)
        self.stage, self.T, self.raw = one["stages"], r.Timber(one), r.Raw(one)
        self.a = one["stages"][3] if level == 2 else load(level - 1)["stages"][3]
        self.b = load(level)["stages"][3]
        self.done, self.men = set(), []

    # ------------------------------------------------ finding pieces: each of both levels has to be used once
    def take(self, level, part, kind=None, group=None):
        out = [p for p in level if p["part"].startswith(part) and (kind is None or chart(p) == kind) and id(p) not in self.done]
        self.done |= {id(p) for p in out}
        return out

    def old(self, part, kind):
        return self.one(self.a, part, kind)

    def new(self, part, kind):
        return self.one(self.b, part, kind)

    def one(self, level, part, kind):
        out = self.take(level, part, kind)
        assert len(out) == 1, (part, kind, len(out))
        return out[0]

    def gone(self, pieces, a, b, path=(0, 0, .5), dur=.012):
        """Pieces of the level below go, one after the other."""
        self.w.pic_now = OLD
        for i, p in enumerate(pieces):
            self.w.piece(p, BEFORE, a + dur + (b - a) * i / len(pieces), path(p) if callable(path) else path, dur=dur)

    def come(self, pieces, a, b, path=(0, 0, .5), dur=.012):
        self.w.pic_now = NEW
        for i, p in enumerate(pieces):
            self.w.piece(p, a + (b - a) * i / len(pieces), AFTER, path(p) if callable(path) else path, dur=dur)

    def reshape(self, p, q, t, dur=.03):
        """The same piece a little moved or larger."""
        assert p["co"].shape == q["co"].shape
        self.w.pic_now = OLD
        self.w.piece(p, BEFORE, t, (0, 0, 0), leaves=False)
        self.w.pic_now = NEW
        self.w.piece(q, t, AFTER, p["co"] - q["co"], dur=dur)

    def keep(self):
        """Everything that is the same in both levels; nothing may be left over."""
        for p in self.a:
            if id(p) in self.done:
                continue
            same = [q for q in self.b if id(q) not in self.done and q["co"].shape == p["co"].shape and [len(f) for f in q["faces"]] == [len(f) for f in p["faces"]] and abs(q["co"] - p["co"]).max() < .02]
            assert same, ("nothing happens to", p["part"], p["chart"])
            self.reshape(p, same[0], SWAP, .01)
            self.done |= {id(p), id(same[0])}
        left = [(q["part"], q["chart"]) for q in self.b if id(q) not in self.done]
        assert not left, ("never built", left)

    # ------------------------------------------------ iron, floors
    def wait(self, p, place, come, go, sectors=8, rows=3):
        """A dome fitted together on two logs; it is taken apart again when its plates go up."""
        w = self.w
        m, foot, wide = middle(p), p["co"][:, 2].min(), np.ptp(p["co"][:, 0]) / 2
        w.pic_now = SITE
        logs = [self.T.pole((place[0] + s * wide * .55, place[1] - wide * .95, .10), (place[0] + s * wide * .55, place[1] + wide * .95, .10), .10) for s in (-1, 1)]
        sequence(w, logs, come[0] - .02, come[0] - .01, go[1] + .01, go[1] + .02, path=(0, 0, .3))
        w.pic_now = NEW
        before = len(w.rows)
        dome(w, p, *come, sectors=sectors, rows=rows, end=2.0, move=lambda c: c - (m[0], m[1], foot) + (*place, .21))
        taken = w.rows[before:]
        for i, row in enumerate(taken):  # the last plate that was fitted is the first one taken
            row["end"][:] = go[0] - .006 + (go[1] - go[0]) * (len(taken) - 1 - i) / len(taken)
            row["final"][:] = False

    def open_top(self, G, z, thick, a, top_end, b):
        """An old tower without its dome: the top of its wall, until the next clay lies there, and the boards inside."""
        for i in range(G.n - 1):
            p, q = (G.at(i + e, z)[0] for e in (0, 1))
            self.w.face([p, q, G.inner(i + 1, z, thick), G.inner(i, z, thick)], [r.UP] * 4, self.raw.strip(i), a, top_end, (0, 0, 0), .01, pic=SITE)
            back = np.r_[G.centre(z) - p[:2], 0]
            x = [G.angle[i + e] * 3.3 for e in (0, 1)]
            low = [G.inner(i + e, z, thick) - (0, 0, .2) for e in (0, 1)]
            self.w.face([low[0], low[1], G.inner(i + 1, z, thick), G.inner(i, z, thick)], [back] * 4, [self.raw.inside(x[0], z - .2), self.raw.inside(x[1], z - .2), self.raw.inside(x[1], z), self.raw.inside(x[0], z)], a, b, (0, 0, 0), .01, pic=SITE)
        mid = G.centre(z)
        inner = np.mean([np.hypot(*(G.at(i, z)[0][:2] - mid)) for i in range(G.n - 1)]) - thick
        self.cover(mid, inner + .10, z - .12, a, b)

    def cover(self, mid, radius, z, a, b):
        """Boards across a round: the floor the Smiths work from. They come and go under the iron."""
        self.w.pic_now = SITE
        n = max(3, round(2 * radius / .34))
        for k in range(n):
            y = -radius + 2 * radius * (k + .5) / n
            half = math.sqrt(radius ** 2 - min(abs(y) + radius / n, radius * .98) ** 2)
            self.w.piece(self.T.plank((mid[0] - half, mid[1] + y, z), (mid[0] + half, mid[1] + y, z), 2 * radius / n - .015), a, b, (0, 0, 0), leaves=False)

    # ------------------------------------------------ clay
    def tower(self, part, kind, raised, layers, dome_, thick=.36, hidden=None):
        """A new tower from the ground. raised, dome_: (from, to)."""
        w = self.w
        G = r.Round(whole := self.new(part, kind))
        foot = self.new(part, "foot")
        w.pic_now = NEW
        w.piece(foot, raised[0] - .02, AFTER, rise(foot), dur=.02)
        done = raised[1] + .01
        r.Clay(w, self.raw, G, thick, hidden).raise_(G.z[:, 0], G.z[:, -1], (*raised, layers), done, lambda i: done + .012, dome_[1] + .012)
        w.pic_now = NEW
        w.piece(whole, done, AFTER, (0, 0, 0))
        self.come([self.new(part, "rim")], done, done + .01, (0, 0, .3))
        self.dome(part, dome_)
        return G

    def dome(self, part, hours, kind="dome"):
        self.w.pic_now = NEW
        p = self.new(part, kind)
        small = np.ptp(p["co"][:, 1]) < 2.8
        dome(self.w, p, *hours, sectors=7 if small else 8, rows=2 if small else 3)
        return p

    def remake(self, part, kind, off, coat, layers, raised, more, dome_, thick=.36, hidden=None):
        """An old tower gets a new shape and more height. off: its dome goes; coat: the old wall is laid over in so many
        layers; raised: `more` layers on top of it, or None when it stays as high."""
        w = self.w
        p, q = self.old(part, kind), self.new(part, kind)
        A, B = r.Round(p), r.Round(q)
        small = A.co[0, 0, 0] and np.ptp(p["co"][:, 0]) < 4
        cap = self.old(part, "dome")
        w.pic_now = OLD
        dome(w, cap, *off, up=False, sectors=7 if small else 8, rows=2 if small else 3)
        self.gone([self.old(part, "rim")], off[1] + .002, off[1] + .003, (0, 0, .3), .010)
        new = B.like(self.turned(A, B))
        self.open_top(A, A.high, thick, off[0] - .012, coat[1], coat[1])
        self.open_top(new, A.high, thick, coat[1], (raised or coat)[1] + .02, dome_[1] + .012)
        end = (raised or coat)[1] + .01
        self.reshape(self.old(part, "foot"), self.new(part, "foot"), coat[0] + .01)
        r.coat(w, self.raw, A, new, 0.0, A.high, (*coat, layers), end=end)
        if raised:
            w.pic_now = NEW
            r.Clay(w, self.raw, B, thick, hidden).raise_(A.high, B.z[:, -1], (*raised, more), end, lambda i: end + .012, dome_[1] + .012)
        w.pic_now = NEW
        w.piece(q, end, AFTER, (0, 0, 0))
        self.come([self.new(part, "rim")], end, end + .01, (0, 0, .3))
        return A, B

    @staticmethod
    def turned(A, B):
        """The columns of A as angles of B."""
        shift = round((B.angle[0] - A.angle[0]) / math.tau) * math.tau
        return np.clip(A.angle + shift, B.angle[0], B.angle[-1])

    # ------------------------------------------------ timber
    def scaffold(self, mid, wall, out, angles, decks, start, last, ladder=None, z0=0.0, top=1.0, planks=3, gap=.05):
        """start: when the posts come. last: (first deck to go, posts). ladder: angle of it. Gives the way up to each deck."""
        w = self.w
        sets = self.T.ring(mid, wall, out, angles, decks, z0=z0, top=top, planks=planks)
        r.scaffold(w, sets, [start, *(start + .014 + gap * k for k in range(len(decks)))], last)
        polar = lambda d, rad, z: (mid[0] + math.sin(math.radians(d)) * rad, mid[1] - math.cos(math.radians(d)) * rad, z)  # noqa: E731
        ways, way = [], []
        if ladder is not None:
            t = (math.cos(math.radians(ladder)), math.sin(math.radians(ladder)), 0)
            low = z0
            for k, z in enumerate(decks):
                turn = ladder + 14 * k
                far, near = (out + .85, out + .10) if k == 0 else (out - .16, out - .30)
                foot, head = polar(turn, far, low), polar(turn, near, z + .75)
                w.pic_now = SITE
                go = last[0] - .012 + .004 * (len(decks) - k)
                sequence(w, self.T.ladder(foot, head, t), start + .024 + gap * k, start + .032 + gap * k, go, go + .008)
                way = way + [foot, polar(turn, out - .30, z)]
                ways.append(way)
                low = z
        w.pic_now = NEW
        return [(way, z) for way, z in zip(ways, decks)]

    def yard(self, crane=(.012, .800), wood=((.05, .20), (.80, .86))):
        """The crane and what lies ready: clay, trough, beams and boards of the approved stage."""
        w = self.w
        r.crane_pieces(w, self.stage[1][95:220], crane[0], crane[1], FIRST + 4 * CYCLE - CYCLE - .008, FIRST + 4 * CYCLE - .010)
        w.pic_now = SITE
        one = [p for p in self.stage[1] if p["part"] == "stock"]
        flat = lambda p: rise(p) * .97  # noqa: E731
        w.piece(one[0], .008, .815, flat(one[0]), dur=.04)
        for i, p in enumerate(one[1:7]):
            w.piece(p, .016 + .001 * i, .800 - .001 * i, (0, 0, .4) if i < 5 else flat(p))
        for rows, high, sleepers, t in ((one[7:22], 3, one[22:24], .012), (one[24:40], 4, one[40:42], .016)):
            for p in sleepers:
                w.piece(p, t - .004, wood[1][1] + .02, (0, 0, .4))
            for n, p in enumerate(rows):  # the upper rows are used for the scaffolds, the lowest ones come back into use last
                j, k = divmod(n, high)
                out = wood[0][0] + (wood[0][1] - wood[0][0]) * ((high - 1 - k) + j / 6) / (high - 1) if k else wood[1][0] + .008 * j
                w.piece(p, t + .0010 * j + .005 * k, out, (0, 0, .4))
        w.pic_now = NEW

    def plates_up(self, p, sector=9):
        """The last load of the crane is plates."""
        small = np.ptp(p["co"][:, 1]) < 2.8
        self.w.pic_now = NEW
        r.stack_of_plates(self.w, p, sector if not small else 8, FIRST + 3 * CYCLE, FIRST + 3 * CYCLE + .64 * CYCLE, *((7, 2) if small else (8, 3)))

    # ------------------------------------------------ the Smiths
    def crew(self, *more, heap=(-10.0, -3.6)):
        """The four of every site: in the wheel, at the clay, at the timber, at the trough."""
        self.men = [
            wheel((3.0, -9.4, -10), .010, .755),
            ((-4.8, -9.4, 15), [(.008, [], (*heap, ), 260, "Attack"), (.800, [], (-4.8, -9.4), 15, "Idle")]),
            ((4.6, -9.2, -15), [(.010, [(9.6, -8.6)], (11.4, -7.3), 180, "Attack"), (.850, [(9.6, -8.6)], (4.6, -9.2), -15, "Idle")]),
            ((-3.2, -9.6, 10), [(.014, [(-6.5, -9.0)], (-9.2, -7.4), 215, "Attack"), (.790, [(-6.5, -9.0)], (-3.2, -9.6), 10, "Idle")]), *more]


def above(G, mid, angles):
    """Distance of a wall from `mid` on the side of a scaffold, by height."""
    rows = []
    for z in np.linspace(G.low, G.high, 9):
        p = np.array([G.at(i, z)[0][:2] for i in range(G.n - 1)]) - mid
        a = np.degrees(np.arctan2(p[:, 0], -p[:, 1]))
        lo, hi = min(angles), max(angles)
        near = [np.hypot(*q) for q, d in zip(p, a) if any(lo - 5 <= d + s <= hi + 5 for s in (-360, 0, 360))]
        rows.append((z, max(near)))
    z, d = zip(*rows)
    return lambda h: float(np.interp(h, z, d))


def at(mid, deg, rad, z=0.0):
    return (mid[0] + math.sin(math.radians(deg)) * rad, mid[1] - math.cos(math.radians(deg)) * rad, z)


def by_side(f):
    for s, side in ((1, "right"), (-1, "left")):
        f(s, side)


def bridges(u, level, come=None, go=None):
    """Old bridges go before new ones come: planks, then the kerbs."""
    for n, name in enumerate(("bridge-front-right", "bridge-front-left", "bridge-back-right", "bridge-back-left")):
        if go:
            u.gone(u.take(u.a, name)[::-1], go[0] + .006 * n, go[1] + .006 * n)
        if come:
            u.come(u.take(u.b, name), come[0] + .012 * n, come[1] + .012 * n, (0, 0, .6))


# ---------------------------------------------------------------- level 2: four corner towers, one behind, bridges
def level_2(u):
    w = u.w
    for s, name in ((-1, "ring-left"), (1, "ring-right")):
        P = u.take(u.a, name)
        cloth = [p for p in P if p["mat"] in ("cloth", "cap", "paint")]
        ring = [p for p in P if chart(p) == "torus"]
        rest = [p for p in P if not any(p is q for q in cloth + ring)]
        late = .004 * (s > 0)
        u.gone(cloth[::-1], .006 + late, .020 + late, (0, 0, .8))
        u.gone(ring, .024 + late, .030 + late, (0, 0, .6))
        u.gone(sorted(rest, key=lambda p: -p["co"][:, 2].min()), .030 + late, .060 + late)  # the balls, then their posts
    ways = {}

    def corners(s, side):
        late = .010 * (s < 0)
        f, b = np.array((6.2 * s, -5.3)), np.array((6.2 * s, 6.2))
        F = u.tower(f"corner-front-{side}", "tower", (.100 + late, .410 + late), 7, (.560 + late, .630 + late))
        B = u.tower(f"corner-back-{side}", "tower", (.130 + late, .530 + late), 9, (.690 + late, .755 + late))
        for part, t in ((f"corner-front-{side}", .420), (f"corner-back-{side}", .540)):
            arch = u.new(part, "arch")
            u.come([arch], t + late, t + late + .01, (0, 0, .4), .014)
        a = [s * d for d in (-20, 20, 60, 100)]
        ways[side] = u.scaffold(f, above(F, f, a), 2.42, a, (1.75,), .190 + late, (.800, .830), ladder=s * 40)
        a = [s * d for d in (20, 60, 100, 140)]
        u.scaffold(b, above(B, b, a), 2.42, a, (1.75, 3.1), .200 + late, (.800, .840), gap=.09)
    by_side(corners)
    G = u.tower("back-tower", "tower", (.150, .600), 11, (.700, .750), hidden=lambda v: math.hypot(v[0], v[1] - 2) < r.main_r(v[2]) - .30)
    a = (125, 160, 200, 235)
    u.scaffold(np.array((0, 6.49)), above(G, (0, 6.49), a), 2.1, a, (2.2, 4.3), .230, (.800, .840), gap=.12)
    # Two doorways behind: the body is the same one with these cut in, out of sight of the camera.
    p, q = u.old("body", "body"), u.new("body", "body")
    w.pic_now = OLD
    w.piece(p, BEFORE, .300, (0, 0, 0), leaves=False)
    w.pic_now = NEW
    w.piece(q, .300, AFTER, (0, 0, 0))
    u.come([p for p in u.take(u.b, "body", "arch") if middle(p)[1] > 3], .320, .340, dur=.012)
    front = [p for p in u.b if p["part"] == "body" and chart(p) == "arch" and middle(p)[1] < 3]
    u.done -= {id(p) for p in front}
    bridges(u, 2, come=(.590, .640))
    domes = {n: next(p for p in u.b if p["part"] == f"corner-{n}" and chart(p) == "dome") for n in ("front-left", "front-right", "back-left", "back-right")}
    for (n, come, go), place in zip((("front-left", (.26, .32), (.570, .640)), ("back-left", (.32, .38), (.700, .765)), ("front-right", (.38, .44), (.560, .630))), WAITS):
        u.wait(domes[n], place, come, go, 7, 2)
    u.plates_up(domes["back-right"])
    u.yard()

    def pair(s, side):
        (way, z), = ways[side]
        f = (6.2 * s, -5.3)
        return ((s * 1.9, -9.0, -s * 5), [(.060, [], at(f, -s * 25, 2.15), 180 - s * 25, "Attack"), (.235, way, at(f, s * 5, 1.95, z), 180 + s * 5, "Attack"),
                                          (.655, way[::-1], at(f, -s * 85, 2.5), 180 - s * 95, "Attack"), (.800, [(s * 3.0, -7.6)], (s * 1.9, -9.0), -s * 5, "Idle")])
    u.crew(pair(1, "right"), pair(-1, "left"),
           ((3.0, 9.6, 0), [(.080, [], (8.2, 7.6), 235, "Attack"), (.820, [], (3.0, 9.6), 0, "Idle")]))


# ---------------------------------------------------------------- level 3: wings and towers grow, level bridges, iron crown
def level_3(u):
    w = u.w
    bridges(u, 3, come=(.600, .660), go=(.010, .040))
    ways = {}
    inside = lambda v: v[2] < 6.2 and math.hypot(v[0], v[1] - 2) < r.main_r(v[2]) - .30  # noqa: E731

    def side_(s, side):
        late = .010 * (s < 0)
        A, B = u.remake(f"wing-{side}", "wing", (.050 + late, .100 + late), (.105 + late, .300 + late), 7, (.310 + late, .620 + late), 6, (.700 + late, .800 + late), .50, inside)
        p = u.dome(f"wing-{side}", (.700 + late, .800 + late))
        u.wait(p, WAITS[0 if s < 0 else 1], (.30 + 3 * late, .37 + 3 * late), (.700 + late, .800 + late))
        if s > 0:
            u.plates_up(p)
        mid = np.array((5.17 * s, 2.55))
        a = [s * d for d in (12, 40, 68, 94)]
        out = lambda z, f=above(A, mid, a), g=above(B, mid, a): max(f(min(z, A.high)), g(z))  # noqa: E731
        ways[side] = u.scaffold(mid, out, 3.45, a, (2.6, 4.9), .150 + late, (.820, .860), ladder=s * 26, gap=.13, top=1.0)
        for n, (part, off, coat, raised, up) in enumerate(((f"corner-front-{side}", (.030, .055), (.070, .220), (.230, .380), (.480, .540)), (f"corner-back-{side}", (.040, .065), (.080, .240), (.250, .430), (.520, .580)))):
            off, coat, raised, up = (tuple(v + late for v in h) for h in (off, coat, raised, up))
            u.gone([u.old(part, "arch")], off[0], off[1], (0, 0, .4))
            A2, B2 = u.remake(part, "tower", off, coat, 5, raised, 3, up)
            u.come([u.new(part, "arch")], raised[1] + .015, raised[1] + .02, (0, 0, .4), .014)
            u.dome(part, up)
            c = np.array((6.2 * s, 6.2 if n else -5.3))
            a = [s * d for d in ((20, 60, 100, 140) if n else (-20, 20, 60, 100))]
            got = u.scaffold(c, lambda z, f=above(A2, c, a), g=above(B2, c, a), h=A2.high: max(f(min(z, h)), g(z)), 2.55, a, (3.5,) if n else (2.3,), .100 + late, (.600, .630) if n == 0 else (.640, .670), ladder=None if n else s * 40)
            if n == 0:
                ways[side + "-corner"] = got
    by_side(side_)
    G, H = u.remake("gate", "tower", (.040, .070), (.110, .300), 8, (.330, .560), 6, (.660, .720), hidden=lambda v: v[2] < 6.2 and inside(v))
    u.dome("gate", (.660, .720))
    c = np.array((0, -2.48))
    for s in (1, -1):
        a = [s * d for d in (54, 100)]
        u.scaffold(c, above(G, c, a), 1.95, a, (4.4, 6.5), .130 + .006 * (s < 0), (.750, .790), gap=.16)
    # The one behind keeps its foot.
    A, B = r.Round(p := u.old("back-tower", "tower")), r.Round(q := u.new("back-tower", "tower"))
    w.pic_now = OLD
    cap = u.old("back-tower", "dome")
    dome(w, cap, .050, .080, up=False, sectors=7, rows=2)
    u.gone([u.old("back-tower", "rim")], .082, .083, (0, 0, .3), .010)
    like = B.like(u.turned(A, B))
    u.open_top(A, A.high, .36, .038, .260, .260)
    u.open_top(like, A.high, .36, .260, .470, .682)
    r.coat(w, u.raw, A, like, 0.0, A.high, (.120, .260, 7), end=.470)
    w.pic_now = NEW
    r.Clay(w, u.raw, B, .36).raise_(A.high, B.z[:, -1], (.280, .460, 4), .470, lambda i: .482, .682)
    w.pic_now = NEW
    w.piece(q, .470, AFTER, (0, 0, 0))
    u.come([u.new("back-tower", "rim")], .470, .480, (0, 0, .3))
    u.dome("back-tower", (.620, .670))
    # The path posts are built up to three drums.
    lids, short = u.take(u.a, "path", "top"), u.take(u.a, "path", "drum")
    tops, tall = u.take(u.b, "path", "top"), u.take(u.b, "path", "drum")
    for i in range(6):
        t = .150 + .030 * i
        w.pic_now = OLD
        w.piece(lids[i], BEFORE, t - .004, (0, 0, .4))
        w.piece(short[i], BEFORE, t, (0, 0, 0), leaves=False)
        w.pic_now = NEW
        w.piece(tall[i], t, AFTER, np.c_[0 * tall[i]["co"][:, :2], np.minimum(tall[i]["co"][:, 2] / 2.2 * .53 - tall[i]["co"][:, 2], 0)], dur=.040)
        w.piece(tops[i], t + .044, AFTER, (0, 0, .4))
    # The crown on the roof: posts, the ring, then the balls.
    crown = u.take(u.b, "crown")
    u.come([p for p in crown if chart(p) == "brick"], .660, .720)
    u.come([p for p in crown if chart(p) == "torus"], .750, .755, (0, 0, .8), .016)
    u.come([p for p in crown if chart(p) in ("neck", "ball")], .780, .830, (0, 0, .4))
    u.yard()

    def pair(s, side):
        up, (way, z) = ways[side], ways[side + "-corner"][0]
        f, m = (6.2 * s, -5.3), (5.17 * s, 2.55)
        return [((s * 1.9, -9.2, -s * 5), [(.050, [], at(f, -s * 25, 2.3), 180 - s * 25, "Attack"), (.145, way, at(f, s * 5, 2.1, z), 180 + s * 5, "Attack"),
                                           (.575, way[::-1], at(f, -s * 85, 2.6), 180 - s * 95, "Attack"), (.760, [(s * 3.0, -7.9)], (s * 1.9, -9.2), -s * 5, "Idle")]),
                ((s * 7.9, -2.4, -s * 10), [(.200, up[0][0], at(m, s * 55, 3.05, up[0][1]), 180 + s * 55, "Attack"), (.360, up[1][0][2:], at(m, s * 55, 2.85, up[1][1]), 180 + s * 55, "Attack"),
                                            (.790, up[1][0][::-1], (s * 7.9, -2.4), -s * 10, "Idle")])]
    u.crew(*pair(1, "right"), *pair(-1, "left"))


# ---------------------------------------------------------------- level 4: half open domes, a low dome on the roof, clay under the bridges
ROOF = [(3.1, 8.2), (3.0, 7.7), (1.75, 5.05, 7.05)]  # up the ladder behind


def back_ladder(u, a, b):
    u.w.pic_now = SITE
    sequence(u.w, u.T.ladder((3.05, 7.75, 0), (1.72, 5.35, 7.75), (.87, .48, 0)), a, a + .02, b, b + .02)


def level_4(u):
    w = u.w
    crown = u.take(u.a, "crown")
    u.gone([p for p in crown if chart(p) == "ball"], .010, .022, (0, 0, .4))
    u.gone([p for p in crown if chart(p) == "neck"], .024, .026, (0, 0, .4))
    u.gone([p for p in crown if chart(p) == "torus"], .032, .034, (0, 0, .7))
    u.gone([p for p in crown if chart(p) == "brick"], .046, .066)
    w.pic_now = OLD
    dome(w, u.old("roof", "dome"), .070, .090, up=False, sectors=6, rows=1)
    for kind in ("disc-side", "disc"):
        w.piece(u.old("roof", kind), BEFORE, .135, (0, 0, -.46), dur=.035)
    ways = {}

    def side_(s, side):
        late = .010 * (s < 0)
        up = (.520 + late, .640 + late)
        A, B = u.remake(f"wing-{side}", "wing", (.050 + late, .105 + late), (.130 + late, .440 + late), 11, None, 0, up, .50)
        sill = u.take(u.b, f"wing-{side}", f"sill-{side}")
        u.come(sill, .470 + late, .472 + late, (0, 0, .25))
        w.pic_now = NEW
        half, black = u.new(f"wing-{side}", "dome half"), u.new(f"wing-{side}", "inside half")
        dome(w, black, *up, sectors=8, rows=3)
        dome(w, half, *up, sectors=8, rows=3)
        u.come(u.take(u.b, f"wing-{side}", f"edge-{side}"), up[1] + .014, up[1] + .016, (0, 0, .4), .016)
        u.wait(half, WAITS[0 if s < 0 else 1], (.26 + 4 * late, .33 + 4 * late), up)
        mid = np.array((5.17 * s, 2.55))
        a = [s * d for d in (12, 40, 68, 94)]
        ways[side] = u.scaffold(mid, lambda z, f=above(A, mid, a), g=above(B, mid, a): max(f(z), g(z)), 3.45, a, (2.6, 4.9), .070 + late, (.720, .770), ladder=s * 26, gap=.07, top=1.0)
    by_side(side_)
    # The drum on the roof and its low dome.
    G = r.Round(q := u.new("crown", "tower"))
    w.pic_now = NEW
    r.Clay(w, u.raw, G, .40).raise_(G.z[:, 0], G.z[:, -1], (.200, .470, 4), .480, lambda i: .492, .712)
    w.pic_now = NEW
    w.piece(q, .480, AFTER, (0, 0, 0))
    u.come([u.new("crown", "rim")], .480, .490, (0, 0, .3))
    top = u.dome("crown", (.610, .700))
    u.wait(top, WAITS[2], (.40, .46), (.610, .700))
    u.plates_up(top)
    # Clay walls grow out of the ground under the bridges.
    for n, name in enumerate(("bridge-front-right", "bridge-front-left", "bridge-back-right", "bridge-back-left")):
        for k, p in enumerate(sorted(u.take(u.b, name, "bridge foot"), key=lambda p: middle(p)[1])):
            u.come([p], .110 + .02 * n + .006 * k, .120 + .02 * n + .006 * k, rise(p), .020)
        for k, p in enumerate(sorted(u.take(u.b, name, "bridge"), key=lambda p: middle(p)[1])):
            u.come([p], .135 + .02 * n + .02 * k, .140 + .02 * n + .02 * k, rise(p), .260)
    back_ladder(u, .012, .800)
    u.yard()

    def pair(s, side):
        up, m = ways[side], (5.17 * s, 2.55)
        return [((s * 1.9, -9.2, -s * 5), [(.090, [(s * 2.6, -7.6)], (s * 3.2, -5.0), 180 - s * 40, "Attack"), (.450, [], (s * 2.6, -4.6), 180 - s * 30, "Attack"), (.700, [(s * 2.6, -7.6)], (s * 1.9, -9.2), -s * 5, "Idle")]),
                ((s * 7.9, -2.4, -s * 10), [(.110, up[0][0], at(m, s * 55, 3.05, up[0][1]), 180 + s * 55, "Attack"), (.260, up[1][0][2:], at(m, s * 55, 2.85, up[1][1]), 180 + s * 55, "Attack"),
                                            (.690, up[1][0][::-1], (s * 7.9, -2.4), -s * 10, "Idle")]),
                ((3.1 + s * .8, 9.4, 0), [(.040 + .012 * (s < 0), ROOF, (s * 2.45, .55, 6.83), 180 + s * 59, "Attack"), (.755 - .012 * (s < 0), ROOF[::-1], (3.1 + s * .8, 9.4), 0, "Idle")])]
    u.crew(*pair(1, "right"), *pair(-1, "left"))


# ---------------------------------------------------------------- level 5: a storey on the roof, a high dome, a pole with a ball
def level_5(u):
    w = u.w
    w.pic_now = OLD
    dome(w, u.old("crown", "dome"), .030, .085, up=False)
    u.gone([u.old("crown", "rim")], .088, .089, (0, 0, .3), .010)
    A = r.Round(u.old("crown", "tower"))
    r.Clay(w, u.raw, A, .40).lower(A.low, A.high, (.105, .170, 3), .030)
    G = r.Round(q := u.new("crown", "tower"))
    w.pic_now = NEW
    r.Clay(w, u.raw, G, .42).raise_(G.z[:, 0], G.z[:, -1], (.190, .590, 10), .600, lambda i: .612, .782)
    w.pic_now = NEW
    w.piece(q, .600, AFTER, (0, 0, 0))
    u.come([u.new("crown", "rim")], .600, .610, (0, 0, .3))
    top = u.dome("crown", (.680, .770))
    u.wait(top, WAITS[0], (.26, .34), (.680, .770))
    u.plates_up(top)
    u.come(u.take(u.b, "pole", "collar"), .775, .776, (0, 0, .4))
    u.come(u.take(u.b, "pole", "rod"), .790, .791, (0, 0, 1.2), .016)
    u.come(u.take(u.b, "pole", "ball"), .812, .813, (0, 0, .7), .014)
    c, ways = np.array((0, 2.0)), []
    for a, t, ladder in (((-48, -16, 16, 48), .160, 32), ((132, 164, 196, 228), .175, None)):
        ways.append(u.scaffold(c, above(G, c, a), 3.16, a, (8.15, 9.65), t, (.840, .890), ladder=ladder, z0=6.80, gap=.17, planks=2))
    back_ladder(u, .012, .905)
    u.yard(crane=(.012, .820))
    up = ways[0]
    m = (0, 2.0)

    def roof(s):
        # Round the storey on the floor of the roof; then up to the decks in front of it.
        around = [*ROOF, (2.5, 3.9, 6.83)] if s > 0 else [*ROOF, (-1.75, 5.05, 6.9), (-2.5, 3.9, 6.83)]
        first = (at(m, s * 60, 2.95, 6.83), 180 + s * 60, "Attack")
        climb = [at(m, 40, 3.05, 6.83), up[0][0][1]]
        return ((3.1 + s * .8, 9.4, 0), [(.030 + .012 * (s < 0), around, *first), (.250 + .012 * (s < 0), climb, at(m, s * 22 - 4, 2.95, up[0][1]), 180 + s * 22, "Attack"),
                                         (.420 + .012 * (s < 0), up[1][0][2:], at(m, s * 22 - 4, 2.85, up[1][1]), 180 + s * 22, "Attack"),
                                         (.815 - .012 * (s < 0), [*up[1][0][2:][::-1], *climb[::-1], *around[::-1]], (3.1 + s * .8, 9.4), 0, "Idle")])
    u.crew(roof(1), roof(-1),
           ((1.9, -9.2, -5), [(.250, [(-6.5, -9.2), (-9.6, -6.6), (-9.8, 1.0)], (-10.2, 2.6), 235, "Attack"), (.790, [(-9.8, 1.0), (-9.6, -6.6), (-6.5, -9.2)], (1.9, -9.2), -5, "Idle")]),
           ((-1.9, -9.2, 5), [(.256, [(-6.5, -9.2), (-9.6, -6.6), (-9.6, 1.0)], (-10.0, 4.6), 285, "Attack"), (.790, [(-9.6, 1.0), (-9.6, -6.6), (-6.5, -9.2)], (-1.9, -9.2), 5, "Idle")]))


BACK_TOWER = math.radians(-38.4)  # from the hook over the right wing to the corner tower behind it
FAR = dict(long=1.46, pick=math.radians(75))
CRANES = {2: dict(put=(1.1, 2.9, 4.4, 5.0), over=(6.2, 6.2, 6.2, 6.3), aim=BACK_TOWER),
          3: dict(put=(4.6, 5.6, 7.1, 7.6), over=(6.6, 6.6, 7.7, 8.2)),
          4: dict(put=(7.2, 7.9, 8.2, 8.6), over=(9.9, 9.9, 9.9, 9.9), **FAR),
          5: dict(put=(7.4, 8.6, 10.0, 10.9), over=(9.9, 9.9, 10.6, 11.4), grow=(.24, .05, .745, .05), raised=.8, **FAR)}


def crane(level):
    c = dict(CRANES[level])
    return r.Crane(FIRST, CYCLE, 4, c.pop("put"), c.pop("over"), slow=True, **c)


def everything(folder, level):
    u = Upgrade(folder, level)
    u.w = r.Works(crane(level))
    {2: level_2, 3: level_3, 4: level_4, 5: level_5}[level](u)
    u.keep()
    u.w.pic_now = NEW
    w = u.w.close()
    w.stages, w.men = {}, u.men
    return w


if __name__ == "__main__":
    import sys
    for n in map(int, sys.argv[2:]):
        w = everything(sys.argv[1], n)
        tri = w.size - 2
        print(n, "faces", len(w.size), "triangles", tri.sum(), "final", tri[w.final].sum(), "| most at once", max((tri[w.there(p)].sum(), round(p, 2)) for p in np.linspace(0, 1, 201)))
