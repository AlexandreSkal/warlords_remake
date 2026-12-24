"""The Citadel going up (T183): every piece of the building site and its hour.

Progress p runs from 0 (empty ground) to 1 (finished). A piece is there while
start <= p < end; it arrives along `path` during `dur`. Nothing else changes, so
the work can stop at any moment or run backwards. Stage 1 is p = 0.30, stage 2
p = 0.56; the walls are cut in brick courses on the joints of the picture.
"""
import math

import numpy as np

import shape
from shape import ARC, Quads, wall, normal

STAGES = {"stage-1": .30, "stage-2": .56}
COURSES = [0, .34, .51, .77, 1.03, 1.30, 1.55, 1.82, 2.09, 2.35, 2.62, 2.89, 3.16, 3.43, 3.69, 3.97, 4.26, 4.54, 4.81, 5.08, 5.36, 5.64, 5.92, 6.25]
THICK = .5
# share of the wall height that stands at each progress: slow footing, two thirds at stage 2
FRACTION, HOUR = (0, .17, .66, 1), (.10, .30, .56, .80)
CRANE, TIP = np.array((11.4, -1.0, 0)), np.array((8.3, -2.7, 9.0))
WHEEL = np.array((12.95, -1.0, 1.72))


def hour(h, top):
    return float(np.interp(h / top, FRACTION, HOUR))


class Piece:
    def __init__(self, q, start, end=2.0, path=((0, 0, .5),), dur=.012, kind=None):
        self.q, self.start, self.end, self.path, self.dur, self.kind = q, start, end, [np.array(x, float) for x in path] + [np.zeros(3)], dur, kind

    def offset(self, p):
        f = min(1, max(0, (p - self.start) / self.dur))
        if f >= 1: return self.path[-1]
        x = f * (len(self.path) - 1); i = int(x); t = x - i; t = t * t * (3 - 2 * t)
        return self.path[i] * (1 - t) + self.path[i + 1] * t


def lift(p):
    """Height of the load on the crane: up with the bricks, down empty."""
    c = (p * 9) % 1; top = 1.2 + 5.6 * min(1, max(0, (p - .12) / .6))
    return .55 + (top - .55) * (c / .6 if c < .6 else (1 - c) / .4)


def walls():
    rng = np.random.default_rng(7); out = []
    for part, n in (("body", 34), ("tower-1", 13), ("tower1", 13), ("porch", 9)):
        lo, hi = ARC[part]; top = shape.WALL_TOP[part]; seed = {"body": 0, "tower-1": 2, "tower1": 4, "porch": 1}[part]
        levels = [h for h in COURSES if h < top - .12] + [top]
        wave = lambda a: .5 + .3 * math.sin(math.radians(a) * 2 + seed) + .2 * math.sin(math.radians(a) * 5 + seed * 2)
        for row, (h0, h1) in enumerate(zip(levels, levels[1:])):
            for i in range(n + row % 2 * (part != "body")):
                shift = .5 * (row % 2); a0, a1 = [lo + (hi - lo) * (i + d - shift) / n for d in (0, 1)]
                if part != "body": a0, a1 = max(a0, lo), min(a1, hi)
                mid = (a0 + a1) / 2
                if shape.in_doorway(part, mid, (h0 + h1) / 2): continue
                centre = wall(part, mid, (h0 + h1) / 2)
                if part != "body" and _in_body(centre, .15): continue
                q = Quads()
                if part == "body" and a0 < -180: _wrapped(q, a0, a1, h0, h1)
                else: shape.wall_quad(q, part, a0, a1, h0, h1)
                shape.wall_quad(q, part, a0, a1, h0, h1, inner=THICK)
                _cap(q, part, a0, a1, h0, h1)
                start = hour(h0, top) + .034 * wave(mid) + .004 * rng.random()
                out.append(Piece(q, start, path=((0, 0, .45),), dur=.008, kind="brick"))
    return out


def _in_body(p, margin):
    ax, ay, cy = 4.53 - .125 * p[2] - margin, 5.58 - .32 * p[2] - margin, -.02 - .025 * p[2]
    return (p[0] / ax) ** 2 + ((p[1] - cy) / ay) ** 2 < 1


def _wrapped(q, a0, a1, h0, h1):
    """A brick across the seam at the back: its picture repeats."""
    pts = [(a0, h0), (a1, h0), (a1, h1), (a0, h1)]
    q.add([wall("body", a, h) for a, h in pts], [shape.wall_uv("body", a, h) for a, h in pts], [normal("body", a, h) for a, h in pts])


def _cap(q, part, a0, a1, h0, h1):
    """Top and both ends of a brick: seen while it is the last one laid."""
    def at(a, h, d):
        n = normal(part, a, h) * (1, 1, 0); return wall(part, a, h) - n / np.linalg.norm(n) * d
    u = shape.plain_uv(30, 3.18), shape.plain_uv(52, 3.18), shape.plain_uv(52, 3.41), shape.plain_uv(30, 3.41)
    q.add([at(a0, h1, 0), at(a1, h1, 0), at(a1, h1, THICK), at(a0, h1, THICK)], u)
    q.add([at(a0, h0, THICK), at(a0, h0, 0), at(a0, h1, 0), at(a0, h1, THICK)], u)
    q.add([at(a1, h0, 0), at(a1, h0, THICK), at(a1, h1, THICK), at(a1, h1, 0)], u)


def openings():
    out = []
    stones, leaf = shape.opening("door")
    for i, (z, q) in enumerate(stones): out.append(Piece(q, .17 + .17 * i / len(stones), path=((0, -.4, .3),)))
    out.append(Piece(leaf, .85, path=((0, -.8, 0),), dur=.02))
    for name in ("window-1", "window1"):
        stones, dark = shape.opening(name)
        for i, (z, q) in enumerate(stones): out.append(Piece(q, .42 + .11 * i / len(stones), path=((0, -.4, .2),)))
        out.append(Piece(dark, .80, path=((0, 0, 0),)))
    q = Quads()  # timber centring under the arch
    for x in (-.5, .5): q.box((x, -5.05, 0), (x, -5.05, 1.6), .14, row=2)
    q.box((-.58, -5.05, 1.55), (.58, -5.05, 1.55), .14, row=3); q.box((-.5, -5.05, 1.6), (0, -5.05, 2.4), .12, row=4); q.box((.5, -5.05, 1.6), (0, -5.05, 2.4), .12, row=5)
    out.append(Piece(q, .14, .82))
    return out


def scaffold():
    """Poles, two or three levels of planks and handrails round the free walls."""
    out = []
    runs = [("body", [128, 145, 163, 180, 197, 215, 232], (1.7, 3.3, 4.9)), ("body", [26, 40, 54], (1.7, 4.9)), ("body", [-54, -40, -26], (1.7, 4.9)),
            ("tower1", [18, 50, 90, 130, 162], (1.7, 3.2)), ("tower-1", [-162, -130, -90, -50, -18], (1.7, 3.2))]
    for r, (part, angles, levels) in enumerate(runs):
        top = shape.WALL_TOP[part]

        def at(a, h, d):
            n = normal(part, a, 2.0) * (1, 1, 0); return wall(part, a, h) + n / np.linalg.norm(n) * d
        for k, z in enumerate(levels):
            begin = hour(max(1.05, z - .55), top) + .008; gone = .945 - .025 * k - .004 * (r % 3)
            low = 0 if k == 0 else levels[k - 1]
            for i, a in enumerate(angles):
                q = Quads(); q.box(at(a, low, .98), at(a, z + .12, .98), .15, row=i + k); q.box(at(a, z + .1, .98), at(a, z + 1.05, .98), .11, row=i)
                q.box(at(a, z - .12, .02), at(a, z - .12, 1.12), .12, row=i + 3)
                out.append(Piece(q, begin + .003 * i, gone))
            for i, (a, b) in enumerate(zip(angles, angles[1:])):
                q = Quads(); m = (a + b) / 2
                for d in (.30, .76): q.box(at(a, z, d) * 1.0, at(b, z, d), .07, .42, row=i * 2 + int(d * 3))
                for up in (.55, 1.0): q.box(at(a, z + up, .98), at(b, z + up, .98), .08, row=i + 5)
                out.append(Piece(q, begin + .012 + .004 * i, gone - .004, path=((0, 0, .8),)))
    for side in (-1, 1):  # ladders, one per level, on the front
        for k, (z0, z1) in enumerate(((0, 2.2), (1.75, 5.4))):
            foot, head = wall("body", 47 * side, z0) + np.array((side * .75, -1.35, 0)), wall("body", 47 * side, z1) + np.array((side * .55, -.72, 0))
            q = Quads()
            for x in (-.24, .24): q.box(foot + (x, 0, 0), head + (x, 0, 0), .08, row=k)
            for i in range(1, 7): c = foot + (head - foot) * i / 7; q.box(c - (.24, 0, 0), c + (.24, 0, 0), .055, row=i)
            out.append(Piece(q, hour(max(1.05, (1.7, 4.9)[k] - .55), 6.25) + .03, .915 - .02 * k))
        q = Quads()  # low trestle of the foundation
        for i in (0, 1): q.box((side * (2.6 + 1.6 * i), -5.9 + .75 * i, 0), (side * (2.6 + 1.6 * i), -5.9 + .75 * i, .55), .3, .5, row=i)
        for d in (0, .3): q.box((side * 2.2, -5.95 - d, .6), (side * 4.6, -4.85 - d, .6), .07, .28, row=4 + int(d * 3))
        out.append(Piece(q, .15, .325))
    return out


def crane():
    out = []; b = CRANE; mast = b + (0, 0, 8.0)
    def add(start, *beams):
        q = Quads()
        for i, (p0, p1, *t) in enumerate(beams): q.box(p0, p1, *t, row=i * 3)
        out.append(Piece(q, start, .97 - (start - .04) * .5, path=((0, 0, 1.2),), dur=.015))
    add(.04, (b + (-1.7, 0, .15), b + (1.7, 0, .15), .32), (b + (0, -1.7, .15), b + (0, 1.7, .15), .32))
    add(.055, (b, mast, .42))
    add(.065, *[(b + (x, y, .25), b + (x * .1, y * .1, 3.4), .24) for x, y in ((-1.5, 0), (1.5, 0), (0, -1.5), (0, 1.5))])
    d = TIP - mast; d2 = np.array((d[0], d[1], 0)) / np.linalg.norm(d[:2])
    add(.085, (mast - d2 * 1.6 - (0, 0, .45), TIP, .32), (b + (0, 0, 5.4), mast + d * .5 - (0, 0, .1), .22))
    iron = Quads()
    for z in (3.3, 5.3, 7.7): iron.box(b + (0, 0, z), b + (0, 0, z + .22), .5, uv="domeroof")
    out.append(Piece(iron, .075, .95))
    w = Quads(); n = 14; R = 1.55  # treadwheel, turning on Y
    pt = lambda a, r, y: WHEEL + np.array((r * math.cos(a), y, r * math.sin(a)))
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        for y in (-.55, .55): w.box(pt(a0, R, y), pt(a1, R, y), .16, .1, row=i, up=(0, 1, 0))
        m = (a0 + a1) / 2; w.box(pt(m, R - .06, -.55), pt(m, R - .06, .55), .06, .5, row=i + 4, up=tuple(pt(m, 1, 0) - WHEEL))
        if i % 2 == 0:
            for y in (-.55, .55): w.box(WHEEL + (0, y, 0), pt(a0, R, y), .1, row=i, up=(0, 1, 0))
    out.append(Piece(w, .09, .94, kind="wheel", path=((0, 0, 0),)))
    axle = Quads(); axle.box(WHEEL - (0, .95, 0), WHEEL + (0, .95, 0), .2)
    for y in (-.85, .85): axle.box(WHEEL * (1, 1, 0) + (-.7, y, 0), WHEEL + (0, y, 0), .18, row=2); axle.box(WHEEL * (1, 1, 0) + (.7, y, 0), WHEEL + (0, y, 0), .18, row=3)
    out.append(Piece(axle, .085, .95))
    rope = Quads(); rope.box(TIP * (1, 1, 0), TIP, .07, uv="rope"); out.append(Piece(rope, .10, .93, kind="rope", path=((0, 0, 0),)))
    line = Quads(); line.box(WHEEL + (0, 0, .1), mast + (.3, 0, .2), .05, uv="rope"); line.box(mast + (.3, 0, .2), TIP, .05, uv="rope"); out.append(Piece(line, .10, .93, path=((0, 0, 0),)))
    load = Quads(); c = TIP * (1, 1, 0); load.box(c + (-.6, 0, 0), c + (.6, 0, 0), .1, 1.0)
    for x, y in ((-.5, -.4), (.5, -.4), (.5, .4), (-.5, .4)): load.box(c + (x, y, 0), c + (0, 0, 1.25), .035, uv="rope")
    _bricks(load, c + (0, 0, .33), (1.0, .8, .55)); out.append(Piece(load, .10, .80, kind="load", path=((0, 0, 0),)))
    return out


def _bricks(q, c, size):
    """A neat stack of loose bricks."""
    x, y, z = [s / 2 for s in size]; c = np.asarray(c, float)
    P = lambda a, b, d: c + (a * x, b * y, d * z)
    for (a, b) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
        w = size[0] if a[1] == b[1] else size[1]; u0, u1 = 10, 10 + w * 23
        uv = [shape.plain_uv(u0, 3.70), shape.plain_uv(u1, 3.70), shape.plain_uv(u1, 3.70 + size[2]), shape.plain_uv(u0, 3.70 + size[2])]
        q.add([P(*a, -1), P(*b, -1), P(*b, 1), P(*a, 1)], uv)
    q.add([P(-1, -1, 1), P(1, -1, 1), P(1, 1, 1), P(-1, 1, 1)], [shape.plain_uv(10, 1.83), shape.plain_uv(10 + size[0] * 23, 1.83), shape.plain_uv(10 + size[0] * 23, 1.83 + size[1]), shape.plain_uv(10, 1.83 + size[1])])


def stock():
    out = []; n = 0
    for j in range(2):  # six pallets in two rows; the layers go one by one
        for i in range(3):
            c = np.array((-10.6 + i * 1.6, -7.2 + j * 1.35, 0)); q = Quads(); q.box(c + (-.62, 0, .06), c + (.62, 0, .06), .1, 1.05); out.append(Piece(q, .015 + .004 * n, .90))
            for k in range(3):
                q = Quads(); _bricks(q, c + (0, 0, .11 + .27 + k * .54), (1.2, 1.0, .54)); order = (2 - k) * 6 + n
                out.append(Piece(q, .02 + .004 * n + .004 * k, .34 + .46 * order / 18, path=((0, 0, .4),)))
            n += 1
    for x in (-5.6, -4.3):  # mortar troughs
        q = Quads(); c = np.array((x, -7.4, 0))
        for y in (-.75, .75): q.box(c + (-.5, y, .22), c + (.5, y, .22), .44, .08)
        for d in (-.48, .48): q.box(c + (d, -.75, .22), c + (d, .75, .22), .44, .08, row=3)
        u, v, w, h = shape.RECT["mortar"]
        q.add([c + (-.45, -.72, .34), c + (.45, -.72, .34), c + (.45, .72, .34), c + (-.45, .72, .34)], [(u + .005, v + .005), (u + w - .005, v + .005), (u + w - .005, v + h - .005), (u + .005, v + h - .005)])
        out.append(Piece(q, .05, .86))
    for k in range(4):  # one straight pile of timber
        for i in range(5):
            q = Quads(); y, z = -7.9 + i * .3, .28 + k * .27; q.box((5.4, y, z), (9.0, y, z), .25, row=i + k * 2); out.append(Piece(q, .02 + .01 * k, .30 + .1 * (3 - k) + .015 * i if k else .84))
    q = Quads()
    for x in (6.0, 8.4): q.box((x, -8.1, .08), (x, -6.5, .08), .16)
    out.append(Piece(q, .015, .85))
    seg = Quads()  # pieces of the blue ring on trestles
    for y in (-3.75, -3.35): seg.box((-12.2, y, .85), (-8.0, y, .85), .3, .3, uv="rim")
    out.append(Piece(seg, .36, .80)); q = Quads()
    for x in (-11.6, -10.1, -8.6):
        for y in (-3.95, -3.15): q.box((x, y, 0), (x, -3.55, .68), .1, row=2)
        q.box((x, -4.0, .68), (x, -3.1, .68), .1)
    out.append(Piece(q, .35, .85))
    return out


def tops():
    out = []
    for k in range(32): out.append(Piece(shape.roof(k), .785 + .035 * k / 32, path=((0, 0, .6),)))
    for k in range(48): out.append(Piece(shape.ring(k), .805 + .035 * k / 48, path=((0, 0, .8),)))
    # domes wait on cradles and are lifted into place
    seat = {"dome-1": (-11.8, -1.0, 4.6, 1.41), "dome1": (-8.7, -1.0, 4.6, 1.41), "domeporch": (-12.2, 1.9, 4.87, 1.09), "domeroof": (-9.8, 1.9, 6.83, .86)}
    home = {"dome-1": (-4.37, -.15), "dome1": (4.37, -.15), "domeporch": (0, -4.3), "domeroof": (0, -.15)}
    for i, (name, (x, y, z, r)) in enumerate(seat.items()):
        d = np.array((x - home[name][0], y - home[name][1], .55 - z)); high = np.array((d[0], d[1], 3.2)); over = np.array((0, 0, 3.2)); go = .842 + .012 * i
        rest = Piece(shape.dome(name), .36 + .01 * i, go, path=((0, 0, 1),)); rest.q.co = [c + d for c in rest.q.co]
        out += [rest, Piece(shape.dome(name), go, path=(d, high, over), dur=.05)]
        q = Quads()
        for a in (-.8, .8): q.box((x - r, y + a * r, .47), (x + r, y + a * r, .47), .15); q.box((x + a * r, y - r, .3), (x + a * r, y + r, .3), .15, row=3)
        for a in (-.8, .8):
            for b in (-.8, .8): q.box((x + a * r, y + b * r, 0), (x + a * r, y + b * r, .45), .14, row=5)
        out.append(Piece(q, .35, .92))
    return out


def ground():
    """Trodden earth under and inside the walls, hidden by the finished building."""
    q = Quads(); u, v, w, h = shape.RECT["soil"]; tex = lambda x, y: (u + w * (.5 + x / 18), v + h * (.5 + y / 18)); n = 32
    out = []
    for part, z in (("body", .03), ("tower-1", .025), ("tower1", .025), ("porch", .02)):
        q = Quads(); c = {"body": (0, 0), "porch": (0, -4.3), "tower-1": (-4.97, -.15), "tower1": (4.97, -.15)}[part]
        for i in range(n):
            ring = [wall(part, 360 * (i + d) / n, 0)[:2] for d in (0, 1)]; ring = [np.array(c) + (r - c) * (1 + .3 / np.linalg.norm(r - c)) for r in ring]
            q.add([(*c, z), (*ring[0], z), (*ring[1], z), (*c, z)], [tex(*c), tex(*ring[0]), tex(*ring[1]), tex(*c)], [np.array((0, 0, 1.))] * 4)
        out.append(Piece(q, .01, path=((0, 0, 0),)))
    return out


def everything():
    return ground() + walls() + openings() + scaffold() + crane() + stock() + tops()


def at(pieces, p, still=False):
    """Corners of every piece at progress p, and which pieces are there. `still`: nothing hangs in the air."""
    out, there = [], []
    for k in pieces:
        co = np.array(k.q.co); on = k.start + k.dur * still * (k.kind != "load") <= p < k.end; there.append(on)
        if on:
            co = co + k.offset(p)
            if k.kind == "wheel":
                a = p * 9 * 2 * math.pi * 2; c, s = math.cos(a), math.sin(a); d = co - WHEEL
                co = WHEEL + np.stack([d[:, 0] * c - d[:, 2] * s, d[:, 1], d[:, 0] * s + d[:, 2] * c], 1)
            elif k.kind == "load": co = co + (0, 0, lift(p))
            elif k.kind == "rope": low = co[:, 2] < TIP[2] / 2; co[low, 2] += lift(p) + 1.25
        else: co = np.repeat(co[:1] * (1, 1, 0) - (0, 0, 5), len(co), 0)
        out.append(co)
    return out, there
