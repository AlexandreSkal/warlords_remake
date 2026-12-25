"""The Dwarf Armory going up (T394): every piece of the work and its hours. Plain numpy.

Method of the Tower (../tower-dwarf/going_up.py): one number, progress p, 0 (empty ground) to 1 (finished), gives the place
of every piece, so the work stops at any moment or runs backwards. Stage 1 is p = 0.30, stage 2 is p = 0.56: the approved ones.
Clay rises layer by layer: a cell of wall grows out of the one below, cut from the faces of the finished building. Moulds
and shutters climb by copies: each one comes from the place of the one before. Only wheel, jib and load follow curves (`moves`).

    works = everything("places.pickle")     from `make_light.py ... places`
    co = works.at(p)                        the corners at that progress; what is away lies deep under the ground
"""
import importlib.util
import math
import pickle
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("tower_going_up", Path(__file__).resolve().parent.parent / "tower-dwarf/going_up.py")
tower = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tower)
FIELDS, DEEP, UP, smooth, radial = tower.FIELDS, tower.DEEP, tower.UP, tower.smooth, tower.radial

STAGES = {1: .30, 2: .56}
KINDS = {"still": 0, "wheel": 1, "jib": 2, "load": 3}
# (first hour, last hour, layers)
SKIRT = ((.062, .292, 4), (.306, .343, 2))
WALL = ((.345, .496, 8), (.578, .733, 6))
PILLARS = ((.066, .288, 4), (.066, .240, 4)), ((.312, .404, 3), (.408, .500, 3)), (.578, .603, 1)  # stage 1: under moulds to the end, or under planks
BUTTRESS = ((.080, .285, 4), (.308, .372, 3))
TURRET = (.600, .790, 8)
LAST_TURRET = (.868, .889, 3)  # the last layers of turret-1: the load comes in over it until then
THICK = .62


# ---------------------------------------------------------------- the crane: that of the Tower, 1.3 times as large
BASE, HEAD = np.array((8.2, .91, 0)), 10.01
WHEEL, SPIN = np.array((11.515, .91, 1.976)), math.pi / 2 / 5.59  # a quarter turn between the loads of the two stages
LOAD, LOAD_2 = 2.66, 8.25      # height of the tub in the two stages
CYCLE, AT_STAGE = .13, .66     # share of the work for one load; both stages catch the crane at the same moment of it
PICK = math.radians(50)        # where it takes the clay, beside the planks
RAISE = 1.5                    # the mast grows for the dome
CRANE = (STAGES[1] - (1 + AT_STAGE) * CYCLE, STAGES[1] + (5 - AT_STAGE) * CYCLE)
HOOK = BASE + np.array((-1, -.22, 0)) / math.hypot(1, .22) * 4.953


def crane(p):
    """Turn of the jib, height of the load, turn of the wheel, how far the mast has grown."""
    q = min(max(p, CRANE[0]), CRANE[1] - 1e-9)
    n = (q - CRANE[0]) / CYCLE
    c = n % 1
    put = float(np.interp(q, (.17, .30, .43, .56, .69, .82), (2.0, LOAD, 5.2, LOAD_2, 8.9, 9.5)))
    over = max(put + .5, 3.3 if n < 2 else 6.4 if n < 3 else 0 if n < 4 else 10.2)  # it must pass over pillars and scaffolding
    turn = PICK * float(1 - smooth((c - .36) / .12) + smooth((c - .71) / .11))
    lift = float(np.interp(c, (.02, .36, .48, .55, .67, .71, .81, 1), (0, over, over, put, put, over, over, 0)))
    grown = RAISE * float(smooth((p - .574) / .026) - smooth((p - .872) / .02))
    return turn, lift, SPIN * (lift - LOAD), grown


def moves(p):
    """For each kind: turn, scale (always 1), way up."""
    turn, lift, wheel, grown = crane(p)
    return {KINDS["wheel"]: (wheel, 1, 0), KINDS["jib"]: (turn, 1, grown), KINDS["load"]: (turn, 1, lift - LOAD)}


# ---------------------------------------------------------------- pieces
class Works(tower.Works):
    def at(self, p):
        o = self.owner
        co = self.co + self.path * self.on_way(p)[o][:, None]
        for k, (turn, _, high) in moves(p).items():
            use = self.kind == k
            c, s = math.cos(turn), math.sin(turn)
            if k == KINDS["wheel"]:
                d = co[use] - WHEEL
                co[use] = WHEEL + np.stack([d[:, 0] * c - d[:, 2] * s, d[:, 1], d[:, 0] * s + d[:, 2] * c], 1)
            else:
                d = co[use] - BASE
                co[use] = BASE + np.stack([d[:, 0] * c - d[:, 1] * s, d[:, 0] * s + d[:, 1] * c, d[:, 2] + high], 1)
        co[~self.there(p)[o], 2] -= DEEP
        return co

    def face(self, co, no, uv, start, end, path, dur):
        """One face of clay; turned round when it would look the wrong way."""
        co, no, uv, path = (np.asarray(v, float) for v in (co, no, uv, path))
        side = np.cross(co - co.mean(0), np.roll(co, -1, 0) - co.mean(0)).sum(0)
        if np.linalg.norm(side) < 1e-7 or end <= start:
            return
        if side @ no.mean(0) < 0:
            co, no, uv, path = (v[::-1] for v in (co, no, uv, path))
        self.faces(co, no, uv, [len(co)], start, end, path, dur, leaves=False)

    def piece(self, p, *a, turn=0, **k):
        """As in the Tower; `turn`: by how many degrees `move` turns the piece, for its normals."""
        super().piece({**p, "mat": "paint" if p["mat"] == "bluestone" else p["mat"], "no": turned(p["no"], turn)}, *a, **k)


class Grid:
    """A turned surface: columns of points going up, with place on the picture and normal."""

    def __init__(self, p, down=False):
        steps = [f[1] - f[0] for f in p["faces"]]
        self.m = m = abs(max(set(steps), key=steps.count))
        if m == 1:
            self.m = m = abs(p["faces"][0][-1] - p["faces"][0][0])
        no = np.zeros((len(p["co"]), 3))
        np.add.at(no, np.concatenate([np.array(f) for f in p["faces"]]), p["no"])
        no /= np.maximum(np.linalg.norm(no, axis=1, keepdims=True), 1e-9)
        self.co, self.uv, self.no = (np.asarray(v).reshape(-1, m, v.shape[1]) for v in (p["co"], p["spot"], no))
        if down:
            self.co, self.uv, self.no = (v[:, ::-1] for v in (self.co, self.uv, self.no))
        self.trim()

    def trim(self):
        """Rows as far as they go up; a rolled edge comes with the finished piece."""
        z = self.co[:, :, 2]
        good = 1
        while good < z.shape[1] and (z[:, good] >= z[:, good - 1] - 1e-4).all():
            good += 1
        self.co, self.uv, self.no = (v[:, :good] for v in (self.co, self.uv, self.no))
        self.z = np.maximum.accumulate(self.co[:, :, 2], 1)
        self.low, self.top, self.n = self.z[:, 0], self.z[:, -1], len(self.z)
        self.angle = np.arctan2(self.co[:, 0, 0], -self.co[:, 0, 1])
        self.angle[0], self.angle[-1] = -math.pi, math.pi

    def like(self, angles):
        """The same surface with other columns."""
        new = object.__new__(Grid)
        for k in ("co", "uv", "no"):
            v = getattr(self, k)
            setattr(new, k, np.stack([np.stack([np.interp(angles, self.angle, v[:, j, c]) for c in range(v.shape[2])], 1) for j in range(v.shape[1])], 1))
        new.trim()
        new.angle = angles
        return new

    def at(self, i, z):
        """Point, place and normal of column i at the height z."""
        r = self.z[i]
        j = int(min(max(np.searchsorted(r, z, "right"), 1), len(r) - 1))
        f = min(max((z - r[j - 1]) / (r[j] - r[j - 1]), 0), 1) if r[j] > r[j - 1] else 0.0
        return tuple(v[i, j - 1] * (1 - f) + v[i, j] * f for v in (self.co, self.uv, self.no))

    def cells(self, w, i, lo, hi, start, dur, end):
        """The outer faces between columns i and i + 1 from lo to hi (two heights each), growing out of lo."""
        rows = [j for j in range(self.z.shape[1]) if lo[0] < self.z[i, j] < hi[0] or lo[1] < self.z[i + 1, j] < hi[1]]
        line = [[l, *(min(max(self.z[i + e, j], l), h) for j in rows), h] for e, l, h in ((0, lo[0], hi[0]), (1, lo[1], hi[1]))]
        foot = [self.at(i + e, lo[e])[0] for e in (0, 1)]
        for j in range(len(rows) + 1):
            if max(line[0][j + 1] - line[0][j], line[1][j + 1] - line[1][j]) < 1e-5:
                continue
            q = [self.at(i, line[0][j]), self.at(i + 1, line[1][j]), self.at(i + 1, line[1][j + 1]), self.at(i, line[0][j + 1])]
            w.face([v[0] for v in q], [v[2] for v in q], [v[1] for v in q], start, end, [foot[e] - v[0] for e, v in zip((0, 1, 1, 0), q)], dur)


def layers(span, late=0.0):
    """(start, duration) of every layer; late: 0 for the walls that go first, 1 for the others."""
    t0, t1, n = span
    dt = (t1 - t0) / n
    return [(t0 + dt * (k + .5 * late), dt * .36) for k in range(n)]


def solid(w, G, lo, hi, hours, lid, end, over):
    """A pillar, buttress or turret going from lo to hi (heights of every column) in layers, each closed above.

    lid: the approved top of such a piece, middle first and then its edge: every layer shows that place of the picture;
    end: when the finished piece takes over; over: when the last top is covered."""
    n = len(hours)
    level = [lo + (hi - lo) * k / n for k in range(n + 1)]
    for k, (start, dur) in enumerate(hours):
        for i in range(G.n - 1):
            G.cells(w, i, level[k][i:i + 2], level[k + 1][i:i + 2], start, dur, end)
        rim = np.array([G.at(i, z)[0] for i, z in enumerate(level[k + 1][:-1])])
        foot = np.array([G.at(i, z)[0] for i, z in enumerate(level[k][:-1])])
        mid, low = rim.mean(0), foot.mean(0)
        spot = lid["spot"][[0, *(1 + round(i * (len(lid["spot"]) - 1) / len(rim)) % (len(lid["spot"]) - 1) for i in range(len(rim)))]]
        for i in range(len(rim)):
            j = (i + 1) % len(rim)
            w.face([mid, rim[i], rim[j]], [UP] * 3, [spot[0], spot[1 + i], spot[1 + j]], start, hours[k + 1][0] if k + 1 < n else over,
                   [low - mid, foot[i] - rim[i], foot[j] - rim[j]], dur)


# ---------------------------------------------------------------- the ring walls
def quarter_of(a):
    return int((math.degrees(a) - 24) % 360 // 90)


class Ring:
    """Skirt or wall: hollow, in four quarters; opposite ones rise together, as the steps of the approved stages show."""

    def __init__(self, data, stage, name, inner, fold):
        S = [p for p in data["stages"][stage] if p["group"] == "wall"]
        get = lambda end: next(p for p in S if p["chart"] == f"{name}-{stage}{end}")  # noqa: E731
        self.whole = Grid(next(p for p in data["stages"][3] if p["chart"] == name))
        self.first = Grid(next(p for p in S if p["chart"] == name))
        self.first.top = self.first.co[:, -1, 2]
        self.second = self.whole.like(self.first.angle)
        self.inside, self.inner, self.fold = Grid(get("-inside"), True), inner, fold
        tops = [p for p in S if str(p["chart"]).startswith(f"{name}-{stage}-top")]
        self.tops = tops
        self.steps = [p for p in S if str(p["chart"]).startswith(f"{name}-{stage}-step")]
        self.ring = np.concatenate([p["co"].reshape(-1, 3, 3) for p in tops])
        self.group = np.repeat(np.arange(len(tops)), [len(p["co"]) // 3 for p in tops])
        self.spots = np.concatenate([p["spot"].reshape(-1, 3, 2) for p in tops])
        self.in_sheet = data["sheets"][f"{name}-{stage}-inside"]
        assert len(self.ring) == self.first.n
        self.done = {}

    def edge(self, s, i, z):
        """The three points across the top of the wall at column i and height z."""
        e = (self.first, self.second)[s].at(i, z)[0]
        a = self.first.angle[i]
        r = self.inner(z) + .035
        end = np.array((math.sin(a) * r, -math.cos(a) * r, z))
        old = self.ring[i]
        if s == 0 and abs(z - self.first.top[i]) < 1e-6:
            return old
        if s == 0:
            end = self.inside.at(i, z)[0]
        bump = old[:, 2] - old[0, 2]
        return np.stack([e, (e + end) / 2, end]) + bump[:, None] * UP

    def build(self, w, s, lo, hi, span, end, skip=None):
        """Stretch s from lo to hi; `end`: when the finished outer face takes over."""
        G, n = (self.first, self.second)[s], span[2]
        level = [np.maximum(lo.min() + (hi - lo.min()) * k / n if s == 0 else lo + (hi - lo) * k / n, G.low if s == 0 else -9) for k in range(n + 1)]
        plan = []
        for i in range(G.n - 1):
            a = (G.angle[i] + G.angle[i + 1]) / 2
            q = quarter_of(a)
            late = 1 if self.group[i] != self.group[i + 1] and G.angle[i + 1] - G.angle[i] < .02 else q % 2
            along = ((math.degrees(a) - 24) % 90) / 90
            plan.append((late, [(t + .25 * along * d / .36, d) for t, d in layers(span, late)]))
        self.done[s] = plan
        for i, (late, hours) in enumerate(plan):
            if skip and skip(i):
                continue
            for k, (start, dur) in enumerate(hours):
                l, h = level[k][i:i + 2], level[k + 1][i:i + 2]
                if (h - l).max() < .01:
                    continue
                G.cells(w, i, l, h, start, dur, end)
                a, b = self.edge(s, i, h[0]), self.edge(s, i + 1, h[1])
                fa, fb = self.edge(s, i, l[0]), self.edge(s, i + 1, l[1])
                last = k == n - 1
                if not (last and s == 0 and self.group[i] != self.group[i + 1]):
                    u, v = self.spots[i], self.spots[i + 1 if self.group[i] == self.group[i + 1] else i]
                    for m in (0, 1):
                        co = np.array([a[m], b[m], b[m + 1], a[m + 1]])
                        w.face(co, [UP] * 4, [u[m], v[m], v[m + 1], u[m + 1]], start, hours[k + 1][0] if not last else self.cover(s, i), np.array([fa[m], fb[m], fb[m + 1], fa[m + 1]]) - co, dur)
                self.lining(w, s, i, l, h, fa, fb, a, b, start, dur, k)
                for e, near in ((0, i - 1), (1, i + 1)):  # the upright end of a layer while the next quarter is behind
                    other = plan[near % len(plan)]
                    if late == 0 and other[0] == 1:
                        spot = self.steps[k % len(self.steps)]["spot"]
                        p, f = (a, fa) if e == 0 else (b, fb)
                        away = np.cross(UP, p[0] * (1, 1, 0)) * (1 if e else -1)
                        w.face([f[0], f[2], p[2], p[0]], [away / np.linalg.norm(away)] * 4, [spot[0], spot[2], spot[5], spot[3]], start, sum(other[1][k]), [(0, 0, 0), (0, 0, 0), f[2] - p[2], f[0] - p[0]], dur)

    def cover(self, s, i):
        """When the top of stretch s is covered by the next one or by the roof."""
        return self.covered[s](i)

    def lining(self, w, s, i, l, h, fa, fb, a, b, start, dur, k):
        """The inner face of a layer."""
        rows = []
        for e, top, foot in ((0, a, fa), (1, b, fb)):
            c = i + e
            low, z = foot[2], [l[e], h[e]]
            if k == 0 and s == 0:
                low, z = self.inside.co[c, 0], [self.inside.co[c, 0, 2], h[e]]
            if s == 0:
                uv = [self.inside.at(c, v)[1] for v in z]
            else:  # higher than the picture goes: the same clay, read downwards
                uv = [np.array((self.first.angle[c] * 3, 2 * self.fold - v, 1)) @ self.in_sheet for v in z]
            no = -np.array((math.sin(self.first.angle[c]), -math.cos(self.first.angle[c]), 0))
            rows.append((low, top[2], uv, no))
        (la, ta, ua, na), (lb, tb, ub, nb) = rows
        w.face([la, lb, tb, ta], [na, nb, nb, na], [ua[0], ub[0], ub[1], ua[1]], start, self.out[s], [(0, 0, 0), (0, 0, 0), lb - tb, la - ta], dur)


# ---------------------------------------------------------------- the building
def chart(p):
    return p["chart"][0] if isinstance(p["chart"], tuple) else p["chart"]


def wall_r(G, z):
    return float(np.interp(z, G.z[0], np.hypot(G.co[:-1, :, 0], G.co[:-1, :, 1]).mean(0)))


def turned(co, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.stack([co[:, 0] * c - co[:, 1] * s, co[:, 0] * s + co[:, 1] * c, co[:, 2]], 1)


def climb(w, pieces, stops, end, first=(0, 0, .5), spread=0.0, turn=0):
    """Copies of pieces, each coming from the place of the one before. stops: (hour, duration, where: corners to corners)."""
    for n, p in enumerate(pieces):
        old = None
        for j, (t, dur, where) in enumerate(stops):
            co = where(p["co"])
            final = j + 1 == len(stops)
            t += .5 * spread * n / len(pieces) if j == 0 else 0
            w.piece(p, t, stops[j + 1][0] if not final else end + spread * (1 - n / len(pieces)), first if old is None else old - co, lambda _, co=co: co, dur=dur, leaves=False, turn=turn)
            old = co


def clay(w, data):
    S = data["stages"]
    walls = lambda s: [p for p in S[s] if p["group"] == "wall"]  # noqa: E731
    find = lambda s, part, name: next(p for p in walls(s) if p["part"] == part and chart(p) == name)  # noqa: E731
    # Skirt: whole below the wall, with a doorway until the door is hung.
    skirt = Ring(data, 1, "skirt", lambda z: 3.72, 1.4)
    wall = Ring(data, 2, "wall", lambda z: wall_r(skirt_wall, max(z, 2.2)) - THICK, 5.9)
    skirt_wall = wall.whole
    ready = SKIRT[1][1] + .006
    skirt.covered = (lambda i: skirt.done_next(i), lambda i: WALL[0][0] + .03)
    skirt.out = WALL[0][0] + .03, WALL[0][0] + .03
    door = lambda i: max(abs(skirt.first.angle[i]), abs(skirt.first.angle[i + 1])) <= .2425  # noqa: E731
    skirt.done_next = lambda i: .3625 if door(i) else SKIRT[1][0] + .001
    skirt.build(w, 0, skirt.first.low, skirt.first.top, SKIRT[0], ready)
    skirt.build(w, 1, skirt.first.top, skirt.second.top, SKIRT[1], ready, door)
    for p in skirt.steps:
        w.piece(p, SKIRT[0][1] + .003, SKIRT[1][0] + .012, (0, 0, 0), leaves=False)
    w.piece(find(2, "skirt", "skirt"), ready, 2.0, (0, 0, 0))
    whole = find(3, "skirt", "skirt")
    gate = np.array([max(abs(math.atan2(whole["co"][i][0], -whole["co"][i][1])) for i in f) <= .2425 for f in whole["faces"]])
    w.piece(whole, .808, 2.0, (0, 0, 0), use=gate)
    # Wall
    wall.covered = (lambda i: wall.next[i], lambda i: .815)
    wall.out = .872, .872
    up = [layers(WALL[1], 0)[0][0], layers(WALL[1], 1)[0][0]]
    wall.next = [up[quarter_of((wall.first.angle[i] + wall.first.angle[i + 1]) / 2) % 2] for i in range(wall.first.n - 1)]
    top = WALL[1][1] + .005
    wall.build(w, 0, wall.first.low, wall.first.top, WALL[0], top)
    wall.build(w, 1, wall.first.top, wall.second.top, WALL[1], top)
    for p in wall.steps:
        w.piece(p, WALL[0][1] + .005, WALL[1][0] + .016, (0, 0, 0), leaves=False)
    w.piece(next(p for p in walls(2) if p["chart"] == "wall-2-arch"), WALL[0][0] + .03, .872, (0, 0, 0), leaves=False)
    w.piece(find(3, "wall", "wall"), top, 2.0, (0, 0, 0))
    # Pillars, buttresses and turrets
    lid = find
    moulds = [p for p in S[1] if p["group"] == "works"]
    radius = lambda G, z: float(np.interp(z, G.z.mean(0), np.linalg.norm((G.co - G.co[:-1].mean(0))[:, :, :2], axis=2).mean(0)))  # noqa: E731
    for i in range(4):
        part, own = f"pillar-{i}", i < 2
        low1, low, high2, high = Grid(find(1, part, "low")), Grid(find(3, part, "low")), Grid(find(2, part, "high")), Grid(find(3, part, "high"))
        l1, l2, l3 = layers(PILLARS[0][0 if own else 1], i % 2), layers(PILLARS[1][0], i % 2), layers(PILLARS[1][1], i % 2)
        done = [l2[-1][0] + l2[-1][1] + .002, .605]
        solid(w, low1, low1.low, low1.co[:, -1, 2], l1, lid(1, part, "low-1-top"), done[0], l2[0][0])
        solid(w, low, low1.co[:, -1, 2], low.top, l2, lid(1, part, "low-1-top"), done[0], done[0])
        w.piece(find(3, part, "low"), done[0], 2.0, (0, 0, 0))
        solid(w, high2, high2.low, high2.co[:, -1, 2], l3, lid(2, part, "high-2-top"), done[1], PILLARS[2][0])
        solid(w, high, high2.co[:, -1, 2], high.top, layers(PILLARS[2]), lid(2, part, "high-2-top"), done[1], .74)
        w.piece(find(3, part, "high"), done[1], 2.0, (0, 0, 0))
        w.piece(find(3, part, "ring"), .632 + .003 * i, 2.0, (0, 0, .3))
        for name in ("frame", "slot"):
            w.piece(find(3, part, name), .512 + .004 * i, 2.0, radial(find(3, part, name)["co"], .4))
        # The mould climbs with the clay, round the leaning axis of the pillar.
        a = math.radians(45 + 90 * i)
        axis = lambda z, a=a: np.array((math.sin(a), -math.cos(a))) * (4.42 - .49 / 5.9 * z)  # noqa: E731
        mine = moulds[:27] if i % 2 == 0 else moulds[27:54]
        ref = 1.75 + .05 * (i % 2)
        R = lambda z, low=low, high=high: radius(low, z) if z < 3.8 else radius(high, z)  # noqa: E731

        def where(z, i=i, axis=axis, ref=ref, R=R):
            k = R(z) / R(ref)

            def move(co):
                co = turned(co, 180) if i > 1 else co
                old = np.stack([axis(q) for q in co[:, 2]])
                new = np.stack([axis(q + z - ref) for q in co[:, 2]])
                return np.c_[new + (co[:, :2] - old) * k, co[:, 2] + z - ref] if z != ref else co
            return move
        def stops(hours, goal, lead):
            dt = hours[1][0] - hours[0][0]
            return [(t - dt * .32 if k else t - lead, dt * .28 if k else lead * .8, where(max(z, .52))) for k, ((t, _), z) in enumerate(zip(hours, goal))]
        one = stops(l1, [ref * (k + 1) / 4 for k in range(4)], .012)
        two = stops([*l2, *l3], [ref + (3.89 - ref) * (k + 1) / 3 for k in range(3)] + [3.75 + (5.55 - 3.75) * (k + 1) / 3 for k in range(3)], .008)
        for some, end in (([*one, *two], .508),) if own else ((one, .246), (two, .508)):
            climb(w, mine, some, end, spread=.004, turn=180 if i > 1 else 0)
    for i in range(1, 4):
        part = f"buttress-{i}"
        one, G = Grid(find(1, part, "buttress")), Grid(find(3, part, "buttress"))
        l1, l2 = layers(BUTTRESS[0], i % 2), layers(BUTTRESS[1], i % 2)
        done = l2[-1][0] + l2[-1][1] + .002
        solid(w, one, one.low, one.co[:, -1, 2], l1, lid(1, part, "buttress-1-top"), done, l2[0][0])
        solid(w, G, one.co[:, -1, 2], G.top, l2, lid(1, part, "buttress-1-top"), done, done)
        w.piece(find(3, part, "buttress"), done, 2.0, (0, 0, 0))
    for i in range(4):
        part = f"turret-{i}"
        G = Grid(find(3, part, "turret"))
        hours = layers(TURRET, i % 2)
        if i == 1:
            hours[-3:] = layers(LAST_TURRET)
        t = hours[-1][0] + hours[-1][1] + .001
        solid(w, G, G.low, G.top, hours, lid(2, f"pillar-{i}", "high-2-top"), t, t + .02)
        w.piece(find(3, part, "turret"), t, 2.0, (0, 0, 0))
        w.piece(find(3, part, "ring"), t + .002, 2.0, (0, 0, .3), dur=.006)
        ball(w, find(3, part, "ball"), t + .006, .0008)
        for k, p in enumerate(p for p in walls(3) if p["part"] == part and chart(p) in ("frame", "slot")):
            w.piece(p, t + .003 + .003 * (k // 2), 2.0, radial(p["co"], .4), dur=.006)
        # The ball waits on the cradles that the balls of the pillars have left.
        p, y = find(3, part, "ball"), -1.2 + 2.35 * i
        lie = np.array((-8.3, y, .30)) - (*((p["co"].min(0) + p["co"].max(0)) / 2)[:2], p["co"][:, 2].min())
        w.piece(p, .718 + .004 * i, t + .004, (0, 0, .5), lambda c, lie=lie: c + lie)
    for i in range(4):
        ball(w, find(3, f"pillar-{i}", "ball"), .676 + .008 * i, .0010)
    return wall


def plates(count, sectors, rows, stack):
    """Which plate each face of a dome belongs to: rows from the foot, the crown last. `stack`: rows of faces."""
    def of(p):
        k = np.arange(len(p["faces"]))
        return np.where(k < count, rows - 1, np.minimum((k // count - 1) * rows // stack, rows - 1)) * sectors + k % count // (count // sectors)
    return of


BALL, DOME = plates(24, 6, 2, 6), plates(72, 8, 3, 11)


def ball(w, p, t, step):
    """An iron ball riveted in place, plate by plate."""
    mid = (p["co"].min(0) + p["co"].max(0)) / 2 * (1, 1, 0) + (0, 0, p["co"][:, 2].min())
    which = BALL(p)
    for i in range(12):
        w.piece(p, t + step * i, 2.0, (p["co"] - mid) * .3, use=which == i, dur=.006)


def parts(w, S):
    """What is neither clay nor site: roof, windows, gate."""
    by = lambda s, part: [p for p in S[s] if p["part"] == part]  # noqa: E731
    for i in range(4):
        for k, p in enumerate(by(3, f"windows-{i}")):
            w.piece(p, .500 + .0014 * (k // 2 + 4 * i), 2.0, radial(p["co"], .4), dur=.007)
    rim = by(3, "rim")[0]
    for i in range(8):
        w.piece(rim, .742 + .0022 * i, 2.0, radial(rim["co"], .35), use=np.arange(len(rim["faces"])) // 27 == i)
    joint, dome = by(3, "dome")
    w.piece(joint, .765, 2.0, (0, 0, .3))
    wait = next(p for p in S[2] if p["chart"] == "dome")
    away = lambda p: (p["co"] - (p["co"].min(0) + p["co"].max(0)) / 2 * (1, 1, 0) - (0, 0, p["co"][:, 2].min())) * .14  # noqa: E731
    which = DOME(dome)
    for i in range(24):
        w.piece(wait, .458 + .0026 * i, .738 + .0032 * (23 - i), away(wait), use=which == i, dur=.009)
        w.piece(dome, .822 + .0020 * i, 2.0, away(dome), use=which == i, dur=.009)
    # The plates travel in a stack on the last load of the crane.
    use = which == 11
    mid = np.concatenate([dome["co"][list(f)] for f, u in zip(dome["faces"], use) if u]).mean(0)
    first, last = STAGES[1] + (4 - AT_STAGE) * CYCLE, STAGES[1] + 4 * CYCLE
    for i in range(5):
        w.piece(dome, first - .010 + .002 * i, last + .002 + .001 * i, (0, 0, .3), lambda c, i=i: c - mid + HOOK + (0, 0, LOAD + .25 + .07 * i), use, KINDS["load"], dur=.004)
    # Ramp and threshold, then the frame on its centering, at last the door.
    grow = lambda p, z=0: np.minimum(z - p["co"], 0) * (0, 0, 1)  # noqa: E731
    for p in by(3, "ramp"):
        w.piece(p, .150, 2.0, grow(p), dur=.050)
    gate = by(3, "gate")
    one = {chart(p): p for p in by(1, "gate")}
    w.piece(one["brick"], .120, .872, grow(one["brick"]), dur=.040, leaves=False)
    arch = next(p for p in by(2, "gate") if chart(p) == "plate")
    w.piece(arch, .372, .812, grow(arch, .63), dur=.030, leaves=False)
    w.piece(next(p for p in gate if chart(p) == "plate"), .810, 2.0, (0, 0, 0))
    blue = sorted((p for p in gate if p["mat"] == "bluestone"), key=lambda p: p["co"][:, 2].mean())
    for i, p in enumerate(blue):
        w.piece(p, .410 + .0036 * i, 2.0, (0, -.45, .1), dur=.007)
    hung = [p for p in gate if p["mat"] not in ("bluestone", "foot")]
    lying = [p for p in S[2] if p["part"] == "stock" and chart(p) in ("skull", "jaw") or p["mat"] == "door"]
    assert len(hung) == len(lying) == 12
    for i, (p, q) in enumerate(zip(hung, lying)):
        w.piece(q, .462 + .0030 * i, .782 + .0012 * i, (0, 0, .4), dur=.007)
        w.piece(p, .788 + .0014 * i, 2.0, (0, -.5, 0), dur=.007)
    return first


# ---------------------------------------------------------------- the site: comes and goes
def sequence(w, pieces, a, b, e0, e1, move=None, path=(0, 0, .5), dur=.007, turn=0):
    """One after the other, and away in the opposite order."""
    for i, p in enumerate(pieces):
        t = i / len(pieces)
        w.piece(p, a + (b - a) * t, e1 - (e1 - e0) * t, path, move, dur=dur, turn=turn)


def site(w, S, G, stack):
    one, two = ([p for p in S[s] if p["group"] == "works"] for s in (1, 2))
    floor = next(p for p in S[1] if p["part"] == "floor")
    w.piece(floor, .045, .350, floor["co"] * (-.98, -.98, 0), dur=.03, leaves=False)
    floor = next(p for p in S[2] if p["part"] == "floor")
    w.piece(floor, .308, .872, (0, 0, -.74), dur=.038, leaves=False)
    for i, p in enumerate(one[54:56]):
        w.piece(p, .262 + .008 * i, .311 + .002 * i, (0, 0, .6))
    # Scaffolding: right, back and left up to stage 2; higher ones, also over the gate, for turrets and dome.
    right, foot_r, top_r, back, left, foot_l, top_l = two[:22], two[22:39], two[39:50], two[50:72], two[72:94], two[94:111], two[111:122]
    sequence(w, right, .392, .424, .957, .967)
    sequence(w, left, .398, .430, .955, .965)
    sequence(w, back, .404, .436, .940, .955)
    sequence(w, foot_r, .428, .438, .957, .966)
    sequence(w, foot_l, .432, .442, .955, .964)
    front = lambda c: turned(c, 180)  # noqa: E731
    sequence(w, [back[0], back[4]], .586, .590, .944, .950, front, (0, 0, .8), turn=180)
    for pieces, out, turn in ((right, (1, 0, 0), None), (left, (-1, 0, 0), None), (back, (0, 1, 0), None), (back, (0, -1, 0), front)):
        out = np.array(out)
        lift = lambda z, out=out, turn=turn: lambda c: (turn(c) if turn else c) - .10 * out + (0, 0, z)  # noqa: E731
        sequence(w, pieces, .588, .612, .922, .936, lift(3.30), turn=180 if turn else 0)
        sequence(w, pieces, *((.8655, .872) if pieces is right else (.660, .690)), .906, .920, lift(5.85), turn=180 if turn else 0)
    for ladder, side in ((top_r, 1), (top_l, -1)):
        out = np.array((side, 0, 0))
        sequence(w, ladder, .466, .476, .572, .572)
        for p in ladder:  # it moves a hand's width out as the wall grows, and a second one goes on from the next platform
            w.piece(p, .572, .938, -.32 * out, lambda c, out=out: c + .32 * out, leaves=False)
        if side < 0:
            sequence(w, ladder, .694, .700, .904, .908, lambda c, out=out: c + .32 * out + (0, 0, 3.30))
    # Shutters: between the pillars up to stage 2, over them after it, where the turrets leave room. The pair of the
    # stage serves the two quarters that go first, a copy of it the other two, except at the stage.
    first, n = layers(WALL[0]), WALL[0][2]
    dt = first[1][0] - first[0][0]
    dt2 = (WALL[1][1] - WALL[1][0]) / WALL[1][2]
    for deg, pieces, goal in ((45, two[122:156], 5.95), (225, two[156:190], 6.29)):
        r0 = wall_r(G, goal)

        def where(z, turn=0, r0=r0, goal=goal):
            k = wall_r(G, z) / r0
            return lambda c: turned(c, turn) * (k, k, 1) + (0, 0, z - goal)
        for turn, late in ((0, 0), (90, .5)):
            top = goal if turn == 0 else 6.12
            aside = turn + (45 if turn == 0 else -135)
            low = [(WALL[0][0] + dt * (2 * j + late - .34) - (0 if j else .002), dt * .30, where(2.05 + (top - 2.05) * 2 * j / n, aside)) for j in range(n // 2)]
            high = [(WALL[1][0] + dt2 * (2 * j + late - .34), dt2 * .30, where(top + (8.9 - top) * 2 * j / WALL[1][2], turn)) for j in range(3)]
            climb(w, pieces, low, .490, spread=.006, turn=aside)
            if turn == 0:  # they wait at stage 2
                high[0] = .514, .008, high[0][2]
            climb(w, pieces, high, .738, spread=.006, turn=turn)
    sequence(w, two[190:198], .352, .366, .700, .715)
    for i, p in enumerate(two[198:215]):  # the floor inside
        w.piece(p, .500 + .0018 * i, .872, (0, 0, .5), leaves=False)
    sequence(w, [*two[217:223], *two[215:217]], .533, .546, .569, .577)
    crane_pieces(w, [p for p in S[1] if p["group"] == "crane"], stack)
    stock(w, S)


def crane_pieces(w, c, stack):
    """As in the Tower, without ropes to hold the mast: it grows only a little."""
    assert len(c) == 125
    wheel, jib, load = (KINDS[k] for k in ("wheel", "jib", "load"))
    off = .895
    for i in (4, 5, 0, 1, 2, 3, 17, 18, 19, 20):
        w.piece(c[i], .022 + .0012 * i, .925 - .0008 * i, (0, 0, .6))
    w.piece(c[6], .030, .912, (0, 0, .8), dur=.010)
    for n, i in enumerate((21, 22, 23, 24, 25, 26, 27, 28, 9, 10, 7, 8, 11, 12, 13, 14, 15, 16)):
        w.piece(c[i], .056 + .0012 * n, off + .008 - .0004 * n, (0, 0, .6), kind=jib)
    w.piece(c[6], .572, .8925, (0, 0, 0), lambda v: (v - BASE) * (.68, .68, 1) + BASE, kind=jib, leaves=False)
    for n, i in enumerate(range(29, 97)):
        w.piece(c[i], .040 + .022 * n / 68, .905 + .016 * (1 - n / 68), (0, 0, .5), kind=wheel)
    for i in range(97, 102):
        w.piece(c[i], .034, .926 if i in (98, 99) else .911, (0, 0, .5))
    n = len(c[102]["co"]) // 2
    w.piece(c[102], .078, off - .003, (0, 0, 0), kind=np.repeat((0, jib), n), leaves=False)
    w.piece(c[103], .078, off - .003, (0, 0, 0), kind=jib, leaves=False)
    w.piece(c[104], .079, .870, (0, 0, 0), kind=np.repeat((jib, load), n), leaves=False)
    for n, i in enumerate(range(105, 125)):
        ropes = i > 121
        w.piece(c[i], .066 + .0006 * n if not ropes else .079, stack - .010 if ropes else stack - .008, (0, 0, .4) if not ropes else (0, 0, 0), kind=load, dur=.006, leaves=not ropes)
        if ropes:
            w.piece(c[i], stack - .010, STAGES[1] + 4 * CYCLE + .008, (0, 0, 0), kind=load, leaves=False)


def stock(w, S):
    one, two = ([p for p in S[s] if p["part"] == "stock"] for s in (1, 2))
    flat = lambda p: (p["co"] - p["co"].min(0)) * (0, 0, -1)  # noqa: E731
    w.piece(one[0], .012, .815, flat(one[0]), dur=.05)
    for i, p in enumerate(one[1:7]):
        w.piece(p, .026 + .001 * i, .800 - .001 * i, (0, 0, .4) if i < 5 else flat(p))
    # Beams and boards in rows: some are left at stage 2.
    for rows, high, few, kept, sleepers, short, t, gone in ((one[7:22], 3, two[7:13], 3, one[22:24], two[13:15], .018, .700), (one[24:40], 4, two[15:23], 4, one[40:42], two[23:25], .024, .690)):
        for p in sleepers:
            w.piece(p, t - .004, .490, (0, 0, .4), leaves=False)
        for p in short:
            w.piece(p, .490, gone + .045, (0, 0, 0), dur=.002)
        for n, p in enumerate(rows):
            j, k = divmod(n, high)
            stays = j < kept and k < 2
            w.piece(p, t + .0010 * j + .006 * k, .488 if stays else .352 + .010 * (high - 1 - k) + .006 * (4 - j) + (0 if k > 1 else .03), (0, 0, .4), leaves=not stays)
            if stays:
                q = few[j * 2 + k]
                w.piece(q, .488, gone + .012 * (1 - k) + .0025 * (3 - j), p["co"] - q["co"], dur=.012, leaves=False)
    blocks, cross, frames, boards = one[42:66], one[66:68], one[68:74], one[74:79]
    for n, p in enumerate(blocks):
        k, i = divmod(n, 12)
        w.piece(p, .026 + .0010 * i + .008 * k, .404 + .0024 * (11 - i) + .024 * (1 - k), (0, 0, .4))
    for p in cross:
        w.piece(p, .022, .446, (0, 0, .4))
    for i, p in enumerate(boards):
        w.piece(p, .030 + .002 * i, .541, (0, 0, .4), leaves=False)
    for i, p in enumerate(frames):
        w.piece(p, .042 + .003 * i, .500 + .005 * i, (0, 0, .4))
    rest = two[25:]
    trestle, rest = rest[:10], rest[10:]
    sequence(w, trestle, .446, .456, .800, .808, path=(0, 0, .4))
    frames, rest = rest[:6], rest[6:]
    boards, rest = rest[:5], rest[5:]
    for i, p in enumerate(boards):
        w.piece(p, .541, .815 + .002 * i, (0, 0, 0), dur=.002, leaves=False)
    for i, p in enumerate(frames):
        w.piece(p, .543 + .0015 * i, .785 + .004 * i, (0, 0, .4), dur=.007)
    for i in range(4):
        p, *cradle = rest[3 * i:3 * i + 3]
        assert chart(p) == "ball"
        w.piece(p, .464 + .012 * i, .674 + .008 * i, (0, 0, .5))
        for q in cradle:
            w.piece(q, .454 + .012 * i, .905 - .004 * i, (0, 0, .3))
    assert rest[12]["chart"] == "dome"
    for i, p in enumerate(rest[13:17]):
        w.piece(p, .446 + .002 * i, .828 - .002 * i, (0, 0, .4))
    racks = [p for p in S[3] if p["group"] == "racks"]
    for side in ("rack-left", "rack-right"):
        mine = [p for p in racks if p["part"] == side]
        for i, p in enumerate(mine):
            w.piece(p, .968 + .016 * i / len(mine), 2.0, (0, 0, .4))


def everything(path):
    data = pickle.load(open(path, "rb"))
    S = data["stages"]
    w = Works()
    wall = clay(w, data)
    stack = parts(w, S)
    site(w, S, wall.whole, stack)
    w.close()
    w.wall = wall
    return w


if __name__ == "__main__":
    import sys
    w = everything(sys.argv[1])
    tri = w.size - 2
    print("faces", len(w.size), "triangles", tri.sum(), "final", tri[w.final].sum(), "| most at once", max((tri[w.there(p)].sum(), round(p, 2)) for p in np.linspace(0, 1, 201)))
