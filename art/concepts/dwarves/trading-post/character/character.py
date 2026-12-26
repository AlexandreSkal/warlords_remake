"""Final concept of the Dwarf Trading Post: option A (VA01) as a solid in real materials (T462).

    blender -b --factory-startup -t 8 -P character.py -- <views: front,high,back,game> <out_dir> <warlords-media> [scale 0..1]

Front -Y, ground at 0; places, sizes and cameras of ../scale/blockout.py, in its units: build() makes
all of it FIT times as large at the end, and then it is in metres. Numbers in brackets are the parts of
../wbc2-details.md. Clay, iron, planks, blue paint and light are those of the Workshop
(../../workshop/character/character.py), so that all look like one base. Every object keeps the
name of its part in o["part"], for the four sides, the stages and the high detail model.
"""
import importlib.util
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

VIEWS, OUT, MEDIA, *rest = sys.argv[sys.argv.index("--") + 1:]
K = float(rest[0]) if rest else 1.0
WORKSHOP = Path(__file__).resolve().parents[2] / "workshop/character/character.py"
spec = importlib.util.spec_from_file_location("workshop_character", WORKSHOP)
W = importlib.util.module_from_spec(spec)
spec.loader.exec_module(W)
F, Y, T, M = W.F, W.Y, W.T, W.M
UP = Vector((0, 0, 1))
FIT, DWARF = 0.9, 2.24  # metres of a dwarf beside a building (T420)
SPOTS = [(-0.4, -1.6), (-2.4, -8.6), (0.6, -9.6), (6.6, -7.6), (9.8, -2.6), (-8.6, -4.4), (-10.2, 1.0), (9.0, 4.4)]
KNEE = Vector((-0.6, 5.7, 0))  # below the ridge at the corner of the L
H = math.sqrt(0.5)
ALONG = {"left": Vector((-H, -H, 0)), "right": Vector((H, -H, 0))}  # from the corner to the gable
INNER = {"left": Vector((H, -H, 0)), "right": Vector((-H, -H, 0))}  # from the ridge to the yard
RIGHT = {"left": -ALONG["left"], "right": ALONG["right"]}  # to the right for who looks at the wall of the yard
LONG = {"left": 9.8, "right": 11.7}
STACK = {"left": 6.6, "right": 8.3}
WALL, EAVE, RIDGE, OVER = 1.95, 3.2, 5.4, 2.45  # half width of the walls, eaves, ridge, half width of the roof
BAND = 0.32  # [3] width of the blue band; 0.26 in VA01, too thin from the game camera
DOOR = 4.75


def wing(side, a, n, z=0.0):
    """Point of a wing: a along the ridge from the corner, n from the ridge towards the yard."""
    return KNEE + ALONG[side] * a + INNER[side] * n + z * UP


def yard(x, y, z=0.0):
    return Vector((KNEE.x + x, KNEE.y + y, z))


def slope(n):
    """Height of the bulging roof at n from the ridge."""
    return EAVE - 0.1 + (RIDGE - EAVE + 0.1) * (1 - (abs(n) / OVER) ** 1.45)


# ---------------------------------------------------------------- materials
DARK = (0.045, 0.022, 0.011)


def clay(colour):
    return Y.over(Y.over(T.clay(), "MULTIPLY", colour), "MIX", DARK, "crease")


M["house"] = clay((1.60, 1.36, 1.10))
M["pillar"] = clay((1.36, 0.92, 0.78))
M["gable"] = clay((0.80, 0.68, 0.58))
M["pale clay"] = Y.over(Y.stone("pale clay", (0.43, 0.300, 0.180), (0.76, 0.560, 0.370)), "MULTIPLY", (1.38, 1.18, 0.98))
M["shingle"] = W.tinted("plank", (1.02, 1.24, 1.26))
M["old shingle"] = W.tinted("plank", (0.30, 0.35, 0.44))
M["under"] = W.tinted("plank", (0.22, 0.20, 0.22))
M["log"] = W.tinted("wood", (0.42, 0.40, 0.42))
M["rail"] = W.tinted("plank", (1.12, 1.02, 1.30))
M["mast"] = W.tinted("wood", (0.62, 0.55, 0.55))
M["cart"] = W.tinted("wood", (0.66, 0.98, 1.05))
M["cask"] = Y.over(W.tinted("plank", (0.88, 0.60, 0.62)), "MIX", (0.035, 0.012, 0.006), "crease")
next(n for n in M["cask"].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Roughness"].default_value = 0.42
M["slab"] = Y.over(Y.stone("slab", (0.62, 0.390, 0.250), (0.98, 0.680, 0.480)), "MULTIPLY", (1.28, 1.08, 0.94))
M["flag"] = Y.over(Y.over(Y.cloth(), "MULTIPLY", (1.35, 1.30, 1.25)), "MIX", (0.62, 0.56, 0.44), "mark")


def ivory():
    """[9] Old tusk: cream, browner at the ground, thin rings and splits along it."""
    g = T.Graph("ivory")
    p, up, crease = g.attr("grain").outputs["Vector"], g.attr("up").outputs["Fac"], g.attr("crease").outputs["Fac"]
    fibre, big = g.noise(g.place(p, (16, 16, 0.9)), 1.0, 5, 0.6), g.noise(g.attr("position").outputs["Vector"], 2.6, 5)
    c = g.mix(g.step(fibre, 0.30, 0.68), (0.500, 0.385, 0.230), (0.800, 0.700, 0.510))
    c = g.mix(g.math("MULTIPLY", g.step(big, 0.48, 0.72), 0.45), c, (0.420, 0.285, 0.150))
    c = g.mix(g.math("MULTIPLY", g.step(g.math("ADD", up, g.math("MULTIPLY", g.math("SUBTRACT", big, 0.5), 0.5)), 0.42, 0.0), 0.75), c, (0.185, 0.115, 0.058))
    c = g.mix(g.math("MULTIPLY", g.step(fibre, 0.315, 0.285), 0.7), c, (0.090, 0.055, 0.028))
    c = g.mix(crease, c, (0.16, 0.10, 0.05))
    c = g.mix(g.step(g.crevice(0.12), 0.7, 0.15), c, g.mix(0.7, c, (0.03, 0.02, 0.012)))
    return g.finish(c, 0.48, fibre, 0.010)


def canvas():
    """[21] Coarse cream cloth, dusty and stained."""
    g = T.Graph("canvas")
    p = g.attr("position").outputs["Vector"]
    weave, stain, z = g.noise(p, 75, 3), g.noise(p, 2.4, 6, 0.65), g.attr("up").outputs["Fac"]
    c = g.mix(g.step(weave, 0.35, 0.65), (0.500, 0.405, 0.255), (0.720, 0.610, 0.420))
    c = g.mix(g.math("MULTIPLY", g.step(stain, 0.48, 0.72), 0.55), c, (0.330, 0.240, 0.135))
    c = g.mix(g.math("MULTIPLY", g.step(z, 0.35, 0.0), 0.6), c, (0.200, 0.140, 0.080))
    return g.finish(c, 0.95, weave, 0.006)


M["ivory"], M["canvas"] = ivory(), canvas()


# ---------------------------------------------------------------- shapes
def grid(name, mat, rows, attributes, smooth=True):
    """A sheet from rows of points."""
    w = len(rows[0])
    faces = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(len(rows) - 1) for i in range(w - 1)]
    return Y.mesh(name, [v for r in rows for v in r], faces, mat, smooth, **attributes)


def cut(o, gone):
    """Take away the faces whose number is in `gone`."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.faces[i] for i in gone], context="FACES")
    bm.to_mesh(o.data)
    bm.free()


def clay_wall(name, mat, at, out, length, top, hole=None, step=0.030, rough=0.85, streak=3.25):
    """[14] Flat wall of hand laid clay: at(x, z) gives its points, top(x) its height. The relief dies out at
    both ends, where walls meet. The layers are lower than those of the towers: VA01 has calm walls."""
    nx, nz = max(2, round(length / step)), 110
    rows, metres, height, below, crease, gone = [], [], [], [], [], []
    seed = Y.SEED()
    for j in range(nz + 1):
        row = []
        for i in range(nx + 1):
            x = length * i / nx
            z = top(x) * j / nz
            v = at(x, z)
            push, deep = W.beds(0, z, v + seed)
            fade = min(1.0, x / 0.10, (length - x) / 0.10)
            foot = 0.05 * max(0.0, 1 - z / 0.35)  # the clay spreads at the ground
            row.append(v + out * fade * (rough * push + foot))
            metres.append(Vector((x + seed.x, z, 0)))
            height.append(z)
            below.append(max(0.0, streak - z))
            crease.append(0.85 * deep * fade)
            if hole and i < nx and j < nz and hole(x + step / 2, z + top(x) / nz / 2):
                gone.append(j * nx + i)
        rows.append(row)
    o = grid(name, mat, rows, dict(metres=metres, height=height, below=below, crease=crease))
    if gone:
        cut(o, gone)
    return o


def tube(mat, pts, radii, seg=28, rings=0.0):
    """Round body along points with a radius at each of them; `rings`: depth of growth rings."""
    verts, grain, up, crease, n = [], [], [], [], len(pts)
    seed, x = Y.SEED(), None
    run = 0.0
    for i, p in enumerate(pts):
        d = (pts[min(n - 1, i + 1)] - pts[max(0, i - 1)]).normalized()
        x = (x - d * x.dot(d)).normalized() if x else d.orthogonal().normalized()
        y = d.cross(x)
        run += (p - pts[i - 1]).length if i else 0
        ring = rings * max(0.0, noise.noise(Vector((run * 9, 3, 1)))) if rings else 0.0
        for k in range(seg):
            a = math.tau * k / seg
            e = x * math.cos(a) + y * math.sin(a)
            r = radii[i] * (1 + 0.05 * noise.noise(p * 1.6 + e + seed)) - ring
            verts.append(p + e * r)
            grain.append(Vector((math.cos(a) * radii[i], math.sin(a) * radii[i], run)) + seed)
            up.append(i / (n - 1))
            crease.append(min(1.0, ring * 14))
    faces = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(n - 1) for k in range(seg)]
    faces += [tuple(reversed(range(seg))), tuple((n - 1) * seg + k for k in range(seg))]
    o = Y.mesh("tube", verts, faces, mat, grain=grain, up=up, crease=crease, tone=[random.random()] * len(verts), rust=[0.3] * len(verts), edge=[1.0] * len(verts))
    o.data.set_sharp_from_angle(angle=math.radians(50))
    return o


def pole(mat, p, q, r0, r1=None, bend=0.03, seg=20):
    """A natural round pole, never quite straight."""
    n = max(4, round((q - p).length / 0.12))
    s = Y.SEED()
    pts = [p.lerp(q, i / n) + noise.noise_vector(s + UP * i * 0.12) * bend * math.sin(math.pi * i / n) for i in range(n + 1)]
    return tube(mat, pts, [r0 + ((r0 if r1 is None else r1) - r0) * i / n for i in range(n + 1)], seg)


def shingles(name, mat, pieces):
    """Wooden shingles with a round lower end in one mesh. A piece is (place, width, length): place(u, s, h)
    gives the point at u across, s down from where it starts to be seen, h above the roof."""
    verts, faces, grain, tone, up = [], [], [], [], []
    cols, down = 8, 5
    for place, w, long in pieces:
        base, seed, shade = len(verts), Y.SEED(), random.random() ** 1.3
        long *= random.uniform(0.93, 1.07)
        wide, turn, lift = w * random.uniform(0.90, 0.97), random.uniform(-0.035, 0.035), random.uniform(0.0, 0.018)
        hidden, thick, edge = 0.10, 0.045, []
        for j in range(down + 1):
            for i in range(cols + 1):
                u = (2 * i / cols - 1)
                end = long - 0.46 * wide * (1 - math.sqrt(max(0.0, 1 - abs(u) ** 2.3)))
                s = -hidden + (end + hidden) * j / down
                h = 0.030 + 0.060 * (s + hidden) / (long + hidden) + lift - 0.014 * u * u + 0.006 * noise.noise(seed + Vector((u, s * 5, 0)))
                verts.append(place(u * wide / 2 + turn * s, s, h))
                grain.append(Vector((u * wide / 2, h, s)) + seed)
                edge.append((u * wide / 2 + turn * s, s, h))
        c = cols + 1
        faces += [(base + j * c + i, base + j * c + i + 1, base + (j + 1) * c + i + 1, base + (j + 1) * c + i) for j in range(down) for i in range(cols)]
        rim = [j * c for j in range(down)] + [down * c + i for i in range(c)] + [j * c + cols for j in reversed(range(down))]
        low = len(verts)
        for k in rim:
            u, s, h = edge[k]
            verts.append(place(u, s, h - thick))
            grain.append(grain[base + k] - Vector((0, thick, 0)))
        faces += [(base + rim[k], base + rim[k + 1], low + k + 1, low + k) for k in range(len(rim) - 1)]
        tone += [shade] * (len(verts) - base)
        up += [0.3] * (len(verts) - base)
    o = Y.mesh(name, verts, faces, mat, grain=grain, tone=tone, up=up)
    o.data.set_sharp_from_angle(angle=math.radians(40))
    return o


# ---------------------------------------------------------------- roofs
CURVE = [(n, slope(n)) for n in (OVER * i / 200 for i in range(201))]
RUN = [0.0]
for (n0, z0), (n1, z1) in zip(CURVE, CURVE[1:]):
    RUN.append(RUN[-1] + math.hypot(n1 - n0, z1 - z0))


def on_roof(s):
    """At s metres down from the ridge: n, z and the slope's normal in that plane."""
    x = max(0.0, min(1.0, s / RUN[-1])) * RUN[-1]
    i = min(199, next((k for k in range(200) if RUN[k + 1] >= x), 199))
    f = (s - RUN[i]) / (RUN[i + 1] - RUN[i])
    (n0, z0), (n1, z1) = CURVE[i], CURVE[i + 1]
    d = Vector((n1 - n0, z1 - z0)).normalized()
    return n0 + (n1 - n0) * f, z0 + (z1 - z0) * f, Vector((-d.y, d.x))


def sweep(name, mat, side, outline, end):
    """Closed outline of (n, z) from the mitre at the corner of the L to `end` along the wing."""
    k = len(outline)
    points = [wing(side, n, n, z) for n, z in outline] + [wing(side, end, n, z) for n, z in outline]
    return Y.mesh(name, points, [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)] + [tuple(range(k)), tuple(range(k, 2 * k))], mat, False,
                  grain=[Vector((p.z, 0, (p - KNEE).dot(ALONG[side]))) for p in points], tone=[0.5] * (2 * k), up=[0.3] * (2 * k))


def roof(side):
    end = LONG[side] + 0.45
    T.PART = f"roof-frame-{side}"  # boards below the shingles
    ns = [OVER * i / 24 for i in range(-24, 25)]
    sweep("boards", "under", side, [(n, slope(n)) for n in ns] + [(n, slope(n) - 0.15) for n in reversed(ns)], end - 0.02)
    rows = 14
    for s, mat, name in ((1, "shingle", "roof"), (-1, "old shingle", "outer-roof")):  # [1, 2]
        T.PART = f"{name}-{side}"
        pieces, long = [], (RUN[-1] + 0.03) / rows
        for row in range(rows):
            start = max(s * on_roof(long * (row + 1))[0], -OVER) if s < 0 else on_roof(long * row)[0]
            count = round((end - start) / 0.295)
            w = (end - start) / count
            for i in range(-1, count + 1):
                a = start + w * (i + 0.5 + 0.5 * (row % 2))
                if a - w / 2 > end - 0.10:
                    continue

                def place(u, d, h, a=a, top=long * row, s=s):
                    n, z, up = on_roof(max(0.0, top + d))
                    n, z = s * (n + up.x * h), z + up.y * h
                    return wing(side, min(end, max(a + u, n)), n, z)  # both roofs are cut where they meet
                pieces.append((place, w, long))
        shingles(name, mat, pieces)
    T.PART = f"roof-edge-{side}"  # dark board along the arch of the gable
    pts = [OVER * 1.005 * i / 40 for i in range(-40, 41)]
    outline = [(n, slope(n) + 0.10) for n in pts] + [(n, slope(n) - 0.20) for n in reversed(pts)]
    k = len(outline)
    verts = [wing(side, end + d, n, z) for d in (-0.05, 0.10) for n, z in outline]
    m = len(pts)
    faces = [(q * k + i, q * k + i + 1, q * k + k - 2 - i, q * k + k - 1 - i) for q in (0, 1) for i in range(m - 1)] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)]
    o = Y.mesh("edge", verts, faces, "log", False, grain=[Vector((p.z * 0.3, d, i * 0.06)) for d in (0, 0.1) for i, p in enumerate(verts[:k])], tone=[0.4] * (2 * k), up=[0.3] * (2 * k))
    b = o.modifiers.new("soft", "BEVEL")
    b.width, b.segments, b.limit_method, b.angle_limit = 0.02, 2, "ANGLE", math.radians(50)
    T.PART = f"eave-log-{side}"  # [2]
    pole("log", wing(side, -2.42, -2.42, slope(2.4) - 0.10), wing(side, end + 0.32, -2.42, slope(2.4) - 0.10), 0.15, 0.14, 0.05)
    T.PART = f"ridge-{side}"
    pole("log", wing(side, 0.0, -0.09, RIDGE + 0.05), wing(side, end + 0.06, -0.09, RIDGE + 0.05), 0.095, 0.095, 0.03)
    T.PART = f"band-{side}"  # [3] painted boards end to end, cut by the chimney
    a, n = STACK[side], 0.03 + BAND / 2
    tilt = math.atan2(slope(0.03) - slope(0.03 + BAND), BAND)
    across = INNER[side] * math.cos(tilt) - UP * math.sin(tilt)
    for s, e in ((0.30, a - 0.50), (a + 0.50, end + 0.06)):
        parts = max(1, round((e - s) / 2.6))
        for i in range(parts):
            p, q = (wing(side, s + (e - s) * (i + d) / parts, n, slope(n) + 0.115) for d in (0, 1))
            F.beam(p, q - (q - p).normalized() * 0.012, BAND, 0.075, across, 1.0, "paint", 0.005)
    T.PART = f"chimney-{side}"  # [4]
    chimney(side, a)


def chimney(side, a):
    """[4] Four bent iron plates, narrower above, each with a top edge of its own."""
    p, x, y = wing(side, a, 0.0), ALONG[side], INNER[side]
    z0, z1, r0, r1 = RIDGE - 0.75, RIDGE + 1.0, 0.63, 0.34
    for i, out in enumerate((x, y, -x, -y)):
        right = UP.cross(out)
        rise = random.uniform(-0.07, 0.08)
        foot, head = p + out * r0 + UP * z0, p + out * r1 + UP * (z1 + rise)
        m = Y.basis(foot, right, head - foot)
        long = (head - foot).length
        g = 0.03
        tooth = random.uniform(-0.05, 0.05)
        Y.plate("rusty" if i == 1 else "dome iron", [(-r0 - g, 0), (r0 + g, 0), (r1 + g, long + tooth), (0.05, long - 0.02), (-r1 - g, long - tooth)], 0.06, m, 0.012)
        lean = (head - foot).normalized()
        face = right.cross(lean).normalized()
        spots = []
        for t in (0.46, 0.68, 0.90):
            w = r0 + (r1 - r0) * t
            spots += [(foot + lean * long * t + right * s * (w - 0.075) + face * 0.03, face) for s in (-1, 1)]
        spots.append((foot + lean * long * 0.57 + face * 0.03, face))
        Y.rivets(spots, 0.050, "stud", 5, 16)
    Y.plate("black", [(-r1, -r1), (r1, -r1), (r1, r1), (-r1, r1)], 0.02, Y.basis(p + UP * (z1 - 0.28), x, y), 0)


# ---------------------------------------------------------------- walls
def pillar(name, p, r0, r1, high):
    """[13] Rows of short slanting dents, turned the other way in each column, like the bones of a fish."""
    T.PART = name
    columns, seed = 10, Y.SEED()

    def bones(a, z, v):
        q = v * 1.3 + seed
        u = (a / math.tau * columns + 0.22 * noise.noise(q)) % 2
        ramp = abs(u - 1)  # 0..1..0: up and down in turn
        s = (z + 0.21 * ramp + 0.05 * noise.noise(q * 2.2)) / 0.150
        f = s % 1.0
        fat = math.sin(math.pi * f) ** 0.6
        there = max(0.25, min(1.0, 0.85 + 0.9 * noise.noise(q * 1.5 + Vector((4, 4, math.floor(s) * 0.4)))))
        there *= min(1.0, (high - 0.02 - z) / 0.08) if z > high - 0.10 else 1.0
        return 0.050 * (fat - 0.7) * there + 0.030 * noise.noise(q * 2), min(1.0, 0.85 * (1 - fat) ** 1.4 * there)

    def prof(t):
        return r1 + (r0 - r1) * (1 - t) ** 1.25
    outline = [(prof(i / 220), high * i / 220) for i in range(221)] + [(r1 - 0.03, high + 0.025), (r1 * 0.6, high + 0.035), (0.0, high + 0.035)]
    Y.turned("pillar", outline, "pillar", Matrix.Translation(p), 0.030, 320, None, bones, high)


def lean(z):
    return WALL + 0.10 * (1 - min(1.0, z / EAVE))


WINDOWS = {"left": 7.15, "right": 7.75}


def in_window(x, z):
    return z > 1.26 and (x / 0.66) ** 2 + (max(0.0, z - 1.35) / 0.66) ** 2 < 1


def walls(side):
    end = LONG[side] - 0.05
    T.PART = f"yard-wall-{side}"
    base = 1.90
    clay_wall("wall", "house", lambda x, z: wing(side, max(lean(z), base + x), lean(z), z), INNER[side], end - base, lambda x: 3.62,
              lambda x, z: in_window(base + x - WINDOWS[side], z))
    T.PART = f"outer-wall-{side}"
    clay_wall("wall", "house", lambda x, z: wing(side, -lean(z) + (end + lean(z)) * x / (end + WALL), -lean(z), z), -INNER[side], end + WALL, lambda x: 3.62)
    T.PART = f"gable-{side}"
    wide = 2 * (WALL + 0.05)
    clay_wall("wall", "house", lambda x, z: wing(side, end + 0.06 * (1 - z / 3.2), (x - wide / 2) * lean(z) / WALL, z), ALONG[side], wide, lambda x: 3.22)
    clay_wall("arch", "gable", lambda x, z: wing(side, end + 0.04, x - 2.25, 3.05 + z), ALONG[side], 4.5, lambda x: max(0.02, slope(x - 2.25) - 0.10 - 3.05), None, 0.04, 0.35, 2.4)  # [16]
    for i, n in enumerate((-1.95, 0.0, 1.95)):  # [13]
        pillar(f"pillar-{side}-gable-{i}", wing(side, LONG[side] + 0.05, n), 0.66, 0.36, 3.35 if n == 0 else 3.10)
    a = {"left": 5.6, "right": 9.3}[side]
    pillar(f"pillar-{side}-yard", wing(side, a, WALL + 0.15), 0.64, 0.38, 3.10)
    pillar(f"pillar-{side}-back", wing(side, a, -WALL - 0.15), 0.64, 0.38, 3.05)  # our guess
    T.PART = f"beam-ends-{side}"  # [15]
    for n in (-1.0, 1.0):
        F.beam(wing(side, LONG[side] - 0.3, n, 2.85), wing(side, LONG[side] + 0.60, n, 2.85), 0.42, 0.34, INNER[side], 1.0, "rail", 0.014)
    for x in {"left": (7.05,), "right": (7.75, 10.35)}[side]:
        F.beam(wing(side, x, WALL - 0.3, 2.72), wing(side, x, WALL + 0.52, 2.72), 0.42, 0.34, ALONG[side], 1.0, "rail", 0.014)
    window(side, WINDOWS[side])


def window(side, a):
    """[17] Half round with a flat sill; small uneven cream stones."""
    T.PART = f"window-{side}"
    right, out = RIGHT[side], INNER[side]
    c = wing(side, a, WALL + 0.03)
    Y.plate("black", [(-0.8, 1.1), (0.8, 1.1), (0.8, 2.2), (-0.8, 2.2)], 0.02, Y.basis(c - out * 0.10, right, UP), 0)
    x = -0.86
    for w in (0.30, 0.25, 0.33, 0.27, 0.31, 0.26):
        Y.brick("cream", (w - 0.012, 0.32 * random.uniform(0.94, 1.06), 0.19 * random.uniform(0.9, 1.1)), Y.basis(c + right * (x + w / 2) + UP * 1.18, right, UP), 0.022)
        x += w
    n = 11
    for i in range(n):
        t = math.pi * (i + 0.5) / n
        d = right * math.cos(t) + UP * math.sin(t)
        Y.brick("cream", (0.215, 0.30 * random.uniform(0.92, 1.08), 0.21 * random.uniform(0.88, 1.15)), Y.basis(c + UP * 1.32 + d * 0.735, right * math.sin(t) - UP * math.cos(t), d), 0.022, 1.25)


# ---------------------------------------------------------------- turret and door
def turret():
    t = wing("left", 3.8, 2.4)
    m = Matrix.Translation(t)
    T.PART = "turret-foot"  # [8]
    pits = lambda a, z, v: (0.045 * noise.noise(v * 3.2) + 0.030 * noise.noise(v * 8), 0.8 * max(0.0, -noise.noise(v * 5)) ** 1.2)  # noqa: E731
    Y.turned("foot", [(0.88 - 0.07 * i / 40, 1.02 * i / 40) for i in range(41)] + [(0.79, 1.06), (0.70, 1.08), (0.4, 1.08)], "pillar", m, 0.03, 300, None, pits, 1.1)
    T.PART = "turret-wall"
    Y.turned("wall", Y.line(0.70, 0.70, 1.0, 3.3, 80), "gable", m, 0.02, 200, None, lambda a, z, v: tuple(0.4 * k for k in W.beds(a, z, v)), 3.0)
    T.PART = "turret-bars"  # [7] five flat bars on the side of the yard
    for i in range(5):
        d = T.around(math.radians(-62 + i * 31), 1, 0)
        F.beam(t + d * 0.80 + UP * 1.02, t + d * 0.80 + UP * 3.05, 0.17, 0.07, UP.cross(d), 1.0, "head", 0.006)
        Y.rivets([(t + d * 0.835 + UP * z, d) for z in (1.22, 2.55)], 0.032, "stud")
    T.PART = "turret-dome"  # [6] rings of shingles, small above and larger below
    c, r = t + UP * 3.75, 1.12
    Y.turned("ball", [(1.09 * math.sin(math.pi * 0.70 * i / 40), 1.09 * math.cos(math.pi * 0.70 * i / 40)) for i in range(41)][::-1], "under", Matrix.Translation(c), 0, 96, grain=lambda v: v)
    pieces, s0 = [], 0.10
    for ring, long in enumerate((0.13, 0.16, 0.20, 0.24, 0.27, 0.30, 0.32, 0.33, 0.33)):
        end = (s0 + long) / r
        count = max(7, round(math.tau * r * max(math.sin(end), 0.93 if end > 1.4 else 0) / (long * 1.22)))
        w = math.tau / count
        for i in range(count):
            def place(u, s, h, a0=w * (i + 0.5 * (ring % 2)), top=s0, w=w, wide=long * 1.22):
                th = max(0.0, (top + s) / r)
                d = T.around(a0 + u / wide * w * 1.09, math.sin(th), math.cos(th))
                return c + d * (r + h * 0.85)
            pieces.append((place, long * 1.22, long))
        s0 += long
    shingles("dome", "shingle", pieces)
    Y.turned("cap", [(0.155 * math.cos(math.pi / 2 * i / 8), 0.075 * math.sin(math.pi / 2 * i / 8)) for i in range(9)], "shingle", Matrix.Translation(c + UP * (r + 0.02)), 0.01, 32, grain=lambda v: v)


def door():
    at = lambda x, z, d=0.0: wing("right", DOOR, WALL + d, z) + RIGHT["right"] * x  # noqa: E731
    T.PART = "door"  # [11]
    right, out = RIGHT["right"], INNER["right"]
    line = lambda t: (1.62 * (1 - t ** 2.1), 3.02 * t ** 0.85)  # noqa: E731  the middle of a tusk
    top = lambda x: 3.02 * max(0.0, 1 - abs(x) / 1.62) ** (0.85 / 2.1)  # noqa: E731
    shape = [(1.30 * math.cos(math.pi * i / 40), top(abs(1.30 * math.cos(math.pi * i / 40)) + 0.30)) for i in range(41)]
    Y.plate("black", shape + [(-1.30, 0), (1.30, 0)], 0.24, Y.basis(at(0, 0, 0.02), right, UP), 0)
    n, w = 10, 2.60
    for i in range(n):
        x = -w / 2 + w * (i + 0.5) / n
        x0, x1 = x - w / n / 2 + 0.017, x + w / n / 2 - 0.017  # each plank is sawn off along the arch
        edge = [x0 + (x1 - x0) * k / 6 for k in range(7)]
        Y.plate("leaf", [(e, min(2.90, top(abs(e) + 0.24))) for e in edge] + [(x1, 0.0), (x0, 0.0)], 0.11, Y.basis(at(0, 0, 0.17 + 0.016 * (i % 2)), right, UP), 0.010)
    T.PART = "skull"  # [12]
    Y.SILL, Y.X, Y.HIGH, Y.FORE = at(0, 0.36, 0.17), right, UP, out
    before = set(bpy.data.objects)
    Y.skull(-0.10)
    c = at(-0.10, 1.70, 0.17)
    for o in set(bpy.data.objects) - before:  # larger than on the other doors: it hangs alone
        o.data.transform(Matrix.Translation(c) @ Matrix.Scale(1.25, 4) @ Matrix.Translation(-c))
    for s, name in ((-1, "left"), (1, "right")):  # [9]
        T.PART = f"tusk-{name}"
        pts, radii = [], []
        for i in range(61):
            t = i / 60
            x, z = line(t)
            pts.append(at(s * (x - (0.05 if t > 0.9 else 0) * (t - 0.9) * 10), z - 0.02, 0.52 + 0.24 * t ** 1.5 + 0.05 * s * t ** 6))
            radii.append(0.37 * (1 - t) ** 0.85 + 0.075)
        tube("ivory", pts, radii, 40, 0.014)
    T.PART = "tusk-knot"  # [10]
    c = at(0, 2.99, 0.77)
    for i in range(6):
        k = -0.17 + 0.068 * i
        tilt = 0.25 * (-1) ** i
        F.round_bar("rail", [c + right * (k + tilt * 0.1 * math.sin(a)) + (UP * math.sin(a) * 0.165 + out * math.cos(a) * 0.185) for a in (math.tau * q / 28 for q in range(28))], 0.037, 10, True)
    for s, z in ((-1, 0.20), (1, 0.24), (1, -0.05), (-1, -0.12)):
        pole("canvas", c + out * 0.15, c + out * 0.24 + right * s * 0.26 + UP * z, 0.030, 0.018, 0.02, 10)


# ---------------------------------------------------------------- yard
def banner():
    p = yard(1.15, -10.9)
    T.PART = "banner-post"  # [18]
    pole("mast", p, p + 4.75 * UP, 0.15, 0.125, 0.05)
    a, b = p + Vector((-0.38, -0.02, 4.42)), p + Vector((2.0, -0.02, 4.52))
    pole("rail", a, b, 0.105, 0.090, 0.03)
    for k in range(4):
        F.round_bar("canvas", [p + Vector((0.17 * math.cos(t), -0.01 + 0.24 * math.sin(t) - 0.02, 4.36 + 0.05 * k + 0.03 * math.cos(t) * (-1) ** k)) for t in (math.tau * q / 24 for q in range(24))], 0.022, 8, True)
    T.PART = "banner"
    x0, wide, high = 0.36, 1.36, 1.52
    for x in (x0 + 0.17, x0 + wide - 0.17):
        c = a.lerp(b, (x + 0.38) / 2.38) - UP * 0.03
        F.round_bar("iron", [c + Vector((0, 0.155 * math.cos(t), 0.165 * math.sin(t) - 0.02)) for t in (math.tau * q / 28 for q in range(28))], 0.024, 10, True)
    nx, nz, rows, mark = 110, 120, [], []

    def drawn(x, y):
        """Hammer with its head up and four dots, x from the middle, y from the upper edge."""
        e = 0.016 * noise.noise(Vector((x * 14, y * 14, 5)))
        head, handle = max(abs(x) - 0.25, abs(y - 0.60) - 0.105), max(abs(x) - 0.066, abs(y - 0.93) - 0.30)
        dots = min(math.hypot(x - q, y - z) for q, z in ((-0.40, 0.27), (0.40, 0.27), (-0.40, 0.56), (0.40, 0.56))) - 0.068
        return max(0.0, min(1.0, 0.5 - (min(head, handle, dots) + e) / 0.014)) * (0.80 + 0.35 * noise.noise(Vector((x * 9, y * 9, 1))))
    for j in range(nz + 1):
        row = []
        for i in range(nx + 1):
            u, v = i / nx, j / nz
            tooth = 0.16 * abs(noise.noise(Vector((u * 7, 2, 2)))) + 0.12 * max(0.0, noise.noise(Vector((u * 23, 8, 2))))
            y = v * (high - 2.0 * tooth * 0.75)
            sag = 0.05 * math.sin(math.pi * u) * (1 - v)
            fold = (0.05 + 0.05 * v) * math.sin(u * 11 + 1.4 * v) * (0.4 + 0.6 * v)
            row.append(p + Vector((x0 + wide * u + 0.02 * noise.noise(Vector((u * 3, v * 5, 9))) * min(1, 4 * v), -0.03 + fold, 4.29 - y - sag + 0.05 * u)))
            mark.append(drawn((u - 0.5) * wide, y))
        rows.append(row)
    grid("flag", "flag", rows, dict(mark=mark))


def cushion(mat, c, size, turn, e=0.30):
    """A block as round as a pillow."""
    n, k = 64, 32
    w = lambda x, p: math.copysign(abs(x) ** p, x)  # noqa: E731
    m, seed = Matrix.Translation(c) @ Matrix.Rotation(math.radians(turn), 4, "Z"), Y.SEED()
    verts = []
    for j in range(k + 1):
        t = -math.pi / 2 + math.pi * j / k
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            v = Vector((w(math.cos(t), e) * w(math.cos(a), e) * size[0] / 2, w(math.cos(t), e) * w(math.sin(a), e) * size[1] / 2, w(math.sin(t), e) * size[2] / 2))
            verts.append(m @ (v + noise.noise_vector(v * 3.2 + seed) * 0.030 + noise.noise_vector(v * 9 + seed) * 0.008))
    faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k) for i in range(n)]
    Y.mesh("cushion", verts, faces, mat, tone=[random.random()] * len(verts))


def slabs():
    T.PART = "slabs"  # [19]
    for i in range(8):
        cushion("slab", yard(0.08 + i * 0.6, -12.8 + i * 0.63, 0.20), (0.73, 0.73, 0.46 + 0.04 * (i % 2)), 45 + 4 * (-1) ** i)


def cart():
    T.PART = "cart"  # [20]
    c, f = yard(3.35, -12.1), Vector((-0.57, -0.82, 0)).normalized()
    side = Vector((-f.y, f.x, 0))
    for i in range(5):  # floor
        q = c + side * (-0.54 + 0.27 * i) + 0.72 * UP
        F.beam(q - f * 1.13, q + f * 1.13, 0.255, 0.07, side, 1.0, "cart", 0.006)
    for s in (-1, 1):
        for z, h in ((0.86, 0.25), (1.12, 0.25)):
            F.beam(c + side * 0.70 * s - f * 1.16 + z * UP, c + side * 0.70 * s + f * 1.16 + z * UP, h - 0.014, 0.075, UP, 1.0, "cart", 0.007)
            F.beam(c + f * 1.12 * s - side * 0.67 + z * UP, c + f * 1.12 * s + side * 0.67 + z * UP, h - 0.014, 0.075, UP, 1.0, "cart", 0.007)
        for e in (-1, 1):
            F.beam(c + side * 0.76 * s + f * 0.98 * e + 0.70 * UP, c + side * 0.76 * s + f * 0.98 * e + 1.29 * UP, 0.13, 0.08, f, 1.0, "cart", 0.007)
            Y.rivets([(c + side * 0.80 * s + f * 0.98 * e + z * UP, side * s) for z in (0.86, 1.12)], 0.026, "iron")
        pole("cart", c + side * 0.60 * s - f * 0.9 + 0.64 * UP, c + side * 0.60 * s + f * 3.0 + 0.09 * UP, 0.075, 0.060, 0.03)
    T.PART = "cart-wheels"
    hub = c - f * 0.35 + 0.53 * UP
    pole("cart", hub - side * 1.06, hub + side * 1.06, 0.075, 0.075, 0)
    r = 0.53
    for s in (-1, 1):
        m = Y.basis(hub + side * 0.91 * s, f, UP)
        for i in range(4):  # upright planks cut to a circle
            x0, x1 = -r + 2 * r * i / 4 + 0.006, -r + 2 * r * (i + 1) / 4 - 0.006
            xs = [x0 + (x1 - x0) * k / 10 for k in range(11)]
            high = [math.sqrt(max(0.0004, r * r - x * x)) for x in xs]
            Y.plate("cart", list(zip(xs, high)) + [(x, -h) for x, h in zip(reversed(xs), reversed(high))], 0.10 + 0.008 * (i % 2), m, 0.008)
        for z in (-0.24, 0.24):
            F.beam(hub + side * (0.91 + 0.075) * s - f * 0.42 + z * UP, hub + side * (0.91 + 0.075) * s + f * 0.42 + z * UP, 0.11, 0.05, UP, 1.0, "cart", 0.005)
        Y.turned("hub", [(0.14, -0.04), (0.14, 0.14), (0.11, 0.17), (0.0, 0.17)], "iron", Y.axis(hub + side * 0.93 * s, hub + side * 2 * s), 0.004, 32, rust=lambda v: 0.7, edge=lambda v: 1.0)


def awning():
    T.PART = "awning"  # [21]
    c = yard(5.45, -10.75)
    n, rows, up = 90, [], []
    for j in range(n + 1):
        row = []
        for i in range(n + 1):
            u, v = 2 * i / n - 1, 2 * j / n - 1
            far, near = max(abs(u), abs(v)), min(abs(u), abs(v))
            corner = near / far if far else 0.0  # 0 in the middle of a side, 1 towards a corner
            pull = 1 - 0.17 * far * (1 - corner ** 2)  # sides hang in between the corners
            z = 1.80 - 1.36 * far ** 0.62 - 0.26 * far ** 2 * corner ** 3
            q = Vector(((u - v) * H, (u + v) * H, 0)) * (1.42 * H * 1.02) * pull
            q.z = z + 0.022 * noise.noise(Vector((u * 2.4, v * 2.4, 3))) + 0.018 * math.sin(9 * math.atan2(v, u)) * far
            row.append(c + q)
            up.append(max(0.0, z / 1.8))
        rows.append(row)
    grid("cloth", "canvas", rows, dict(up=up, mark=[0.0] * len(up)))
    T.PART = "awning-pole"
    pole("log", c, c + 2.12 * UP, 0.055, 0.045, 0.02)
    for q in (rows[0][0], rows[0][-1], rows[-1][0], rows[-1][-1]):
        d = (q - c)
        d.z = 0
        d.normalize()
        peg = Vector((q.x, q.y, 0)) + d * 0.16
        pole("canvas", q - d * 0.03, peg + UP * 0.10, 0.018, 0.018, 0, 8)
        pole("log", peg + d * 0.03, peg - d * 0.03 + UP * 0.20, 0.035, 0.045, 0, 8)


def wares():
    for i, (x, y) in enumerate(((-3.4, -8.1), (-2.4, -7.6), (-3.0, -9.05))):  # [22]
        T.PART = f"cask-{i}"
        c, staves, turn = yard(x, y), 16, random.random()
        prof = []
        for k in range(91):
            t = -math.pi / 2 * 0.86 + (math.pi / 2 * 1.86) * k / 90
            prof.append((max(0.0, 0.52 * math.cos(t) * (1 - 0.10 * math.sin(t))), 0.84 + 0.86 * math.sin(t)))

        def stripes(a, z, v, turn=turn):
            f = (a / math.tau * staves + turn) % 1.0
            d = min(f, 1 - f)
            line = math.exp(-(d / 0.075) ** 2)
            tone = 0.35 * max(0.0, noise.noise(Vector((math.floor(a / math.tau * staves + turn) * 3.7, turn * 50, 0))))
            return -0.014 * line, min(1.0, 0.75 * line + tone)
        Y.turned("cask", prof, "cask", Matrix.Translation(c), 0.02, 390, None, stripes, grain=lambda v, c=c: Vector((math.atan2(v.x - c.x, v.y - c.y) * 0.5, 0, v.z)) + c)
    T.PART = "jars"  # [23]
    for x, y in ((-1.95, -8.7), (-1.3, -9.05), (-2.2, -9.5), (-1.55, -9.85)):
        k = random.uniform(0.95, 1.05)
        prof = [(0.29, 0.0), (0.31, 0.08), (0.32, 0.28), (0.315, 0.50), (0.305, 0.62), (0.27, 0.70), (0.19, 0.735), (0.0, 0.75)]
        fine = [(a[0] + (b[0] - a[0]) * i / 6, (a[1] + (b[1] - a[1]) * i / 6) * k) for a, b in zip(prof, prof[1:]) for i in range(6)] + [(0.0, 0.75 * k)]
        Y.turned("jar", fine, "pale clay", Matrix.Translation(yard(x, y)), 0.022, 96)
    T.PART = "fence"  # [24]
    posts = [yard(-4.1, -9.25), yard(-3.05, -10.3), yard(-2.0, -11.4), yard(-0.76, -10.15)]
    for p in posts:
        prof = [(0.29 - 0.115 * (i / 30) ** 0.8, 1.10 * i / 30) for i in range(31)] + [(0.15, 1.15), (0.09, 1.18), (0.0, 1.185)]
        Y.turned("post", prof, "pale clay", Matrix.Translation(p), 0.030, 80)
    for a, b in zip([yard(-4.75, -8.6)] + posts, posts):
        d = (b - a).normalized() * 0.05
        pole("rail", a - d + 0.75 * UP, b + d + 0.75 * UP, 0.092, 0.086, 0.04)


def valley_pole():
    T.PART = "valley-pole"  # [5] thin and crooked, from the ridge to the eaves
    pts = []
    for i in range(50):
        y = -3.62 * i / 49
        n = -y * H  # in the fold both roofs have the same height
        pts.append(KNEE + Vector((0.07 * math.sin(i * 0.17) + 0.05 * math.sin(i * 0.41), y + 0.10 * (1 - i / 49), slope(min(n, OVER)) + 0.19)))
    tube("rail", [KNEE + Vector((0, 0.16, RIDGE + 0.13))] + pts, [0.125] + [0.125 - 0.035 * i / 49 for i in range(50)], 20)


def build():
    random.seed(462)
    for side in ("left", "right"):
        roof(side)
        walls(side)
    valley_pole()
    turret()
    door()
    banner()
    slabs()
    cart()
    awning()
    wares()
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
            sys.path.insert(0, str(WORKSHOP.parents[2] / "armory/solid"))
            import field
            field.battlefield((6.6, 9.6), (0.6, -4.5), (13.0, -15.0), 22, 42000)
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
            cam.type, cam.ortho_scale = "ORTHO", 19.2
            shot(view, 0 if view == "front" else 38, view == "back", (0, 0, 2.6 if view == "front" else 0.9), 60, (1536, 1152))
