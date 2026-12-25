"""The Ore Mine coming back by itself (T365): every piece and its way. Plain numpy, no Blender.

One number drives everything: progress p, 0 (empty ground) to 1 (finished). Stage 1, the ruin, is p = 0.30 and stage 2,
half restored, is p = 0.56: the approved stages, piece by piece. Nothing remembers the past, so it can stop at any
moment or run backwards. No builders, scaffolding or crane: the earth gives the bricks back and each finds its place.

    back = Return("pieces.npz")     pieces.npz: make_mine.py <out> pieces
    co = back.at(p)                 all corners at that progress; what is away lies DEEP under the ground

Ways, turns and hours work as in ../gold-mine/coming_back.py, whose engine is used here. What changes its shape is a
skin: the rubble inside the walls, the dark core behind them, and the broken vat that closes again.
"""
import importlib.util
import math
import re
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("gold_return", Path(__file__).resolve().parents[1] / "gold-mine/coming_back.py")
gold = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gold)
smooth, q_mul, q_axis, q_of, q_turn, Part, UNIT, STAGES, DEEP = (getattr(gold, n) for n in "smooth q_mul q_axis q_of q_turn Part UNIT STAGES DEEP".split())

K = .82                                   # sizes of character.py times K are metres
CAP, LOW = 5.4, 6 * 5.4 / 11 - .55        # tops of the finished and the half restored core
AXLE, ROPE, REEL = (0, 4.0 * K, 6.3 * K), 4.8 * K, .26 * K
SUNK = 2.4                                # how deep walls and rubble of the ruin wait under the ground
LOWER = (.868, .930)                      # the rope runs down from the roller, which turns with it
TOGETHER = {"upper-f": "frame-f", "bars-f": "frame-f", "upper-b": "frame-b", "bars-b": "frame-b"}
half = lambda z: np.array([3.6 - 2.5 * z / 5.9, 3.0 - 2.24 * z / 5.9])
up = lambda z: np.array([0, 0, float(z)])
# Free ground round the mine, where pieces come out: clear of track, vat, tub and of what lies ready in stage 2.
GROUND = np.array([(3.9, -2.3), (4.1, -1.0), (4.1, .5), (3.7, 1.9), (3.9, 4.6), (1.0, 5.9), (-4.2, -1.1), (-4.3, .3), (-4.0, 1.6), (-2.6, 5.0), (-2.2, 3.4), (1.7, -4.7), (-1.9, -4.9)])

# Hours: name, start, length, how far out and up it arrives from, later for each number in the name.
WAY = {
    2: [("rail|sleeper", .322, .045, 0, .3, .003), ("frame-f", .312, .056, 0, .8, 0), ("keg", .350, .045, 0, .8, 0), ("cart", .372, .056, 0, .5, 0),
        ("jamb-.", .352, .045, .9, .3, .010), ("stone-m", .400, .050, 0, .9, 0), ("stone-", .470, .046, .9, .9, 0), ("cap-", .372, .055, 0, 1.0, .0025),
        ("tub-1", .385, .045, 0, .9, .0020), ("tub-2", .418, .045, 0, 1.1, .0030), ("buttress-..", .385, .050, .8, .5, .012), ("tube-.", .372, .045, 1.5, .1, .0022),
        ("lower-", .385, .045, 0, .8, 0), ("frame-b", .445, .062, 0, 1.4, 0), ("roller", .405, .050, 0, .9, 0)],
    3: [("buttress-..", .580, .055, .8, .7, 0), ("tube-.", .540, .045, 1.7, .1, .0025), ("tub-3", .610, .045, 0, 1.2, .008), ("frame-f", .650, .080, 0, 1.6, 0),
        ("roller", .752, .080, 0, 1.4, 0), ("cap-", .806, .056, 0, 1.6, .0014), ("stone-m", .852, .046, 1.0, 1.0, 0)]}


def when(name, s, c, way=WAY):
    """Start, length, out, up."""
    if name.startswith("course"):  # course by course, round the corners
        i, turn = int(name.split("-")[1]), (math.atan2(c[1], c[0]) / math.tau - .3) % 1
        return (.335 + .0235 * (i - 3 + turn), .045, .5, 1.1) if s == 2 else (.582 + .0335 * (i - 6 + turn), .050, .5, 1.2)
    t0, length, out, high, later = next(r for r in way[s] if re.match(r[0], name))[1:]
    digits = re.findall(r"\d+", name)
    n = int(digits[-1]) if digits else 0
    return t0 + later * (n % 10 if name.startswith("tub-") else n), length, out, high


def outwards(c):
    """Away from the pyramid, straight off the nearest side."""
    x, y = c[0] / 3.6, c[1] / 3.0
    return np.array([math.copysign(1, x), 0, 0]) if abs(x) > abs(y) else np.array([0, math.copysign(1, y), 0])


def fit(a, pivot, b):
    """Middle and turn that bring points a (round pivot) to b."""
    A, B = a - a.mean(0), b - b.mean(0)
    u, _, v = np.linalg.svd(A.T @ B)
    m = (u @ np.diag([1, 1, np.sign(np.linalg.det(u @ v))]) @ v).T
    if abs(m - np.eye(3)).max() < 1e-3:
        m = np.eye(3)
    return m @ (pivot - a.mean(0)) + b.mean(0), q_of(m) if m[0, 0] + m[1, 1] + m[2, 2] < 3 else UNIT


class Skin:
    """Points that change shape: shapes[n] to shapes[n + 1] during spans[n]."""

    def __init__(self, part, shapes, spans):
        self.part, self.shapes, self.spans, self.rows = part, shapes, spans, None

    def weights(self, p):
        w = np.zeros(len(self.shapes))
        n = max(0, sum(p > a for a, _ in self.spans) - 1)
        a, b = self.spans[n]
        k = float(smooth((p - a) / (b - a)))
        w[n], w[n + 1] = 1 - k, k
        return w

    def at(self, p):
        """Its shape, before the turn and place of its part (most skins stand still)."""
        return sum(w * s for w, s in zip(self.weights(p), self.shapes) if w)


class Return(gold.Return):
    WAY, GROUND, SPOTS = WAY, GROUND, {}  # SPOTS: parts that come out of the ground at a place of their own
    ALONE = ("ore", "rocks", "crumbs", "metal")
    LOOSE = ("filling", "core", "vat", "vat-fill", "vat-dark", "metal", "ore", "ore-fill", "crumbs", "line", "dark")

    def __init__(self, path):
        d = np.load(path)
        self.rnd = np.random.default_rng(365)
        cut = lambda a, n: np.split(a, np.cumsum(n)[:-1])
        self.co_, sizes = cut(d["co"], d["verts"]), cut(d["sizes"], d["faces"])
        loops = [int(s.sum()) for s in sizes]
        self.faces = list(zip(sizes, cut(d["corner"], loops), cut(d["uv"], loops)))
        self.mat, self.parts, self.bits, self.holes, self.skins = d["mat"], [], [], [], []
        units = {}  # name of the part -> stage -> its pieces
        for i, (s, g, key) in enumerate(zip(d["stage"], d["group"], d["key"])):
            g = str(g)
            name = self.name(g, str(key))
            alone = g.startswith("course") or g in self.ALONE
            units.setdefault((name, str(key) if alone else ""), {}).setdefault(int(s), []).append(i)
        self.loose = {}
        for (g, _), where in units.items():
            if g in self.LOOSE:
                self.loose.setdefault(g, []).append(where)
            else:
                self.solid(g, where)
        self.inside()
        self.vat()
        self.metal()
        self.ore()
        self.crumbs()
        self.rope()
        self.bursts()
        self.close()
        for s in self.skins:
            s.rows = np.where(self.owner == self.parts.index(s.part))[0]
        self.roller = next(n for n, p in enumerate(self.parts) if p.name == "roller")

    # -------------------------------------------------------- building the list
    def name(self, g, key):
        """Name of the part that a piece of this group belongs to."""
        return next((v for k, v in TOGETHER.items() if g.startswith(k)), g)

    def lies(self, part, s, co):
        """Middle and turn of the part whose points are co in stage s."""
        return fit(part.co, part.pivot, co)

    def points(self, rows):
        return np.concatenate([self.co_[i] for i in rows])

    def new(self, name, rows, pivot=None, stage=3, co=None):
        """A part of these pieces, drawn as they are in their own stage."""
        co = self.points(rows) if co is None else co
        part = Part(name, co, (co.min(0) + co.max(0)) / 2 if pivot is None else pivot, stage)
        self.parts.append(part)
        base = 0
        for i in rows:
            n = len(self.co_[i])
            self.bits.append((part, co[base:base + n], *self.faces[i], str(self.mat[i]) in ("blue", "bluewood")))
            base += n
        return part

    def solid(self, g, where):
        last = max(where)
        part = self.new(g, where[last], AXLE if g == "roller" else None, last)
        back = q_axis((1, 0, 0), ROPE / REEL) if g == "roller" else UNIT  # taken out of its turn: spin(p) puts it back
        place = {}
        for s, rows in where.items():
            c, q = self.lies(part, s, self.points(rows))
            place[s] = c, q_mul(q, back if s < 3 else UNIT), 1.0
        same = lambda a, b: abs(place[a][0] - place[b][0]).max() < 1e-3 and abs(abs((place[a][1] * place[b][1]).sum()) - 1) < 1e-6
        if 1 in place:
            self.rise(part, place[1], g, same(1, last))
        for s in (2, 3):
            if s in place and s - 1 in place:
                if same(s, s - 1):
                    continue
                t0, long, out, high = when(g, s, place[s][0], self.WAY)
                lift = 1.3 + .35 * abs(place[s][0][2] - place[s - 1][0][2])
                part.go(t0, t0 + long, place[s - 1], place[s], up(lift), outwards(place[s][0]) * out + up(high))
            elif s in place:  # out of the ground beside the mine
                t0, long, out, high = when(g, s, place[s][0], self.WAY)
                a = self.buried(part, place[s])
                if part.segs:
                    part.gap = part.segs[-1][1], t0
                else:
                    part.start = t0
                part.go(t0, t0 + long, a, place[s], up(2.2 + .4 * place[s][0][2]), outwards(place[s][0]) * out + up(high))
            elif s - 1 in place:  # the earth takes it back, and gives it again later
                a = place[s - 1]
                t0 = STAGES[1] + .008 + .035 * self.rnd.random()
                self.sink(part, a, t0, .055)

    def reach(self, part, q):
        """How far the part reaches above its middle when turned so."""
        return q_turn(q[None], part.co - part.pivot)[:, 2].max()

    def sink(self, part, a, t0, long):
        part.go(t0, t0 + long, a, (a[0] - up(a[0][2] + self.reach(part, np.asarray(a[1])) + .1), a[1], a[2]))

    def rise(self, part, b, g, stands):
        """The ruin comes out of the ground: walls and what lies on them together, then what lies round them."""
        c, r = b[0], self.rnd
        on = abs(c[0]) < 2.9 and abs(c[1]) < 2.4
        flat = 0
        if on and not stands:
            t0, long = .022 + .014 * r.random(), .170
        elif g.startswith("course"):
            t0, long = .012 + .022 * ((math.atan2(c[1], c[0]) / math.tau + .1) % 1), .165
        elif g.startswith("lower"):
            t0, long = .050, .120
        elif stands:
            t0, long = {"rail": .04, "slee": .04, "jamb": .03, "butt": .05, "tube": .06, "tub-": .075}.get(g[:4], .08) + .02 * r.random(), .10
        else:
            t0, long, flat = r.uniform(.11, .205), .075, math.radians(r.uniform(5, 13))
            if g == "frame-b" or g.startswith(("cart", "hood")):
                t0, long = .13, .10
        a = r.uniform(0, math.tau)
        turn = q_mul(q_axis((math.cos(a), math.sin(a), 0), flat), b[1])
        deep = max(SUNK if on and g.startswith("course") else 0, c[2] + .1 + (self.reach(part, turn) if g != "roller" else .6))
        part.start = t0
        part.go(t0, t0 + long, (c - up(deep), turn, 1.0), b)

    def buried(self, part, b):
        spot = self.GROUND[np.argmin(np.linalg.norm(self.GROUND - b[0][:2] - self.rnd.normal(0, .5, 2), axis=1))] + self.rnd.uniform(-.3, .3, 2)
        spot = np.array(self.SPOTS.get(part.name, spot))
        q = q_mul(q_axis(self.rnd.normal(size=3), self.rnd.uniform(.4, 1.1)), b[1])
        self.holes.append((*spot, part))
        return np.array([*spot, -self.reach(part, q) - .08]), q, 1.0

    def skin(self, name, rows, shapes, spans, start, end=2.0):
        part = self.new(name, rows, (0, 0, 0), co=shapes[-1])
        part.start, part.end = start, end
        self.skins.append(Skin(part, shapes, spans))

    def inside(self):
        """Rubble that fills the walls while they are open, and the dark core behind their joints."""
        one, two = (next(w[s][0] for w in self.loose["filling"] if s in w) for s in (1, 2))
        R, S = self.co_[one], self.co_[two]
        m = round(math.sqrt(len(S)))
        i, j = np.meshgrid(range(m), range(m))
        rim = ((i == 0) | (j == 0) | (i == m - 1) | (j == m - 1)).ravel()  # the lower edge
        foot = S.copy()
        foot[rim, 2] = 0
        # The rubble of the ruin gives way to the next, corner by corner, while both grow.
        under, over = (self.rnd.uniform(.06, .45, len(S))[:, None] * (0, 0, 1) * ~rim[:, None] for _ in range(2))
        low = foot * (.985, .985, 1) - over
        sunk = R - up(SUNK)
        self.skin("filling", [one], [sunk, R, low], [(.022, .192), (.355, .525)], .022, .527)
        # u, v of every corner give its place at another height.
        hz = np.array([half(z / K) - .34 for z in np.where(rim, 0, S[:, 2])])
        top = S[:, 2].copy()
        for k in np.where(rim)[0]:  # an edge corner stands under its neighbour
            a, b = min(max(k % m, 1), m - 2), min(max(k // m, 1), m - 2)
            top[k] = S[b * m + a, 2]
            hz[k] = half(top[k] / K) - .34
        uv = np.clip(S[:, :2] / K / hz, -1, 1)
        full = S.copy()
        level = (CAP - .20) * K + .5 * (S[:, 2] - top.max())
        full[:, :2] = uv * [half(z / K) - .34 for z in level] * K
        full[~rim, 2] = level[~rim]
        self.skin("filling", [two], [R - under, foot, S, full, full * (1, 1, 1) - up(.55) * ~rim[:, None]],
                  [(.355, .525), (.538, .556), (.592, .806), (.908, .926)], .355, .928)

        def core(co, z):
            out = co.copy()
            edge = co[:, 2] > co[:, 2].max() - .01
            out[edge] = np.c_[np.sign(co[edge, :2]) * (half(z) - .09) * K, np.full(edge.sum(), z * K)]
            return out
        a, b = (next(w[s][0] for w in self.loose["core"] if s in w) for s in (2, 3))
        a, b = (a, self.co_[a]), (b, self.co_[b])
        # It opens out of the rubble to the back of the walls, so nothing crosses the tunnel.
        self.skin("core", [a[0]], [a[1] * (.5, .5, 1) - up(.12), a[1]], [(.500, .542)], .500, .575)
        self.skin("core", [b[0]], [core(b[1], LOW), core(b[1], CAP - .55), b[1]], [(.62, .806), (.908, .926)], .575)

    def vat(self):
        """The torn wall of the vat grows whole; dark water covers the earth in it."""
        where = self.loose["vat"][0]
        torn, whole = self.co_[where[1][0]], self.co_[where[3][0]]
        self.skin("vat", where[3], [torn - up(torn[:, 2].max() + .1), torn, whole], [(.045, .165), (.365, .445)], .045)
        back = self.new("dark", self.loose["dark"][0][3])  # the end of the tunnel comes up behind the rubble
        back.start = .400
        back.go(.400, .460, (back.pivot - up(2.2 * K), UNIT, 1), (back.pivot, UNIT, 1))
        part = self.new("vat-fill", self.loose["vat-fill"][0][1], stage=1)
        a = part.pivot, UNIT, 1.0
        part.start, part.end = .045, .470
        part.go(.045, .165, (a[0] - up(torn[:, 2].max() + .1), UNIT, 1), a)
        part = self.new("vat-dark", self.loose["vat-dark"][0][3])
        part.start = .425
        part.go(.425, .465, (part.pivot - up(.45), UNIT, (.98, .98, 1)), (part.pivot, UNIT, 1))

    def metal(self):
        """The spilt metal draws back to the tub; a crust forms, breaks open from the middle and glows."""
        spilt = [w[1] for w in self.loose["metal"] if 1 in w]
        crust = next(w[2] for w in self.loose["metal"] if 2 in w)
        bright = next(w[3] for w in self.loose["metal"] if 3 in w)
        lip = np.array([3.05, 5.15, .02]) * K
        for rows in spilt:
            mid = self.points(rows).mean(0)
            pool = mid[0] > 2.9 * K
            part = self.new("metal", rows, lip if pool else None, 1)
            if pool:
                part.start, part.end = .205, .392
                part.go(.205, .285, (lip, UNIT, .01), (lip, UNIT, 1))
                part.go(.335, .390, (lip, UNIT, 1), (lip, UNIT, .01))
            else:
                a = part.pivot, UNIT, 1.0
                part.start, part.end = .075, .500
                part.go(.075, .190, (a[0] - up(1.1), UNIT, 1), a)
        part = self.new("crust", crust, stage=2)
        c = part.pivot
        part.start, part.end = .400, .792
        low = c * (1, 1, 0) + up(.52 * K)
        part.go(.400, .440, (low, UNIT, (.01, .01, 1)), (low, UNIT, (.80, .80, 1)))
        part.go(.450, .520, (low, UNIT, (.80, .80, 1)), (c, UNIT, 1))
        glow = self.new("molten", bright)
        top = glow.pivot - up(.02)
        part.go(.690, .790, (c, UNIT, 1), (top, UNIT, 1))
        glow.start = .690
        size = lambda z, k: (c * (1, 1, 0) + up(z), UNIT, (k, k, 1))
        glow.go(.690, .790, size(c[2] + .02, .01), size(glow.pivot[2], 1))

    def ore(self):
        """Ore jumps from the ground into the cart, first one layer, at the end the full heap."""
        n = 0
        for where in self.loose["ore"]:
            (one,), (three,) = where[1], where[3]
            part = self.new("ore", [three])
            c, q = fit(part.co, part.pivot, self.co_[one])
            lies = c, q, 1.0
            t0 = .195 + .070 * self.rnd.random()
            self.throw(part, t0, lies, .3)
            full = part.pivot, UNIT, 1.0
            if 2 in where:
                b = self.co_[where[2][0]]
                size = np.ptp(b, axis=0) / np.ptp(part.co, axis=0)
                floor = b.mean(0) + (part.pivot - part.co.mean(0)) * size, UNIT, size
                t = .436 + .0014 * n
                part.go(t, t + .032, lies, floor, up(1.7), up(1.5), True)
                part.go(.800, .860, floor, full)
            else:
                self.sink(part, lies, .325 + .06 * self.rnd.random(), .035)
                t, side = .858 + .0021 * (n - 46), 1 if n % 2 else -1
                hole = np.array([side * self.rnd.uniform(1.35, 1.75), self.rnd.uniform(-4.6, -3.5), -.25])
                part.gap = part.segs[-1][1], t
                part.go(t, t + .034, (hole, q, 1), full, up(1.9), up(1.6), True)
            n += 1
        part = self.new("ore-fill", self.loose["ore-fill"][0][3])
        part.start, part.grow = .800, (.800, .004)
        part.go(.800, .860, (part.pivot * (1, 1, 0) + up(.72 * K), UNIT, (.92, .97, .25)), (part.pivot, UNIT, 1))

    def throw(self, part, t0, b, reach=.9, long=.030):
        """Out of the ground in a bow, to lie at b."""
        a = b[0] * (1, 1, 0) + (*(self.rnd.normal(0, reach, 2) - .12 * b[0][:2]), -.2)
        high = self.rnd.uniform(.5, 1.4)
        part.start = t0
        part.go(t0, t0 + long, (a, q_mul(q_axis(self.rnd.normal(size=3), self.rnd.uniform(1.5, 3)), b[1]), 1), b, up(high), up(high), True)

    def crumbs(self):
        """Broken bits: those in the rubble move with it, the others are thrown out and later taken back."""
        self.bit = []
        for where in self.loose["crumbs"]:
            (s, rows), = where.items()
            part = self.new("crumb", rows, stage=s)
            lies = part.pivot, UNIT, 1.0
            c, r = part.pivot, self.rnd
            within = c[2] > .3 or abs(c[0]) < 1.9 and abs(c[1]) < 1.5
            if s == 1:
                self.bit.append(rows)
                if within:
                    part.start = .022
                    part.go(.022, .192, (c - up(SUNK), UNIT, 1), lies)
                    t = r.uniform(.318, .365)
                else:
                    self.throw(part, r.uniform(.05, .255), lies)
                    t = r.uniform(.325, .52)
            elif within:
                part.start = r.uniform(.512, .528)
                part.go(part.start, part.start + .028, (c - up(.5), UNIT, 1), lies)
                t = r.uniform(.566, .590)
            else:
                self.throw(part, r.uniform(.42, .525), lies)
                t = r.uniform(.59, .90)
            part.go(t, t + .03, lies, (c - up(.45), UNIT, 1))
            part.end = t + .03

    def rope(self):
        co = self.points(self.loose["line"][0][3])
        top = np.array([*(co.min(0) + co.max(0))[:2] / 2, co[:, 2].max()])
        part = self.new("line", self.loose["line"][0][3], top)
        part.start = LOWER[0]
        part.go(*LOWER, (top, UNIT, (1, 1, .01)), (top, UNIT, 1))

    def bursts(self):
        """Bits of earth that jump where a piece leaves the ground, and fall back into it."""
        for x, y, part in self.holes:
            t0 = part.segs[-1][0]
            for _ in range(4):
                b = self.new("burst", self.bit[self.rnd.integers(len(self.bit))], stage=0)
                a = np.array([x, y, -.2]) + (*self.rnd.normal(0, .25, 2), 0)
                z, high, t = a + (*self.rnd.normal(0, .45, 2), 0), self.rnd.uniform(.7, 1.6), t0 + self.rnd.uniform(.002, .010)
                b.start, b.end = t, t + .020
                b.go(t, t + .020, (a, UNIT, 1), (z, q_axis(self.rnd.normal(size=3), 2.5), 1), up(high), up(high), True)

    # -------------------------------------------------------- arrays
    def close(self):
        self.skin_part = self.skins[0].part
        super().close()

    @staticmethod
    def spin(p):
        """Turn of the roller, tied to the length of the rope; 0 when finished."""
        return ROPE / REEL * (float(smooth((p - LOWER[0]) / (LOWER[1] - LOWER[0]))) - 1)

    def pose(self, p):
        c, q, s = super().pose(p)
        q[self.roller] = q_mul(q[self.roller], q_axis((1, 0, 0), self.spin(p)))
        return c, q, s

    def at(self, p):
        c, q, s = self.pose(p)
        o = self.owner
        co = c[o] + q_turn(q[o], self.local * s[o])
        for k in self.skins:
            n = self.owner[k.rows[0]]
            co[k.rows] = c[n] + q_turn(q[n][None], (k.at(p) - k.part.pivot) * s[n])
        co[~self.there(p)[o], 2] -= DEEP
        return co
