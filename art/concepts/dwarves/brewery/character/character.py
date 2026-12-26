"""Final concept of the Dwarf Brewery: option A (VA01) as a solid in real materials (T468).

    blender -b --factory-startup -t 8 -P character.py -- <views: front,high,back,game> <out_dir> <warlords-media> [scale 0..1]

Front -Y, ground at 0; places, sizes and cameras of ../scale/blockout.py, in its units: build() makes
all of it FIT times as large at the end, and then it is in metres. Numbers in brackets are the parts of
../wbc2-details.md. Clay, shingles, iron, paint and light are those of the Trading Post and the Workshop
(../../trading-post/character/character.py), so that all look like one base. Every object keeps the
name of its part in o["part"], for the four sides, the stages and the high detail model.
"""
import importlib.util
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector, noise

VIEWS, OUT, MEDIA, *rest = sys.argv[sys.argv.index("--") + 1:]
K = float(rest[0]) if rest else 1.0
POST = Path(__file__).resolve().parents[2] / "trading-post/character/character.py"
spec = importlib.util.spec_from_file_location("trading_post_character", POST)
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)
W, F, Y, T, M = P.W, P.F, P.Y, P.T, P.M
UP = Vector((0, 0, 1))
FIT, DWARF = 0.85, 2.24  # metres of a dwarf beside a building (T420)
SPOTS = [(-7.4, -6.0), (-4.2, -8.6), (0.8, -8.4), (4.4, -7.2), (7.6, -3.6), (-8.4, -1.4), (-7.8, 3.4), (8.6, 1.4)]
HOME = Vector((-0.7, 0, 0))  # axis of the hall
TOWER = HOME + Vector((4.45, 3.7, 0))
TURRET = HOME + Vector((6.6, 3.85, 0))
DOOR, HALF, SPRING, RISE = -46, 1.42, 2.02, 0.95  # degrees from the front; half the opening, where the arch begins, its rise


def axes(angle):
    """Along the wall to the right, and outwards."""
    return W.axes(angle)


def at(home, angle, r, z=0.0):
    return home + axes(angle)[1] * r + UP * z


def radius(z):
    """[7] Outer line of the hall, bulging and much wider at the foot."""
    return 6.43 - 1.81 * (max(0.0, z) / 3.4) ** 1.83


def slant(z):
    return 1.81 * 1.83 / 3.4 * (z / 3.4) ** 0.83


# ---------------------------------------------------------------- materials
def gold():
    """[11, 15] Pale old brass, brown in the hollows."""
    g = T.Graph("gold")
    p = g.attr("position").outputs["Vector"]
    a, b = g.noise(p, 8, 5), g.noise(p, 40, 4)
    c = g.mix(g.step(a, 0.35, 0.65), (0.520, 0.340, 0.105), (0.830, 0.620, 0.260))
    c = g.mix(g.math("MULTIPLY", g.step(b, 0.55, 0.7), 0.4), c, (0.240, 0.140, 0.045))
    c = g.mix(g.step(g.crevice(0.08), 0.72, 0.2), c, (0.080, 0.045, 0.016))
    return g.finish(c, 0.42, b, 0.004, 0.55)


M["gold"] = gold()
M["hollow"] = W.tinted("plank", (0.07, 0.06, 0.06))
M["blind"] = Y.stone("blind", (0.110, 0.052, 0.022), (0.290, 0.150, 0.066))
M["arch"] = Y.over(M["bluestone"].copy(), "MULTIPLY", (1.45, 1.40, 1.35))
M["ochre"] = P.clay((1.90, 1.56, 1.22))
M["golden"] = W.tinted("plank", (1.16, 1.46, 1.38))
M["rim"] = Y.over(M["slab"].copy(), "MULTIPLY", (0.66, 0.66, 0.70))
M["stave"] = Y.over(M["dome iron"].copy(), "MULTIPLY", (0.62, 0.62, 0.66))
M["stave"] = Y.over(M["stave"], "MIX", (0.008, 0.008, 0.009), "crease")


# ---------------------------------------------------------------- shapes
class Curve:
    """A smooth line of (radius, height) from the top down; at(s) goes on straight past both ends."""

    def __init__(self, points):
        p = [Vector(q) for q in points]
        p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
        self.pts = []
        for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
            for i in range(24):
                t = i / 24
                self.pts.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
        self.pts.append(p[-2])
        self.run = [0.0]
        for a, b in zip(self.pts, self.pts[1:]):
            self.run.append(self.run[-1] + (b - a).length)
        self.long = self.run[-1]

    def at(self, s):
        """Radius, height and the normal in that plane."""
        i = next((k for k in range(len(self.pts) - 1) if self.run[k + 1] >= s), len(self.pts) - 2)
        a, b = self.pts[i], self.pts[i + 1]
        d = (b - a).normalized()
        q = a + d * (s - self.run[i])
        return max(0.0, q.x), q.y, Vector((-d.y, d.x))


def shingled(name, home, curve, rows, wide, mat="golden"):
    """[2, 5, 14] Rows of shingles round an axis. rows: length of each row that is seen, from the top down."""
    pieces, top = [], 0.0
    k = curve.long / sum(rows)
    for row, long in enumerate(rows):
        long *= k
        low = max(curve.at(top + long)[0], curve.at(top)[0])
        w = wide * (0.62 + 0.38 * min(1.0, long / 0.30))
        count = max(7, round(math.tau * low / w))
        step = math.tau / count
        w = step * low
        turn = random.uniform(-0.06, 0.06)
        for i in range(count):
            def place(u, s, h, a0=step * (i + 0.5 * (row % 2) + turn), top=top, low=low):
                r, z, n = curve.at(top + s)
                return home + T.around(a0 + u / low, r + n.x * h, z + n.y * h)
            pieces.append((place, w, long))
        top += long
    P.shingles(name, mat, pieces)


def lining(name, home, curve, mat="under"):
    """What the shingles lie on."""
    Y.turned(name, [(max(0.0, q.x - 0.03), q.y - 0.02) for q in curve.pts[::4]], mat, Matrix.Translation(home), 0, 128, grain=lambda v: v)


def cut_where(o, gone):
    """Take away the faces whose middle is inside one of the openings."""
    P.cut(o, [f.index for f in o.data.polygons if any(g(f.center) for g in gone)])


def almond_hole(p, out, h, w):
    """Inside the middle of the frame of a window."""
    out = out.normalized()
    right = UP.cross(out).normalized()
    up = out.cross(right)

    def inside(c):
        d = c - p
        if d.length > h:
            return False
        y = d.dot(up) / (h * 0.40)
        return abs(y) < 1 and abs(d.dot(right)) < w * 0.36 * (1 - y * y) ** 0.85
    return inside


def pole(name, p, high, r, ball, mat):
    """[1, 15]"""
    T.PART = name
    Y.turned("collar", [(r * 2.3, -0.12), (r * 2.3, 0.02), (r * 1.9, 0.07), (r, 0.09)], "iron", Matrix.Translation(p), 0, 40, rust=lambda v: 0.5)
    Y.rod("iron", p, p + UP * high, r * 1.08, r * 0.92, 24)
    sphere("ball", p + UP * (high + ball * 0.7), ball, mat, 0.3)


def sphere(name, c, r, mat, rust=0.3, seg=40, wobble=0.0):
    f = rust if callable(rust) else lambda v: rust
    Y.turned(name, [(r * math.sin(math.pi * i / 40), -r * math.cos(math.pi * i / 40)) for i in range(41)], mat, Matrix.Translation(c), wobble, seg, rust=f, edge=lambda v: 1.0)


def beds(k):
    return lambda a, z, v: tuple(q * k for q in W.beds(a, z, v))


# ---------------------------------------------------------------- hall
WINDOWS = [(a, 1.55) for a in (-2.5, 13, 33, 50, 67, 83)]  # [8]


def hall_window(angle, z):
    right, out = axes(angle)
    return at(HOME, angle, radius(z) - 0.02, z), out + UP * slant(z)


def door_at(x, h, d=0.0):
    """[9] The door leans back with the wall. x: along it, h: up along it, d: out of it."""
    right, out = axes(DOOR)
    c, s = math.cos(LEAN), math.sin(LEAN)
    return HOME + out * 6.36 + right * x + (UP * c - out * s) * h + (out * c + UP * s) * d


LEAN = math.radians(18.5)
HIGH = (door_at(0, 1) - door_at(0, 0)).normalized()
FORE = (door_at(0, 0, 1) - door_at(0, 0)).normalized()


def arch(x, grow=0.0):
    """Height of the opening at x."""
    return SPRING + (RISE + grow) * math.sqrt(max(0.0, 1 - (x / (HALF + grow)) ** 2))


def in_door(c):
    d = c - door_at(0, 0)
    x, h = d.dot(axes(DOOR)[0]), d.dot(HIGH)
    return d.dot(axes(DOOR)[1]) > -2 and abs(x) < HALF + 0.12 and h < arch(x, 0.12)


def hall():
    T.PART = "hall-wall"  # [7]
    n = 250
    o = Y.turned("wall", [(radius(z), z) for z in (3.46 * i / n for i in range(n + 1))], "ochre", Matrix.Translation(HOME), 0.05, 1500, None, beds(0.58), 3.30)
    cut_where(o, [in_door] + [almond_hole(*hall_window(*w), 1.6, 0.66) for w in WINDOWS])
    for i, (a, z) in enumerate(WINDOWS):
        T.PART = f"hall-window-{i}"
        p, out = hall_window(a, z)
        Y.window(p, out, radius(z), 1.62, 0.68)
    T.PART = "stone-rim"  # [6]
    Y.turned("bed", [(4.70, 3.38), (4.70, 3.45), (4.10, 3.60)], "under", Matrix.Translation(HOME), 0, 128, grain=lambda v: v)  # closes the gaps between the stones
    for i in range(36):
        p = at(HOME, i * 10 + random.uniform(-0.5, 0.5), 4.70, 3.47)
        if (p - TOWER).xy.length > 1.35:
            P.cushion("rim", p, (0.795, 0.64, 0.42 * random.uniform(0.94, 1.06)), i * 10 + random.uniform(-2, 2), 0.24)
    T.PART = "belt"  # [5]
    belt = Curve([(3.08, 5.00), (3.42, 4.81), (3.80, 4.50), (4.13, 4.12), (4.36, 3.72), (4.47, 3.52)])
    lining("belt", HOME, belt)
    shingled("belt", HOME, belt, [1] * 8, 0.40)
    T.PART = "hollow"
    Y.turned("hollow", [(3.05, 4.95), (2.98, 4.62), (0.0, 4.60)], "hollow", Matrix.Translation(HOME), 0, 96, grain=lambda v: v)
    Y.turned("core", [(2.05, 4.60), (2.05, 5.55)], "hollow", Matrix.Translation(HOME), 0, 96, grain=lambda v: v)  # nobody looks through below the cap
    T.PART = "timber-ring"  # [3] twelve straight beams, mitred
    r0, r1 = 2.92, 3.36
    for i in range(12):
        t = math.tan(math.radians(15))
        right, out = axes(i * 30)
        g = 0.006
        m = Matrix.Translation(HOME + UP * 4.965) @ Matrix((right, UP, -out)).transposed().to_4x4()
        shape = [(-r1 * t + g, -r1), (r1 * t - g, -r1), (r0 * t - g, -r0), (-r0 * t + g, -r0)]
        o = Y.plate("rail", shape, 0.25, m, 0.016)
        seed = Y.SEED()
        inv = m.inverted()
        a, tone = o.data.attributes["grain"], random.random()
        a.data.foreach_set("vector", [q for v in o.data.vertices for q in Vector(((inv @ v.co).z, (inv @ v.co).y, (inv @ v.co).x)) + seed])
        o.data.attributes["tone"].data.foreach_set("value", [tone] * len(o.data.vertices))
    for i in range(6):  # [4]
        T.PART = f"spoke-{i}"
        right, out = axes(30 + i * 60)
        z = 5.205 + random.uniform(-0.01, 0.01)
        F.beam(HOME + out * 1.0 + UP * z, HOME + out * random.uniform(3.42, 3.50) + UP * z, 0.38, 0.23, right, 1.0, "rail", 0.014)
    T.PART = "cap"  # [2]
    cap = Curve([(0.05, 7.20), (0.40, 6.90), (0.95, 6.52), (1.55, 6.14), (2.10, 5.74), (2.45, 5.44), (2.66, 5.35)])
    lining("cap", HOME, cap)
    Y.turned("cap", [(2.60, 5.34), (2.52, 5.33), (0.0, 5.60)], "under", Matrix.Translation(HOME), 0, 96, grain=lambda v: v)
    shingled("cap", HOME, cap, [0.7, 0.75, 0.8, 0.9, 1, 1, 1, 1, 1, 1], 0.42)
    pole("hall-pole", HOME + UP * 7.16, 1.22, 0.095, 0.145, "iron")


# ---------------------------------------------------------------- door
def door():
    right, out = axes(DOOR)
    line = [(HALF * 1.06 * math.cos(math.pi * i / 40), SPRING + RISE * 1.06 * math.sin(math.pi * i / 40)) for i in range(41)] + [(-HALF * 1.06, -0.2), (HALF * 1.06, -0.2)]
    T.PART = "door"  # [10]
    Y.plate("black", line, 0.05, Y.basis(door_at(0, 0, -0.10), right, HIGH), 0)
    n, w = 10, 2 * HALF
    for i in range(n):  # five planks in each leaf, sawn off along the arch
        gap = 0.030 if i in (n // 2 - 1, n // 2) else 0.017
        x0, x1 = -HALF + w * i / n + gap, -HALF + w * (i + 1) / n - gap
        edge = [x0 + (x1 - x0) * k / 6 for k in range(7)]
        Y.plate("leaf", [(e, arch(e) - 0.02) for e in edge] + [(x1, -0.05), (x0, -0.05)], 0.11, Y.basis(door_at(0, 0, 0.0 + 0.016 * (i % 2)), right, HIGH), 0.010)
    T.PART = "door-arch"  # [9] separate rough blocks
    a, b, deep = HALF + 0.21, RISE + 0.21, 0.66
    for s in (-1, 1):
        z = -0.06
        for tall in (0.55, 0.50, 0.53, 0.50):
            k = random.uniform(0.94, 1.08)
            Y.brick("arch", (0.46 * k, deep * random.uniform(0.92, 1.08), tall - 0.022), Y.basis(door_at(s * a, z + tall / 2, 0.10), right, HIGH), 0.042)
            z += tall
    for x, h, d, long in W.arc(a, b, 8):
        u = right * d[0] + HIGH * d[1]
        Y.brick("arch", (long - 0.022, deep * random.uniform(0.92, 1.08), 0.47 * random.uniform(0.94, 1.08)), Y.basis(door_at(x, SPRING + h, 0.10), right * d[1] - HIGH * d[0], u), 0.042, 1.22)
    for s, name in ((-1, "left"), (1, "right")):  # [11]
        T.PART = f"knocker-{name}"
        c = door_at(s * 0.34, 1.72, 0.10)
        m = Y.basis(c, right, HIGH)
        head = [(0.0, -0.17), (0.07, -0.165), (0.115, -0.12), (0.13, -0.05), (0.13, 0.0), (0.152, 0.02), (0.158, 0.05), (0.135, 0.10), (0.085, 0.155), (0.035, 0.20), (0.0, 0.235)]
        Y.turned("head", [q for q in head], "gold", m, 0.004, 40)
        Y.turned("rose", [(0.10, 0.0), (0.10, 0.05), (0.0, 0.05)], "gold", Y.axis(c - FORE * 0.08, c), 0, 32)
        ring = c - HIGH * 0.31 + FORE * 0.11
        F.round_bar("gold", [ring + right * 0.195 * math.sin(t) + HIGH * 0.195 * math.cos(t) for t in (math.tau * q / 40 for q in range(40))], 0.045, 14, True)
    T.PART = "door-sill"  # [12] its front edge is round like the wall
    prof = [(5.9, 0.0), (5.9, 0.15)] + [(5.9 + 1.12 * i / 14, 0.15) for i in range(1, 15)] + [(7.07, 0.135), (7.11, 0.10), (7.13, 0.05), (7.14, 0.0)]
    n, half, seed, verts, crease = 90, 15.2, Y.SEED(), [], []
    for i in range(n + 1):
        t = -half + 2 * half * i / n
        end = min(1.0, (half - abs(t)) / 0.5)
        for r, z in prof:
            v = at(HOME, DOOR + t, r + 0.05 * noise.noise(Vector((t * 0.35, 0, 3)) + seed) * (r > 6.5), z)
            v.z = max(0.0, (v.z + (0.022 * noise.noise(v * 2.3 + seed) - 0.02 * math.exp(-(t / 6) ** 2)) * (z > 0.1)) * (0.8 + 0.2 * end))
            verts.append(v)
            crease.append(0.0)
    k = len(prof)
    faces = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j)[::-1] for i in range(n) for j in range(k - 1)] + [tuple(range(k)), tuple(n * k + j for j in reversed(range(k)))]
    o = Y.mesh("sill", verts, faces, "ramp", tone=[0.8] * len(verts), crease=crease)
    o.data.set_sharp_from_angle(angle=math.radians(50))


# ---------------------------------------------------------------- tower and turret
def tower_window(home, name, angle, z, r, h, w, blind=False):
    T.PART = name
    Y.window(at(home, angle, r - 0.02, z), axes(angle)[1], r, h, w)
    if blind:  # [17]
        Y.LAST.data.materials[0] = M["blind"]


def tower():
    r = lambda z: 1.66 + 0.19 * (1 - z / 5.3) ** 1.6  # noqa: E731
    T.PART = "tower-wall"  # [13]
    slits = [(-12, 4.42, 0.84, 0.40), (28, 3.45, 0.86, 0.40)]
    blind = (50, 2.70, 0.78, 0.37)
    o = Y.turned("wall", [(r(5.2 * i / 330), 5.2 * i / 330) for i in range(331)], "ochre", Matrix.Translation(TOWER), 0.03, 560, None, beds(0.48), 4.95)
    cut_where(o, [almond_hole(at(TOWER, a, r(z), z), axes(a)[1], h, w) for a, z, h, w in slits + [blind]])
    for i, (a, z, h, w) in enumerate(slits):  # [16]
        tower_window(TOWER, f"tower-window-{i}", a, z, r(z), h, w)
    tower_window(TOWER, "tower-window-blind", blind[0], blind[1], r(blind[1]), *blind[2:], True)
    T.PART = "tower-roof"  # [14] bulging below, straight tip
    roof = Curve([(0.04, 8.00), (0.42, 7.55), (0.82, 7.06), (1.22, 6.58), (1.62, 6.10), (1.87, 5.68), (1.90, 5.34), (1.76, 5.04)])
    lining("roof", TOWER, roof)
    Y.turned("soffit", [(1.74, 5.03), (1.5, 5.08)], "under", Matrix.Translation(TOWER), 0, 96, grain=lambda v: v)
    shingled("roof", TOWER, roof, [0.6, 0.7, 0.8, 0.85, 0.9, 0.95, 1, 1.05, 1.1, 1.1, 1.1], 0.44)
    pole("tower-pole", TOWER + UP * 7.92, 0.60, 0.075, 0.14, "gold")

    T.PART = "turret-wall"  # [18]
    o = Y.turned("wall", Y.line(0.60, 0.55, 0, 4.12, 260), "ochre", Matrix.Translation(TURRET), 0.02, 240, None, beds(0.36), 3.95)
    cut_where(o, [almond_hole(at(TURRET, 20, 0.565, 3.05), axes(20)[1], 0.74, 0.32)])
    T.PART = "turret-lip"
    Y.turned("lip", [(0.56 + 0.065 * math.cos(t), 4.12 + 0.065 * math.sin(t)) for t in (math.pi + math.tau * i / 20 for i in range(21))], "pale clay", Matrix.Translation(TURRET), 0.012, 96)
    Y.turned("lip", [(0.57, 4.14), (0.0, 4.14)], "pale clay", Matrix.Translation(TURRET), 0, 48)
    tower_window(TURRET, "turret-window", 20, 3.05, 0.565, 0.74, 0.32)  # [20]
    T.PART = "iron-ball"  # [19]
    c, glow = TURRET + UP * 4.62, Vector((-0.30, -0.72, 0.60)).normalized()
    sphere("ball", c, 0.57, "dome iron", lambda v: 1.35 * max(0.0, 1 - ((v - c).normalized() - glow).length / 0.75) + 0.3 * max(0.0, 1 - (v.z - 4.05) / 0.25), 128, 0.004)
    d = Vector((0.96, -0.22, 0.12)).normalized()  # bolt
    Y.turned("bolt", [(0.075, 0.0), (0.075, 0.05), (0.040, 0.055), (0.040, 0.13), (0.072, 0.135), (0.078, 0.17), (0.055, 0.20), (0.0, 0.21)], "iron", Y.axis(c + d * 0.55, c + d), 0, 28, rust=lambda v: 0.4)


# ---------------------------------------------------------------- before the wall
def barrel(i, angle):
    """[21] Cast like a cask: sixteen staves, four raised hoops, flat lid."""
    T.PART = f"barrel-{i}"
    p = at(HOME, angle, 7.02)
    m = Matrix.Translation(p) @ Matrix.Rotation(random.uniform(0, 1), 4, "Z")
    r = lambda z: 0.565 - 0.135 * abs((z - 0.56) / 0.56) ** 2.1  # noqa: E731

    def staves(a, z, v):
        f = (a / math.tau * 16) % 1.0
        k = math.exp(-(min(f, 1 - f) / 0.07) ** 2)
        return -0.014 * k, 0.8 * k
    Y.turned("cask", [(r(1.12 * j / 60), 1.12 * j / 60) for j in range(61)] + [(0.40, 1.13), (0.375, 1.12), (0.37, 1.06)], "stave", m, 0.006, 384, None, staves, rust=lambda v: 0.05 + 0.3 * max(0.0, 1 - v.z / 0.2))

    def boards(a, z, v):
        f = (v.x / 0.185 + 0.5) % 1.0
        k = math.exp(-(min(f, 1 - f) / 0.06) ** 2)
        return 0.0, 0.8 * k
    Y.turned("lid", [(0.38 * (1 - j / 40), 1.07) for j in range(41)], "stave", m, 0, 160, None, boards, rust=lambda v: -0.35)
    for z in (0.10, 0.38, 0.72, 1.02):
        s = [(r(z - 0.05) - 0.01, z - 0.055), (r(z - 0.05) + 0.030, z - 0.050), (r(z) + 0.042, z), (r(z + 0.05) + 0.030, z + 0.050), (r(z + 0.05) - 0.01, z + 0.055)]
        Y.turned("hoop", s, "dome iron", m, 0.002, 128, rust=lambda v: 0.05)


def rail():
    """[22] Six posts in three pairs, one rod in each."""
    for i, pair in enumerate(((4, 17), (31, 44), (56, 69))):
        T.PART = f"rail-{i}"
        ends = [at(HOME, t, 6.87) for t in pair]
        for p in ends:
            Y.turned("post", [(0.125, 0.0), (0.125, 0.05), (0.095, 0.09), (0.082, 0.14), (0.078, 0.66), (0.100, 0.68), (0.100, 0.72), (0.07, 0.75)], "iron", Matrix.Translation(p), 0.004, 32, rust=lambda v: 0.25 + 0.5 * max(0.0, 1 - v.z / 0.3))
            sphere("knob", p + UP * 0.85, 0.135, "iron")
        Y.rod("iron", ends[0] + UP * 0.62, ends[1] + UP * 0.62, 0.055, 0.055, 16)


def build():
    random.seed(468)
    hall()
    door()
    tower()
    for i, angle in enumerate((-19.5, -8)):
        barrel(i, angle)
    rail()
    for o in bpy.data.objects:  # nothing below the ground; from here on in metres
        if o.type == "MESH":
            for v in o.data.vertices:
                v.co.z = max(v.co.z, 0.0)
                v.co *= FIT


if __name__ == "__main__":
    build()
    points = [v.co for o in bpy.data.objects if o.type == "MESH" for v in o.data.vertices]
    print("size", [(round(min(p[i] for p in points), 2), round(max(p[i] for p in points), 2)) for i in range(3)], len(points))
    s, bg, sun, so, cam, co = T.studio(max(16, int(64 * K)))

    def shot(name, pitch, back, target, dist, size):
        p, side = math.radians(pitch), 1 if back else -1
        co.location = Vector(target) + Vector((0, side * dist * math.cos(p), dist * math.sin(p)))
        co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
        s.render.resolution_x, s.render.resolution_y = (int(x * K) for x in size)
        s.render.filepath = f"{OUT}/{name}.png"
        bpy.ops.render.render(write_still=True)

    for view in VIEWS.split(","):  # light of the Workshop, cameras of ../scale/blockout.py
        if view == "game":
            sys.path.insert(0, str(POST.parents[2] / "armory/solid"))
            import field
            step = at(HOME, DOOR, 7.3) * FIT
            field.battlefield((6.4, 9.4), (step.x, step.y), (-15.5, -13.5), 22, 42000)
            field.dwarves(MEDIA, SPOTS)
            for o in bpy.data.objects:  # field.py makes them 1.40 m
                if o.type == "EMPTY" and o.name.startswith("dwarf"):
                    o.scale *= DWARF / 1.40
                    o.location.z *= DWARF / 1.40
            s.render.film_transparent = False
            bg.inputs["Strength"].default_value, sun.energy, sun.angle = 0.80, 2.6, math.radians(9)
            so.rotation_euler = (math.radians(46), 0, math.radians(-42))
            cam.type, cam.angle = "PERSP", math.radians(54)
            shot("game", 38, False, (0, 0.5, 0), 20.0 / math.tan(math.radians(27)), (2048, 1152))
        else:
            bg.inputs["Strength"].default_value, sun.energy = 0.95, 2.3
            so.rotation_euler = (math.radians(48), 0, math.radians(-28) + (math.pi if view == "back" else 0))
            cam.type, cam.ortho_scale = "ORTHO", 13.4
            shot(view, 0 if view == "front" else 38, view == "back", (0, 0, 3.3 if view == "front" else 1.9), 60, (1408, 1408))
