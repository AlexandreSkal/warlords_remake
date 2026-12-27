"""The Dwarf Trading Post going up (T490): every piece of the work and its hours. Plain numpy, on ../foundry/going_up.py.

One number, progress p, 0 (empty ground) to 1 (finished), gives the place of every piece, so the work stops at any moment
or runs backwards. Stage 1 is p = 0.30, stage 2 is p = 0.56: there the approved stages stand, piece by piece. New here:

- `Wall`: a flat wall in layers. Each shutter serves two or three stretches: it is moved along the wall, then up, and the
  clay follows it. Below a window or a door arch a layer stops, above it goes on;
- `hoist`: a mast in the yard whose arm turns and whose hook runs along it. It lifts the dome of the turret and both
  chimneys, for the crane does not reach them;
- the roof: rafters, battens, then the shingles from the eaves up, cut from the finished sheet;
- `fit`: what lies in the stock is the finished piece itself, so door, tusks and slabs are turned into place (`Way`).

    works = everything("places.pickle")     from `make_light.py ... places`, then mark_seen.py
    co = works.at(p)                        the corners at that progress; what is away lies deep under the ground
"""
import importlib.util
import math
import pickle
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def script(name, path):
    spec = importlib.util.spec_from_file_location(name, HERE.parent / path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


f, mortar = script("foundry_going_up", "foundry/going_up.py"), script("mortar_going_up", "mortar/going_up.py")
r, slab = f.r, mortar.slab
r.TEAM = ("paint", "flag")
FIELDS, KINDS, UP, AFTER, smooth = f.FIELDS, f.KINDS, f.UP, f.AFTER, f.smooth
chart, middle, sequence, Way, turn = f.chart, f.middle, f.sequence, f.Way, f.turn

STAGES = {1: .30, 2: .56}
FIT, H = .9, math.sqrt(.5)                       # as in character.py, whose units the numbers of the wings have
KNEE = np.array((-.6, 5.7, 0))
ALONG = {"left": np.array((-H, -H, 0)), "right": np.array((H, -H, 0))}
INNER = {"left": np.array((H, -H, 0)), "right": np.array((-H, -H, 0))}
LONG, WALL, THICK, OVER = {"left": 9.8, "right": 11.7}, 1.95, .50, 2.45
WINDOWS, DOOR, STACK = {"left": 7.15, "right": 7.75}, 4.75, {"left": 6.6, "right": 8.3}
SIDES = ("left", "right")
ONE, TWO = .294, .529                            # the approved walls take over
CLOSED = .776                                    # the roof is closed: nobody sees the inside any more
HUNG = .834                                      # so is the door


def wing(side, a, n, z=0.0):
    """Point of a wing in metres: a along the ridge from the corner, n from the ridge towards the yard."""
    return (KNEE + ALONG[side] * a + INNER[side] * n + UP * z) * FIT


def slope(n):
    return 3.1 + 2.3 * (1 - (abs(n) / OVER) ** 1.45)


# ---------------------------------------------------------------- the crane: that of the Workshop, on its own place
CYCLE = .13
FIRST = STAGES[1] - (1 + r.Crane.AT) * CYCLE
LAST = FIRST + 4 * CYCLE                         # the last load: shingles
r.Crane.BASE, r.Crane.HEAD = np.array((-12.2, 1.4, 0)), 10.01
r.Crane.WHEEL, r.Crane.SPIN = np.array((-15.515, 1.4, 1.976)), -math.pi / 2 / 5.59
r.Crane.LOAD, r.Crane.PICK = 2.66, -math.radians(38)
r.Crane.HOOK = r.Crane.BASE + np.array((1, -.22, 0)) / math.hypot(1, .22) * 4.953


def crane():
    return r.Crane(FIRST, CYCLE, 5, (3.0, 2.66, 5.0, 8.25, 4.2), (3.5, 3.6, 5.7, 8.75, 5.2))


CRANE = crane()
moves = CRANE.moves


def Works():
    return r.Works(crane())


def fit(a, b):
    """Turn and shift that bring the points a onto the points b."""
    ca, cb = a.mean(0), b.mean(0)
    u, _, v = np.linalg.svd((a - ca).T @ (b - cb))
    R = (v.T * (1, 1, np.sign(np.linalg.det(v.T @ u.T)))) @ u.T
    return R, cb - R @ ca


def only(p, keep):
    loops = np.repeat(keep, [len(q) for q in p["faces"]])
    return {**p, "faces": [q for q, k in zip(p["faces"], keep) if k], "no": p["no"][loops], "uv": p["uv"][loops]}


# ---------------------------------------------------------------- walls in layers
class Wall:
    def __init__(self, data, part):
        S, self.sheets = data["stages"], data["sheets"]
        self.part, (self.kind, self.side) = part, part.rsplit("-", 1)
        of = lambda s, name: next(p for p in S[s] if p["part"] == part and chart(p) == name)  # noqa: E731
        self.pieces = {s: [p for p in S[s] if p["part"] == part and p["group"] == "wall"] for s in (1, 2, 3)}
        self.skin, self.back = self.grid(of(3, "wall")), self.grid(of(2, "inside-2"), -1)
        self.xs = {s: self.grid(of(s, "wall"))[0] for s in (1, 2)}
        self.tops = {s: of(s, f"top-{s}") for s in (1, 2)}
        self.start = {"yard-wall": 1.90, "outer-wall": -WALL, "gable": -WALL - .05}[self.kind]
        self.long = self.skin[0][-1]
        self.out = {"yard-wall": INNER[self.side], "outer-wall": -INNER[self.side], "gable": ALONG[self.side]}[self.kind]

    def grid(self, p, sign=1):
        """(x of the columns, points by column and row, normals): x in the units of character.py, from the picture."""
        M = self.sheets[p["chart"]]
        x = sign * ((p["spot"] - M[2]) @ np.linalg.inv(M[:2]))[:, 0].reshape(-1, 6)[:, 0]
        co = p["co"].reshape(-1, 6, 3)
        k = np.argsort(x, kind="stable")
        return x[k], co[k]

    def at(self, grid, x, z):
        xs, co = grid
        c = int(np.clip(np.searchsorted(xs, x, "right") - 1, 0, len(xs) - 2))
        g = np.clip((x - xs[c]) / max(xs[c + 1] - xs[c], 1e-9), 0, 1)
        a, b = (np.array([np.interp(z, np.maximum.accumulate(co[i, :, 2]) + np.arange(6) * 1e-7, co[i, :, k]) for k in (0, 1)]) for i in (c, c + 1))
        return np.r_[a + (b - a) * g, z]

    def outer(self, x, z):
        return self.at(self.skin, x, z)

    def inner(self, x, z):
        return self.at(self.back, x, z)

    def height(self, s, x):
        return np.interp(x, self.xs[s], self.tops[s]["co"].reshape(-1, 3, 3)[:, 0, 2])

    def spot(self, s, x):
        """Places across the top of the wall at x: outer edge and inner edge."""
        q = self.tops[s]["spot"].reshape(-1, 3, 2)
        return [np.array([np.interp(x, self.xs[s], q[:, i, k]) for k in (0, 1)]) for i in (0, 2)]

    def hole(self, x0, x1, x):
        """Lower and upper end of the opening at x, when the stretch x0..x1 is in one."""
        m = (x0 + x1) / 2 + self.start
        if self.kind == "yard-wall":
            d = abs(x + self.start - WINDOWS[self.side])
            if abs(m - WINDOWS[self.side]) < .66:
                return 1.26 * FIT, (1.35 + math.sqrt(max(0, .66 ** 2 - d * d))) * FIT
            if self.side == "right" and abs(m - DOOR) < 1.10:
                return .05, (1.25 + 1.10 * math.sqrt(max(0, 1 - ((x + self.start - DOOR) / 1.10) ** 2))) * FIT
        return None

    def raise_(self, w, s, levels, plan, end):
        """s: whose picture (stage 1 or 2). levels(x): heights of the layers there. plan: [(from, to, [(start, duration) of each
        layer])] of every stretch. end: when the approved wall takes over."""
        edges = sorted({round(v - self.start, 4) for a, b, _ in plan for v in (a, b)})
        xs = [x for x in self.xs[s] if min(abs(x - e) for e in edges) > .012 and edges[0] < x < edges[-1]] + edges
        xs = np.array(sorted(xs))
        seg = [next(i for i, (a, b, _) in enumerate(plan) if a - self.start - 1e-3 <= (x + y) / 2 <= b - self.start + 1e-3) for x, y in zip(xs, xs[1:])]
        lev = np.array([levels(x) for x in xs])
        cells = len(xs) - 1
        no, back = np.tile(self.out, (4, 1)), np.tile(-self.out, (4, 1))
        sheet = self.sheets["wall", self.part]
        upper, lining = self.sheets.get(("upper wall", self.part)) if s == 2 else None, self.sheets[f"inside-{s}", self.part]
        place = lambda M, x, z: np.array((x, z / FIT, 1)) @ M  # noqa: E731
        for c in range(cells):
            X = xs[c:c + 2]
            hours = plan[seg[c]][2]
            holes = [self.hole(*X, x) for x in X]
            for k, (start, dur) in enumerate(hours):
                L, T = lev[c:c + 2, k], lev[c:c + 2, k + 1]
                if holes[0]:
                    h0, h1 = np.array(holes).T
                    parts = [(np.minimum(L, h0), np.minimum(T, h0), True), (np.maximum(L, h1), np.maximum(T, h1), False)]
                else:
                    parts = [(L, T, False)]
                for lo, hi, sill in parts:
                    if (hi - lo).max() < .012:
                        continue
                    foot = [self.outer(x, z) for x, z in zip(X, lo)]
                    cuts = [v for v in (.315, 2.16) if lo.min() < v < hi.max()]
                    line = [[l, *(min(max(v, l), h) for v in cuts), h] for l, h in zip(lo, hi)]
                    for j in range(len(cuts) + 1):
                        z = (line[0][j], line[1][j], line[1][j + 1], line[0][j + 1])
                        if max(z[3] - z[0], z[2] - z[1]) < 1e-4:
                            continue
                        at = [X[0], X[1], X[1], X[0]]
                        M = upper if upper is not None and sum(z) / 4 > 2.16 else sheet
                        q = np.array([self.outer(x, v) for x, v in zip(at, z)])
                        w.face(q, no, [place(M, x, v) for x, v in zip(at, z)], start, end, np.array([foot[0], foot[1], foot[1], foot[0]]) - q, dur)
                    a, b, ib, ia = q = np.array([self.outer(X[0], hi[0]), self.outer(X[1], hi[1]), self.inner(X[1], hi[1]), self.inner(X[0], hi[0])])
                    ja, jb = self.inner(X[0], lo[0]), self.inner(X[1], lo[1])
                    (ua, va), (ub, vb) = self.spot(s, X[0]), self.spot(s, X[1])
                    stays = k + 1 == len(hours) or sill and (hi >= h0 - 1e-6).all()
                    w.face(q, [UP] * 4, [ua, ub, vb, va], start, end if stays else hours[k + 1][0] + hours[k + 1][1] * .8, np.array([foot[0], foot[1], jb, ja]) - q, dur)
                    q = np.array([ja, jb, ib, ia])
                    w.face(q, back, [place(lining, -x, v) for x, v in zip((X[0], X[1], X[1], X[0]), (lo[0], lo[1], hi[1], hi[0]))], start, end, np.array([ja, jb, jb, ja]) - q, dur)
                    # The upright ends, where the neighbour is behind or an opening is.
                    for e, near in ((0, c - 1), (1, c + 1)):
                        l, h, late = lo[e], hi[e], end
                        if 0 <= near < cells:
                            other = self.hole(xs[near], xs[near + 1], X[e])
                            if other and not holes[0]:
                                l, h = max(l, other[0]), min(h, other[1])
                            elif seg[near] != seg[c]:
                                late = sum(plan[seg[near]][2][k])
                            else:
                                continue
                        if h - l < .012 or late <= start + dur * .5:
                            continue
                        q = np.array([self.outer(X[e], l), self.inner(X[e], l), self.inner(X[e], h), self.outer(X[e], h)])
                        side = np.cross(UP, self.out) * 1.0
                        side = side if side @ (self.outer(X[e], l) - self.outer(X[1 - e], l)) > 0 else -side
                        u, v = self.spot(s, X[e])
                        d = (self.spot(s, X[1 - e])[0] - u) * (h - l) / max(abs(X[1] - X[0]) * FIT, .05)
                        w.face(q, [side] * 4, [u, v, v + d, u + d], start, late, np.array([q[0], q[1], q[1], q[0]]) - q, dur)

    def frame(self, a):
        """Middle of the wall at a, the way along it and out of it."""
        axis = WALL - THICK / 2
        if self.kind == "gable":
            return wing(self.side, LONG[self.side] - .05 - THICK / 2, a), INNER[self.side], self.out
        return wing(self.side, a, axis if self.kind == "yard-wall" else -axis), ALONG[self.side], self.out


class Shutter:
    """The mould of an approved stage; it can stand on any wall, as long as it must be."""

    def __init__(self, pieces, wall, a0, a1, top):
        self.pieces, self.long, self.top = pieces, a1 - a0, top * FIT
        self.O, self.t, self.n = wall.frame((a0 + a1) / 2)

    def on(self, wall, a0, a1, top):
        """The pieces with the clay under them `top` metres high, from a0 to a1."""
        O, t, n = wall.frame((a0 + a1) / 2)
        if np.cross(t, n)[2] * np.cross(self.t, self.n)[2] < 0:
            t = -t
        A = np.stack([self.t, self.n, UP], 1)
        B = np.stack([t, n, UP], 1)
        k = np.array(((a1 - a0) / self.long, 1, 1))
        return [{**p, "co": ((p["co"] - self.O) @ A * k) @ B.T + O + UP * (top - self.top), "no": p["no"] @ A @ B.T} for p in self.pieces]


def climb(w, stops, end):
    """stops: (hour, how long the way there takes, pieces as they stand there). Each copy comes from the place of the one before."""
    n = len(stops[0][2])
    for m in range(n):
        old = None
        for j, (t, dur, pieces) in enumerate(stops):
            p, last = pieces[m], j + 1 == len(stops)
            w.piece(p, t + (.006 * m / n if old is None else 0), end + .006 * (1 - m / n) if last else stops[j + 1][0], (0, 0, .5) if old is None else old - p["co"],
                    dur=.006 if old is None else dur, leaves=False)
            old = p["co"]


LOW, STEP1, STEP2 = .95 * FIT, .02 * FIT, 3.50 * FIT
LEG1, LEG2 = (.060, .270, 3), (.312, .508, 5)
# wall: [stretches of one shutter: (from, to, where the shutter stands, where it stands beside the turret)]
PLAN = {
    "outer-wall-left": ([(-1.95, .4, (-1.35, .3)), (.4, 2.6, (.5, 2.5))], [(7.3, 9.75, (7.4, 9.1)), (4.9, 7.3, (5.0, 7.2)), (2.6, 4.9, (2.7, 4.8))]),
    "outer-wall-right": ([(-1.95, .6, (-1.35, .5)), (.6, 3.2, (.7, 3.1))], [(8.5, 11.65, (8.7, 11.0)), (6.0, 8.5, (6.1, 8.4)), (3.2, 6.0, (3.4, 5.9))]),
    "yard-wall-left": ([(1.90, 5.6, (2.2, 4.85), (2.05, 2.8)), (5.6, 9.75, (6.3, 9.0))],),
    "yard-wall-right": ([(1.90, 3.65, (2.2, 3.55)), (3.65, 5.85, (3.75, 5.75))], [(9.3, 11.65, (10.0, 10.95)), (5.85, 9.3, (5.95, 8.6))]),
    "gable-left": ([(-2.0, 2.0, (-1.2, 1.2))],),
    "gable-right": ([(-2.0, 2.0, (-1.2, 1.2))],),
}
PARTS = tuple(PLAN)
HOURS = {}                                       # (wall, leg, from) -> hours of its layers


def walls(w, data):
    S = data["stages"]
    W = {part: Wall(data, part) for part in PARTS}
    works = [p for p in S[1] if p["part"] == "works"]
    A = Shutter(works[29:49], W["yard-wall-right"], 7.65, 8.75, .95 + .34)
    B = Shutter(works[49:69], W["outer-wall-left"], 2.7, 4.8, .95 + .34)
    C = Shutter(works[69:89], W["outer-wall-right"], 6.1, 8.4, .95 + .34)
    approved = {("yard-wall-right", 1): (A, 7.65, 8.75), ("outer-wall-left", 1): (B, 2.7, 4.8), ("outer-wall-right", 1): (C, 6.1, 8.4)}
    HOURS.clear()
    for part, sets in PLAN.items():
        wall = W[part]
        base = lambda x, wall=wall: min(wall.height(1, x), LOW + .05)  # noqa: E731
        low = lambda x, wall=wall, base=base: [0, *(min(base(x), LOW * (k + 1) / LEG1[2]) for k in range(LEG1[2] - 1)), base(x), max(wall.height(1, x), base(x))]  # noqa: E731

        def high(x, wall=wall):
            t1, t2, n = wall.height(1, x), wall.height(2, x), LEG2[2]
            t1 = t1 if t1 > .5 else LOW  # over the door nothing is laid under its arch
            return [min(t1, t2), *(max(t1, LOW + (t2 - LOW) * (k + 1) / n) for k in range(n - 1)), t2]
        plans = {1: [], 2: []}
        for q, stretches in enumerate(sets):
            who, *home = approved.get((part, q), (B, None, None))
            n = len(stretches)
            for leg, (t0, t1, count) in ((1, LEG1), (2, LEG2)):
                dt = (t1 - t0) / count
                late = dt * .10 * ((PARTS.index(part) + q) % 3)
                stops, hours = [], {i: [] for i in range(n)}
                for k in range(count):
                    line = list(range(n))[::1 if k % 2 == 0 else -1]
                    for j, i in enumerate(line):
                        t, d = t0 + late + dt * (k + j / n), dt / n
                        hours[i].append((t + .42 * d, .48 * d))
                        a, b, *where = stretches[i]
                        mid = (max(a, wall.start) + b) / 2 - wall.start
                        if part == "yard-wall-right" and i == 1 and q == 0 and (leg == 1 or k < 2):
                            continue  # the doorway
                        z = LOW * k / count if leg == 1 else high(mid)[k]
                        stops.append((t, .50 * d, who.on(wall, *where[-1 if leg == 2 else 0], max(z, .40))))
                if leg == 1:  # one more layer in places, as in the approved foundation
                    for i in range(n):
                        hours[i].append((.276 + .004 * (n - 1 - i), .006))
                    if home[0]:
                        stops.append((.282, .009, who.on(wall, *home, who.top)))
                        climb(w, stops, .3135 + .002 * q)
                    else:
                        climb(w, stops, .284)
                else:
                    if home[0]:  # it went away for a moment, to be set up at the first stretch
                        stops[0] = (max(stops[0][0], .3205), .005, stops[0][2])
                    climb(w, stops, .513)
                plans[leg] += [(a, b, hours[i]) for i, (a, b, *_) in enumerate(stretches)]
                for i, (a, *_) in enumerate(stretches):
                    HOURS[part, leg, a] = hours[i]
        wall.raise_(w, 1, low, sorted(plans[1], key=lambda q: q[0]), ONE)
        wall.raise_(w, 2, high, sorted(plans[2], key=lambda q: q[0]), TWO)
        for p in wall.pieces[1]:
            w.piece(p, ONE, .372 if chart(p) == "top-1" else TWO, (0, 0, 0), leaves=False)
        door = part == "yard-wall-right"
        over = HUNG if door else CLOSED
        for p in wall.pieces[2]:
            if chart(p) == "reveal":  # the worn edges of the openings
                w.piece(p, .436 if middle(p)[2] > 1.2 else .432, over, (middle(p) - p["co"]) * .15, dur=.010, leaves=False)
            else:
                w.piece(p, TWO, over, (0, 0, 0), leaves=False)
        for p in wall.pieces[3]:
            if chart(p) == "arch":
                foot = p["co"][:, 2].min()
                for k in range(4):  # the clay of the gable, in layers under the edge of the roof
                    a, b = (foot + (p["co"][:, 2].max() - foot) * q / 4 for q in (k, k + 1))
                    q = slab(p, a, b + (.01 if k == 3 else 0))
                    t = .566 + .010 * k + .004 * (wall.side == "right")
                    w.piece(q, t, .64, r.rise(q, a), dur=.008, leaves=False)
                w.piece(p, .64, AFTER, (0, 0, 0))
            else:
                w.piece(p, over, AFTER, (0, 0, 0))
    return W


# ---------------------------------------------------------------- pillars and turret
def grown(w, p, cap, n, a, b, end=AFTER, last=AFTER):
    """A round body laid in n rings from a to b, closed above by its top, made as wide as the ring."""
    z0, z1 = p["co"][:, 2].min(), p["co"][:, 2].max()
    axis, wide = middle(cap)[:2], np.hypot(*(cap["co"][:, :2] - middle(cap)[:2]).T).max()
    levels, dt = np.linspace(z0, z1, n + 1), (b - a) / n
    done = b - dt * .4 + .001
    for k in range(n):
        t, d = a + dt * k, dt * .6
        ring = slab(p, levels[k], levels[k + 1] + (.01 if k == n - 1 else 0))
        w.piece(ring, t, done, r.rise(ring, levels[k]), dur=d, leaves=False)
        if k < n - 1:
            z = levels[k + 1]
            near = p["co"][p["co"][:, 2] > -1]
            radius = np.interp(z, *np.array(sorted({(round(v[2], 3), round(float(np.hypot(*(v[:2] - axis))), 3)) for v in near})).T)
            co = np.c_[axis + (cap["co"][:, :2] - axis) * radius / wide, cap["co"][:, 2] - middle(cap)[2] + z]
            w.piece({**cap, "co": co}, t, t + dt + d * .5, (0, 0, levels[k] - z), dur=d, leaves=False)
        else:
            w.piece(cap, t, last, (0, 0, levels[k] - z1), dur=d, leaves=False)
    w.piece(p, done, end, (0, 0, 0), leaves=False)


def pillars(w, S):
    of = lambda s, part: [p for p in S[s] if p["part"] == part]  # noqa: E731
    for q, side in enumerate(SIDES):
        for i, name in enumerate(("gable-0", "yard", "gable-2")):
            body, cap = of(3, f"pillar-{side}-{name}")
            t = .070 + .022 * i + .011 * q
            grown(w, body, cap, 5, t, t + .150)
        for i, name in enumerate(("back", "gable-1")):  # they come when the shutters no longer need the place
            body, cap = of(3, f"pillar-{side}-{name}")
            grown(w, body, cap, 4, .455 + .004 * i + .003 * q, .522 + .004 * i + .003 * q)
    foot, = of(3, "turret-foot")
    wall, = of(3, "turret-wall")
    one = next(p for p in of(1, "turret-foot") if chart(p) == "top")
    two = next(p for p in of(2, "turret-wall") if chart(p) == "top")
    grown(w, foot, one, 3, .222, .286, last=.362)
    grown(w, wall, two, 4, .334, .420, last=CLOSED)
    for i, p in enumerate(of(3, "turret-bars")):
        d = middle(p) - middle(wall)
        w.piece(p, .424 + .005 * i, AFTER, d * (1, 1, 0) / np.linalg.norm(d[:2]) * .5, dur=.008)


# ---------------------------------------------------------------- windows, beams, floor
def details(w, S):
    of = lambda s, part: [p for p in S[s] if p["part"] == part]  # noqa: E731
    for q, side in enumerate(SIDES):
        dark, *blocks = of(3, f"window-{side}")
        assert dark["mat"] == "black" and len(blocks) == 17
        w.piece(dark, CLOSED, AFTER, (0, 0, 0))
        out = INNER[side]
        for i, p in enumerate(blocks[:6]):  # the sill, then the arch from both ends
            w.piece(p, .345 + .0022 * i + .004 * q, AFTER, out * .5, dur=.007)
        order = sorted(range(6, 17), key=lambda i: (round(middle(blocks[i])[2], 1), i))
        for n, i in enumerate(order):
            w.piece(blocks[i], .361 + .0022 * n + .004 * q, AFTER, out * .5, dur=.007)
        for i, p in enumerate(of(3, f"beam-ends-{side}")):
            w.piece(p, .492 + .004 * i + .002 * q, AFTER, (0, 0, .7), dur=.009)
    for i, p in enumerate(of(2, "ties")):
        w.piece(p, .494 + .0036 * i, CLOSED, (0, 0, .8), dur=.009, leaves=False)
    for p in of(1, "floor"):
        w.piece(p, .100, CLOSED, (0, 0, -.12), dur=.05, leaves=False)


# ---------------------------------------------------------------- the hoist in the yard
POST, ARM, MAST = np.array((.3, -2.6, 0)), 6.45, 8.5
polar = lambda q: (math.atan2(q[1] - POST[1], q[0] - POST[0]), math.hypot(q[0] - POST[0], q[1] - POST[1]))  # noqa: E731


def hoist_stand(T):
    out = [T.beam(POST - q * 1.4 + UP * .1, POST + q * 1.4 + UP * .1, .24, .2) for q in np.eye(3)[:2]]
    out.append(T.beam(POST, POST + UP * (MAST + .4), .28, .28, (0, 1, 0)))
    return out + [T.beam(POST + q * 1.25 + UP * .15, POST + UP * 2.6 + q * .1, .15, .15) for q in np.array(((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0)), float)]


def hoist_arm(T, a, far, hook, load, yaw):
    """What moves: arm with its strut, rope, slings and load. load: (pieces, their foot, height of the hook over it, height
    and width where the slings hold)."""
    d = np.array((math.cos(a), math.sin(a), 0))
    t = np.array((-d[1], d[0], 0))
    top, tip = POST + UP * MAST, POST + d * far
    out = [T.beam(top - d * 1.0 + s * t * .20, top + d * ARM + s * t * .20, .13, .26) for s in (-1, 1)]
    out.append(T.beam(top - UP * 2.6 + d * .12, top + d * 3.0 - UP * .1, .14, .14, t))
    out.append(T.beam(tip + UP * (MAST + .16) - d * .16, tip + UP * (MAST + .16) + d * .16, .62, .14))
    out += [T.string(top - d * .85 + UP * .22, tip + UP * (MAST + .22)), T.string(tip + UP * (MAST + .2), tip + UP * hook), T.string(top - d * .85 + UP * .2, POST - d * .35 + UP * .6)]
    if load:
        pieces, origin, over, grip, wide = load
        foot, R = tip + UP * (hook - over), turn(UP, yaw)
        x = R @ np.array((H, H, 0))
        y = R @ np.array((H, -H, 0))
        out += [T.string(tip + UP * hook, foot + UP * grip + v * wide) for v in (x, -x, y, -y)]
        out += [{**p, "co": (p["co"] - origin) @ R.T + foot, "no": p["no"] @ R.T} for p in pieces]
    return out


def hoist(w, T, rows, up, down):
    """rows: (hour, turn of the arm, way of the hook along it, its height, load, turn of the load); between two of them it goes straight."""
    stand = hoist_stand(T)
    sequence(w, stand, up, up + .010, down, down + .010, path=(0, 0, .9), dur=.007)
    first = hoist_arm(T, *rows[0][1:4], None, 0)
    sequence(w, first, up + .010, up + .015, 2, 2, path=(0, 0, .6), dur=.004)
    for q in w.rows[-len(first):]:
        q["end"][:], q["final"][:], q["leaves"][:] = rows[0][0], False, False
    for (t0, a0, f0, z0, load, y0), (t1, a1, f1, z1, _, y1) in zip(rows, rows[1:]):
        for old, p in zip(hoist_arm(T, a0, f0, z0, load, y0), hoist_arm(T, a1, f1, z1, load, y1)):
            w.piece(p, t0, t1, old["co"] - p["co"], dur=(t1 - t0) * .97, leaves=False)
    for p in hoist_arm(T, *rows[-1][1:4], None, 0):
        w.piece(p, rows[-1][0], down, (0, 0, 0), leaves=False)
        w.piece({**p, "co": p["co"] + UP * .6}, down, down + .005, -.6 * UP, dur=.005, leaves=False)


def swing(t0, t1, start, stop, load, y0=0.0, y1=0.0):
    """Rows of a turn of the arm from (turn, way, height) to another, in hops of 30 degrees at most: the Smiths heave it round."""
    n = max(2, math.ceil(abs(stop[0] - start[0]) / math.radians(30)))
    out = []
    for k in range(n):
        g = k / n
        out.append((t0 + (t1 - t0) * g, *(a + (b - a) * g for a, b in zip(start, stop)), load, y0 + (y1 - y0) * g))
    return out


HAULS = {}                                       # the way of everything that is moved by hand
DOME_FROM, IRON_FROM = np.array((-5.6, -5.0, .20)), np.array((5.2, -6.7, .20))
# leaves the ground, begins to turn, is over its place, lies there
LIFTS = {"dome": (.598, .608, .627, .635), "right": (.673, .686, .701, .709), "left": (.728, .741, .781, .789)}
IRON = {"right": (.632, .671), "left": (.690, .726)}  # pushed to the hoist


def haul(w, name, pieces, sled, start, points, t0, t1):
    """On its two timbers, pushed from the stock to the hoist."""
    I, path = np.eye(3), [np.array(start, float), *(np.array((*q, start[2]), float) for q in points)]
    far = np.cumsum([0, *(np.linalg.norm(b - a) for a, b in zip(path, path[1:]))])
    way = Way([(t0 + (t1 - t0) * d / far[-1], q, I) for d, q in zip(far, path)], far=99)
    way.carry(w, pieces, path[0], t1, None)
    way.carry(w, sled, path[0], t1 + .010, None)
    HAULS[name] = way


def lifted(w, S, T):
    """Dome of the turret and chimneys: made in the stock, pushed to the hoist, lifted, swung and let down."""
    stock = [p for p in S[2] if p["part"] == "stock"]
    beds = [p for p in stock if p["mat"] == "post"][:18]
    dome = next(p for p in stock if chart(p) == "dome")
    end = next(p for p in S[3] if p["part"] == "turret-dome" and chart(p) == "dome")
    foot = lambda some: np.r_[middle({"co": np.concatenate([p["co"] for p in some])})[:2], .20]  # noqa: E731
    # The dome: its rings of shingles from the ground up, four at a time.
    for p in beds[:2]:
        w.piece(p, .372, .586, (0, 0, .3), leaves=False)
    c = middle(dome)
    mids = np.array([dome["co"][list(q)].mean(0) for q in dome["faces"]])
    ring = np.minimum(((mids[:, 2] - mids[:, 2].min()) / np.ptp(mids[:, 2]) * 10).astype(int), 9)
    quarter = (np.arctan2(mids[:, 1] - c[1], mids[:, 0] - c[0]) / math.tau * 4 % 4).astype(int)
    for k in range(10):
        for e in range(4):
            if ((ring == k) & (quarter == e)).any():
                w.piece(dome, .378 + .0135 * k + .0033 * e, .586, (dome["co"] - c) * .25, use=(ring == k) & (quarter == e), dur=.008, leaves=False)
    iron = {side: [p for p in stock if p["mat"] in ("dome iron", "rusty")][4 * q:4 * q + 4] for q, side in enumerate(SIDES)}
    rows, last, at = [], None, None
    jobs = [("dome", [dome], beds[:2], [end], DOME_FROM, [DOME_FROM[:2]], (.586, .597), (3.05, 1.35, .95))]
    for side in SIDES[::-1]:  # the right one first: the arm turns less
        q = SIDES.index(side)
        done = [p for p in S[3] if p["part"] == f"chimney-{side}"]
        dark, plates = [p for p in done if p["mat"] == "black"], [p for p in done if p["mat"] != "black"]
        sled = beds[14 + 2 * q:16 + 2 * q]
        for p in sled:
            w.piece(p, .386 + .012 * q, IRON[side][0], (0, 0, .3), leaves=False)
        for i, p in enumerate(iron[side]):  # riveted together where they wait
            away = (middle(p) - foot(iron[side])) * (1, 1, 0)
            w.piece(p, .394 + .030 * q + .012 * i, IRON[side][0], away / np.linalg.norm(away) * .5, dur=.009, leaves=False)
        jobs.append((side, iron[side], sled, plates, IRON_FROM, [(8.9, -4.2), (7.0, -6.5), IRON_FROM[:2]], IRON[side], (2.75, 1.15, .52)))
        for p in dark:
            w.piece(p, LIFTS[side][3], AFTER, (0, 0, 0))
    for name, pieces, sled, done, pick, points, (t0, t1), (over, grip, wide) in jobs:
        start = foot(pieces)
        haul(w, name, pieces, sled, start, points, t0, t1)
        R, shift = fit(np.concatenate([p["co"] for p in pieces]), np.concatenate([p["co"] for p in done]))
        yaw, land = math.atan2(R[1, 0], R[0, 0]), R @ start + shift
        load = (pieces, start, over, grip, wide)
        (a, near), (b, far) = polar(pick), polar(land)
        up, away, over_it, down = LIFTS[name]
        if name == "dome":  # by the left, over the jars
            a %= math.tau
        high = max(land[2] + .45, 3.3) + over
        if at:
            rows += swing(last + .002, up, at, (a, near, pick[2] + over), None)
        rows += [(up, a, near, pick[2] + over, load, 0.0), *swing(away, over_it, (a, near, high), (b, far, high), load, 0.0, yaw), (over_it, b, far, high, load, yaw)]
        rows.append((down, b, far, land[2] + over, None, yaw))
        at = b, far, land[2] + over
        last = down
        for p in done:
            w.piece(p, down, AFTER, (0, 0, 0))
    rows.append((last + .001, *at, None, 0.0))
    hoist(w, T, rows, .574, .793)


# ---------------------------------------------------------------- the roof
RAFTERS = {"left": (.4, 2.9, 5.2, 7.5, 9.6), "right": (.4, 2.8, 5.0, 7.2, 9.4, 11.5)}
SHINGLES = (.655, .748)                          # first row at the eaves, last at the ridge


def roof(w, S, T):
    of = lambda part: [p for p in S[3] if p["part"] == part]  # noqa: E731
    count = 0
    for q, side in enumerate(SIDES):
        end = LONG[side] + .45
        # Pairs of rafters, with a ridge board, then battens over them. The first pair stands in the corner of the L.
        for i, a in enumerate(RAFTERS[side]):
            for s in (1, -1):
                foot, head = wing(side, max(a, s * 2.25), s * 2.25, slope(2.25) - .24), wing(side, a, 0, slope(0) - .30)
                w.piece(T.beam(foot, head, .16, .17), .584 + .0064 * i + .003 * q + .0015 * (s < 0), CLOSED, (0, 0, .9), dur=.008, leaves=False)
                count += 1
        w.piece(T.beam(wing(side, 0, 0, slope(0) - .22), wing(side, end - .1, 0, slope(0) - .22), .13, .20), .619 + .002 * q, CLOSED, (0, 0, .7), dur=.008, leaves=False)
        for s in (1, -1):
            for j, n in enumerate((2.30, 1.95, 1.55, 1.10, .60, .18)):
                m = s * n
                w.piece(T.plank(wing(side, max(m, -9), m, slope(n) - .10), wing(side, end - .08, m, slope(n) - .10), .15), .624 + .0044 * j + .002 * q, CLOSED, (0, 0, .7), dur=.008, leaves=False)
        w.piece(of(f"eave-log-{side}")[0], .628 + .003 * q, AFTER, -INNER[side] * .5 + UP * .3, dur=.010)
        edge, = of(f"roof-edge-{side}")
        w.piece(edge, .644 + .004 * q, AFTER, ALONG[side] * .6, dur=.010)
        for p in of(f"roof-frame-{side}"):  # dark boards under the shingles, seen from below
            w.piece(p, .652, AFTER, (0, 0, 0))
        for s, name in ((1, "roof"), (-1, "outer-roof")):
            sheet, = of(f"{name}-{side}")
            n = len(sheet["faces"])
            assert n == 112
            for k in range(n):
                col, row = divmod(k, 14)
                t = SHINGLES[0] + (SHINGLES[1] - SHINGLES[0]) * (13 - row + (col if (q + (s < 0)) % 2 else 7 - col) / 8) / 14
                up = sheet["no"][4 * k:4 * k + 4].mean(0)
                w.piece(sheet, t, AFTER, up * .5, use=np.arange(n) == k, dur=.006)
        w.piece(of(f"ridge-{side}")[0], .749 + .003 * q, AFTER, (0, 0, .5), dur=.007)
        band = of(f"band-{side}")
        for i, p in enumerate(band):
            w.piece(p, .7685 + .0022 * i, AFTER, INNER[side] * .15 + UP * .5, dur=.007)
    steps = T.ladder(wing("right", 7.6, 3.6), wing("right", 7.6, 2.62, 3.75), ALONG["right"])  # up to the roof from the yard
    sequence(w, steps, .600, .608, .776, .783, dur=.006)
    for p in of("valley-pole"):
        w.piece(p, .778, AFTER, (0, -.3, .6), dur=.010)
    return count


# ---------------------------------------------------------------- door and wares
def bring(w, name, lying, done, t0, t1, via, t_wait, end=AFTER):
    """Finished pieces from where they lie in the stock to their place. via: [(share of the time, middle, share of the turn)]."""
    a, b = np.concatenate([p["co"] for p in done]), np.concatenate([p["co"] for p in lying])
    R, _ = fit(a, b)
    ca, cb = middle({"co": a}), (R @ (middle({"co": a}) - a.mean(0))) + b.mean(0)
    keys = [(t0, cb, R), *((t0 + (t1 - t0) * s, np.array(c, float), f.between(R, np.eye(3), k)) for s, c, k in via), (t1, ca, np.eye(3))]
    way = Way(keys, far=99)
    way.carry(w, done, ca, end, done)
    HAULS[name] = way
    for p in lying:
        w.piece(p, t_wait, t0, (0, 0, .4), leaves=False)


def door(w, S):
    stock = [p for p in S[2] if p["part"] == "stock"]
    pick = lambda *mats: [p for p in stock if p["mat"] in mats]  # noqa: E731
    final = [p for p in S[3] if p["part"] in ("door", "skull")]
    dark = [p for p in final if p["mat"] == "black"]
    leaf = [p for p in final if p["mat"] != "black"]
    for p in dark:
        w.piece(p, HUNG, AFTER, (0, 0, 0))
    at = lambda n, z: wing("right", DOOR, WALL + n, z)  # noqa: E731
    bring(w, "door", pick("leaf", "bone"), leaf, .780, HUNG, [(.18, (9.4, -6.8, 1.35), .12), (.42, (6.4, -7.6, 1.45), .30), (.64, (.4, -5.2, 1.45), .62), (.86, at(1.3, 1.35), 1.0)], .470)
    tusks = pick("ivory")
    for i, name in enumerate(("tusk-left", "tusk-right")):
        done = [p for p in S[3] if p["part"] == name]
        x = -.3 + .8 * i
        bring(w, name, [tusks[i]], done, .816 + .018 * i, .866 + .018 * i, [(.12, (-3.9 + 1.4 * i, -8.0, 1.1), .1), (.45, (x - .4, -6.2, 1.2), .3), (.74, (x + .5, -2.8, 1.5), .7), (.90, middle(done[0]) + INNER["right"] * .7 + UP * .1, .96)], .440 + .014 * i)
    for i, p in enumerate(p for p in S[3] if p["part"] == "tusk-knot"):
        w.piece(p, .886 + .0014 * i, AFTER, INNER["right"] * .3, dur=.006)


def wares(w, S):
    of = lambda s, *parts: [p for p in S[s] if p["part"] in parts]  # noqa: E731
    # The cart comes backwards up the path, with four beams on it.
    cart, stock = of(3, "cart", "cart-wheels"), of(1, "stock")
    beams, slabs1 = [p for p in stock if p["mat"] == "rail"][-4:], [p for p in stock if p["mat"] == "slab"]
    c = middle({"co": np.concatenate([p["co"] for p in cart])})
    way = Way([(.004, c + np.array((-.57, -.82, 0)) * 11.5, np.eye(3)), (.046, c, np.eye(3))], far=99)
    way.carry(w, cart, c, AFTER, cart)
    way.carry(w, beams, c, .0461, None)
    for i, p in enumerate(beams):
        w.piece(p, .0461, .468 - .004 * i, (0, 0, 0), leaves=False)
        w.piece({**p, "co": p["co"] + UP * .4}, .468 - .004 * i, .474 - .004 * i, -.4 * UP, dur=.006, leaves=False)
    HAULS["cart"] = way
    # Slabs: eight in the stock, three laid before stage 2, five after the door is hung.
    slabs2, laid, done = [p for p in of(2, "stock") if p["mat"] == "slab"], of(2, "slabs-laid"), of(3, "slabs")
    assert len(slabs1) == len(done) == 8 and len(slabs2) == 5 and len(laid) == 3
    for i in range(8):
        late = i < 5
        t = .896 + .008 * (4 - i) if late else .438 + .012 * (7 - i)
        q = middle(done[i])
        lying = slabs2[i] if late else slabs1[i]
        over = [(.15, middle(lying) + UP * .8, .1), (.55, (np.array((4.6, -8.2, 1.0)) + q * (0, 0, 1)), .6), (.85, q + UP * .7, 1.0)]
        bring(w, f"slab-{i}", [lying], [done[i]], t, t + .036, over, .528 if late else .052 + .002 * i)
        if late:
            if i < 4:
                w.piece(slabs1[i], .052 + .002 * i, .528, (0, 0, .4), leaves=False)
            else:
                w.piece(slabs1[i], .052 + .002 * i, .516, (0, 0, .4), leaves=False)
                w.piece(slabs2[i], .516, .528, middle(slabs1[i]) - middle(slabs2[i]) + UP * .01, dur=.010, leaves=False)
    # The copies of `bring` that wait would come from above at .528: they stand there already.
    for i, p in enumerate(of(3, "jars")):
        w.piece(p, .168 + .006 * i, AFTER, (0, 0, .4))
    fence = of(3, "fence")
    for i, p in enumerate(fence[:4]):
        w.piece(p, .474 + .004 * i, AFTER, r.rise(p) * .98, dur=.010)
    for i, p in enumerate(fence[4:]):
        w.piece(p, .490 + .003 * i, AFTER, (0, 0, .4), dur=.008)
    pole, *pegs = of(3, "awning-pole")
    w.piece(pole, .496, AFTER, r.rise(pole) * .98, dur=.010)
    for p in of(3, "awning"):
        w.piece(p, .507, AFTER, (middle(p) * (1, 1, 0) - p["co"] * (1, 1, 0)) * .8 + UP * .3, dur=.012)
    for i, p in enumerate(pegs):
        w.piece(p, .518 + .002 * i, AFTER, (0, 0, .2), dur=.006)
    for i in range(3):
        for p in of(3, f"cask-{i}"):
            w.piece(p, .930 + .009 * i, AFTER, (0, 0, .6), dur=.010)
    post = of(3, "banner-post")
    w.piece(post[0], .926, AFTER, r.rise(post[0]) * .98, dur=.014)
    for i, p in enumerate(post[1:]):
        w.piece(p, .940 + .002 * i, AFTER, (0, 0, .4), dur=.007)
    flags = of(3, "banner")
    top = max(p["co"][:, 2].max() for p in flags)
    for p in flags:
        w.piece(p, .952, AFTER, (top - p["co"]) * (0, 0, .97) if chart(p) == "flag" else (0, 0, .4), dur=.014)


# ---------------------------------------------------------------- the site: comes and goes
class Timber(r.Timber):
    def __init__(self, data):
        S = data["stages"][2]
        works, stock = ([p for p in S if p["part"] == q] for q in ("works", "stock"))
        self.pole_, self.rope, self.thin = works[0], works[1], works[27]
        self.plank_, self.rung = works[22], works[29]
        self.beam_ = next(p for p in stock if p["mat"] == "post")
        self.string_ = next(p for p in S if p["part"] == "crane" and p["mat"] == "rope" and chart(p) == "pole")

    def beam(self, a, b, wide=.18, thick=.18, up=UP):
        return self.lay(self.beam_, a, b, up, wide, thick)

    def string(self, a, b):
        return self.lay(self.string_, a, b, UP, .05, .05)


OUT = .50 * FIT                                  # the trestles are pushed out by it: the eaves need the place


def site(w, S):
    one, two = ([p for p in S[s] if p["part"] == "works"] for s in (1, 2))
    assert len(one) == 89 and len(two) == 159
    sequence(w, one[:12], .200, .216, .398, .410)          # gangways inside the wings
    sequence(w, one[12:24], .208, .224, .402, .414)
    sequence(w, one[24:29], .255, .266, .325, .333)        # ramp of planks, where the door will be
    sequence(w, two[96:129], .321, .342, .574, .590, path=(0, 0, .5))  # centring of the door
    for side, frame, ladder, planks, late in (("left", two[:27], two[27:43], two[43:48], 0), ("right", two[48:75], two[75:91], two[91:96], .004)):
        sequence(w, frame, .440 + late, .470 + late, 2, 2, leaves=False)
        sequence(w, ladder, .474 + late, .484 + late, 2, 2, leaves=False)
        push = -INNER[side] * OUT
        for q in w.rows[-43:]:
            q["end"][:], q["final"][:] = .582 + late, False
        n = 43
        for i, p in enumerate([*frame, *ladder]):  # taken down from the top, the ladder first
            w.piece(p, .582 + late, .800 + late - .022 * i / n, -push, lambda c, push=push: c + push, dur=.010, leaves=False)
        sequence(w, planks, .530, .542, .5725, .580)
    sequence(w, two[129:144], .515, .526, .574, .584)      # ladders in the yard
    sequence(w, two[144:], .518, .529, .572, .582)
    r.crane_pieces(w, [p for p in S[1] if p["group"] == "crane"], .022, .806, LAST - .008, LAST + CYCLE - .012)
    stock(w, S)


def stock(w, S):
    one, two = ([p for p in S[s] if p["part"] == "stock"] for s in (1, 2))
    flat = lambda p: r.rise(p) * .97  # noqa: E731
    heap, trough, rest = one[0], one[1:7], one[7:]
    blocks, u1, rails, u2, boards, u3, short, u4 = rest[:20], rest[20:22], rest[22:30], rest[30:32], rest[32:47], rest[47:49], rest[49:55], rest[55:57]
    assert {p["mat"] for p in blocks} == {"cream"} and {p["mat"] for p in rails + short} == {"rail"} and {p["mat"] for p in boards} == {"cap"} and {p["mat"] for p in u1 + u2 + u3 + u4} == {"post"}
    w.piece(heap, .012, .846, flat(heap), dur=.04)
    for i, p in enumerate(trough):
        w.piece(p, .024 + .001 * i, .826 - .001 * i, (0, 0, .4) if i < 5 else flat(p))
    for some, a, b, e0, e1 in ((u1, .020, .021, .402, .403), (blocks, .024, .046, .342, .398), (u2, .016, .017, .466, .467), (rails, .020, .034, .440, .462),
                               (u3, .016, .017, .434, .435), (boards, .020, .044, .360, .430), (u4, .030, .031, .428, .429), (short, .034, .046, .400, .424)):
        sequence(w, some, a, b, e0, e1, path=(0, 0, .4))
    beds = [p for p in two if p["mat"] == "post"]
    assert len(beds) == 24
    sequence(w, beds[2:4], .430, .432, .858, .860, path=(0, 0, .3))    # under the tusks
    sequence(w, beds[4:14], .452, .466, .826, .838, path=(0, 0, .3))   # bench of the door
    rafters, blue, stacks = ([p for p in two if p["mat"] == m] for m in ("rail", "paint", "shingle"))
    stacks = [p for p in stacks if chart(p) == "stack"]
    assert (len(rafters), len(blue), len(stacks)) == (12, 3, 12)
    for some, a, b, e0, e1 in ((beds[18:20], .468, .469, .628, .630), (rafters, .472, .494, .582, .624), (beds[20:22], .490, .491, .776, .777), (blue, .494, .502, .764, .774),
                               (beds[22:24], .500, .501, .752, .753), (stacks, .504, .526, .660, .748)):
        sequence(w, some, a, b, e0, e1, path=(0, 0, .35))
    # The last load of the crane: a bundle of shingles.
    p, u = stacks[0], stacks[1]["co"].mean(0) - stacks[0]["co"].mean(0)
    for i in range(6):
        to = r.Crane.HOOK + UP * (r.Crane.LOAD + .30 + .37 * (i // 4)) + np.array((.34 * (i % 2) - .17, .42 * (i // 2 % 2) - .21, 0))
        w.piece(p, LAST - .010 + .0015 * i, LAST + .60 * CYCLE + .001 * i, (0, 0, .3), lambda c, to=to: c - middle(p) + to, kind=KINDS["load"], dur=.004)


def everything(path):
    data = pickle.load(open(path, "rb"))
    S = data["stages"]
    w, T = Works(), Timber(data)
    # What the approved models leave out of the site lies on the ground or against its neighbour: nobody sees it.
    for s in (1, 2):
        works = [p for p in S[s] if p["part"] == "works"]
        still = {id(p) for p in ([p for p in works[:29]] if s == 1 else works)}
        S[s] = [only(p, p["seen"]) if p["seen"].any() and (p["group"] == "crane" or id(p) in still or p["part"] == "stock" and p["mat"] in ("post", "cap", "cream")) and chart(p) in ("bar", "brick") else p for p in S[s]]
    HAULS.clear()
    walls(w, data)
    pillars(w, S)
    details(w, S)
    lifted(w, S, T)
    roof(w, S, T)
    door(w, S)
    wares(w, S)
    site(w, S)
    return w.close()


if __name__ == "__main__":
    import sys
    w = everything(sys.argv[1])
    tri = w.size - 2
    print("faces", len(w.size), "triangles", tri.sum(), "final", tri[w.final].sum(), "| most at once", sorted(((int(tri[w.there(p)].sum()), round(p, 3)) for p in np.linspace(0, 1, 401)), reverse=True)[:8])
    print(" ".join(f"{p:.2f}:{int(tri[w.there(p)].sum())}" for p in np.linspace(0, 1, 51)))
