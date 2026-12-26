"""The Dwarf Mortar going up (T483): every piece of the work and its hours. Plain numpy, on ../foundry/going_up.py.

One number, progress p, 0 (empty ground) to 1 (finished), gives the place of every piece, so the work stops at any moment
or runs backwards. Stage 1 is p = 0.30, stage 2 is p = 0.56: there the approved stages stand, piece by piece. It is a
machine, so nothing grows: parts are riveted together on the ground and set in place whole. New here:

- `Crane`: its hours are a table (progress, turn, height of the load), because every load is another one: the bowl, a tub of
  rivets, the barrel, the mouth, and twice the sheets of the coat. `hang` puts pieces in the slings;
- the barrel is pushed on a sled from its place to the crane, over planks; the lid of the furnace goes up a slipway;
- the hoses are carried on the shoulder, three at a time on two poles (`Load`), and set up one by one;
- the case of the furnace grows plate by plate, cut from the finished one (`slab`).
All of it goes in straight hops, each a copy that comes from the place of the one before, as in the Foundry.

    works = everything("places.pickle")     from `make_light.py ... places`, then align_places.py
    co = works.at(p)                        the corners at that progress; what is away lies deep under the ground
"""
import importlib.util
import math
import pickle
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("foundry_going_up", Path(__file__).resolve().parent.parent / "foundry/going_up.py")
f = importlib.util.module_from_spec(spec)
spec.loader.exec_module(f)
r = f.r
FIELDS, KINDS, UP, AFTER, smooth = f.FIELDS, f.KINDS, f.UP, f.AFTER, f.smooth
chart, middle, sequence, Way, turn = f.chart, f.middle, f.sequence, f.Way, f.turn

STAGES = {1: .30, 2: .56}
H = math.sqrt(.5)
BACK, NEAR = np.array((H, H, 0)), np.array((H, -H, 0))      # as in character.py: along the beams, to the near one
ORIGIN, AXIS = np.array((-1.8, -1.75, 0)), 1.65
B0, B1, B2 = 3.37, 5.0, 5.35                                 # furnace along u: front, end of the top, end of the shoulder
FURNACE = (B0 + B1) / 2


def at(u, v, z=0.0):
    return ORIGIN + BACK * u + NEAR * v + UP * z


TIP = at(AXIS, 0)                                            # middle of the barrel: the crane sets everything down here

# ---------------------------------------------------------------- the crane: that of the Tower, in a mirror
HANG, HOLD = 5.388, 1.25                                     # height of the hook in the pose of stage 1; load under it
r.Crane.BASE, r.Crane.HEAD = np.array((-5.097, .40, 0)), 9.24
r.Crane.WHEEL, r.Crane.LOAD = np.array((-8.157, .40, 1.824)), 3.61
r.Crane.SPIN = -math.pi / 2 / 2.80                           # a quarter turn between the two stages: it looks the same
r.Crane.HOOK = TIP
PICK, ASIDE = -math.radians(50), -math.radians(32)           # where it takes its loads; where it holds the sheets
PLACE = r.turned(TIP[None], math.degrees(PICK), r.Crane.BASE)[0]
over = lambda top: top + HOLD - HANG + r.Crane.LOAD          # noqa: E731  height of the crane when the top of its load is there

BOWL, BARREL, LIP, SHEETS = over(1.75), over(5.0), over(5.29), over(1.50)
LAND = {"bowl": .137, "barrel": .463, "lip": .588}
LIFT = {"bowl": .082, "tub": .190, "barrel": .398, "lip": .510, "blue": .640, "brass": .738}
ROWS = (  # progress, turn, height
    (.080, PICK, BOWL - .33), (.082, PICK, BOWL - .33), (.098, PICK, BOWL + 1.75), (.120, 0, BOWL + 1.75), (.137, 0, BOWL), (.141, 0, BOWL), (.151, 0, 3.2), (.169, PICK, 3.2), (.182, PICK, 0),
    (.190, PICK, 0), (.210, PICK, 4.4), (.238, 0, 4.4), (.258, 0, 3.61), (.310, 0, 3.61), (.334, PICK, 3.61), (.350, PICK, 0), (.355, PICK, 0),
    (.370, PICK, 4.7), (.386, PICK, 4.7), (.393, PICK, BARREL - 1.44), (.398, PICK, BARREL - 1.44), (.418, PICK, BARREL + 1.1), (.444, 0, BARREL + 1.1), (.463, 0, BARREL),
    (.467, 0, BARREL), (.473, 0, 5.4), (.491, PICK, 5.4), (.505, PICK, LIP - 4.53), (.510, PICK, LIP - 4.53), (.530, PICK, 6.9), (.548, 0, 6.9), (.554, 0, 6.41), (.572, 0, 6.41), (.588, 0, LIP),
    (.592, 0, LIP), (.597, 0, 5.8), (.615, PICK, 5.8), (.632, PICK, .6), (.640, PICK, .6), (.658, PICK, 5.1), (.672, ASIDE, 5.1), (.712, ASIDE, 5.1), (.721, PICK, 5.1), (.736, PICK, .6),
    (.738, PICK, .6), (.754, PICK, 5.1), (.766, ASIDE, 5.1), (.808, ASIDE, 5.1), (.820, PICK, 5.1))


class Crane(r.Crane):
    def __init__(self):
        self.t, self.a, self.h = np.array(ROWS).T
        self.first, self.last, self.grow, self.raised = float(self.t[0]), float(self.t[-1]), None, 0.0
        self.along = (TIP - self.BASE) * (1, 1, 0) / np.linalg.norm((TIP - self.BASE)[:2])
        self.further, self.long = np.zeros(3), 1.0

    def at(self, p):
        """Turn of the jib, height of the load, turn of the wheel, how far the mast has grown (never)."""
        p = min(max(p, self.first), self.last)
        k = int(np.clip(np.searchsorted(self.t, p, "right") - 1, 0, len(self.t) - 2))
        s = float(smooth((p - self.t[k]) / (self.t[k + 1] - self.t[k])))
        a, h = (float(v[k] + (v[k + 1] - v[k]) * s) for v in (self.a, self.h))
        return a, h, self.SPIN * (h - self.LOAD), 0.0


CRANE = Crane()
moves = CRANE.moves


def Works():
    return r.Works(Crane())


def shifted(p, d):
    return {**p, "co": p["co"] + d}


def turned(p, R, origin, to):
    """The piece as it is with its `origin` at `to`, turned by R."""
    return {**p, "co": (p["co"] - origin) @ R.T + to, "no": p["no"] @ R.T}


def picked(p, height):
    """A piece of the load, given in the pose of stage 1, as it lies at the place of the crane."""
    return turned(p, turn(UP, PICK), r.Crane.BASE, r.Crane.BASE + UP * (height - r.Crane.LOAD))


def hang(w, pieces, a, b, height=None, made=None):
    """In the slings from a to b. pieces: in the pose of stage 1. made(p): before that, how it came to lie there."""
    for p in pieces:
        if made:
            made(picked(p, height))
        w.piece(p, a, b, (0, 0, 0), kind=KINDS["load"], leaves=False)


def slings(w, T, radius, a, b):
    """Three ropes from the hook to a load of that radius, one metre and a quarter under it."""
    for d in (90, 210, 330):
        q = np.array((math.sin(math.radians(d)), -math.cos(math.radians(d)), 0)) * radius
        w.piece(T.string(TIP + q + UP * (HANG - HOLD), TIP + UP * (HANG - .17)), a, b, (0, 0, 0), kind=KINDS["load"], leaves=False)


# ---------------------------------------------------------------- parts of pieces
def cells(p, n, m, of):
    """Groups of the faces of a sheet of `of` columns: n round, m up; -> number of the group of each face."""
    k = np.arange(len(p["faces"]))
    rows = len(k) // of
    return k // rows * n // of + n * ((k % rows) * m // rows)


def parts(w, p, which, a, b, end, path, dur=.010, order=None, **k):
    """Group after group; end: an hour, or (first, last) to take it apart the other way round."""
    names = [i for i in (order if order is not None else np.unique(which)) if (which == i).any()]
    for n, i in enumerate(names):
        e = end if np.ndim(end) == 0 else end[1] - (end[1] - end[0]) * n / len(names)
        w.piece(p, a + (b - a) * n / len(names), e, path, use=which == i, dur=dur, **k)


def away(p, far, mid=None):
    return r.outward(p, far, middle(p) if mid is None else mid)


def slab(p, low, high):
    """What of a piece is between two heights, cut with its picture."""
    faces, co, uv, no, first = [], [], [], [], 0
    for q in p["faces"]:
        n = len(q)
        rows = np.c_[p["co"][list(q)], p["uv"][first:first + n], p["no"][first:first + n]]
        first += n
        if np.ptp(rows[:, 2]) < 1e-6 and not low <= rows[0, 2] < high:
            continue
        for s, z in ((1, low), (-1, high)):
            out = []
            for a, b in zip(rows, np.roll(rows, -1, 0)):
                da, db = s * (a[2] - z), s * (b[2] - z)
                if da >= -1e-9:
                    out.append(a)
                if da * db < -1e-12:
                    out.append(a + (b - a) * da / (da - db))
            rows = np.array(out).reshape(-1, 8)
            if not len(out):
                break
        if len(rows) < 3:
            continue
        around = rows[:, :3] - rows[:, :3].mean(0)
        if np.linalg.norm(np.cross(around, np.roll(around, -1, 0)).sum(0)) > 1e-5:
            base = sum(map(len, co))
            faces.append(tuple(range(base, base + len(rows))))
            co.append(rows[:, :3]), uv.append(rows[:, 3:5]), no.append(rows[:, 5:])
    return {**p, "faces": faces, "co": np.concatenate(co), "uv": np.concatenate(uv), "no": np.concatenate(no)}


def only(p, keep):
    """The piece without some of its faces."""
    loops = np.repeat(keep, [len(q) for q in p["faces"]])
    return {**p, "faces": [q for q, k in zip(p["faces"], keep) if k], "no": p["no"][loops], "uv": p["uv"][loops]}


# ---------------------------------------------------------------- timber
class Timber(r.Timber):
    def __init__(self, data):
        S = data["stages"][2]
        works, site = [p for p in S if p["part"] == "works"], [p for p in S if p["part"] == "crane"]
        self.pole_, self.rope, self.thin = works[8], works[9], works[14]
        self.plank_, self.rung = works[32], works[40]
        self.beam_ = next(p for p in S if p["part"] == "stock" and p["mat"] == "post")
        self.string_ = next(p for p in site if p["mat"] == "rope" and chart(p) == "pole")

    def beam(self, a, b, wide=.18, thick=.18, up=UP):
        return self.lay(self.beam_, a, b, up, wide, thick)

    def string(self, a, b):
        return self.lay(self.string_, a, b, UP, .048, .048)


# ---------------------------------------------------------------- frame, bowl and barrel
def frame(w, S):
    of = lambda s, name: [p for p in S[s] if p["part"] == name]  # noqa: E731
    for name, side, t in (("near", 1, .026), ("far", -1, .034)):
        for i, p in enumerate(reversed(of(3, f"beam-{name}"))):  # the long timber first, then its ends
            w.piece(p, t + .004 * i, AFTER, side * NEAR * 1.1 + UP * .25, dur=.016)
        w.piece(of(3, f"axle-{name}")[0], .062 + .006 * (side < 0), AFTER, side * NEAR * .6, dur=.012)
        w.piece(of(3, f"knob-{name}")[0], .074 + .004 * (side < 0), AFTER, (0, 0, .3))
        w.piece(of(1, f"bracket-{name}")[0], .102 + .008 * (side < 0), LAND["barrel"], (0, 0, .5), dur=.012, leaves=False)  # open, until the barrel lies in it
        w.piece(of(3, f"bracket-{name}")[0], LAND["barrel"], AFTER, (0, 0, 0))


def bowl(w, S, T):
    find = lambda s, name: next(p for p in S[s] if p["chart"] == name)  # noqa: E731
    whole, hoop, edge, bed = find(3, "bowl"), find(3, "hoop"), find(1, "bowl edge"), find(1, "bed")
    down, height = UP * (BOWL - r.Crane.LOAD), BOWL - .33
    a = LIFT["bowl"]

    def riveted(t0, t1, up):
        def make(p):
            n = 48
            which = cells(p, 8, up, n)
            parts(w, p, which, t0, t1, a, away(p, .35), .008, leaves=False)
        return make
    hang(w, [shifted(whole, -down)], a, LAND["bowl"], height, riveted(.028, .056, 2))
    hang(w, [shifted(edge, -down)], a, LAND["bowl"], height, riveted(.054, .064, 1))
    hang(w, [shifted(hoop, -down)], a, LAND["bowl"], height, riveted(.062, .074, 1))
    slings(w, T, 1.60, .078, .141)
    w.piece(whole, LAND["bowl"], AFTER, (0, 0, 0))
    w.piece(hoop, LAND["bowl"], AFTER, (0, 0, 0))
    w.piece(edge, LAND["bowl"], LAND["barrel"], (0, 0, 0), leaves=False)
    w.piece(bed, .160, LAND["barrel"], (0, 0, -.60), dur=.045, leaves=False)  # rammed clay
    rivets = [p for p in S[3] if p["part"] == "rivets"]
    for p, t in zip(rivets[:3], (.142, .147, .152)):
        w.piece(p, t, AFTER, away(p, .2, TIP))
    # It hangs in a cradle of timbers while it is made.
    for i, (u, v) in enumerate(((.62, 0), (-.62, 0), (0, .62), (0, -.62))):
        c, d = PLACE * (1, 1, 0) + (u, v, 0), np.array((v, u, 0)) / .62
        w.piece(T.beam(c - d * .75 + UP * .13, c + d * .75 + UP * .13, .26, .26), .020 + .002 * i, .098 + .002 * i, (0, 0, .4))


SLED = .26
_q = [np.array((7.6, .6)), np.array((5.6, -1.7)), np.array((2.9, -3.45)), np.array((.45, -4.75)), np.array((-1.35, -4.80)), PLACE[:2]]
ROAD = [np.array((*q, SLED)) for q in _q]                    # the way of the barrel, round the front of the machine


def road():
    """From its place (turned by 45 degrees) to that of the crane; one hop for each stretch of the way."""
    far = np.cumsum([0, *(np.linalg.norm(b - a) for a, b in zip(ROAD, ROAD[1:]))])
    a0, a1 = math.radians(45), PICK
    return [(.322 + (.388 - .322) * d / far[-1], q, turn(UP, a0 + (a1 - a0) * d / far[-1])) for d, q in zip(far, ROAD)]


BARREL_WAY = Way(road(), 60, 99)


def barrel(w, S, T):
    whole = [p for p in S[3] if chart(p) in ("egg",)] + [p for p in S[2] if chart(p) == "neck" or chart(p) == "deep" and p["part"] == "barrel"]
    drums = [p for p in S[3] if p["part"].startswith("trunnion")]
    studs = [p for p in S[3] if p["part"] == "rivets"][3:]
    egg, neck, deep = whole
    foot = np.array((*TIP[:2], 1.70))
    stand = lambda p: turned(p, turn(UP, math.radians(45)), foot, ROAD[0])  # noqa: E731
    go, up = BARREL_WAY.t[0], LIFT["barrel"]
    q = stand(egg)
    parts(w, q, cells(q, 8, 4, 72), .072, .205, go, away(q, .45, ROAD[0]) + UP * .1, .012, leaves=False)
    q = stand(neck)
    parts(w, q, cells(q, 8, 1, 40), .206, .222, go, away(q, .2, ROAD[0]) + UP * .3, .008, leaves=False)
    w.piece(stand(deep), .206, go, (0, 0, 0), leaves=False)
    for i, p in enumerate(drums):
        q = stand(p)
        d = (middle(q) - ROAD[0]) * (1, 1, 0)
        w.piece(q, .226 + .012 * i, go, d / np.linalg.norm(d) * .7, dur=.016, leaves=False)
    for i, p in enumerate(studs):
        q = stand(p)
        w.piece(q, .256 + .008 * i, go, away(q, .2, ROAD[0]), leaves=False)
    every = [egg, neck, deep, *drums, *studs]
    BARREL_WAY.carry(w, every, foot, up)
    for p in every:
        w.piece(shifted(p, -UP * (BARREL - r.Crane.LOAD)), up, LAND["barrel"], (0, 0, 0), kind=KINDS["load"], leaves=False)
    slings(w, T, .84, up - .006, .467)
    for p in (egg, *drums, *studs):
        w.piece(p, LAND["barrel"], AFTER, (0, 0, 0))
    for p in (neck, deep):
        w.piece(p, LAND["barrel"], LAND["lip"], (0, 0, 0), leaves=False)
    # The sled under it, and planks on its way.
    sled = [T.beam(ROAD[0] + (-1.3, y, -.13), ROAD[0] + (1.3, y, -.13), .22, .25) for y in (-.62, .62)] + [T.beam(ROAD[0] + (x, -.9, -.06), ROAD[0] + (x, .9, -.06), .18, .10) for x in (-.8, .8)]
    for i, p in enumerate(sled):
        w.piece(p, .306 + .001 * i, go, np.array((0, -1.6, 0)), leaves=False)
    BARREL_WAY.carry(w, [turned(p, turn(UP, math.radians(-45)), ROAD[0], ROAD[0]) for p in sled], ROAD[0], .414)
    n = 0
    for a, b in zip(ROAD, ROAD[1:]):
        d = (b - a) / np.linalg.norm(b - a)
        s = np.array((-d[1], d[0], 0))
        for k in (-.62, .62):
            w.piece(T.plank(a * (1, 1, 0) + s * k - d * .2 + UP * .03, b * (1, 1, 0) + s * k + d * .2 + UP * .03, .36), .306 + .0024 * n, .396 + .0022 * n, (0, 0, .4))
            n += 1


# ---------------------------------------------------------------- furnace
PLATES = (.336, .358, .380)                                  # when each round of its plates is set up
KNOTS = (.55, 1.22, 1.88, 2.24)


def far_end(z):
    """Back end of the furnace at that height, as open_case() of stages.py."""
    return float(np.interp(z, (1.22, 1.88, 2.30), (B2, B1 + .03, B1)))


def rim(p, z):
    """The edge of the open plates at another height. p: the inside of stage 2."""
    top = only(p, np.array([np.ptp(p["co"][list(q)][:, 2]) < 1e-6 and p["co"][q[0], 2] > 2 for q in p["faces"]]))
    co = top["co"].copy()
    u = (co - ORIGIN) @ BACK
    back = u > FURNACE
    co[back] += BACK * (far_end(z) - far_end(2.24))
    co[:, 2] = z
    return {**top, "co": co}


def furnace(w, S):
    of = lambda s, name: [p for p in S[s] if p["part"] == name]  # noqa: E731
    out = {"case": BACK, ("case", 1): NEAR, ("case", -1): -NEAR}
    case, sides = of(2, "furnace")[1], of(2, "furnace")[2:]
    inner1, inner2 = of(1, "furnace")[0], of(2, "furnace")[0]
    assert chart(case) == "case" and case["chart"] == "case" and len(sides) == 2

    def plates(low, high, t, end):
        """Four plates round it: front, both sides, back."""
        q = slab(case, low, high)
        front = np.array([(q["co"][list(g)] - ORIGIN).mean(0) @ BACK < FURNACE for g in q["faces"]])
        for n, (piece, use, d) in enumerate(((q, front, -BACK * .3), (slab(sides[0], low, high), None, None), (slab(sides[1], low, high), None, None), (q, ~front, BACK * .45))):
            d = out[piece["chart"]] * .45 if d is None else d
            w.piece(piece, t + .0045 * n, end, d + UP * .1, use=use, dur=.010, leaves=False)
    plates(0, .55, .086, TOP_ON)
    w.piece(inner1, .108, PLATES[0] + .020, (0, 0, -.2), dur=.012, leaves=False)
    w.piece(slab(inner2, 0, .55), PLATES[0] + .020, TOP_ON, (0, 0, 0), leaves=False)
    for low, high, t in zip(KNOTS, KNOTS[1:], PLATES):
        plates(low, high, t, TOP_ON)
        last = high == KNOTS[-1]
        w.piece(slab(inner2, low, high), t + .020, TOP_ON, (0, 0, 0), leaves=False)
        w.piece(rim(inner2, high), t + .020, TOP_ON if last else PLATES[KNOTS.index(high)] + .020, (0, 0, 0), leaves=False)
    for p in of(3, "furnace")[:3]:
        w.piece(p, TOP_ON, AFTER, (0, 0, 0))


START, TOP_ON, FIRE = .604, .668, .872                       # the lid leaves its place, lies on the furnace; the coals burn
TAN = .65
LEAN = math.atan(TAN)


def rail(v):
    """Height of the slipway at v."""
    return .05 + max(0, min(4.35 - v, 3.55)) * TAN


def lid_way():
    I, R = np.eye(3), turn(BACK, LEAN)
    n = NEAR * math.sin(LEAN) + UP * math.cos(LEAN)
    on = lambda v: at(FURNACE, v, rail(v)) + n * .40  # noqa: E731
    keys = [((3.0, -7.0, .62), turn(UP, -math.radians(45))), ((3.0, -7.0, 1.05), turn(UP, -math.radians(45))), (at(FURNACE, 5.2, 1.05), I),
            (on(3.7), R), (on(2.5), R), (on(1.3), R), (at(FURNACE, .25, 2.95), I), (at(FURNACE, 0, 2.85), I), (at(FURNACE, 0, 2.27), I)]
    return [(START + (TOP_ON - START) * h, c, q) for h, (c, q) in zip((0, .06, .34, .46, .58, .70, .84, .90, 1), keys)]


LID_WAY = Way(lid_way(), 99, 99)


def lid(w, S, T):
    mine = lambda p: chart(p) in ("lid", "grate", "cold grate") or p["part"] in ("grate", "large-knobs") or p["part"].startswith("collar")  # noqa: E731
    done = [p for p in S[3] if mine(p)]
    lies = [p for p in S[2] if p["part"] == "stock" and (chart(p) in ("lid", "cold grate", "collar", "collar hole") or p["mat"] == "knob" or chart(p) == "plate" and p["mat"] == "mount")]
    assert len(done) == len(lies) == 26, (len(done), len(lies))
    for i, p in enumerate(lies):
        t = {"lid": .432, "cold grate": .452, "plate": .444, "knob": .458}.get(chart(p), .464 + .0020 * i)
        w.piece(p, t + .001 * (i % 4), START, (0, 0, .35), leaves=False)
    fire = done.pop(next(i for i, p in enumerate(done) if p["chart"] == "grate"))
    cold = {**fire, "uv": next(p for p in lies if p["chart"] == "cold grate")["uv"], "chart": "cold grate"}
    origin = at(FURNACE, 0, 2.27)
    LID_WAY.carry(w, done, origin, AFTER, done)
    LID_WAY.carry(w, [cold], origin, FIRE)
    w.piece(fire, FIRE, AFTER, (0, 0, 0))
    rails = [T.beam(at(u, 4.35, .05), at(u, .80, rail(.80) - .02), .12, .16) for u in (FURNACE - .265, FURNACE + .265)]
    rungs = [T.pole(at(FURNACE - .45, v, rail(v) - .12), at(FURNACE + .45, v, rail(v) - .12), .045, True) for v in np.arange(1.2, 4.2, .62)]
    feet = [T.beam(at(u, 3.1, 0), at(u, 3.1, rail(3.1) - .1), .13, .13, BACK) for u in (FURNACE - .33, FURNACE + .33)]
    sequence(w, [*feet, *rails, *rungs], .573, .596, .674, .690)


# ---------------------------------------------------------------- hoses
class Load:
    """Three hoses on two poles, on the shoulders of two Smiths. rows: (hour, middle, turn in degrees)."""

    def __init__(self, middle_, rows):
        self.middle = np.array((*middle_, .11))
        self.rows = [(t, np.array(c, float), turn(UP, math.radians(a))) for t, c, a in rows]
        self.way = Way(self.rows, 999, 999)

    def hose(self, pose):
        """The hops of something that lies there at `pose` (turn, place) before."""
        R0, c0 = pose
        return [(t, (np.asarray(c0) - self.middle) @ R.T + c, R @ R0) for t, c, R in self.rows]


HIGH = 1.50                                                  # height of what lies on a shoulder


def rounds(t0, t1, line):
    """Lifted at the first point, along the line, set down at the last one. line: (x, y, degrees)."""
    p = np.array(line, float)
    far = np.cumsum([0, *np.hypot(*np.diff(p[:, :2], axis=0).T)]) / np.hypot(*np.diff(p[:, :2], axis=0).T).sum()
    lift = .007
    return [(t0, (*p[0, :2], .11), p[0, 2]), *((t0 + lift + (t1 - t0 - 2 * lift) * s, (q[0], q[1], HIGH), q[2]) for s, q in zip(far, p)), (t1, (*p[-1, :2], .11), p[-1, 2])]


NEARS = Load((-3.93, -6.6), rounds(.680, .738, [(-3.93, -6.6, 0), (-.6, -5.0, 14), (2.6, -3.3, 38), (*at(4.55, 3.95)[:2], 45)]))
FARS = Load((-6.67, -6.6), rounds(.636, .766, [(-6.67, -6.6, 0), (-3.4, -6.1, 14), (.2, -4.6, 24), (3.6, -2.5, 45), (5.1, .3, 80), (4.6, 3.4, 122), (2.6, 5.4, 160), (*at(5.05, -3.35)[:2], 205)]))
SET = {"near": (.744, .760, .776), "far": (.772, .788, .804)}


def rigid(a, b):
    """Turn and place that bring the points a on b."""
    ma, mb = a.mean(0), b.mean(0)
    u, _, v = np.linalg.svd((a - ma).T @ (b - mb))
    d = np.sign(np.linalg.det(v.T @ u.T))
    R = v.T @ np.diag((1, 1, d)) @ u.T
    assert np.abs((a - ma) @ R.T + mb - b).max() < 2e-3
    return R, mb - R @ ma


def hoses(w, S, T):
    stock = [p for p in S[2] if p["part"] == "stock" and p["mat"] == "hose"]
    for side, load, lying in (("near", NEARS, stock[:9]), ("far", FARS, stock[9:])):
        s = 1 if side == "near" else -1
        for i in range(3):
            done, lies = [p for p in S[3] if p["part"] == f"hose-{side}-{i}"], lying[3 * i:3 * i + 3]
            assert len(done) == len(lies) == 3
            t = .462 + .0135 * (i + 3 * (s > 0))
            for p in lies:
                w.piece(p, t, load.way.t[0], (0, 0, .5), dur=.012, leaves=False)
            origin = middle(done[0])
            R0, d = rigid(done[0]["co"], lies[0]["co"])
            pose = R0, R0 @ origin + d
            rows = load.hose(pose)
            on = Way(rows, 999, 999)
            t = SET[side][i]
            on.carry(w, done, origin, t)
            last = rows[-1]
            stand = Way([(t, last[1], last[2]), (t + .012, origin + s * NEAR * .75 + UP * .25, np.eye(3)), (t + .020, origin, np.eye(3))], 65, 99)
            stand.carry(w, done, origin, AFTER, done)
        poles = [T.pole(load.middle + (-2.25, y, .02), load.middle + (2.25, y, .02), .06) for y in (-.62, .62)]
        for k, p in enumerate(poles):
            w.piece(p, load.way.t[0] - .012 + .002 * k, load.way.t[0], np.array((0, -.8 if k == 0 else .8, .3)), leaves=False)
        load.way.carry(w, poles, load.middle, SET[side][2] + .010)


# ---------------------------------------------------------------- mouth and coat
BAND, COAT = (.676, .710), (.770, .806)                      # when the sheets are laid round the barrel


def mouth(w, S, T):
    lip, bore, deep = [p for p in S[3] if p["part"] == "mouth"]
    spikes = [p for p in S[3] if p["part"] == "spikes"]
    down, height, a = UP * (LIP - r.Crane.LOAD), LIP - 4.53, LIFT["lip"]
    hang(w, [shifted(lip, -down)], a, LAND["lip"], height, lambda p: parts(w, p, cells(p, 8, 1, 48), .426, .462, a, away(p, .35), .010, leaves=False))
    for i, p in enumerate(spikes):
        hang(w, [shifted(p, -down)], a, LAND["lip"], height, lambda q, i=i: w.piece(q, .464 + .003 * i, a, away(q, .4, PLACE), leaves=False))
    slings(w, T, 1.0, a - .003, .592)
    for p in (lip, bore, deep, *spikes):
        w.piece(p, LAND["lip"], AFTER, (0, 0, 0))
    for i, y in enumerate((-.75, .75)):  # it lies on two timbers
        c = PLACE * (1, 1, 0) + (0, y, 0)
        w.piece(T.beam(c + (-1.35, 0, .13), c + (1.35, 0, .13), .22, .26), .418 + .003 * i, .528 + .002 * i, (0, 0, .4))


def coat(w, S, T):
    """Band and mantle: ten sheets each, one for every point. They wait as rings, go up as a pile and are laid round one by one."""
    for name, hours, (t0, t1), lift, off, i0 in (("band", (.384, .436), BAND, LIFT["blue"], (.598, .636), 0), ("mantle", (.436, .500), COAT, LIFT["brass"], (.692, .732), 3)):
        done, lies = [p for p in S[3] if p["part"] == name], [p for p in S[2] if p["part"] == "stock" and chart(p) == name]
        assert len(done) == len(lies) == 2
        for p, q in zip(done, lies):
            n = 40 if len(p["faces"]) > 20 else 20
            which = cells(p, 10, 1, n)
            order = [(k * 3 + i0) % 10 for k in range(10)]
            parts(w, q, which, *hours, off, away(q, .4) + UP * .1, order=np.roll(np.arange(10), 2), leaves=True)
            parts(w, p, which, t0, t1, AFTER, away(p, .55, TIP), .012, order=order)
        p = done[0]
        use = cells(p, 10, 1, 40) == 0
        mid = np.concatenate([p["co"][list(q)] for q, u in zip(p["faces"], use) if u]).mean(0)
        d = (mid - TIP) * (1, 1, 0)
        lay = turn(np.cross(UP, d / np.linalg.norm(d)), math.radians(-78))
        for i in range(5):
            q = turned(p, lay, mid, TIP + UP * (HANG - HOLD - .05 + .06 * i))
            low = picked(q, .6)
            w.piece(low, lift - .012 + .002 * i, lift, (0, 0, .3), use=use, dur=.004, leaves=False)
            w.piece(q, lift, t0 + (t1 - t0) * (5 - i) / 5 - .001, (0, 0, 0), use=use, kind=KINDS["load"], leaves=False)
        slings(w, T, .55, lift - .003, t1)


# ---------------------------------------------------------------- crane and tub
def crane(w, S, T):
    c = [p for p in S[1] if p["part"] == "crane"]
    assert len(c) == 126
    a, off = .016, .824
    wheel, jib, load = (KINDS[k] for k in ("wheel", "jib", "load"))
    w.pic_now = r.SITE
    for i in (4, 5, 0, 1, 2, 3, 17, 18, 19, 20):
        w.piece(c[i], a + .0010 * i, off + .030 - .0008 * i, (0, 0, .6))
    w.piece(c[6], a + .008, off + .017, (0, 0, .8), dur=.010)
    for n, i in enumerate((21, 22, 23, 24, 25, 26, 27, 28, 9, 10, 7, 8, 11, 12, 13, 14, 15, 16)):
        w.piece(c[i], a + .026 + .0012 * n, off + .008 - .0004 * n, (0, 0, .6), kind=jib)
    for n, i in enumerate(range(29, 97)):
        w.piece(c[i], a + .012 + .024 * n / 68, off + .010 + .016 * (1 - n / 68), (0, 0, .5), kind=wheel)
    for i in range(97, 102):
        w.piece(c[i], a + .010, off + .031 if i in (98, 99) else off + .016, (0, 0, .5))
    n = len(c[102]["co"]) // 2
    w.piece(c[102], a + .052, off - .003, (0, 0, 0), kind=np.repeat((0, jib), n), leaves=False)
    w.piece(c[103], a + .052, off - .003, (0, 0, 0), kind=jib, leaves=False)
    w.piece(c[121], a + .053, off - .003, (0, 0, 0), kind=np.repeat((jib, load), n), leaves=False)
    w.piece(c[122], a + .053, off - .003, (0, 0, 0), kind=load, leaves=False)
    up, away_ = LIFT["tub"], .352
    for n, i in enumerate(range(104, 121)):  # the tub is there before the hook comes
        low = picked(c[i], 0)
        w.piece(low, .164 + .001 * n, up, (0, 0, .3), dur=.006, leaves=False)
        w.piece(c[i], up, away_, (0, 0, 0), kind=load, leaves=False)
        w.piece(low, away_, away_ + .001 + .0006 * (17 - n), (0, 0, .3), dur=.006)
        w.rows[-1]["path"][:] = 0
    for i in range(123, 126):
        w.piece(c[i], up - .004, away_, (0, 0, 0), kind=load, leaves=False)
    w.pic_now = r.NEW


# ---------------------------------------------------------------- the site: comes and goes
def site(w, data, T):
    S = data["stages"]
    one, two = ([p for p in S[s] if p["part"] == "works"] for s in (1, 2))
    assert len(one) == 35 and len(two) == 87
    # Crib with its wedges, spreaders: they hold until all of it is tied together.
    for n, i in enumerate((0, 3)):
        w.piece(one[i], .046 + .006 * n, .826 + .004 * n, -BACK * 1.2)
    for n, i in enumerate((1, 2, 4, 5)):
        w.piece(one[i], .140 + .003 * n, .814 + .003 * n, (-.4, .4, 0) if i in (1, 4) else (.4, -.4, 0))
    for n, i in enumerate((6, 7)):
        w.piece(one[i], .058 + .004 * n, .836 + .004 * n, (0, 0, .6))
    trestle, stakes = one[8:25], one[25:]
    sequence(w, stakes, .070, .092, .314, .330)
    sequence(w, trestle, .110, .138, .466, .478)
    high, ladder, front, low = two[8:38], two[38:52], two[52:71], two[71:]
    assert len(low) == 16
    sequence(w, high, .476, .506, .838, .862)
    sequence(w, ladder, .506, .516, .830, .838)
    sequence(w, front, .492, .510, .818, .832)
    sequence(w, low, .398, .420, .698, .712)
    crane(w, S, T)
    stock(w, S)


def stock(w, S):
    one, two = ([p for p in S[s] if p["part"] == "stock"] for s in (1, 2))
    mat = lambda some, m: [p for p in some if p["mat"] == m]  # noqa: E731
    lay = lambda some, a, b, e0, e1: sequence(w, some, a, b, e0, e1, path=(0, 0, .4))  # noqa: E731
    post, cap = mat(one, "post"), mat(one, "cap")
    assert len(post) == 17 and len(cap) == 31 and len(mat(one, "oxblood")) == 5
    rests, sleepers, beams, under, plates_on = post[:3], post[11:13], post[3:11], post[13:15], post[15:]
    lay(rests, .058, .064, .372, .376)
    lay(sleepers, .012, .014, .470, .471)
    lay(beams, .016, .032, .316, .462)
    lay(under, .014, .016, .347, .348)
    lay(cap[:15], .018, .044, .314, .344)
    lay(plates_on, .038, .040, .410, .412)
    lay(mat(one, "oxblood"), .042, .054, .330, .392)
    # Coals and rivets: once for the frame and the barrel, once for the coat.
    for some, a, e in ((one, (.040, .062), (.316, .326)), (two, (.424, .436), (.852, .866))):
        coals = [p for p in some if p["mat"] in ("iron", "ember") and chart(p) != "hoop" or chart(p) == "pan"]
        tub = [p for p in some if chart(p) in ("hoop", "coal")]
        staves = cap[15:] if some is one else [p for p in two if p["mat"] == "cap"][3:]
        assert len(coals) == 5 and len(tub) == 3 and len(staves) == 16
        sequence(w, sorted(coals, key=lambda p: ("bar", "pan", "coals").index(chart(p))), a[0], a[0] + .010, e[0], e[0] + .008, path=(0, 0, .3))
        sequence(w, [*staves, *tub], a[1], a[1] + .012, e[1] + (.100 if some is one else 0), e[1] + .010 + (.100 if some is one else 0), path=(0, 0, .3))
    beds, boards = mat(two, "post"), [p for p in two if p["mat"] == "cap"][:3]
    assert len(beds) == 10
    lay(beds[:3], .374, .380, .640, .646)
    lay(beds[3:6], .424, .430, .736, .742)
    lay(beds[6:], .424, .430, .610, .616)
    lay(boards, .450, .456, .772, .780)


def everything(path):
    data = pickle.load(open(path, "rb"))
    w, T = Works(), Timber(data)
    S = data["stages"]
    frame(w, S)
    bowl(w, S, T)
    barrel(w, S, T)
    furnace(w, S)
    lid(w, S, T)
    hoses(w, S, T)
    mouth(w, S, T)
    coat(w, S, T)
    site(w, data, T)
    w.pieces = S[3]
    return w.close()


if __name__ == "__main__":
    import sys
    w = everything(sys.argv[1])
    tri = w.size - 2
    print("faces", len(w.size), "triangles", tri.sum(), "final", tri[w.final].sum(), "| most at once", sorted(((int(tri[w.there(p)].sum()), round(p, 3)) for p in np.linspace(0, 1, 401)), reverse=True)[:8])
    print(" ".join(f"{p:.2f}:{int(tri[w.there(p)].sum())}" for p in np.linspace(0, 1, 51)))
