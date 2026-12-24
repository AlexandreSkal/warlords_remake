"""Shape of the Citadel level 1 in metres (T183): front -Y, up +Z, ground at 0.

The body is a wide cone that closes towards the blue ring. Its walls are single
bricks: each one takes a real brick of the scan, and the length of a course is
fitted to its circle, so no seam exists. Everything is a list of loose quads
with corners, normals, texture coordinates and a tone (soot, damp, moss, age).
"""
import copy, functools, math

import numpy as np

SIZE = 4096
# places in the picture: left, top, width, height in pixels (paint.py fills them)
AREA = {
    "brick": (0, 0, 2392, 2180), "stone": (2404, 0, 1024, 1024), "timber": (2404, 1036, 1024, 1000), "roof": (2404, 2190, 1690, 1690),
    "banner": (3440, 0, 256, 512), "glass": (3708, 0, 256, 512), "slit": (3976, 0, 96, 256), "flame": (3976, 268, 96, 256), "ember": (3440, 524, 128, 128),
    "iron": (3580, 524, 224, 224), "rope": (3816, 536, 128, 128), "mortar": (3440, 664, 128, 128), "moss": (3816, 676, 256, 256), "soil": (3440, 1036, 512, 512),
    "dome-1": (0, 2190, 900, 900), "domeporch": (910, 2190, 700, 700), "domeroof": (1620, 2190, 520, 520), "door": (0, 3100, 586, 800), "ring": (0, 3920, 4096, 106), "rim": (0, 4032, 4096, 57),
}
AREA["dome1"] = AREA["dome-1"]
# bricks of the scan: top and bottom of each row, and its upright joints, in pixels
ROWS = [(52, 169, (176, 452, 825, 1073, 1200, 1544, 1943)), (169, 287, (143, 557, 911, 1237, 1685)), (287, 404, (151, 567, 911, 1243, 1688)),
        (404, 581, (16, 369, 690, 1065, 1520, 1823)), (581, 703, (94, 301, 444, 717, 1139, 1454, 1864)), (703, 891, (330, 665, 1020, 1182, 1311, 1698, 2028)),
        (891, 1059, (20, 420, 553, 971, 1170, 1597, 1833)), (1059, 1245, (242, 475, 860, 1143, 1423, 1710, 2007)), (1245, 1414, (137, 481, 666, 946, 1133, 1335, 1620, 1847, 2007)),
        (1414, 1589, (68, 311, 610, 860, 1139, 1538, 1688, 1823)), (1589, 1771, (16, 268, 528, 983, 1147, 1352, 1780)), (1771, 1925, (197, 440, 737, 1049, 1380, 1515, 1921)), (1925, 2100, (127, 502, 705, 1137, 1362, 1765))]
# blocks of the pale stone: left, top, right, bottom
BLOCKS = [(x0 // 2 + 2, y0 // 2 + 2, x1 // 2 - 2, y1 // 2 - 2) for y0, y1, xs in
          ((28, 339, (53, 475, 844, 1321, 1747)), (655, 972, (283, 653, 1016, 1376, 1886)), (972, 1288, (264, 719, 881, 1280, 1853)), (1288, 1528, (31, 405, 836, 1174, 1503)), (1528, 1762, (248, 705, 852, 1665, 2001)))
          for x0, x1 in zip(xs, xs[1:]) if x1 - x0 > 300]
METRE = 512  # pixels of the brick scan per metre of wall

WALL_TOP = {"body": 6.25, "tower-1": 4.65, "tower1": 4.65, "porch": 4.9}
# full circles; the towers and the porch start and end inside the body. Angle 0 is the front, + towards +X
ARC = {"body": (-180, 180), "tower-1": (-270, 90), "tower1": (-90, 270), "porch": (-180, 180)}
WINDOW, FOOTING = 36, 2  # degrees from the front; courses of dark red bricks


def circle(part, h):
    """Centre x, y and radius of a wall at height h."""
    if part == "body": return 0, -.1, 3.42 + 1.95 * max(0, 1 - h / 6.25) ** 1.25
    if part == "porch": t = max(0, 1 - h / 4.9); return 0, -4.05 - .95 * t, 1.02 + .22 * t
    side, t = int(part[5:]), max(0, 1 - h / 4.65)
    return side * (4.62 + .38 * t), -.1, 1.36 + .66 * t ** 1.15


def wall(part, a, h, out=0.0):
    """Point on the outside of a wall at angle a (degrees) and height h."""
    x, y, r = circle(part, h); s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
    return np.array((x + (r + out) * s, y - (r + out) * c, h))


def normal(part, a, h):
    n = np.cross(wall(part, a + .5, h) - wall(part, a - .5, h), wall(part, a, h + .05) - wall(part, a, h - .05))
    return n / np.linalg.norm(n)


def gap(part, p):
    """Distance from point p to the outside of a wall: below 0 is inside."""
    x, y, r = circle(part, min(p[2], WALL_TOP[part])); return math.hypot(p[0] - x, p[1] - y) - r


def buried(part, points):
    """True when a piece of this wall lies inside another part."""
    others = ("tower-1", "tower1", "porch") if part == "body" else ("body",)
    return any(all(gap(o, p) < -.03 and p[2] < WALL_TOP[o] for p in points) for o in others)


def at(area, x, y):
    """Texture coordinate of a place in an area: 0..1 from its left and its bottom."""
    u, v, w, h = AREA[area] if isinstance(area, str) else area
    return (u + x * w) / SIZE, 1 - (v + (1 - y) * h) / SIZE


def block(i):
    x0, y0, x1, y1 = BLOCKS[i % len(BLOCKS)]; u, v = AREA["stone"][:2]
    return u + x0, v + y0, x1 - x0, y1 - y0


def cut(i, long, high):
    """A piece of pale stone of this size in metres, at the same scale everywhere."""
    x, y, w, h = block(i); k = min(w / (long * 300), h / (high * 300), 1); w1, h1 = long * 300 * k, high * 300 * k
    return x + (w - w1) * ((i * 37) % 10) / 10, y + (h - h1) * ((i * 53) % 10) / 10, w1, h1


class Quads:
    """Loose quads: corners, normals, texture coordinates and tone, 4 of each per face."""

    def __init__(self):
        self.co, self.no, self.uv, self.tone = [], [], [], []

    def add(self, co, uv, no=None, tone=1.0):
        co = [np.asarray(c, float) for c in co]
        if no is None:
            n = np.cross(co[2] - co[0], co[3] - co[1])
            no = [n / max(np.linalg.norm(n), 1e-9)] * 4
        self.co += co; self.no += list(no); self.uv += [tuple(u) for u in uv]
        self.tone += [np.ones(3) * t for t in tone] if isinstance(tone, list) else [np.ones(3) * tone] * 4

    def join(self, o):
        self.co += o.co; self.no += o.no; self.uv += o.uv; self.tone += o.tone; return self

    def box(self, a, b, thick, wide=None, uv="timber", row=0, up=(0, 0, 1), tone=1.0):
        """A beam from a to b; the grain of the wood runs along it."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = b - a; n = np.linalg.norm(d); d = d / n
        side = np.cross(d, up)
        if np.linalg.norm(side) < .05: side = np.cross(d, (0, 1, 0))
        side = side / np.linalg.norm(side); top = np.cross(side, d)
        s, t = side * (wide or thick) / 2, top * thick / 2
        ring = [a - s - t, a + s - t, a + s + t, a - s + t]; end = [p + d * n for p in ring]
        wood = uv == "timber"; long = min(1, n / 4.0) if wood else 1
        for i in range(4):
            j = (i + 1) % 4; r = ((row + i) % 10) / 10 if wood else 0
            y0, y1 = r + .012, r + (.088 if wood else .988); x1 = .01 + .98 * long; face = uv
            if uv == "stone": face = cut(row + i, n, thick if i % 2 else wide or thick)
            self.add([ring[j], ring[i], end[i], end[j]], [at(face, .01, y1), at(face, .01, y0), at(face, x1, y0), at(face, x1, y1)], tone=tone)
        if uv == "stone": uv = cut(row, wide or thick, thick)
        E = .08 if wood else .9
        e = [at(uv, .02, .02), at(uv, E, .02), at(uv, E, E), at(uv, .02, E)]
        self.add(ring, e, tone=np.asarray(tone) * .8); self.add(end[::-1], e, tone=np.asarray(tone) * .8)

    def lathe(self, profile, centre, area, segments=24, disc=True, tone=1.0, turns=1):
        """Turn (height, radius) round an upright axis, with the picture as a disc or rolled round it."""
        arc = [0]
        for (h0, r0), (h1, r1) in zip(profile, profile[1:]): arc.append(arc[-1] + math.hypot(h1 - h0, r1 - r0))
        far = [x / arc[-1] for x in arc]
        for i in range(len(profile) - 1):
            (h0, r0), (h1, r1) = profile[i], profile[i + 1]
            m = np.array((h1 - h0, r0 - r1)); m = m / np.linalg.norm(m)
            for k in range(segments):
                a = [2 * math.pi * (k + d) / segments for d in (0, 1)]
                pt = lambda t, z, r: np.array((centre[0] + r * math.sin(t), centre[1] - r * math.cos(t), z))
                def tex(d, f):
                    if disc: q = .5 * (1 - f); return at(area, .5 + q * math.sin(a[d]), .5 - q * math.cos(a[d]))
                    x = (k * turns / segments) % 1; return at(area, x + d * turns / segments, f)
                nn = lambda t: np.array((m[0] * math.sin(t), -m[0] * math.cos(t), m[1]))
                self.add([pt(a[0], h0, r0), pt(a[1], h0, r0), pt(a[1], h1, r1), pt(a[0], h1, r1)], [tex(0, far[i]), tex(1, far[i]), tex(1, far[i + 1]), tex(0, far[i + 1])], [nn(a[0]), nn(a[1]), nn(a[1]), nn(a[0])], tone)


# ---- walls

def ogive(half, low, spring, apex, steps=6):
    """Pointed arch from the lower left corner round to the lower right one."""
    left = [(-half, low), (-half, (low + spring) / 2), (-half, spring)]
    for i in range(1, steps + 1): t = i / steps; left.append((-half * (1 - t * t), spring + (apex - spring) * t))
    return left + [(-x, z) for x, z in left[-2::-1]]


def hole(part, h0, h1):
    """Openings in one course: (from, to) in degrees. The stone frames cover their edges."""
    def half(w, low, spring, apex): return 0 if not low - .06 < (h0 + h1) / 2 < apex else w * (1 - max(0, (h0 - spring) / (apex - spring)) ** 2) + .12
    r = circle(part, h0)[2]; deg = lambda x: math.degrees(math.asin(min(1, x / r)))
    if part == "porch": x = half(.64, 0, 1.5, 2.57); return [(-deg(x), deg(x))] if x else []
    if part != "body": return []
    x = half(.44, 2.08, 3.0, 4.14); d = half(.8, 0, 1.7, 2.8); out = [(s * WINDOW - deg(x), s * WINDOW + deg(x)) for s in (-1, 1)] if x else []
    return out + ([(-deg(d), deg(d))] if d else [])


class Brick:
    """Angles, heights, pixels of its picture (left, right, bottom, top), how far it stands out, its tone."""

    def __init__(self, part, a0, a1, h0, h1, px, out, tone, footing):
        self.part, self.a0, self.a1, self.h0, self.h1, self.px, self.out, self.tone, self.footing = part, a0, a1, h0, h1, px, out, tone, footing
        self.corners = [wall(part, a, h) for a, h in ((a0, h0), (a1, h0), (a1, h1), (a0, h1))]


def weather(part, a, h, p):
    """Tone of the wall at a place: damp and moss at the foot, soot under the metal, dirt in the corners."""
    up = WALL_TOP[part] - h
    t = (1 - .42 * math.exp(-h / .45)) * (1 - .45 * math.exp(-up / .30))
    for o in (("tower-1", "tower1", "porch") if part == "body" else ("body",)):
        if h < WALL_TOP[o]: t *= 1 - .55 * math.exp(-abs(gap(o, p)) / .28)
    if part == "body" and h < 1.75 and abs(abs(a) - WINDOW) < 7: t *= 1 - .30 * math.exp(-(1.75 - h) / .7)
    wet = .75 * math.exp(-h / .8) * (.5 + .5 * math.sin(math.radians(a) * 3 + h * 2 + len(part))) * (.55 + .45 * (p[1] > 1))
    return t * (np.ones(3) * (1 - wet) + np.array((.66, .92, .50)) * wet)


@functools.lru_cache(None)
def bricks():
    rng = np.random.default_rng(11); out = []
    for index, part in enumerate(("body", "tower-1", "tower1", "porch")):
        lo, hi = ARC[part]; top = WALL_TOP[part]; h, k = 0.0, 0
        pale = [(rng.uniform(lo, hi), rng.uniform(.8, top - .6)) for _ in range({"body": 9, "porch": 1}.get(part, 3))]
        while h < top - .01:
            y0, y1, xs = ROWS[(10 - k + index * 4) % 13]; h1 = h + (y1 - y0) / METRE
            if top - h1 < .12: h1 = top
            r = circle(part, (h + min(h1, top)) / 2)[2]; length = 2 * math.pi * r * METRE
            low_px = y1; high_px = y1 - (min(h1, top) - h) * METRE if h1 > top else y0; h1 = min(h1, top)
            reps = max(1, round(length / 2048)); scale = 360 / (reps * 2048) if part == "body" else 360 / length; phase = rng.uniform(0, 360) if part == "body" else -rng.uniform(0, 1) * 2048 * scale
            joints = [x + 2048 * i for i in range(reps + 2) for x in xs]
            for x0, x1 in zip(joints, joints[1:]):
                a0, a1 = lo + phase + x0 * scale, lo + phase + x1 * scale
                if part == "body":
                    if x0 >= xs[0] + 2048 * reps: break
                    shift = 360 * math.floor((a0 + 180) / 360); a0, a1 = a0 - shift, a1 - shift
                else: 
                    if a1 <= lo or a0 >= hi: continue
                    c0, c1 = max(a0, lo), min(a1, hi); x0, x1 = x0 + (c0 - a0) / scale, x1 - (a1 - c1) / scale; a0, a1 = c0, c1
                base = x0 // 2048 * 2048; mid, zm = (a0 + a1) / 2, (h + h1) / 2; kind = rng.random(); age = np.clip(rng.normal(.76, .11), .5, .97)
                tone = age * np.array((1, 1, 1)) * (np.array((.74, .66, .62)) if kind < .13 else np.array((1.0, .93, .84)) if kind < .3 else 1)
                if any(((mid - a) * math.radians(1) * r / 1.0) ** 2 + ((zm - z) / .45) ** 2 < 1 + rng.random() * .4 for a, z in pale): tone = np.array((1.0, 1.0, 1.0)) * rng.uniform(.93, 1)
                footing = k < FOOTING
                if footing: tone = age * np.array((.60, .36, .33)) * 1.05
                proud = .07 if footing else rng.uniform(.02, .055) if rng.random() < .16 else 0
                pieces = [(a0, a1)]
                for g0, g1 in hole(part, h, h1):
                    pieces = [q for p0, p1 in pieces for q in ((p0, min(p1, g0)), (max(p0, g1), p1)) if q[1] - q[0] > .6]
                for p0, p1 in pieces:
                    n = math.ceil((p1 - p0) / (12 if part == "body" else 17))
                    for i in range(n):
                        b0, b1 = p0 + (p1 - p0) * i / n, p0 + (p1 - p0) * (i + 1) / n
                        out.append(Brick(part, b0, b1, h, h1, (x0 - base + (b0 - a0) / scale, x0 - base + (b1 - a0) / scale, low_px, high_px), proud, tone, footing))
                        out[-1].ends = (i == 0, i == n - 1)
            h, k = h1, k + 1
    for b in out: b.hidden = buried(b.part, b.corners)
    return out


def brick_quads(b, inner=0.0, whole=False):
    """The face of a brick, its edges when it stands out, and with `inner` its back, top and ends."""
    q = Quads(); f = lambda x, y: (x / SIZE, 1 - y / SIZE); (x0, x1, y0, y1) = b.px
    P = [(b.a0, b.h0), (b.a1, b.h0), (b.a1, b.h1), (b.a0, b.h1)]; uv = [f(x0, y0), f(x1, y0), f(x1, y1), f(x0, y1)]
    tone = [np.clip(b.tone * weather(b.part, a, h, c), 0, 1) for (a, h), c in zip(P, b.corners)]
    face = [wall(b.part, a, h, b.out) for a, h in P]; back = [wall(b.part, a, h, -inner) for a, h in P]; no = [normal(b.part, a, h) for a, h in P]
    q.add(face, uv, no, tone)
    e = min(14, (x1 - x0) / 4); dy = 14 * (1 if y1 < y0 else -1)
    edges = (((3, 2), [f(x0, y1 + dy), f(x1, y1 + dy), f(x1, y1), f(x0, y1)], True), ((1, 0), [f(x1, y0), f(x0, y0), f(x0, y0 - dy), f(x1, y0 - dy)], not b.footing), ((0, 3), [f(x0, y0), f(x0, y1), f(x0 + e, y1), f(x0 + e, y0)], b.ends[0] and not b.footing), ((2, 1), [f(x1, y1), f(x1, y0), f(x1 - e, y0), f(x1 - e, y1)], b.ends[1] and not b.footing))
    if b.out and not inner:
        for (i, j), t, on in edges:
            if on: q.add([face[i], face[j], wall(b.part, *P[j]), wall(b.part, *P[i])], t, tone=[tone[i] * .8, tone[j] * .8, tone[j] * .5, tone[i] * .5])
    if inner:
        dull = b.tone * .8
        q.add(back[::-1], uv[::-1], tone=dull)
        for (i, j), t in (((3, 2), [f(x0, y1 + 40), f(x1, y1 + 40), f(x1, y0 - 12), f(x0, y0 - 12)]), ((0, 3), uv), ((2, 1), uv)): q.add([face[i], face[j], back[j], back[i]], t, tone=dull)
    return q


# ---- iron domes, ring, roof

DOME = [(4.55, 1.36), (4.55, 1.49), (4.92, 1.47), (4.95, 1.37), (5.23, 1.29), (5.5, 1.12), (5.72, .91), (5.9, .62), (6.02, .29), (6.07, 0)]
DOME_PORCH = [(4.8, 1.02), (4.8, 1.14), (5.09, 1.13), (5.12, 1.06), (5.35, .99), (5.56, .86), (5.73, .67), (5.87, .43), (5.95, .2), (5.99, 0)]
DOME_ROOF = [(6.83, .86), (7.0, .8), (7.11, .7), (7.23, .5), (7.31, .3), (7.345, 0)]
AXIS = (0, -.1)
RING, RING_IN, RING_Z, ROOF_Z, STEP = 3.54, 3.22, (6.20, 6.86), 6.62, 1.52
HOME = {"dome-1": (-4.62, -.1), "dome1": (4.62, -.1), "domeporch": (0, -4.05), "domeroof": AXIS}


def dome(name):
    q = Quads()
    if name == "domeroof": q.lathe(DOME_ROOF, HOME[name], name, 20)
    else: q.lathe(DOME_PORCH if name == "domeporch" else DOME, HOME[name], name, 20 if name == "domeporch" else 24)
    return q


def ring(k, n=48, beams=True):
    """One of n pieces of the blue iron ring; every other piece rests on the end of a roof beam."""
    q = Quads(); a = [2 * math.pi * (k + d) / n for d in (0, 1)]
    p = lambda t, r, z: np.array((AXIS[0] + r * math.sin(t), AXIS[1] - r * math.cos(t), z))
    o = lambda t: np.array((math.sin(t), -math.cos(t), 0))
    f = lambda area, d, e: at(area, (k + d) / n, e)
    z0, z1 = RING_Z
    q.add([p(a[0], RING, z0), p(a[1], RING, z0), p(a[1], RING, z1), p(a[0], RING, z1)], [f("ring", 0, 0), f("ring", 1, 0), f("ring", 1, 1), f("ring", 0, 1)], [o(a[0]), o(a[1]), o(a[1]), o(a[0])])
    for (r0, h0), (r1, h1) in (((RING, z1), (RING_IN, z1)), ((RING_IN, z1), (RING_IN, ROOF_Z)), ((RING_IN, z0), (RING, z0))):
        q.add([p(a[0], r0, h0), p(a[1], r0, h0), p(a[1], r1, h1), p(a[0], r1, h1)], [f("rim", 0, 0), f("rim", 1, 0), f("rim", 1, 1), f("rim", 0, 1)])
    if k % 2 and beams:
        m = (a[0] + a[1]) / 2; q.box(p(m, RING_IN, z0 - .13), p(m, RING + .22, z0 - .13), .24, .2, row=k)
    return q


def roof(k, n=32):
    """One of n slices of the roof: the low part, the brick step and the raised part."""
    q = Quads(); a = [2 * math.pi * (k + d) / n for d in (0, 1)]
    p = lambda t, r, z: np.array((AXIS[0] + r * math.sin(t), AXIS[1] - r * math.cos(t), z))
    tex = lambda t, r: at("roof", .5 + .5 * r / RING * math.sin(t), .5 - .5 * r / RING * math.cos(t))
    top = ROOF_Z + .22; up = [np.array((0, 0, 1.))] * 4
    for r0, r1, z in ((RING_IN + .02, STEP, ROOF_Z), (STEP, .0, top)):
        q.add([p(a[0], r0, z), p(a[1], r0, z), p(a[1], r1, z), p(a[0], r1, z)], [tex(a[0], r0), tex(a[1], r0), tex(a[1], r1), tex(a[0], r1)], up)
    y0, y1, _ = ROWS[4]; w = 4864 // n; x = (k * w) % 2048
    f = lambda d, y: ((x + d * w) / SIZE, 1 - y / SIZE)
    q.add([p(a[0], STEP, ROOF_Z), p(a[1], STEP, ROOF_Z), p(a[1], STEP, top), p(a[0], STEP, top)], [f(0, y1), f(1, y1), f(1, y0), f(0, y0)], tone=.7)
    return q


# ---- door and windows

def opening(name):
    """Stone frame of the door or of a window; returns its stones, lowest first, and what fills it."""
    if name == "door":
        base = np.array((0, -6.32, 0.)); right = np.array((1., 0, 0)); out = np.array((0, -1., 0)); lean = np.array((0, .15, 0))
        outer, inner, depth, back = ogive(1.07, 0, 1.54, 3.12), ogive(.64, 0, 1.5, 2.57), .75, .34; low = 0
    else:
        side = int(name[6:]); a = WINDOW * side; low = 1.74
        r0, r1 = circle("body", 1.74)[2], circle("body", 4.7)[2]; n = wall("body", a, 0) - (0, -.1, 0); out = n * (1, 1, 0) / np.linalg.norm(n[:2])
        right = np.array((-out[1], out[0], 0)); lean = -out * (r0 - r1) / 2.96; base = np.array((0, -.1, 0)) + out * (r0 + .24)
        outer, inner, depth, back = ogive(.80, 1.74, 3.3, 4.70), ogive(.44, 2.08, 3.0, 4.14), .6, .28
    P = lambda x, z, d=0: base + right * x + lean * (z - low) - out * d + np.array((0, 0, z))
    stones = []
    for i in range(len(outer) - 1):
        (x0, z0), (x1, z1), (a0, b0), (a1, b1) = outer[i], outer[i + 1], inner[i], inner[i + 1]
        q = Quads(); wide = math.hypot(a0 - x0, b0 - z0); tall = math.hypot(x1 - x0, z1 - z0); s = cut(i * 5 + len(name), max(wide, .3), max(tall, .2)); T = lambda y, x: at(s, x, y); t = .80 + .2 * ((i * 37) % 10) / 10
        d = .03 * ((i * 7) % 3)  # no two stones lie quite level
        q.add([P(x0, z0, -d), P(a0, b0, -d), P(a1, b1, -d), P(x1, z1, -d)], [T(0, 0), T(0, 1), T(1, 1), T(1, 0)], tone=t)
        q.add([P(x1, z1, -d), P(x1, z1, depth), P(x0, z0, depth), P(x0, z0, -d)], [T(1, 0), T(1, .8), T(0, .8), T(0, 0)], tone=[t, t * .5, t * .5, t])
        q.add([P(a0, b0, -d), P(a0, b0, back), P(a1, b1, back), P(a1, b1, -d)], [T(0, 0), T(0, .6), T(1, .6), T(1, 0)], tone=[t, t * .6, t * .6, t])
        stones.append(((z0 + z1) / 2, q))
    fill = Quads(); low_z, high_z = inner[0][1], max(z for _, z in inner)
    # the door in its old picture: 1.2 m to each side, 3.2 m high
    F = (lambda x, z: at("door", .5 + .5 * x / 1.2, z / 3.2)) if name == "door" else (lambda x, z: at("glass", .5 + .5 * x / .44, (z - low_z) / (high_z - low_z)))
    for i in range(len(inner) // 2):
        (x0, z0), (x1, z1) = inner[i], inner[i + 1]
        fill.add([P(x0, z0, back), P(-x0, z0, back), P(-x1, z1, back), P(x1, z1, back)], [F(x0, z0), F(-x0, z0), F(-x1, z1), F(x1, z1)])
    q = Quads()
    if name == "door":  # threshold and two worn steps
        for i, (y, z, ends) in enumerate(((-6.42, .10, (-1.35, -.5, .35, 1.4)), (-6.88, .04, (-1.6, -.85, .1, .8, 1.55)))):
            for k, (x0, x1) in enumerate(zip(ends, ends[1:])): q.box((x0 + .012, y + .02 * (k % 2), z - .1 + .012 * (k % 3)), (x1 - .012, y + .02 * (k % 2), z - .1 + .012 * (k % 3)), .2, .46, uv="stone", row=k * 3 + i, tone=.72 + .06 * (k % 3))
    else:  # sill, longer than the frame
        [q.box(P(x0, 1.76, .1), P(x1, 1.76, .1), .2, .5, uv="stone", row=k * 4 + 1, tone=.82 + .08 * k) for k, (x0, x1) in enumerate(((-.93, -.33), (-.32, .38), (.39, .93)))]
    stones.append((outer[0][1], q))
    return sorted(stones, key=lambda s: s[0]), fill


def slit(part, a, h, tall=.72, wide=.17):
    """Arrow slit with a light behind it, between four stones."""
    q = Quads(); r = circle(part, h)[2]; n = normal(part, a, h); right = np.array((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)); up = np.cross(n, right); c = wall(part, a, h)
    P = lambda x, z, d: c + right * x + up * z + n * d
    x, z = wide / 2, tall / 2
    q.add([P(-x, -z, .03), P(x, -z, .03), P(x, z, .03), P(-x, z, .03)], [at("slit", 0, 0), at("slit", 1, 0), at("slit", 1, 1), at("slit", 0, 1)])
    for i, s in enumerate((-1, 1)):
        q.box(P(s * (x + .06), -z, .0), P(s * (x + .06), z, .0), .16, .13, uv="stone", row=i * 3 + 1, up=n, tone=.85)
        q.box(P(-x - .2, s * (z + .08), .02), P(x + .2, s * (z + .08), .02), .2, .17, uv="stone", row=i * 5 + 2, up=n, tone=.9)
    return q


SLITS = [("tower-1", -32, 3.55), ("tower1", 32, 3.55), ("tower-1", -150, 3.55), ("tower1", 150, 3.55), ("porch", -19, 3.75), ("porch", 0, 3.85), ("porch", 19, 3.75), ("body", 155, 4.3), ("body", 180, 4.3), ("body", -155, 4.3)]
# wall torches: part, angle, height
TORCHES = [("body", 148, 2.5), ("body", -148, 2.5)]  # only behind the house (owner, 2026-12-23)


def flame(q, c, size=1.0, twist=0):
    """Three tongues of fire that lean apart."""
    for k, (tall, off) in enumerate(((.60, .0), (.40, .075), (.33, .085))):
        t = 2.6 * k + twist; m = np.array((math.sin(t), math.cos(t))) * off * size; lean = np.array((math.sin(t * 1.7 + 1), math.cos(t * 1.7 + 1))) * .07 * size
        rings = [(z * tall * size, r * size * (1 if k == 0 else .72), w) for z, r, w in ((0, .075, 0), (.22, .115, .1), (.48, .085, -.5), (.76, .04, .35), (1, 0, 1.2))]
        P = lambda i, j: np.array((c[0] + m[0] + lean[0] * rings[i][2] + rings[i][1] * math.sin(j * math.tau / 5), c[1] + m[1] + lean[1] * rings[i][2] - rings[i][1] * math.cos(j * math.tau / 5), c[2] + rings[i][0]))
        for i in range(4):
            for j in range(5): q.add([P(i, j), P(i, j + 1), P(i + 1, j + 1), P(i + 1, j)], [at("flame", .1, i / 4), at("flame", .9, i / 4), at("flame", .9, i / 4 + .25), at("flame", .1, i / 4 + .25)])


def torch(part, a, h):
    """Iron basket on a bracket; returns the piece and the place of its light."""
    q = Quads(); n = normal(part, a, h) * (1, 1, 0); n = n / np.linalg.norm(n); c = wall(part, a, h); tip = c + n * .42
    q.box(c + (0, 0, -.32), c + (0, 0, .12), .05, .16, uv="iron", up=n); q.box(c + n * .0 + (0, 0, -.1), tip + (0, 0, -.1), .055, uv="iron")
    q.box(tip + (0, 0, -.5), tip + (0, 0, .1), .085, row=4)
    q.lathe([(tip[2] + .02, .05), (tip[2] + .08, .12), (tip[2] + .26, .15)], tip, "iron", 6, disc=False); flame(q, tip + (0, 0, .16), 1.15)
    return q, tip + n * .30 + (0, 0, .50)


def barrel(x, y, z=0.0, turn=0):
    q = Quads(); q.lathe([(z, .24), (z + .17, .30), (z + .36, .32), (z + .55, .30), (z + .72, .24)], (x, y), "timber", 10, disc=False, tone=.9, turns=1)
    q.lathe([(z + .69, .235), (z + .69, 0)], (x, y), "timber", 10, tone=.75)
    for h, r in ((.13, .295), (.54, .31)): q.lathe([(z + h, r + .004), (z + h + .07, r + .012)], (x, y), "iron", 10, disc=False)
    return q


def crate(x, y, z, size, turn):
    q = Quads(); c, s = math.cos(turn), math.sin(turn); d = np.array((c, s, 0)) * size / 2
    for k in range(3): q.box(np.array((x, y, z + size * (k + .5) / 3)) - d, np.array((x, y, z + size * (k + .5) / 3)) + d, size / 3 - .012, size, row=k * 3 + 1)
    for e in (-.8, .8): q.box(np.array((x, y, z - .005)) + d * e, np.array((x, y, z + size + .02)) + d * e, .07, size + .05, row=5, up=(c, s, 0), tone=.75)
    return q


def banner(x, y, turn):
    """Banner of the anvil on a pole with three feet."""
    q = Quads(); r = np.array((math.cos(turn), math.sin(turn), 0)); n = np.array((math.sin(turn), -math.cos(turn), 0)); c = np.array((x, y, 0.))
    q.box(c, c + (0, 0, 2.95), .09, row=2); q.box(c - r * .62 + n * .07 + (0, 0, 2.72), c + r * .62 + n * .07 + (0, 0, 2.72), .075, row=6)
    q.lathe([(2.93, .055), (3.02, .075), (3.18, 0)], (x, y), "iron", 5, disc=False)
    for k in range(3): t = 2.094 * k + .5; q.box(c + (.46 * math.sin(t), .46 * math.cos(t), 0), c + (0, 0, .62), .065, row=k)
    f = lambda u, v: c + r * (u - .5) * 1.0 + n * (.12 + .05 * math.sin(u * 9 + v * 3) * v + .10 * v * v) + (0, 0, 2.70 - 1.62 * v)
    for i in range(3):
        for j in range(3):
            g = [(i / 3, (j + 1) / 3), ((i + 1) / 3, (j + 1) / 3), ((i + 1) / 3, j / 3), (i / 3, j / 3)]
            co = [f(*p) for p in g]; uv = [at("banner", u, 1 - v) for u, v in g]; q.add(co, uv); q.add([p - n * .012 for p in co][::-1], uv[::-1], tone=.8)
    return q


def loose(q, c, size, tone=.8):
    """A neat stack of loose bricks round the point c."""
    x, y, z = [s / 2 for s in size]; c = np.asarray(c, float); y1 = ROWS[8][1]
    f = lambda u, v: ((u * METRE + 137) / SIZE, 1 - (y1 - v * METRE) / SIZE); P = lambda a, b, d: c + (a * x, b * y, d * z)
    for n, (a, b) in enumerate((((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)))):
        w = size[0] if a[1] == b[1] else size[1]; u = .9 * n
        q.add([P(*a, -1), P(*b, -1), P(*b, 1), P(*a, 1)], [f(u, 0), f(u + w, 0), f(u + w, size[2]), f(u, size[2])], tone=tone)
    q.add([P(-1, -1, 1), P(1, -1, 1), P(1, 1, 1), P(-1, 1, 1)], [f(1.2, 1.35), f(1.2 + size[0], 1.35), f(1.2 + size[0], 1.35 + size[1]), f(1.2, 1.35 + size[1])], tone=tone)


def chimney(x, y, z):
    """Chimney of the forge: bricks, an iron hood and embers inside. Smoke rises from here."""
    q = Quads(); s, tall = .46, 1.35; y1 = ROWS[8][1]; f = lambda u, v: ((u * METRE + 140) / SIZE, 1 - (y1 - v * METRE) / SIZE)
    ring = lambda e, h: [np.array((x + a * e, y + b * e, h)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    low, high, inn = ring(s, z), ring(s * .86, z + tall), ring(s * .55, z + tall)
    for i in range(4):
        j = (i + 1) % 4; q.add([low[i], low[j], high[j], high[i]], [f(i * .92, 0), f(i * .92 + .92, 0), f(i * .92 + .88, tall), f(i * .92 + .04, tall)], tone=[.45, .45, .62, .62])
        q.add([high[i], high[j], inn[j], inn[i]], [f(0, .7), f(.8, .7), f(.7, .85), f(.1, .85)], tone=.4)
        q.box(ring(s * .76, z + tall)[i], ring(s * .76, z + tall + .34)[i], .06, uv="iron")
    q.add([p - (0, 0, .06) for p in inn], [at("ember", 0, 0), at("ember", 1, 0), at("ember", 1, 1), at("ember", 0, 1)])
    q.lathe([(z + tall + .30, .60), (z + tall + .62, 0)], (x, y), "iron", 8)
    for i in range(4): j = (i + 1) % 4; q.box(ring(s * .98, z + tall - .2)[i], ring(s * .98, z + tall - .2)[j], .09, uv="iron")
    return q


def hatch(x, y, z, turn):
    """Trapdoor to the roof, left half open."""
    q = Quads(); r = np.array((math.cos(turn), math.sin(turn), 0)); n = np.array((-math.sin(turn), math.cos(turn), 0)); c = np.array((x, y, z))
    for s in (-1, 1): q.box(c - r * .62 + n * s * .5 + (0, 0, .08), c + r * .62 + n * s * .5 + (0, 0, .08), .2, .13, row=s + 3); q.box(c - n * .5 + r * s * .6 + (0, 0, .08), c + n * .5 + r * s * .6 + (0, 0, .08), .2, .13, row=s + 6)
    q.add([c - r * .55 - n * .45 + (0, 0, .03), c + r * .55 - n * .45 + (0, 0, .03), c + r * .55 + n * .45 + (0, 0, .03), c - r * .55 + n * .45 + (0, 0, .03)], [at("iron", 0, 0), at("iron", 1, 0), at("iron", 1, 1), at("iron", 0, 1)], tone=.25)
    a, b = c + n * .5 + (0, 0, .2), c + n * .82 + (0, 0, 1.05)  # lid against its stop
    for k in range(3): m = r * (k - 1) * .39; q.box(a + m, b + m, .06, .37, row=k * 2, up=np.cross(r, b - a))
    for e in (.22, .75): q.box(a + (b - a) * e - r * .57 - n * .04, a + (b - a) * e + r * .57 - n * .04, .06, .09, uv="iron")
    return q


def rock(x, y, size, seed):
    rng = np.random.default_rng(seed); q = Quads(); n = 6; b = block(seed); j = [[(1 + rng.uniform(-.25, .25)) for _ in range(n)] for _ in range(3)]
    P = lambda k, i: np.array((x + size * (1.0, .82, 0)[i] * j[i][k % n] * math.sin(k * math.tau / n), y - size * (1.0, .82, 0)[i] * j[i][k % n] * math.cos(k * math.tau / n), size * (-.1, .42, .68)[i]))
    for i in range(2):
        for k in range(n): q.add([P(k, i), P(k + 1, i), P(k + 1, i + 1), P(k, i + 1)], [at(b, k / n, i / 2), at(b, (k + 1) / n, i / 2), at(b, (k + 1) / n, i / 2 + .5), at(b, k / n, i / 2 + .5)], tone=[np.array((.42, .41, .36))] * 2 + [np.array((.62, .60, .56))] * 2)
    return q


def tuft(x, y, size, seed):
    """A few blades of dry grass."""
    rng = np.random.default_rng(seed); q = Quads()
    for k in range(5):
        t = rng.uniform(0, math.tau); w = np.array((math.cos(t), math.sin(t), 0)) * .035 * size; c = np.array((x, y, 0)) + rng.uniform(-.1, .1, 3) * (1, 1, 0) * size
        tip = c + np.array((math.sin(t) * rng.uniform(.1, .3), math.cos(t) * rng.uniform(.1, .3), rng.uniform(.3, .55))) * size
        co = [c - w, c + w, tip + w * .15, tip - w * .15]; uv = [at("moss", .1 * k, .1), at("moss", .1 * k + .08, .1), at("moss", .1 * k + .08, .9), at("moss", .1 * k, .9)]
        up = [np.array((0, 0, 1.))] * 4; q.add(co, uv, up, [.55, .55, 1., 1.]); q.add(co[::-1], uv[::-1], up, [1., 1., .55, .55])
    return q


def polar(a, r): return AXIS[0] + r * math.sin(math.radians(a)), AXIS[1] - r * math.cos(math.radians(a))


@functools.lru_cache(None)
def details():
    """Everything that makes the house lived in: (kind, quads). Lights are in lights()."""
    out = [("slit", slit(*s)) for s in SLITS] + [("torch", torch(*t)[0]) for t in TORCHES]
    out += [("chimney", chimney(*polar(128, 2.35), ROOF_Z)), ("hatch", hatch(*polar(-122, 2.35), ROOF_Z, math.radians(58)))]
    out += [("store", barrel(*polar(-78, 2.7), ROOF_Z)), ("store", barrel(*polar(-92, 2.6), ROOF_Z))]
    for s in (-1, 1):
        out += [("store", barrel(s * x, y)) for x, y in ((1.75, -6.0), (2.38, -5.85), (2.02, -6.6))]; out.append(("banner", banner(s * 3.75, -5.35, s * .30)))
    out.append(("store", crate(-6.0, -2.75, 0, .72, .5))); out.append(("store", crate(6.15, -2.7, 0, .62, -.3)))
    rng = np.random.default_rng(5)
    for k in range(46):  # stones and grass where the wall meets the earth
        a = rng.uniform(0, 360); p = min((wall(o, a, 0) for o in ("body", "tower-1", "tower1")), key=lambda p: -min(gap(o, p) for o in ("body", "tower-1", "tower1", "porch")))
        if abs(p[0]) < 2.7 and p[1] < 0 or min(gap(o, p) for o in WALL_TOP) < -.02: continue
        d = np.array((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)); q = p + d * rng.uniform(.12, .4)
        out.append(("rock", rock(q[0], q[1], rng.uniform(.10, .26), k)) if k % 3 == 0 else ("grass", tuft(q[0], q[1], rng.uniform(.8, 1.3), k)))
    return out


def lights():
    """Places of the warm lights: name, position, strength (1 = a wall torch)."""
    out = [("torch", torch(*t)[1], 1.0) for t in TORCHES]
    for s in (-1, 1): p = wall("body", s * WINDOW, 3.0); out.append(("window", p + normal("body", s * WINDOW, 3.0) * (1, 1, 0) * .7, .7))
    return out


def courses(widest=20):
    """The walls for far away: bricks side by side joined into longer pieces, none standing out."""
    q = Quads(); run = []

    def close():
        if not run: return
        a, z = run[0], run[-1]; tone = np.mean([b.tone for b in run], 0); f = lambda x, y: (x / SIZE, 1 - y / SIZE)
        P = [(a.a0, a.h0), (z.a1, a.h0), (z.a1, a.h1), (a.a0, a.h1)]; x0, x1, y0, y1 = a.px[0], z.px[1], a.px[2], a.px[3]; out = .06 if a.footing else .012
        co = [wall(a.part, t, h, out) for t, h in P]
        q.add(co, [f(x0, y0), f(x1, y0), f(x1, y1), f(x0, y1)], [normal(a.part, t, h) for t, h in P], [np.clip(tone * weather(a.part, t, h, c), 0, 1) for (t, h), c in zip(P, co)]); run.clear()
    for b in bricks():
        if b.hidden: close(); continue
        if run and (b.part, b.h0) == (run[-1].part, run[-1].h0) and abs(b.a0 - run[-1].a1) < .01 and abs(b.px[0] - run[-1].px[1]) < 1 and b.a1 - run[0].a0 < widest: run.append(b)
        else: close(); run.append(b)
    close(); return q


def finished(level=0):
    """The finished building as one list of quads; level 1 and 2 are for farther away."""
    q = Quads()
    if level == 2:
        q.join(courses())
        for name in ("dome-1", "dome1", "domeporch", "domeroof"):
            profile = {"domeporch": DOME_PORCH, "domeroof": DOME_ROOF}.get(name, DOME); q.lathe(profile[1::3] + [profile[-1]] * (len(profile) % 3 != 2), HOME[name], name, 10)
        for k in range(16): q.join(ring(k, 16, False)); q.join(roof(k, 16))
        for name in ("door", "window-1", "window1"):
            stones, fill = opening(name); q.join(fill)
            for _, s in stones: q.co += s.co[:4]; q.no += s.no[:4]; q.uv += s.uv[:4]; q.tone += s.tone[:4]
        for kind, d in details():
            if kind == "slit": q.co += d.co[:4]; q.no += d.no[:4]; q.uv += d.uv[:4]; q.tone += d.tone[:4]
            elif kind in ("chimney", "torch"): q.join(d)
        return q
    for b in bricks():
        if b.hidden: continue
        if level: b, keep = copy.copy(b), b; b.out = .07 if keep.footing else 0
        d = brick_quads(b)
        if level and not b.footing: d.co, d.no, d.uv, d.tone = d.co[:4], d.no[:4], d.uv[:4], d.tone[:4]
        q.join(d)
    for name in ("dome-1", "dome1", "domeporch", "domeroof"): q.join(dome(name))
    for k in range(48): q.join(ring(k))
    for k in range(32): q.join(roof(k))
    for name in ("door", "window-1", "window1"):
        stones, fill = opening(name); q.join(fill)
        for _, s in stones: q.join(s)
    for kind, d in details():
        if level == 0 or kind not in ("grass", "rock"): q.join(d)
    return q


def to_object(q, name, bpy):
    n = len(q.co)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(c) for c in q.co], [], [tuple(range(i, i + 4)) for i in range(0, n, 4)])
    mesh.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(q.uv, np.float32).ravel())
    tone = np.ones((n, 4), np.float32); tone[:, :3] = q.tone
    mesh.color_attributes.new("Tone", "FLOAT_COLOR", "CORNER").data.foreach_set("color", tone.ravel()); mesh.color_attributes.active_color_index = 0
    for f in mesh.polygons: f.use_smooth = True
    mesh.normals_split_custom_set_from_vertices([tuple(v) for v in q.no])
    o = bpy.data.objects.new(name, mesh); bpy.context.scene.collection.objects.link(o)
    return o
