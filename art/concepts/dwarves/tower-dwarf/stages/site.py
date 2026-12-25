"""Sides and construction stages of the Dwarf Tower (T354), from the solid of VA03.

    blender -b --factory-startup -t 10 -P site.py -- <stage 1|2|3> <pictures,...> <out_dir> [scale 0..1] [Smith Attack.glb] [Smith Walk.glb]

Every stage starts from ../character/tower.py: a part is there or not, and the two walls
under work are the same walls cut at a height, hollow, with the same surface. So nothing
moves from one stage to the next. Metres, front -Y, `left` is the tower's own left (+X).

Pictures: front, left, back, right   one building without crane, stock and people: stage 3
                                     straight on, stages 1 and 2 from 30 degrees above
          high, rear                 game angle, front and back, with the crane
          game                       the whole site, shadows on a clear ground (compose.py)
          flat-front, flat-left ...  straight on without scaffolding, for check_sides.py
`game` goes alone; the others can share one run, each hides what it does not show.
"""
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Euler, Matrix, Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "character"))
import tower as T  # noqa: E402

STAGE, VIEWS, OUT, *rest = sys.argv[sys.argv.index("--") + 1:]
STAGE, VIEWS = int(STAGE), VIEWS.split(",")
K = float(rest[0]) if rest else 1.0
SMITH = rest[1:]
THICK = 0.52                          # of a clay wall
LIFT = 0.17                           # one layer of rammed clay
CUT = {1: 0.86, 2: 5.02}              # lowest top of the unfinished wall
FORMS = (30, 210)                     # middle of the two shutters, degrees from the front
LADDERS = ((-45, 3.62), (135, 1.42))  # degrees, height of the platform it reaches
LEVELS = (1.36, 3.56)                 # platforms: under the lower band, over the lower crown
HAVE = {1: (), 2: ("foot", "lower-band", "lower-crown", "lower-windows")}
FOOT = (lambda z: 2.10 - 0.02 * (z + 0.15) / 2.35, -0.15)
MIDDLE = (lambda z: 2.055 - (z - 2.0) * 0.145 / 4.4, 2.0)


# ---------------------------------------------------------------- materials
def earth():
    g = T.Graph("earth")
    p = g.attr("position").outputs["Vector"]
    broad, fine = g.noise(p, 1.6, 5), g.noise(p, 11, 8, 0.7)
    c = g.mix(g.step(fine, 0.32, 0.68), (0.040, 0.024, 0.013), (0.150, 0.088, 0.045))
    c = g.mix(g.math("MULTIPLY", g.step(broad, 0.4, 0.7), 0.4), c, (0.080, 0.045, 0.024))
    return g.finish(c, 0.97, fine, 0.05)


def cord():
    g = T.Graph("rope")
    fine = g.noise(g.attr("position").outputs["Vector"], 45, 4)
    return g.finish(g.mix(g.step(fine, 0.35, 0.65), (0.27, 0.18, 0.09), (0.60, 0.45, 0.27)), 0.9, fine, 0.01)


T.M["earth"], T.M["rope"] = earth(), cord()


# ---------------------------------------------------------------- shapes
def polar(deg, r, z):
    return T.around(math.radians(deg), r, z)


def bar(mat, a, b, w, t, across=(0, 0, 1), rough=0.006, tone=None):
    """A squared timber from a to b, w wide along `across`."""
    a, b = Vector(a), Vector(b)
    d = b - a
    n = max(2, int(d.length / 0.25))
    d.normalize()
    s = Vector(across) - d * Vector(across).dot(d)
    s.normalize()
    u = d.cross(s)
    seed = Vector([random.uniform(0, 90) for _ in range(3)])
    verts, grain, up, faces = [], [], [], []
    for i in range(n + 1):
        for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            q = a.lerp(b, i / n) + s * x * w / 2 + u * y * t / 2
            verts.append(q + noise.noise_vector(q * 3 + seed) * rough)
            grain.append(Vector((x * w / 2, y * t / 2, i / n * (b - a).length)) + seed)
            up.append(0.4)
    for i in range(n):
        for k in range(4):
            faces.append((i * 4 + k, i * 4 + (k + 1) % 4, i * 4 + 4 + (k + 1) % 4, i * 4 + 4 + k))
    faces += [(3, 2, 1, 0), tuple(n * 4 + k for k in range(4))]
    o = T.mesh("bar", verts, faces, mat, False, grain=grain, up=up, tone=[random.random() if tone is None else tone] * len(verts))
    m = o.modifiers.new("soft", "BEVEL")
    m.width, m.segments, m.limit_method = min(w, t) * 0.12, 2, "ANGLE"
    return o


def pole(mat, a, b, r, segs=14, r2=None):
    """A round pole, a little crooked."""
    a, b = Vector(a), Vector(b)
    d = b - a
    n = max(1, int(d.length / 0.3))
    d.normalize()
    s = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized()
    u = d.cross(s)
    seed = Vector([random.uniform(0, 90) for _ in range(3)])
    verts, grain, faces = [], [], []
    for i in range(n + 1):
        c = a.lerp(b, i / n) + noise.noise_vector(Vector((i * 0.4, 0, 0)) + seed) * r * 0.35
        q = r + ((r2 or r) - r) * i / n
        for k in range(segs):
            f = 2 * math.pi * k / segs
            verts.append(c + (s * math.cos(f) + u * math.sin(f)) * q)
            grain.append(Vector((q * math.cos(f), q * math.sin(f), i / n * (b - a).length)) + seed)
    for i in range(n):
        faces += [(i * segs + k, i * segs + (k + 1) % segs, (i + 1) * segs + (k + 1) % segs, (i + 1) * segs + k) for k in range(segs)]
    faces += [tuple(range(segs - 1, -1, -1)), tuple(n * segs + k for k in range(segs))]
    o = T.mesh("pole", verts, faces, mat, grain=grain, up=[0.3] * len(verts), tone=[random.random()] * len(verts))
    o.data.set_sharp_from_angle(angle=math.radians(50))
    return o


def lashing(at, axis, r):
    """Rope wound round a joint, as the pale knots of WBC2."""
    axis = Vector(axis).normalized()
    for k in (-1.5, -0.5, 0.5, 1.5):
        ring(Vector(at) + axis * k * 0.032, axis, r, 0.019, "rope")


def ring(at, axis, r, thick, mat, n=24, m=8):
    s = axis.cross(Vector((0, 0, 1)) if abs(axis.z) < 0.9 else Vector((1, 0, 0))).normalized()
    u, verts = axis.cross(s), []
    for i in range(n):
        out = s * math.cos(2 * math.pi * i / n) + u * math.sin(2 * math.pi * i / n)
        verts += [at + out * (r + thick * math.cos(2 * math.pi * j / m)) + axis * thick * math.sin(2 * math.pi * j / m) for j in range(m)]
    faces = [(i * m + j, i * m + (j + 1) % m, (i + 1) % n * m + (j + 1) % m, (i + 1) % n * m + j) for i in range(n) for j in range(m)]
    return T.mesh("ring", verts, faces, mat, grain=verts, up=[0.4] * len(verts), tone=[0.5] * len(verts), rust=[0.4] * len(verts))


def disc(mat, z, r, rough):
    n, m = 96, 14
    verts = [Vector((0, 0, z))] + [T.around(2 * math.pi * k / n, r * i / m, z) for i in range(1, m + 1) for k in range(n)]
    verts = [v + Vector((0, 0, rough * noise.noise(v * 2.5))) for v in verts]
    faces = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
    faces += [(1 + i * n + k, 1 + (i + 1) * n + k, 1 + (i + 1) * n + (k + 1) % n, 1 + i * n + (k + 1) % n) for i in range(m - 1) for k in range(n)]
    return T.mesh("floor", verts, faces, mat)


def heap(at, radius, height, mat="clay"):
    n, m, seed = 90, 24, Vector(at)
    verts = [Vector(at) + Vector((0, 0, height))]
    for i in range(1, m + 1):
        for k in range(n):
            f = i / m
            q = T.around(2 * math.pi * k / n, radius * f * (1 + 0.12 * noise.noise(T.around(2 * math.pi * k / n, 1.2, 3) + seed)), 0) + seed
            lump = 0.10 * noise.noise(q * 2.4) + 0.05 * noise.noise(q * 7)
            verts.append(q + Vector((0, 0, height * (1 - f) ** 1.1 + lump * min(1, (1 - f) * 5) - 0.02 * (i == m))))
    faces = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
    faces += [(1 + i * n + k, 1 + (i + 1) * n + k, 1 + (i + 1) * n + (k + 1) % n, 1 + i * n + (k + 1) % n) for i in range(m - 1) for k in range(n)]
    return T.mesh("heap", verts, faces, mat, metres=[(v.x, v.y, 0) for v in verts], height=[1.2] * len(verts), below=[99.0] * len(verts))


# ---------------------------------------------------------------- the building
def top_at(deg):
    """Height of the unfinished wall: whole layers, up and down once round the tower."""
    return CUT[STAGE] + LIFT * (0, 1, 2, 1)[int(deg % 360 // 90)]


def open_wall(name, radius, z0):
    """The finished wall cut at top_at(), with its rough top and its inside down to the floor."""
    rows, seg = 56, T.SEG
    line = []  # for each column: (radius, z, which face)
    for i in range(seg + 1):
        a = 2 * math.pi * i / seg - math.pi
        deg = math.degrees(a)
        top = top_at(deg) + 0.035 * noise.noise(T.around(a, 3.0, 7)) + 0.02 * noise.noise(T.around(a, 14.0, 3))
        r1, col = radius(top), []
        for j in range(rows + 1):
            z = z0 + (top - 0.03 - z0) * j / rows
            v = T.around(a, radius(z), z)
            k = 0.028 * (noise.noise(v * 0.9) + 0.45 * noise.noise(v * 2.7)) if i not in (0, seg) else 0
            col.append((T.around(a, radius(z) + k, z), (a * radius(z0), z, 0.0)))
        for j in range(9):
            r = r1 - 0.025 - (THICK - 0.05) * j / 8
            v = T.around(a, r, top)
            v.z += 0.05 * noise.noise(v * 4.5) + 0.03 * noise.noise(v * 12)
            col.append((v, (v.x, v.y, 0.0)))
        for j in range(21):
            z = (top - 0.03) * (1 - j / 20)
            v = T.around(a, radius(max(z, z0)) - THICK, z)
            col.append((T.around(a, radius(max(z, z0)) - THICK + 0.03 * noise.noise(v * 1.7), z), (a * 1.5, z + 20, 0.0)))
        line.append(col)
    m = len(line[0])
    verts, uv = [c[0] for col in line for c in col], [c[1] for col in line for c in col]
    faces = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(seg) for j in range(m - 1)]
    o = T.mesh(name, verts, faces, "clay", metres=uv, height=[v.z for v in verts], below=[99.0] * len(verts))
    o.data.set_sharp_from_angle(angle=math.radians(50))


def shutter(middle, radius):
    """Boards on both faces of the wall: the mould the next layer of clay is rammed in."""
    top = max(top_at(middle - 20), top_at(middle + 20))
    low, high = top - 0.42, top + 0.50
    r0, r1 = radius(top) - THICK - 0.045, radius(top) + 0.065
    for r, n in ((r0, 6), (r1, 8)):
        for i in range(n):
            d = middle - 22 + 44 * (i + 0.5) / n
            w = 2 * r * math.sin(math.radians(22 / n)) * 0.97
            t = Vector((math.cos(math.radians(d)), math.sin(math.radians(d)), 0))
            bar("cap", polar(d, r, low + random.uniform(-.03, .03)), polar(d, r, high + random.uniform(-.03, .03)), w, 0.05, t)
        out = 0.06 if r > r0 + .1 else -0.06
        for z in (low + 0.16, high - 0.16):
            for i in range(4):
                bar("post", polar(middle - 23 + 11.5 * i, r + out, z), polar(middle - 23 + 11.5 * (i + 1), r + out, z), 0.10, 0.07)
    for d in (middle - 15, middle, middle + 15):  # cross ties keep the two sides apart
        bar("post", polar(d, r0 - 0.10, high + 0.05), polar(d, r1 + 0.10, high + 0.05), 0.09, 0.09)
    # clay of the new layer, still under the rammer
    verts, n, m = [], 24, 8
    for i in range(n + 1):
        for j in range(m + 1):
            v = polar(middle - 21 + 42 * i / n, r0 + 0.03 + (r1 - r0 - 0.06) * j / m, top + 0.16)
            v.z += 0.10 * noise.noise(v * 3) + 0.06 * noise.noise(v * 9)
            verts.append(v)
    faces = [(i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1) for i in range(n) for j in range(m)]
    T.mesh("fresh", verts, faces, "clay", metres=[(v.x, v.y, 0) for v in verts], height=[9.0] * len(verts), below=[99.0] * len(verts))


def scaffold():
    """Eight lashed poles between the windows, two platforms: the same from the four sides."""
    ends = [22.5 + 45 * i for i in range(8)]
    r = 2.86
    for d in ends:
        pole("post", polar(d, r, -0.12), polar(d, r - 0.05, 5.85 + random.uniform(-.25, .25)), 0.085, r2=0.065)
    for level in LEVELS:
        for q, d in enumerate(ends):
            e = d + 45
            t = (polar(e, 1, 0) - polar(d, 1, 0)).normalized()
            for z, rad in ((level - 0.09, 0.062), (level + 0.95, 0.05)):
                pole("post", polar(d, r + 0.10, z) - t * 0.22, polar(e, r + 0.10, z) + t * 0.22, rad)
                lashing(polar(d, r + 0.03, z), (0, 0, 1), 0.125)
            pole("post", polar(d, 2.0, level - 0.03), polar(d, r + 0.22, level - 0.03), 0.055)
            inner = 2.23 if level < 2 else 2.17
            for k in range(3):
                far = inner + 0.10 + 0.205 * k  # distance of the plank from the axis
                half = far * math.tan(math.radians(22.5)) + (0.07 if q % 2 else -0.05)
                mid = polar(d + 22.5, far, level + 0.055 + (0.012 if q % 2 else 0))
                bar("cap", mid - t * half, mid + t * half, 0.19, 0.05, polar(d + 22.5, 1, 0))
    for d in (90 + 22.5, -90 - 22.5, 45 + 22.5 - 90 - 90, 22.5 + 135):  # braces at the back half and the sides
        pole("post", polar(d, r + 0.09, 1.55), polar(d + 45, r + 0.09, 3.40), 0.045)
    for d, z in LADDERS:
        ladder(d, z)
    for k in (-0.95, -0.32, 0.32, 0.95):  # joists of the upper floor, half of its boards laid
        half = math.sqrt(1.62 ** 2 - k * k)
        bar("post", (k, -half, 4.30), (k, half, 4.30), 0.17, 0.14)
    for i in range(5):
        y = 1.22 - i * 0.235
        half = math.sqrt(1.40 ** 2 - y * y) - 0.02
        bar("cap", (-half, y, 4.41), (half - random.uniform(0, .1), y, 4.41), 0.05, 0.21)


def ladder(deg, z):
    foot, high = 2.98 + 0.20 * z, z + 0.85
    side = polar(deg + 90, 1, 0)
    a, b = polar(deg, foot, -0.03), polar(deg, foot - 0.20 * high, high)
    for s in (-0.23, 0.23):
        pole("post", a + side * s, b + side * s, 0.042)
    for i in range(1, int(high / 0.31) + 1):
        c = a.lerp(b, i * 0.31 / high)
        if (c - a).length < (b - a).length - 0.1:
            pole("cap", c - side * 0.27, c + side * 0.27, 0.027)


# ---------------------------------------------------------------- crane, stock and people
def crane():
    """The one treadwheel crane; it stands at the tower's own left and lifts clay."""
    T.PART = "crane"
    x, y, h = 5.0, 0.7, 7.7
    base = Vector((x, y, 0))
    for d in (45, 135, 225, 315):
        bar("post", base + polar(d, 1.25, 0.05), base + Vector((0, 0, 2.7)), 0.17, 0.17, polar(d + 90, 1, 0))
    for d in (0, 90):
        bar("post", base + polar(d, 1.35, 0.09), base - polar(d, 1.35, -0.09), 0.2, 0.18)
    bar("post", base, base + Vector((0, 0, h)), 0.30, 0.30, (1, 0, 0))
    out = Vector((-1, -0.22, 0)).normalized()
    tail, tip = base - out * 1.5 + Vector((0, 0, h - 0.25)), base + out * 3.75 + Vector((0, 0, h + 0.95))
    side = out.cross(Vector((0, 0, 1)))
    for s in (-0.21, 0.21):
        bar("post", tail + side * s, tip + side * s, 0.24, 0.12)
    bar("post", base + side * 0.21 + Vector((0, 0, h - 1.5)), base + out * 1.7 + side * 0.21 + Vector((0, 0, h + 0.3)), 0.14, 0.12)
    bar("post", base - side * 0.21 + Vector((0, 0, h - 1.5)), base + out * 1.7 - side * 0.21 + Vector((0, 0, h + 0.3)), 0.14, 0.12)
    for p in (tip - out * 0.12, base + Vector((0, 0, h + 0.27))):
        pole("iron", p - side * 0.34, p + side * 0.34, 0.035)
        for k in (-0.05, 0.05):
            ring(p + side * k, side, 0.15, 0.035, "post")
    for z in (0.9, h - 0.55, h - 1.6):
        for dx, dy, ax in ((0, -.16, 0), (0, .16, 0), (-.16, 0, 1), (.16, 0, 1)):
            q = base + Vector((dx, dy, z))
            w = Vector((0, .17, 0)) if ax else Vector((.17, 0, 0))
            bar("iron", q - w, q + w, 0.11, 0.025, rough=0)
    for o in bpy.context.scene.objects:  # plates need the rust value of the iron
        if o.type == "MESH" and o.data.materials[0].name == "iron" and "rust" not in o.data.attributes:
            o.data.attributes.new("rust", "FLOAT", "POINT")
    # wheel, open so that the smith inside is seen
    c, r = base + Vector((2.55, 0, 1.52)), 1.42
    for s in (-0.42, 0.42):
        for i in range(16):
            a, b = 2 * math.pi * i / 16, 2 * math.pi * (i + 1) / 16
            bar("post", c + Vector((r * math.cos(a), s, r * math.sin(a))), c + Vector((r * math.cos(b), s, r * math.sin(b))), 0.09, 0.17, (0, 1, 0))
        if s > 0:
            for i in range(4):
                a = math.pi * i / 4 + 0.2
                q = Vector((math.cos(a), 0, math.sin(a))) * r
                bar("post", c - q + Vector((0, s, 0)), c + q + Vector((0, s, 0)), 0.07, 0.10, (0, 1, 0))
    for i in range(32):
        a = 2 * math.pi * (i + 0.5) / 32
        q = c + Vector((math.cos(a), 0, math.sin(a))) * (r + 0.02)
        bar("cap", q - Vector((0, 0.42, 0)), q + Vector((0, 0.42, 0)), 0.045, 0.255, (math.cos(a), 0, math.sin(a)))
    pole("post", c + Vector((0, 0.35, 0)), c + Vector((0, 1.0, 0)), 0.10)
    for d in (-0.45, 0.45):
        bar("post", c + Vector((d * 2, 0.86, -c.z + 0.02)), c + Vector((0, 0.86, 0.05)), 0.14, 0.12)
    bar("post", base + Vector((0, 0.15, 1.52)), c + Vector((0.2, 0.75, 0)), 0.14, 0.14)
    lashing(c + Vector((0, 0.65, 0)), (0, 1, 0), 0.115)
    # rope: wheel, mast, tip, load
    load = 2.05 if STAGE == 1 else 6.35
    pts = [c + Vector((0, 0.65, 0.11)), base + Vector((0, 0, h + 0.44)), tip - out * 0.12 + Vector((0, 0, 0.17)), None]
    end = tip - out * -0.06
    for a, b in ((pts[0], pts[1]), (pts[1], pts[2]), (end, Vector((end.x, end.y, load + 0.95)))):
        pole("rope", a, b, 0.026, 8)
    # tub of clay
    t = Vector((end.x, end.y, load))
    n = 14
    for i in range(n):
        d = 360 * (i + .5) / n
        bar("cap", t + polar(d, 0.27, 0), t + polar(d, 0.34, 0.46), 0.145, 0.035, polar(d + 90, 1, 0))
    for z, q in ((0.10, 0.315), (0.36, 0.355)):
        ring(t + Vector((0, 0, z)), Vector((0, 0, 1)), q, 0.018, "iron", 32)
    heap(t + Vector((0, 0, 0.36)), 0.31, 0.17)
    for d in (0, 120, 240):
        pole("rope", t + polar(d, 0.33, 0.42), t + Vector((0, 0, 0.98)), 0.018, 8)


def move(objects, matrix):
    for o in objects:
        o.matrix_world = matrix @ o.matrix_world


def sleepers(x, y, w, d, n=2):
    for i in range(n):
        q = x - w / 2 + w * (i + 0.5) / n
        bar("post", (q, y - d / 2, 0.07), (q, y + d / 2, 0.07), 0.14, 0.16)


def stock(kept):
    """Parts that wait for their turn, in straight rows; they are the parts of the tower itself."""
    T.PART = "stock"
    heap((-5.2, -3.3, 0), 1.15, 0.95)
    x, y = -3.35, -4.35  # mixing trough beside the clay
    bar("cap", (x - .62, y, .10), (x + .62, y, .10), .05, .62)
    for s in (-1, 1):
        bar("cap", (x - .66, y + s * .32, .22), (x + .66, y + s * .32, .22), .34, .05)
        bar("cap", (x + s * .64, y - .3, .22), (x + s * .64, y + .3, .22), .34, .05)
    heap((x, y, .20), .33, .14)
    for i in range(6 if STAGE == 1 else 4):  # hewn posts of the crowns
        for j in range(3 if STAGE == 1 else 2):
            e = random.uniform(-.09, .09)
            bar("post", (3.6 + e, -4.1 - i * .43, .28 + j * .31), (4.85 + e, -4.1 - i * .43, .28 + j * .31), .27, .34, rough=.012)
    sleepers(4.2, -5.1 if STAGE == 1 else -4.7, 1.0, 2.5 if STAGE == 1 else 1.7)
    for i in range(6):  # their pale blocks
        for j in range(2):
            for k in range(2 if STAGE == 1 or i < 3 else 1):
                q = Vector((-1.45 + i * .42, -6.1 + j * .42, .11 + k * .225))
                bar("cap", q - Vector((.165, 0, 0)), q + Vector((.165, 0, 0)), .21, .31, rough=.012)
    band = "lower-band" if STAGE == 1 else "upper-band"
    at, low = Vector((-6.6, 1.1, .16)), 1.50 if STAGE == 1 else 5.80
    move(kept[band], Matrix.Translation(at - Vector((0, 0, low))))
    for d in (0, 90):
        q = polar(d, 2.35, 0)
        bar("post", at + q - Vector((0, 0, .09)), at - q - Vector((0, 0, .09)), .14, .16)
    if STAGE == 2:
        at = Vector((-8.9, -2.6, .62))
        move(kept["dome"], Matrix.Translation(at - Vector((0, 0, 9.66))))
        for d in range(45, 360, 90):
            bar("post", at + polar(d, 1.55, -.62), at + polar(d, 1.55, .02), .2, .2, polar(d, 1, 0))
        for d in range(45, 360, 90):
            bar("post", at + polar(d, 1.72, -.10), at + polar(d + 90, 1.72, -.10), .18, .16)
        for i in range(4):  # copper frames for the upper windows, laid on boards
            lay = Matrix.Translation((1.75 + i * .62, -6.7, .17)) @ Matrix.Rotation(-math.pi / 2, 4, "X") @ Matrix.Translation((0, 1.79, -8.2)) @ Matrix.Rotation(-math.pi / 4 * i, 4, "Z")
            move([kept["upper-windows"][i]], lay)
        for j in range(4):
            bar("cap", (1.35, -6.34 - j * .24, .06), (4.05, -6.34 - j * .24, .06), .05, .22)


# (x, y, z, faces: degrees, 0 is the front, clip, frame): everyone has a job.
JOBS = {1: [(-2.05, -2.05, 0, 135, "Attack", 12), (.35, -5.15, 0, 20, "Attack", 9), (-4.6, -5.0, 0, 215, "Attack", 14),
            (3.15, -4.75, 0, 90, "Attack", 11), (7.5, .7, .14, 90, "Walk", 8), (1.9, -3.0, 0, 208, "Attack", 16)],
        2: [(1.28, -2.32, 3.62, 200, "Attack", 10), (.35, -5.15, 0, 20, "Attack", 9), (-4.6, -5.0, 0, 215, "Attack", 14),
            (3.15, -4.55, 0, 90, "Attack", 11), (7.5, .7, .14, 90, "Walk", 8), (-.35, -2.52, 1.42, 180, "Attack", 9)]}


def people():
    """Dwarven Smiths of the game with their own clips: only they build (owner, 2026-12-24)."""
    files = {Path(f).stem: f for f in SMITH}
    for i, (x, y, z, face, clip, frame) in enumerate(JOBS[STAGE]):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=files[clip])
        new = [o for o in bpy.data.objects if o not in before]
        rig = next(o for o in new if o.type == "ARMATURE")
        for o in new:
            if o.type == "MESH" and not o.find_armature():
                o.hide_render = True  # the shape glTF uses to draw bones
        act = rig.animation_data.action or rig.animation_data.nla_tracks[0].strips[0].action
        for track in list(rig.animation_data.nla_tracks):
            rig.animation_data.nla_tracks.remove(track)
        rig.animation_data.action = None
        strip = rig.animation_data.nla_tracks.new().strips.new("pose", 1, act)
        strip.action_frame_start, strip.action_frame_end, strip.extrapolation = frame, frame + 1, "HOLD"
        root = bpy.data.objects.new(f"smith{i}", None)
        bpy.context.collection.objects.link(root)
        for o in new:
            if o.parent is None:
                o.parent = root
        root.location, root.rotation_euler = (x, y, z), Euler((0, 0, math.radians(face)))
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    for o in bpy.data.objects:
        if o.type == "MESH" and o.find_armature():
            zs = [(o.matrix_world @ v.co).z for v in o.evaluated_get(deps).data.vertices]
            print("SMITH", o.name, round(min(zs), 2), round(max(zs), 2))


# ---------------------------------------------------------------- put together
def main():
    T.finished()
    random.seed(354)
    site = any(v in ("game", "high", "rear") for v in VIEWS)
    assert VIEWS == ["game"] or "game" not in VIEWS
    if STAGE < 3:
        kept = {}
        for o in list(bpy.context.scene.objects):
            part = o["part"]
            if part in HAVE[STAGE]:
                continue
            waits = "game" in VIEWS and part in (("lower-band",) if STAGE == 1 else ("upper-band", "dome", "upper-windows"))
            if waits and (part != "upper-windows" or len([k for k in kept.get(part, []) if k]) < 4) and not (part == "upper-windows" and o.name.startswith("slot")):
                kept.setdefault(part, []).append(o)
            else:
                bpy.data.objects.remove(o)
        T.PART = "wall"
        radius, z0 = FOOT if STAGE == 1 else MIDDLE
        open_wall("open", radius, z0)
        disc("earth", 0.03, 1.62, 0.05)
        T.PART = "works"
        for d in FORMS:
            shutter(d, radius)
        if STAGE == 2:
            scaffold()
        if site:
            crane()
        if "game" in VIEWS:
            stock(kept)
            people()
    s, bg, sun, so, cam, co = T.studio(max(16, int(40 * K)))
    low, high = Vector((9, 9, 9)), Vector((-9, -9, -9))
    deps = bpy.context.evaluated_depsgraph_get()
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and o.get("part") not in ("crane", "stock", None) and "game" not in VIEWS:
            for v in o.evaluated_get(deps).data.vertices:
                p = o.matrix_world @ v.co
                low, high = Vector(map(min, low, p)), Vector(map(max, high, p))
    print("SIZE", STAGE, *(round(v, 2) for v in (*low, *high)))

    def shot(name, pitch, turn, target, dist, size):
        p, t = math.radians(pitch), math.radians(turn)
        co.location = Vector(target) + dist * Vector((math.sin(t) * math.cos(p), -math.cos(t) * math.cos(p), math.sin(p)))
        co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
        so.rotation_euler = (math.radians(48), 0, math.radians(28) + t)
        s.render.resolution_x, s.render.resolution_y = (int(v * K) for v in size)
        s.render.filepath = f"{OUT}/{name}.png"
        bpy.ops.render.render(write_still=True)

    turns = {"front": 0, "left": 90, "back": 180, "right": 270}
    for view in VIEWS:
        for o in bpy.context.scene.objects:
            if view != "game" and o.type == "MESH":
                o.hide_render = o["part"] == "crane" and view not in ("high", "rear") or o["part"] == "works" and view.startswith("flat")
        if view == "game":
            bpy.ops.mesh.primitive_plane_add(size=60)
            bpy.context.object.is_shadow_catcher = True
            bg.inputs["Strength"].default_value, sun.energy = 0.46, 1.35
            cam.type, cam.angle = "PERSP", math.radians(54)
            shot("game", 38, 0, (0, 4.5, 0), 20.0 / math.tan(math.radians(27)), (1672, 941))
            continue
        bg.inputs["Strength"].default_value, sun.energy = 0.95, 2.3
        cam.type = "ORTHO"
        if view in ("high", "rear"):
            cam.ortho_scale = 13.4
            shot(view, 38, 0 if view == "high" else 180, (2.4, 0, 3.3), 60, (1536, 1536))
        else:
            flat = STAGE == 3 or view.startswith("flat")
            cam.ortho_scale = 13.0 if flat else {1: 6.4, 2: 9.4}[STAGE]
            shot(view, 0 if flat else 30, turns[view.split("-")[-1]], (0, 0, 5.75 if flat else {1: 0.55, 2: 2.75}[STAGE]), 60, (2048, 2048))


if __name__ == "__main__":  # the Armory borrows its carpentry (T376)
    main()
