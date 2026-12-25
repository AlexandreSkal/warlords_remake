"""The Gold Mine coming back by itself (T359): every piece and its way. Plain numpy, no Blender.

One number drives everything: progress p, 0 (empty ground) to 1 (finished). Stage 1, the ruin, is p = 0.30 and stage 2,
half restored, is p = 0.56: the approved stages, piece by piece. Nothing remembers the past, so it can stop at any
moment or run backwards. There are no builders, scaffolding or crane: the earth gives the timber back, broken posts
close again, and every piece finds its place. Before 0.30 the ruin itself comes out of the ground.

    back = Return("pieces.npz")     pieces.npz: make_mine.py <textures> <out> pieces
    co = back.at(p)                 all corners at that progress; what is away lies DEEP under the ground

A part is rigid: middle, turn (quaternion) and size. `segs` are its ways: from one place to another in a span of p on
a cubic curve that leaves along one arrow and arrives along another. Only the earth of the heap changes shape.
"""
import math
import re

import numpy as np

STAGES = {1: .30, 2: .56}
DEEP = 50.0
AX, DECK, AXLE = -.12, 4.05, 5.90             # sizes of build_mine.py
ROPE, LOW, REEL = 3.28, .70, .50              # rope of the finished mine, how much deeper the bucket is caught, radius on the coil
LOWER, PULL = (.888, .924), (.930, .966)      # the rope goes down to the bucket, and lifts it
HEAP = ((.015, .24), (.315, .545), (.58, .975))  # the earth grows to the ruin's, the half restored and the finished heap
BED = .50                                     # floor of a cart
SPLIT = {"heap", "gold", "flow", "debris"}    # loose stones: each one is a part
SPUN = {"drum-f", "drum-b", "coil", "axle"}


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- turns (w, x, y, z)
def q_mul(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    w, x, y, z = np.moveaxis(a, -1, 0)
    W, X, Y, Z = np.moveaxis(b, -1, 0)
    return np.stack([w * W - x * X - y * Y - z * Z, w * X + x * W + y * Z - z * Y, w * Y - x * Z + y * W + z * X, w * Z + x * Y - y * X + z * W], -1)


def q_axis(axis, a):
    v = np.asarray(axis, float) / np.linalg.norm(axis)
    return np.r_[math.cos(a / 2), v * math.sin(a / 2)]


def q_of(m):
    """Quaternion of a turning matrix."""
    k = np.array([[m[0, 0] - m[1, 1] - m[2, 2], 0, 0, 0], [m[0, 1] + m[1, 0], m[1, 1] - m[0, 0] - m[2, 2], 0, 0],
                  [m[0, 2] + m[2, 0], m[1, 2] + m[2, 1], m[2, 2] - m[0, 0] - m[1, 1], 0],
                  [m[2, 1] - m[1, 2], m[0, 2] - m[2, 0], m[1, 0] - m[0, 1], m[0, 0] + m[1, 1] + m[2, 2]]]) / 3
    w, v = np.linalg.eigh(k)
    x, y, z, r = v[:, -1]
    return np.array([r, x, y, z]) * (1 if r >= 0 else -1)


def q_turn(q, v):
    u, w = q[..., 1:], q[..., :1]
    t = 2 * np.cross(u, v)
    return v + w * t + np.cross(u, t)


def slerp(a, b, k):
    d = (a * b).sum(-1, keepdims=True)
    b, d = np.where(d < 0, -b, b), np.minimum(abs(d), 1)
    t = np.arccos(d)
    s = np.sin(t)
    near = s < 1e-5
    s = np.where(near, 1, s)
    k = k[:, None]
    q = np.where(near, a * (1 - k) + b * k, (np.sin((1 - k) * t) * a + np.sin(k * t) * b) / s)
    return q / np.linalg.norm(q, axis=-1, keepdims=True)


UNIT = np.array([1.0, 0, 0, 0])


class Part:
    """One rigid piece: rows of points it owns, its middle in the finished mine, its ways and hours."""

    def __init__(self, name, co, pivot=None, stage=3):
        self.name, self.co, self.stage = name, co, stage
        self.pivot = co.mean(0) if pivot is None else np.asarray(pivot, float)
        self.segs, self.start, self.end = [], 0.0, 2.0
        self.gap = (3.0, 3.0)  # away under the ground between these hours
        self.grow = self.fade = None  # (from, how long): a stone that swells out of the earth or goes into it

    def go(self, t0, t1, a, b, leave=(0, 0, 0), arrive=(0, 0, 0), even=False):
        """From place a to place b (middle, turn, size); `even` keeps one speed, as a thrown clod does."""
        a, b = [(np.asarray(c, float), np.asarray(q, float), np.broadcast_to(np.asarray(s, float), 3)) for c, q, s in (a, b)]
        self.segs.append((t0, t1, *a, *b, a[0] + leave, b[0] + arrive, float(even)))
        return self


# ---------------------------------------------------------------- hours: name, start, length, arrow of arrival (out, up), later for each number in the name
RISE = [  # the ruin comes out of the ground
    ("feet|patch", .010, .085), ("shaft", .025, .07), ("post-fr", .010, .085), ("post-..", .030, .09), ("sill", .055, .06), ("floor-", .070, .06),
    ("low-", .100, .06), ("strut-|post-..-top", .115, .075), ("rim-b", .135, .07), ("gate-b", .120, .10), ("deck-l|rim-l|joist-l|top-l", .165, .10),
    ("trough|prop", .095, .08), ("cart", .130, .08), ("bucket", .160, .06), ("rim-r", .175, .06), ("drum-b", .165, .085), ("drum-f", .185, .09), ("axle|coil", .200, .075), ("keg", .205, .05), ("deck-r", .225, .05)]
WAY = {
    2: [("floor-", .325, .050, 0, 1.2, .003), ("keg1", .335, .045, 0, .8, 0), ("keg3", .355, .045, 0, .8, 0), ("keg", .345, .045, 0, .8, 0),
        ("drum-b", .322, .058, 0, 0, 0), ("axle|coil", .358, .052, 0, 0, 0), ("drum-f", .392, .052, 0, 0, 0), ("cart", .318, .052, 0, .7, 0), ("bucket", .372, .045, 0, 1.0, 0),
        ("prop", .392, .046, -.6, .9, 0), ("trough", .432, .055, 0, 1.3, 0), ("low-", .392, .048, 1.2, .6, .004), ("xf1", .392, .05, 1.6, .2, 0), ("xf2", .408, .05, 1.6, .2, 0),
        ("xb", .400, .05, 1.6, .2, 0), ("strut-", .412, .046, 1.2, .2, 0), ("rim-", .424, .050, .8, 1.0, 0), ("joist-", .440, .046, 0, 1.2, 0), ("deck-", .452, .046, .3, 1.5, .0035),
        ("gate-f-beam", .455, .055, 0, .8, 0), ("gate-.-postl", .478, .042, 0, 1.8, 0), ("gate-.-postr", .486, .042, 0, 1.8, 0), ("gate-b-beam", .507, .042, 0, 2.2, 0), ("top-", .498, .040, .8, 1.2, .005)],
    3: [("low-", .572, .045, 1.2, .6, .006), ("xb2", .585, .050, 1.6, .2, 0), ("deck-l", .600, .042, .4, 1.6, .012), ("deck-r", .604, .042, .4, 1.6, .009),
        ("top-l2", .655, .042, .8, 1.2, .006), ("gate-f-beam", .785, .055, 0, 0, 0), ("top-r", .815, .042, .9, 1.1, .008), ("top-f", .838, .042, 1.1, .9, .006)]}


def when(table, name):
    row = next(r for r in table if re.match(r[0], name))
    digits = re.findall(r"\d+", name)
    return (row[1] + row[5] * int(digits[-1]) if len(row) > 5 and digits else row[1]), row


def outwards(c):
    """Away from the tower, straight off the nearest side."""
    x, y = c[0], c[1]
    return np.array([math.copysign(1, x), 0, 0]) if abs(x) > abs(y) else np.array([0, math.copysign(1, y), 0])


class Return:
    """The mine of level 1. coming_back_level.py (T407) changes the sizes, hours and ways named here."""
    SECONDS = 24  # of the film
    AXLE, ROPE, SPLIT, RISE, WAY = AXLE, ROPE, SPLIT, RISE, WAY
    LOWER, PULL = LOWER, PULL
    SEAT = {"post-fr": .362, "post-br": .372, "post-bl": .380, "post-fl": .388}  # when a broken post closes
    TOGETHER = [("deck-l|rim-l|joist-l|top-l", 4.6)]  # what leans as one piece in the ruin comes up as one, from so deep
    FREE = [(-2.75, -2.25, 3.2, 4.1), (-1.25, -.25, 3.2, 4.1), (.35, 2.55, 3.2, 4.1)]  # clear ground: angles between them, and how far out
    CHUTE = (-1.62, DECK + .62), (-3.52, DECK + .10), 1.1  # the trough from, to, and how far the earth falls
    LEAN = 6, 13, .15  # a piece that rises leans so many degrees at first, and starts so much deeper than it is high
    SPOOL = (3.05, -.85, 0)  # the coil in the ruin

    def __init__(self, path):
        d = np.load(path)
        self.rnd = np.random.default_rng(359)
        cut = lambda a, n: np.split(a, np.cumsum(n)[:-1])
        co, face_sizes = cut(d["co"], d["verts"]), cut(d["sizes"], d["faces"])
        loops = [int(s.sum()) for s in face_sizes]
        corner, uv = cut(d["corner"], loops), cut(d["uv"], loops)
        units = {}  # (group, key) -> stage -> its rows
        for i in range(len(co)):
            units.setdefault((str(d["group"][i]), str(d["key"][i])), {}).setdefault(int(d["stage"][i]), []).append(i)
        self.parts, self.bits, self.holes = [], [], []
        self.d, self.raw = d, (co, face_sizes, corner, uv)
        groups = {}
        for (g, key), rows in units.items():
            if g in self.SPLIT or g == "line":
                continue
            groups.setdefault(g, []).append((key, rows))
        self.places = {}  # group -> stage -> matrix
        for g, items in groups.items():
            self.places[g] = {s: d["matrix"][i[0]] for _, rows in items for s, i in rows.items()}
        for g, items in groups.items():
            self.solid(g, items)
        self.earth()
        self.gold()
        self.flow()
        self.debris()
        self.ropes()
        self.clods()
        self.close()

    # -------------------------------------------------------- building the list
    def mesh(self, part, i, rows=None, co=None):
        """Faces of unit i belong to the part; `rows` when it is one stone of many: its first and last point."""
        pts, sizes, corner, uv = (a[i] for a in self.raw)
        if rows is None:
            rows = 0, len(pts)
        ends = np.cumsum(sizes)
        first = np.minimum.reduceat(corner, ends - sizes)
        use = (first >= rows[0]) & (first < rows[1])
        loop = np.repeat(use, sizes)
        self.bits.append((part, (pts if co is None else co)[rows[0]:rows[1]], sizes[use], corner[loop] - rows[0], uv[loop], bool(self.d["team"][i])))
        return part

    def new(self, *a, **kw):
        p = Part(*a, **kw)
        self.parts.append(p)
        return p

    def solid(self, g, items):
        where = self.places[g]
        rows = [(r.get(3) or r.get(2) or r[1])[0] for _, r in items]
        all_ = np.concatenate([self.raw[0][i] for i in rows])
        spun = g in SPUN
        pivot = (AX, all_[:, 1].mean() if g != "axle" else 0, self.AXLE) if spun else (all_.min(0) + all_.max(0)) / 2
        whole = 3 in where
        torn = re.match(r"post-..$", g)  # the stump of the ruin and the whole post are two shapes
        part = self.new(g, all_, pivot, 3 if whole else 1)
        for i in rows:
            self.mesh(part, i)
        back = q_axis((0, 1, 0), self.ROPE / REEL) if spun else UNIT  # taken out of its turn: spin(p) puts it back

        def place(s):
            m = where[s]
            return m[:3, :3] @ part.pivot + m[:3, 3], q_mul(q_of(m[:3, :3]), back if s < 3 else UNIT), 1.0
        if torn:
            stump = self.new(g + "-stump", self.raw[0][items[0][1][1][0]])
            self.mesh(stump, items[0][1][1][0])
            self.rise(stump, (stump.pivot, UNIT, 1.0), g)
            stump.end = part.start = self.SEAT[g]
            part.go(part.start, part.start, place(3), place(3))
            return
        if g.endswith("-top"):  # it finds its stump and the post is whole again
            t1 = self.SEAT[g[:-4]]
            self.rise(part, place(1), g)
            m = np.array(part.pivot)
            lean = np.array([-m[0], -m[1], 8.0]) / 8
            part.go(t1 - .052, t1, place(1), (part.pivot, UNIT, 1.0), (0, 0, 2.2), lean * 1.8)
            part.end = t1
            return
        if 1 in where:
            self.rise(part, place(1), g)
        for s in (2, 3):
            here, before = s in where, s - 1 in where
            if here and before:
                if np.allclose(where[s], where[s - 1], atol=1e-6) and not spun:
                    continue
                self.travel(part, g, s, place(s - 1), place(s))
            elif here:
                t0, row = when(self.WAY[s], g)
                a = self.buried(part, place(s))
                if part.segs:
                    part.gap = part.segs[-1][1], t0
                else:
                    part.start = t0
                self.move(part, t0, row, a, place(s), (0, 0, 2.6 + .35 * place(s)[0][2]))
            elif before:  # it goes back into the ground and comes again later
                self.sink(part, place(s - 1))

    def sink(self, part, a):
        t0 = STAGES[1] + .02 + .02 * self.rnd.random()
        part.go(t0, t0 + .06, a, (a[0] * (1, 1, 0) - (0, 0, 1.6), a[1], 1.0))

    def rise(self, part, b, g):
        t0, row = when(self.RISE, g)
        deep = next((far for names, far in self.TOGETHER if re.match(names, g)), None)
        together = deep is not None
        if deep is None:
            w = q_turn(b[1][None], part.co - part.pivot)
            if g in SPUN:  # b still carries the turn of the reel
                w = q_turn(q_mul(b[1], q_axis((0, 1, 0), -self.ROPE / REEL))[None], part.co - part.pivot)
            deep = b[0][2] + w[:, 2].max() + self.LEAN[2]
        still = together or re.match("feet|shaft|sill|floor|patch|post-..$", g) or g in SPUN
        lean = 0 if still else math.radians(self.rnd.uniform(*self.LEAN[:2]))
        a = self.rnd.uniform(0, 2 * math.pi)
        part.start = t0
        part.go(t0, t0 + row[2], (b[0] - (0, 0, deep), q_mul(q_axis((math.cos(a), math.sin(a), 0), lean), b[1]), 1.0), b)

    def buried(self, part, b):
        """A place in the ground beside the tower, on the side where the piece belongs, clear of cart, heap and spool."""
        c = b[0]
        a = math.atan2(c[1], c[0]) + self.rnd.uniform(-.5, .5)
        if not any(lo <= a <= hi for lo, hi, _, _ in self.FREE):
            a = min((q for f in self.FREE for q in f[:2]), key=lambda q: abs((q - a + math.pi) % (2 * math.pi) - math.pi)) + self.rnd.uniform(-.05, .05)
        r = self.rnd.uniform(*min(self.FREE, key=lambda f: max(f[0] - a, a - f[1]))[2:])
        co = part.co - part.pivot
        _, _, axes = np.linalg.svd(co - co.mean(0), full_matrices=False)  # longest side first
        axes[2] = np.cross(axes[0], axes[1])
        yaw = a + math.pi / 2 + self.rnd.uniform(-.5, .5)
        lie = np.array([[math.cos(yaw), -math.sin(yaw), 0], [math.sin(yaw), math.cos(yaw), 0], [0, 0, 1]]) @ axes
        q = q_mul(q_axis((-math.sin(yaw), math.cos(yaw), 0), self.rnd.uniform(-.35, .35)), q_of(lie))
        high = q_turn(q[None], co)[:, 2].max()
        self.holes.append((r * math.cos(a), r * math.sin(a), part))
        return np.array([r * math.cos(a), r * math.sin(a), -high - .12]), q, 1.0

    def move(self, part, t0, row, a, b, leave):
        out = outwards(b[0]) * row[3] if row[3] >= 0 else np.array([row[3], 0, 0])
        part.go(t0, t0 + row[2], a, b, leave, out + (0, 0, row[4]))

    def travel(self, part, g, s, a, b):
        """Its way from stage to stage, when it is there in both."""
        up = lambda z: np.array([0, 0, z])
        if s == 3 and g in SPUN:
            if g == "axle":  # left behind by drums and coil it drops, then slides through frames and hubs from the front
                low = a[0] - up(a[0][2] - .16)
                front = b[0] + (0, -4.1, 0)
                part.go(.768, .782, a, (low, a[1], 1), even=False)
                part.go(.800, .858, (low, a[1], 1), (front, b[1], 1), (1.5, -6.0, .8), (.8, -2.5, -1.0))
                part.go(.860, .900, (front, b[1], 1), b)
            else:
                t0, slide, length = {"drum-f": (.652, 2.8, .078), "coil": (.690, 3.4, .076), "drum-b": (.722, 4.4, .078)}[g]
                part.go(t0, t0 + length, a, b, (.8, -slide, 5.0), up(3.4))
            return
        if s == 3 and g == "bucket":
            low = b[0] - up(LOW)
            part.go(.838, .882, a, (low, b[1], 1), up(1.6), up(1.8))
            part.go(*self.PULL, (low, b[1], 1), b)
            return
        t0, row = when(self.WAY[s], g)
        if s == 3 and g == "gate-f-beam":  # round the right side, clear of the drums
            part.go(t0, t0 + row[2], a, b, (6.5, 0, 5.5), (2.5, -2.5, 2.6))
        elif g in SPUN:  # drum, axle with its coil, drum: threaded from the front
            part.go(t0, t0 + row[2], a, b, up(3.0) + ((1.5, 1.0, 0) if g == "drum-b" else 0), (.6, 0, 1.2) if g == "drum-b" else (0, -4.2, .2))
        else:
            self.move(part, t0, row, a, b, up(1.6 + .35 * abs(b[0][2] - a[0][2])))

    def stones(self, group, key, stage):
        """The loose stones of a unit: rows of points and middles, in the world."""
        i = next(i for i in range(len(self.raw[0])) if self.d["stage"][i] == stage and self.d["group"][i] == group and self.d["key"][i] == (key if isinstance(key, str) else f"{group}.{key}"))
        n = {8: 6, 20: 12}[int(self.d["stones"][i])]
        m = self.d["matrix"][i]
        co = self.raw[0][i] @ m[:3, :3].T + m[:3, 3]
        rows = [(k, k + n) for k in range(0, len(co), n)]
        return i, co, rows, np.array([co[a:b].mean(0) for a, b in rows])

    def stone(self, i, co, rows, c, stage, name):
        part = self.new(name, co[rows[0]:rows[1]], c, stage)
        return self.mesh(part, i, rows, co)

    def earth(self):
        """The heap: one skin that changes shape, and its stones, which ride on it. Stones differ a little from stage
        to stage; each gives way to the one that takes its place at a moment of its own."""
        rows = {s: next(i for i in range(len(self.raw[0])) if self.d["stage"][i] == s and self.d["key"][i] == "heap.0") for s in (1, 2, 3)}
        skin = {s: self.raw[0][i] for s, i in rows.items()}
        mid = skin[1][0] * (1, 1, 0)
        flat = lambda co: np.stack([mid[0] + (co[:, 0] - mid[0]) * .3, mid[1] + (co[:, 1] - mid[1]) * .3, co[:, 2] * .02 - .25], 1)
        self.skin = [flat(skin[1]), skin[1], skin[2], skin[3]]
        self.skin_part = self.new("heap", skin[3], (0, 0, 0))
        self.skin_part.start = HEAP[0][0]
        self.mesh(self.skin_part, rows[3])
        for key in (1, 2):
            sets = {s: self.stones("heap", key, s) for s in (1, 2, 3)}
            swap = {s: self.rnd.uniform(HEAP[s - 1][0] + .02, HEAP[s - 1][1] - .02, len(sets[1][2])) for s in (2, 3)}
            for s, (i, co, cuts, c) in sets.items():
                for n, cut in enumerate(cuts):
                    part = self.stone(i, co, cut, c[n], s, "heap stone")
                    at = lambda q: (sets[q][3][n], UNIT, 1)
                    if s == 1:
                        part.start = HEAP[0][0]
                        part.go(*HEAP[0], (flat(c[n][None])[0], UNIT, 1), at(1))
                    else:
                        part.start = swap[s][n]
                        part.grow = part.start, .010
                        part.go(*HEAP[s - 1], at(s - 1), at(s))
                    if s < 3:
                        part.go(*HEAP[s], at(s), at(s + 1))
                        part.fade = swap[s + 1][n], .010
                        part.end = sum(part.fade)

    def gold(self):
        """Nuggets on the ground jump into the cart; the gold in it rises."""
        self.nuggets([(self.stones("gold", 1, 2)[3], lambda c: True)])
        self.fill("gold", "gold.0", "gold.1", .895, .975)

    def nuggets(self, carts, lag=.005):
        """carts: middles of the gold that ends in it, and which nuggets jump there."""
        i1, co1, cuts1, c1 = self.stones("gold", 0, 1)
        up = np.array([0, 0, 1.0])
        for n, cut in enumerate(cuts1):
            part = self.stone(i1, co1, cut, c1[n], 1, "gold nugget")
            t0, t = .235 + .004 * n * lag / .005, .378 + lag * n
            two = next(mid for mid, its in carts if its(c1[n]))
            part.start = t0
            part.go(t0, t0 + .025, (c1[n] - up * .3, q_axis((1, .3, 0), 3), 1), (c1[n], UNIT, 1), up * 1.2, up * .8, True)
            goal = two[(n * 7) % len(two)] * (1, 1, 0) + up * (BED + .06)
            part.go(t, t + .032, (c1[n], UNIT, 1), (goal, q_axis((.4, 1, 0), 4), 1), up * 2.4, up * 2.0, True)
            part.fade, part.end = (.445, .02), .465

    def fill(self, group, box, pile, t0, t1):
        """The gold in a cart: half full in stage 2 if it is there, full between t0 and t1."""
        boxes = {s: next((i for i in range(len(self.raw[0])) if self.d["stage"][i] == s and self.d["group"][i] == group and self.d["key"][i] == box), None) for s in (2, 3)}
        half = boxes[2] is not None
        m = self.d["matrix"][boxes[3]]
        co = self.raw[0][boxes[3]]
        pivot = np.array([0, 0, BED])
        part = self.new("gold", co, pivot)
        self.mesh(part, boxes[3])
        c, q = m[:3, :3] @ pivot + m[:3, 3], q_of(m[:3, :3])
        first = .425 if half else t0
        part.start, part.grow = first, (first, .03)
        full = (self.raw[0][boxes[2]][:, 2].max() - BED) / (co[:, 2].max() - BED) if half else .04
        if half:
            part.go(.425, .515, (c, q, (1, 1, .04)), (c, q, (1, 1, full)))
        part.go(t0, t1, (c, q, (1, 1, full)), (c, q, 1))
        base = lambda p: p * (1, 1, .12) + np.array([0, 0, 1.0]) * BED * .88
        three = self.stones(group, pile, 3)
        if not half:
            i, co, cuts, mid = three
            for n, cut in enumerate(cuts):
                part = self.stone(i, co, cut, mid[n], 3, "gold nugget")
                part.start, part.grow = t0, (t0, .03)
                part.go(t0, t1, (base(mid[n]), UNIT, 1), (mid[n], UNIT, 1))
            return
        two = self.stones(group, pile, 2)
        for (i, co, cuts, mid), s in ((two, 2), (three, 3)):
            for n, cut in enumerate(cuts):
                part = self.stone(i, co, cut, mid[n], s, "gold nugget")
                other = (three if s == 2 else two)[3]
                k = int(np.argmin(np.linalg.norm((other - mid[n])[:, :2], axis=1)))
                swap = lambda k: t0 + .010 + .06 * ((k * 7) % len(cuts)) / len(cuts)
                if s == 2:
                    part.start, part.grow = .425, (.425, .03)
                    part.go(.425, .515, (base(mid[n]), UNIT, 1), (mid[n], UNIT, 1))
                    part.go(t0, t1, (mid[n], UNIT, 1), (other[k], UNIT, 1))
                    part.fade, part.end = (swap(k), .010), swap(k) + .010
                else:
                    part.start, part.grow = swap(n), (swap(n), .010)
                    part.go(t0, t1, (other[k], UNIT, 1), (mid[n], UNIT, 1))

    def flow(self):
        """Earth runs down the trough and falls on the heap, last of all."""
        (hx, hz), (ex, ez), fall = self.CHUTE
        head, end = np.array([hx, 0, hz]), np.array([ex, 0, ez])
        for key in (0, 1):
            i, co, cuts, c = self.stones("flow", key, 3)
            far = np.clip((c[:, 0] - head[0]) / (end[0] - head[0]), 0, 1) if key == 0 else np.clip((end[2] - c[:, 2]) / fall, 0, 1)
            for n, cut in enumerate(cuts):
                part = self.stone(i, co, cut, c[n], 3, "earth")
                t0 = .934 + (.020 * far[n] if key == 0 else .022 + .012 * far[n]) + self.rnd.uniform(0, .006)
                a = np.array([max(c[n][0], head[0] + .1) if key == 0 and far[n] < .3 else c[n][0] + (.55 if key == 0 else .15), c[n][1], c[n][2] + (.15 if key == 0 else .10 + .5 * far[n])])
                part.start, part.grow = t0, (t0, .004)
                part.go(t0, t0 + .012, (a, UNIT, 1), (c[n], UNIT, 1), even=True)

    def throw(self, part, t0, c, reach=.9, high=1.1, long=.028):
        """Out of the ground in a bow, to lie at c."""
        a = c + np.array([*(self.rnd.normal(0, reach, 2) - .25 * c[:2]), 0])
        part.start = t0
        turn = q_axis(self.rnd.normal(size=3), self.rnd.uniform(1.5, 3))
        high *= self.rnd.uniform(.6, 1.4)
        part.go(t0, t0 + long, ((a[0], a[1], -.18), turn, 1), (c, UNIT, 1), (0, 0, high), (0, 0, high), True)

    def debris(self):
        """Clods and splinters: thrown out when the ruin comes, taken back by the ground later."""
        for s, (lo, hi), (out0, out1) in ((1, (.03, .262), (.315, .520)), (2, (.34, .52), (.590, .930))):
            i, co, cuts, c = self.stones("debris", 0, s)
            loose = [self.stone(i, co, cut, c[n], s, "clod") for n, cut in enumerate(cuts)]
            for i in range(len(self.raw[0])):
                if self.d["stage"][i] == s and self.d["group"][i] == "debris" and "beam" in str(self.d["key"][i]):
                    part = self.new("splinter", self.raw[0][i], stage=s)
                    loose.append(self.mesh(part, i))
            for part in loose:
                self.throw(part, self.rnd.uniform(lo, hi), part.pivot)
                t = self.rnd.uniform(out0, out1)
                part.go(t, t + .03, (part.pivot, UNIT, 1), (part.pivot - (0, 0, .4), UNIT, 1))
                part.end = t + .03

    def ropes(self):
        """The rope on the ground is drawn in to the coil, ring by ring; the new one runs down from the coil."""
        i = next(i for i in range(len(self.raw[0])) if self.d["group"][i] == "line" and self.d["stage"][i] == 1)
        co = self.raw[0][i]
        rings = co.reshape(-1, 4, 3)
        mid = rings.mean(1)
        if np.linalg.norm(mid[0] - self.SPOOL) > np.linalg.norm(mid[-1] - self.SPOOL):
            order = range(len(mid) - 1, -1, -1)
        else:
            order = range(len(mid))
        order = list(order)
        long = np.r_[0, np.cumsum(np.linalg.norm(np.diff(mid[order], axis=0), axis=1))]
        t0, t1 = .306, .352
        owners = {}
        for n, k in enumerate(order):
            part = self.new("rope end", rings[k], stage=1)
            part.start, part.end, part.fade = .245, t1, (t1 - .006, .006)
            part.go(.245, .285, (mid[k] - (0, 0, .35), UNIT, 1), (mid[k], UNIT, 1))
            t = t0
            for j in range(n, 0, -1):
                dt = (long[j] - long[j - 1]) / long[-1] * (t1 - t0)
                part.go(t, t + dt, (mid[order[j]], UNIT, 1), (mid[order[j - 1]], UNIT, 1), even=True)
                t += dt
            owners[k] = part
        pts, sizes, corner, uv = (a[i] for a in self.raw)
        self.bits.append(([owners[v // 4] for v in range(len(pts))], pts, sizes, corner, uv, False))
        i = next(i for i in range(len(self.raw[0])) if self.d["group"][i] == "line" and self.d["stage"][i] == 3)
        co = self.raw[0][i]
        top = np.array([*co[:, :2].mean(0), co[:, 2].max()])
        part = self.mesh(self.new("line", co, top), i)
        part.start, part.grow = self.LOWER[0], (self.LOWER[0], .01)
        size = lambda k: (top, UNIT, (1, 1, k))
        part.go(*self.LOWER, size(.01), size(1 + LOW / self.ROPE))
        part.go(*self.PULL, size(1 + LOW / self.ROPE), size(1))

    def clods(self):
        """Earth that jumps where a piece leaves the ground, and falls back into it."""
        i, co, cuts, c = self.stones("debris", 0, 1)
        n = 0
        for x, y, part in self.holes:
            t0 = next(s[0] for s in part.segs[::-1] if abs(s[2][0] - x) < 1e-9)
            for _ in range(5):
                cut = cuts[n % len(cuts)]
                n += 7
                b = self.stone(i, co, cut, c[(n - 7) % len(cuts)], 0, "burst")
                t = t0 + self.rnd.uniform(.002, .012)
                a = np.array([x + self.rnd.normal(0, .3), y + self.rnd.normal(0, .3), -.15])
                z = a + (*self.rnd.normal(0, .45, 2), 0)
                high = self.rnd.uniform(.7, 1.7)
                b.start, b.end = t, t + .020
                b.go(t, t + .020, (a, UNIT, 1), (z, q_axis(self.rnd.normal(size=3), 2.5), 1), (0, 0, high), (0, 0, high), True)

    # -------------------------------------------------------- arrays
    def close(self):
        index = {id(p): n for n, p in enumerate(self.parts)}
        co, owner, sizes, corner, uv, team, base = [], [], [], [], [], [], 0
        for part, pts, s, c, u, t in self.bits:
            co.append(pts)
            owner.append([index[id(q)] for q in part] if isinstance(part, list) else [index[id(part)]] * len(pts))
            sizes.append(s)
            corner.append(c + base)
            uv.append(u)
            team.append([t] * len(s))
            base += len(pts)
        self.co, self.owner, self.sizes, self.corner, self.uv, self.team = (np.concatenate(a) for a in (co, owner, sizes, corner, uv, team))
        self.local = self.co - np.array([p.pivot for p in self.parts])[self.owner]
        self.skin_rows = np.where(self.owner == index[id(self.skin_part)])[0]
        segs = [(n, *s) for n, p in enumerate(self.parts) for s in sorted(p.segs, key=lambda s: s[0])]
        self.seg_part = np.array([s[0] for s in segs])
        self.t0, self.t1 = (np.array([s[k] for s in segs]) for k in (1, 2))
        self.ac, self.aq, self.as_, self.bc, self.bq, self.bs, self.p1, self.p2 = (np.array([s[k] for s in segs], float) for k in range(3, 11))
        self.even = np.array([s[11] for s in segs]) > 0
        self.first = np.searchsorted(self.seg_part, np.arange(len(self.parts)))
        self.count = np.bincount(self.seg_part, minlength=len(self.parts))
        self.start, self.end = np.array([p.start for p in self.parts]), np.array([p.end for p in self.parts])
        span = lambda what: np.array([getattr(p, what) or (-9, 1) for p in self.parts], float)
        self.gap = np.array([p.gap for p in self.parts])
        self.grow, self.fade = span("grow"), span("fade")
        self.fade[self.fade[:, 0] < -5, 0] = 9
        self.spun = np.array([p.name in SPUN for p in self.parts])
        self.stage = np.array([p.stage for p in self.parts])
        self.names = np.array([p.name for p in self.parts])

    def now(self, p):
        """The way each part is on, and how far along it is (0 to 1)."""
        k = np.zeros(len(self.parts), int)
        np.add.at(k, self.seg_part, self.t0 <= p)
        seg = self.first + np.maximum(k - 1, 0)
        seg = np.minimum(seg, len(self.t0) - 1)
        u = np.clip((p - self.t0[seg]) / np.maximum(self.t1[seg] - self.t0[seg], 1e-9), 0, 1)
        return seg, np.where(self.even[seg], u, smooth(u))

    def there(self, p):
        return (self.start <= p) & (p < self.end) & ~((self.gap[:, 0] <= p) & (p < self.gap[:, 1]))

    def pose(self, p):
        """Middle, turn and size of every part."""
        seg, u = self.now(p)
        v, k = 1 - u, u[:, None]
        c = (v ** 3)[:, None] * self.ac[seg] + (3 * v * v * u)[:, None] * self.p1[seg] + (3 * v * u * u)[:, None] * self.p2[seg] + (u ** 3)[:, None] * self.bc[seg]
        q = slerp(self.aq[seg], self.bq[seg], smooth((u - .08) / .84))
        s = self.as_[seg] * (1 - k) + self.bs[seg] * k
        s = s * (smooth((p - self.grow[:, 0]) / self.grow[:, 1]) * (1 - smooth((p - self.fade[:, 0]) / self.fade[:, 1])))[:, None]
        q[self.spun] = q_mul(q[self.spun], q_axis((0, 1, 0), self.spin(p)))
        none = self.count == 0
        c[none], q[none], s[none] = np.array([q_.pivot for q_ in self.parts])[none], UNIT, 1
        return c, q, s

    def spin(self, p):
        """Turn of the reel, tied to the length of the rope; 0 when finished."""
        long = (self.ROPE + LOW) * float(smooth((p - self.LOWER[0]) / (self.LOWER[1] - self.LOWER[0]))) - LOW * float(smooth((p - self.PULL[0]) / (self.PULL[1] - self.PULL[0])))
        return (long - self.ROPE) / REEL

    def at(self, p):
        c, q, s = self.pose(p)
        o = self.owner
        co = c[o] + q_turn(q[o], self.local * s[o])
        a, b = self.skin[0], self.skin[1]
        for n in (1, 2):
            if p > HEAP[n][0]:
                a, b = self.skin[n], self.skin[n + 1]
        n = sum(p > h[0] for h in HEAP[1:])
        co[self.skin_rows] = a + (b - a) * float(smooth((p - HEAP[n][0]) / (HEAP[n][1] - HEAP[n][0])))
        co[~self.there(p)[o], 2] -= DEEP
        return co

    def blend(self, p):
        """How much of the shade of stage 1, 2 and 3 each part has: a piece takes the new shade on its way."""
        out = np.zeros((len(self.parts), 3))
        seg, u = self.now(p)
        turn = [float(smooth((p - a) / (b - a))) for a, b in ((.32, .55), (.58, .98))]
        for n in (0, 1):  # from stage n+1 to n+2
            lo, hi = (STAGES[1], STAGES[2]) if n == 0 else (STAGES[2], 1.01)
            if lo < p <= hi:
                k = np.full(len(self.parts), turn[n])
                on_way = np.zeros(len(self.parts), bool)
                np.logical_or.at(on_way, self.seg_part, (self.t0 > lo) & (self.t0 < hi))
                began = self.t0[seg] > lo
                last = self.first + self.count - 1
                k = np.where(on_way, np.where(began, np.where(seg < last, np.where(self.t0[np.minimum(seg + 1, len(self.t0) - 1)] < hi, 0, u), u), 0), k)
                out[:, n], out[:, n + 1] = 1 - k, k
        if p <= STAGES[1]:
            out[:, 0] = 1
        return out
