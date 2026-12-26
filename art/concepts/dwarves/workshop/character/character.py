"""Final concept of the Dwarf Workshop: option A (VA01) as a solid in real materials (T422).

    blender -b --factory-startup -t 8 -P character.py -- <views: front,high,back,game> <out_dir> <warlords-media> [scale 0..1]

Metres, front -Y, ground at 0; places, sizes and cameras of ../scale/blockout.py. Numbers in brackets
are the parts of ../wbc2-details.md. Clay, iron, planks, steel and light are those of the Foundry and
the Armory (../../foundry/character/character.py), so that all look like one base. Every object keeps
the name of its part in o["part"], for the four sides, the stages and the high detail model.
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
FOUNDRY = Path(__file__).resolve().parents[2] / "foundry/character/character.py"
spec = importlib.util.spec_from_file_location("foundry_character", FOUNDRY)
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)
Y, T, M = F.Y, F.T, F.M
UP = Vector((0, 0, 1))
HOME = Vector((-0.5, 0.5, 0))  # the middle of the drum in the plot
AT = Matrix.Translation(HOME)
DOOR, WINDOW, CHIMNEYS = 45, -45, (225, 118)  # degrees from the front, turning to the right of the picture
RIM, DOME, SLIT, HOLE = 4.4, 2.68, 0.425, 0.85  # height of the rim, radius of the dome, half the slit, radius of the smoke hole
SPOTS = [(-2.2, -6.6), (0.4, -7.0), (3.0, -7.6), (6.4, -4.6), (7.2, -0.6), (-5.8, -4.2), (-6.8, 0.6), (5.6, 3.8)]


def axes(angle):
    """Along the wall to the right, and outwards."""
    a = math.radians(angle)
    return Vector((math.cos(a), math.sin(a), 0)), Vector((math.sin(a), -math.cos(a), 0))


# ---------------------------------------------------------------- materials
def tinted(name, colour, crease=None):
    m = Y.over(M[name].copy(), "MULTIPLY", colour)
    return Y.over(m, "MIX", crease, "crease") if crease else m


M["drum"] = Y.over(Y.over(T.clay(), "MULTIPLY", (1.42, 1.22, 0.98)), "MIX", (0.045, 0.022, 0.011), "crease")
M["rim clay"] = tinted("roll", (1.22, 0.86, 0.60))
M["step clay"] = tinted("roll", (0.98, 1.06, 1.36))
M["stud"] = tinted("steel", (1.35, 1.22, 1.14))
M["cream"] = Y.stone("cream", (0.46, 0.385, 0.270), (0.84, 0.735, 0.560))
M["ramp"] = Y.over(Y.over(Y.stone("ramp", (0.52, 0.350, 0.190), (0.86, 0.620, 0.375)), "MULTIPLY", (1.42, 1.34, 1.22)), "MIX", (0.20, 0.115, 0.055), "crease")
M["leaf"] = tinted("door", (0.62, 0.55, 0.50))
M["shaving"] = tinted("plank", (1.20, 1.10, 0.95))
M["rack"] = tinted("wood", (0.50, 0.48, 0.52))
M["head"] = tinted("iron", (0.62, 0.72, 0.95))


# ---------------------------------------------------------------- clay
def beds(a, z, v):
    """[10] Fine, wavy, nearly level layers, broken again and again."""
    q = v + noise.noise_vector(v * 0.8) * 0.25
    s = z * 6.2 + 1.1 * noise.noise(q * 0.55) + 0.85 * noise.noise(q * 2.1 + Vector((9, 9, 9))) + 0.30 * noise.noise(q * 5.5)
    row, f = math.floor(s), s % 1.0
    there = max(0.05, min(1.0, 0.52 + 2.2 * noise.noise(Vector((v.x * 1.5, v.y * 1.5, z * 1.8 + row * 0.7)))))
    fat = math.sin(math.pi * f) ** 0.45
    lump = 0.040 * noise.noise(v * 2.6) + 0.020 * noise.noise(v * 8)
    return 0.072 * (fat - 0.75) * there + lump, min(1.0, (1 - fat) ** 1.5 * 1.05 * there)


def roll(z, r, thick):
    """[9, 18] Thick round roll of clay, a little uneven, with small pits."""
    def pits(a, h, v):
        q = Vector((v.x, v.y, v.z * 1.5)) * 3.6
        d, _ = noise.voronoi(q)
        deep = max(0.0, 1 - d[0] / 0.20) ** 0.7 if noise.noise(q * 0.7 + Vector((5, 5, 5))) > 0.10 else 0.0
        return 0.028 * noise.noise(v * 2.1) + 0.010 * noise.noise(v * 7) - 0.030 * deep, 0.60 * deep
    n = 56
    Y.turned("roll", [(r + thick * math.cos(t), z + thick * math.sin(t)) for t in (math.pi + math.tau * i / n for i in range(n + 1))], "rim clay", AT, 0.04, 900, None, pits)


def in_window(x, z, grow=0.0):
    """Inside the middle line of the window frame; x along the wall."""
    a, b = 1.20 + grow, 0.65 + grow
    if abs(x) >= a or z <= 1.65 - grow:
        return False
    return z <= 2.40 + b * math.sqrt(1 - (x / a) ** 2)


def open_window(o, r):
    """[11] Cut the window out of a turned wall; the frame covers the edge."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    gone = []
    for f in bm.faces:
        c = f.calc_center_median() - HOME
        a = (math.atan2(c.x, -c.y) - math.radians(WINDOW) + math.pi) % math.tau - math.pi
        if in_window(a * r, c.z):
            gone.append(f)
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    bm.to_mesh(o.data)
    bm.free()


def drum():
    T.PART = "drum"  # [10]
    open_window(Y.turned("wall", Y.line(2.92, 2.92, 0.5, RIM, 330), "drum", AT, 0.04, 900, None, beds, 4.18), 2.92)
    T.PART = "inside"
    open_window(Y.turned("inside", Y.line(2.55, 2.55, 0.9, RIM, 160), "drum", AT, 0.02, 480, None, lambda a, z, v: tuple(k * 0.8 * min(1.0, max(0.0, (4.25 - z) / 0.3)) for k in beds(a, z, v))), 2.92)
    Y.turned("floor", [(2.6, 1.05), (0.0, 1.06)], "step clay", AT, 0, 96)
    T.PART = "upper-rim"
    roll(RIM, 2.80, 0.27)
    T.PART = "foot-roll"
    roll(0.80, 2.86, 0.28)
    T.PART = "foot-step"  # [19] one low ring, chipped along its upper edge, no joints

    def chips(a, z, v):
        q = Vector((math.sin(a) * 9, math.cos(a) * 9, 0))
        bite = max(0.0, noise.noise(q * 0.9) + 0.45 * noise.noise(q * 2.6) - 0.12) * max(0.0, (z - 0.26) / 0.29)
        split = math.exp(-((noise.noise(q * 0.55 + Vector((0, 0, z * 0.9))) - 0.05) / 0.012) ** 2)
        return -0.42 * bite - 0.03 * split + 0.030 * noise.noise(v * 2.4) + 0.012 * noise.noise(v * 9), min(1.0, 0.75 * split + 0.35 * min(1.0, 2 * bite))

    Y.turned("step", Y.line(3.30, 3.26, 0.0, 0.50, 26) + [(3.23, 0.54), (3.17, 0.555), (3.05, 0.56), (2.85, 0.56)], "step clay", AT, 0.02, 1200, None, chips)


# ---------------------------------------------------------------- iron
def shells():
    """[6, 7, 8] Two curved shells: each is the part of the ball on one side of the slit, with a bite of the smoke hole."""
    T.PART = "dome"
    ahead, side = axes(WINDOW)[1], axes(DOOR)[1]  # along the slit, and across it towards the door
    thick, rows, cols = 0.15, 90, 420
    # the corner where the slit meets the hole gets a column of its own, on both sides of the top
    corner = math.acos(math.sqrt((HOLE ** 2 - SLIT ** 2) / (DOME ** 2 - SLIT ** 2)))
    angles = sorted([-0.06 + (math.pi + 0.12) * i / cols for i in range(cols + 1)] + [corner, math.pi - corner])
    glow = (axes(-2)[1] * 0.90 + UP * 0.30).normalized()
    for s, name in ((1, "front-shell"), (-1, "back-shell")):
        verts, rust, edge = [], [], []
        for k in (1.0, 1 - thick / DOME):
            for t in angles:
                c2 = math.cos(t) ** 2
                bite = (HOLE ** 2 - DOME ** 2 * c2) / max(1e-6, 1 - c2)
                u0 = max(SLIT, math.sqrt(max(0.0, bite)))
                for j in range(rows + 1):
                    u = DOME * math.sin(math.asin(u0 / DOME) + (math.pi / 2 - math.asin(u0 / DOME)) * j / rows)
                    r = math.sqrt(max(0.0, DOME ** 2 - u * u))
                    d = (side * s * u + ahead * r * math.cos(t) + UP * r * math.sin(t)) / DOME
                    p = HOME + UP * RIM + d * DOME * k
                    verts.append(p + d * 0.012 * noise.noise(p * 1.1))
                    low = max(0.0, 1 - d.z / 0.16)
                    rust.append((1.05 * max(0.0, 1 - (d - glow).length / 0.62) if s > 0 else 0.0) + 0.30 * low + 0.15 * noise.noise(p * 0.9))
                    edge.append(1.0)
        w, n = rows + 1, len(angles) * (rows + 1)
        faces = []
        for q in (0, 1):
            for i in range(len(angles) - 1):
                for j in range(rows):
                    f = (q * n + i * w + j, q * n + (i + 1) * w + j, q * n + (i + 1) * w + j + 1, q * n + i * w + j + 1)
                    faces.append(f if (q == 0) == (s > 0) else f[::-1])
        faces += [(i * w, n + i * w, n + (i + 1) * w, (i + 1) * w)[::s] for i in range(len(angles) - 1)]
        o = Y.mesh(name, verts, faces, "dome iron", rust=rust, edge=edge)
        o.data.materials.append(M["black"])  # sooty inside, so the smoke hole reads as black
        for f in o.data.polygons[(len(angles) - 1) * rows:2 * (len(angles) - 1) * rows]:
            f.material_index = 1
        o.data.set_sharp_from_angle(angle=math.radians(50))


def chimney(i, angle):
    """[1-5]"""
    p = HOME + axes(angle)[1] * 3.50
    m = Matrix.Translation(p)
    seed = Vector((i * 17, 3, 1))
    T.PART = f"chimney-{i}"  # [1, 2]
    pipe = Y.line(0.80, 0.80, 0.0, 8.30, 60) + [(0.80 * math.cos(math.pi / 2 * k / 40), 8.30 + 0.80 * math.sin(math.pi / 2 * k / 40)) for k in range(1, 41)]
    spot = p + UP * 8.75 + Vector((-0.25, -0.62, 0))

    def rust(v):
        run = noise.noise(Vector((v.x * 3.2, v.y * 3.2, v.z * 0.35)) + seed)  # long runs down the pipe
        return 0.50 * max(0.0, run) - 0.12 + 0.80 * max(0.0, 1 - (v - spot).length / 0.60) + 0.35 * max(0.0, 1 - v.z / 0.7)

    Y.turned("pipe", pipe, "dome iron", m, 0.006, 192, rust=rust)
    T.PART = f"mouth-{i}"  # [3]
    q = (HOME - p).normalized()
    c = p + 8.38 * UP
    a = Y.axis(c, c + q + 0.24 * UP)
    Y.turned("mouth", [(0.46, 0.45), (0.46, 0.86), (0.53, 0.88), (0.55, 0.92), (0.55, 1.04), (0.52, 1.08), (0.42, 1.08), (0.39, 1.05), (0.385, 0.80)], "dome iron", a, 0.004, 96, rust=lambda v: 0.10)
    Y.turned("hole", [(0.40, 0.84), (0.0, 0.84)], "black", a, 0, 48)
    T.PART = f"band-{i}"  # [4]
    b = 0.03
    prof = [(0.78, 7.10), (0.88 - b, 7.10), (0.88, 7.10 + b)] + [(0.88, 7.13 + 0.34 * k / 10) for k in range(1, 11)] + [(0.88 - b, 7.50), (0.78, 7.50)]
    Y.turned("band", prof, "paint", m, 0.003, 192, edge=lambda v: min(v.z - 7.10, 7.50 - v.z) + 0.02)
    T.PART = f"rivets-{i}"  # [5] none on the cap
    around = [T.around(math.tau * (k + 0.5) / 10, 1, 0) for k in range(10)]
    Y.rivets([(p + d * 0.797 + z * UP, d) for z in [0.52 + 0.64 * k for k in range(11)] + [7.70] for d in around], 0.082, "stud", 6, 20)


# ---------------------------------------------------------------- openings
def arc(a, b, n):
    """n pieces of equal length on half an ellipse: middle, slope outwards, length."""
    pts = [(-a * math.cos(math.pi * i / 600), b * math.sin(math.pi * i / 600)) for i in range(601)]
    run = [0.0]
    for p, q in zip(pts, pts[1:]):
        run.append(run[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    out = []
    for i in range(n):
        want = run[-1] * (i + 0.5) / n
        k = next(k for k, v in enumerate(run) if v >= want)
        x, z = pts[k]
        d = Vector((x / a ** 2, z / b ** 2)).normalized()
        out.append((x, z, d, run[-1] / n))
    return out


def window():
    T.PART = "window-frame"  # [12] sixteen blocks, bent round the wall
    r, a0 = 2.92, math.radians(WINDOW)

    def block(x, z, up, wide, tall, narrow=1.0):
        """wide across `up`, tall along it; up as (along the wall, height)"""
        right, out = axes(math.degrees(a0 + x / r))
        u = right * up[0] + UP * up[1]
        k = random.uniform(0.95, 1.06)
        Y.brick("cream", (wide - 0.018, 0.56 * k, tall * random.uniform(0.95, 1.05)), Y.basis(HOME + out * (r - 0.07) + UP * z, right * up[1] - UP * up[0], u), 0.030, narrow)

    for i in range(5):
        block((i - 2) * 0.545, 1.65, (0, 1), 0.545, 0.33)
    for s in (-1, 1):
        for k in range(2):
            block(s * 1.21, 1.98 + 0.31 * k, (0, 1), 0.36, 0.31)
    for x, z, d, long in arc(1.21, 0.67, 7):
        block(x, 2.43 + z, d, long, 0.35, 1.22)
    T.PART = "shavings"  # [13] a heap of curls on the floor behind the sill
    right, out = axes(WINDOW)
    heap, high = HOME + out * 1.72 + 1.02 * UP, 1.22
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1)
    ball = bpy.context.object
    lumps = [Vector((v.co.x * 1.25, v.co.y * 0.66, max(0.0, v.co.z) * high)) for v in ball.data.vertices]
    turn = Matrix((right, -out, UP)).transposed()
    Y.mesh("heap", [heap + turn @ (v * (0.93 + 0.12 * noise.noise(v * 4))) for v in lumps], [tuple(f.vertices) for f in ball.data.polygons], "shaving",
           grain=lumps, tone=[1.0] * len(lumps), position=lumps)
    bpy.data.objects.remove(ball)
    verts, faces, grain, tone = [], [], [], []
    for _ in range(420):  # ribbons wound like a spring
        a, h = random.uniform(-math.pi, math.pi), random.random() ** 0.8
        flat = math.sqrt(1 - h * h)
        at = Vector((1.25 * math.sin(a) * flat, 0.66 * math.cos(a) * flat, high * h)) * random.uniform(0.96, 1.05)
        axis = Vector((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 0.5))).normalized()
        x = axis.orthogonal().normalized()
        y = axis.cross(x)
        turns, wide, rad, step = random.uniform(1.0, 2.6), random.uniform(0.035, 0.065), random.uniform(0.045, 0.085), random.uniform(0.05, 0.10)
        n, base, shade = 26, len(verts), random.random()
        for i in range(n + 1):
            t = math.tau * turns * i / n
            for s in (-0.5, 0.5):
                q = at + (x * math.cos(t) + y * math.sin(t)) * rad * (1 - 0.25 * i / n) + axis * (step * turns * (i / n - 0.5) + s * wide)
                verts.append(heap + turn @ q)
                grain.append(Vector((s * wide, 0, t * rad)) + at * 9)
                tone.append(shade)
        faces += [(base + 2 * i, base + 2 * i + 1, base + 2 * i + 3, base + 2 * i + 2) for i in range(n)]
    Y.mesh("curls", verts, faces, "shaving", grain=grain, tone=tone)


def door():
    right, out = axes(DOOR)
    face = lambda x, z, d=0.0: HOME + out * (3.05 + d) + right * x + UP * z  # noqa: E731
    spring, a, b = 2.12, 1.45, 1.23  # where the arch begins, half its width and its rise, on the middle line
    top = lambda x: spring + b * math.sqrt(max(0.0, 1 - (x / a) ** 2))  # noqa: E731
    line = [(-a, 0.0)] + [(-a * math.cos(math.pi * i / 32), spring + b * math.sin(math.pi * i / 32)) for i in range(33)] + [(a, 0.0)]
    T.PART = "porch"  # carries the flat frame on the round wall
    Y.plate("step clay", line, 0.90, Y.basis(face(0, 0, -0.52), right, UP), 0.02)
    Y.plate("black", [(x * 0.95, z) for x, z in line], 0.02, Y.basis(face(0, 0, -0.05), right, UP), 0)
    T.PART = "door-frame"  # [14] thirteen blocks, not blue
    z = 0.0
    for tall in (0.74, 0.66, 0.72):
        for s in (-1, 1):
            Y.brick("cream", (0.42 * random.uniform(0.95, 1.08), 0.74 * random.uniform(0.95, 1.05), tall - 0.018), Y.basis(face(s * a, z + tall / 2), right, UP), 0.034)
        z += tall
    for x, h, d, long in arc(a, b, 7):
        Y.brick("cream", (long - 0.018, 0.74 * random.uniform(0.95, 1.06), 0.42 * random.uniform(0.96, 1.06)), Y.basis(face(x, spring + h), right * d[1] - UP * d[0], right * d[0] + UP * d[1]), 0.034, 1.27)
    T.PART = "door"  # [15] two leaves of upright planks
    n, w = 10, 2.60
    for i in range(n):
        x = -w / 2 + w * (i + 0.5) / n
        h = top(abs(x) + 0.02) - 0.12
        gap = 0.030 if i in (n // 2 - 1, n // 2) else 0.022
        Y.brick("leaf", (w / n - gap, 0.11, h - 0.85), Y.basis(face(x, (h + 0.85) / 2, 0.02 + 0.014 * (i % 2)), right, UP), 0.006)
    T.PART = "skulls"  # [16]
    Y.SILL, Y.X, Y.HIGH, Y.FORE = face(0, 0.98), right, UP, out
    for x in (-0.33, 0.33):
        Y.skull(x)
    T.PART = "ramp"  # [17] one slab, five soft worn steps like waves, solid sides
    steps, n, k, r0, length, wide = 5, 180, 44, 3.10, 1.98, 1.22
    verts, crease = [], []
    for i in range(n + 1):
        t = i / n
        s = min(t * steps, steps - 1e-4)
        f = s % 1.0
        drop = max(0.0, (f - 0.58) / 0.42)
        drop = drop * drop * (3 - 2 * drop)
        h = 0.07 + 1.03 * (1 - (0.84 * (math.floor(s) + drop) / steps + 0.16 * t))
        foot = (max(0.0, 1 - f / 0.20) if s > 0.5 else 0.0) + 0.6 * max(0.0, min(1.0, (f - 0.62) / 0.2))
        for j in range(k + 1):
            x = -wide + 2 * wide * j / k
            q = Vector((x * 1.3, math.floor(s) * 7, 2))
            v = face(x + 0.02 * noise.noise(Vector((t * 6, x, 4))), h, r0 - 3.05 + length * t + 0.07 * noise.noise(q) * min(1, t * 6))
            v.z += 0.028 * noise.noise(v * 2.2) - 0.040 * math.exp(-(x / 0.55) ** 2) - 0.035 * max(0.0, abs(x) - wide + 0.09) / 0.09
            verts.append(v)
            crease.append(max(0.0, 0.85 * foot * (0.8 + 0.6 * noise.noise(v * 3))))
    w = k + 1
    faces = [(i * w + j, (i + 1) * w + j, (i + 1) * w + j + 1, i * w + j + 1) for i in range(n) for j in range(k)]
    for edge, s in (([i * w for i in range(n + 1)], 1), ([i * w + k for i in range(n + 1)], -1), ([n * w + j for j in range(w)], 1)):
        base = len(verts)
        verts += [Vector((verts[e].x, verts[e].y, 0)) for e in edge]
        crease += [0.25] * len(edge)
        faces += [(edge[i], base + i, base + i + 1, edge[i + 1])[::s] for i in range(len(edge) - 1)]
    o = Y.mesh("ramp", verts, faces, "ramp", tone=[0.8] * len(verts), crease=crease)
    o.data.set_sharp_from_angle(angle=math.radians(50))


HEAD = [(0, 0.27), (0.045, 0.14), (0.085, -0.02), (0.095, -0.13), (0.038, -0.045), (0.026, -0.05), (0.026, -0.16),
        (-0.026, -0.16), (-0.026, -0.05), (-0.038, -0.045), (-0.095, -0.13), (-0.085, -0.02), (-0.045, 0.14)]


def rack(i, x, y, turn):
    """[20] Two low rails and a high one, six shafts whose ends stand on the ground, barbed heads."""
    T.PART = f"rack-{i}"
    right, out = axes(turn)
    c = HOME + Vector((x, y, 0))
    for z in (0.24, 0.52, 1.70):
        F.beam(c - right * 0.63 + UP * (z + random.uniform(-0.01, 0.01)) + out * 0.055, c + right * 0.63 + UP * (z + random.uniform(-0.01, 0.01)) + out * 0.055, 0.125, 0.07, UP, 1.0, "rack", 0.006)
        Y.rivets([(c + right * (-0.5 + k * 0.2) + UP * z + out * 0.092, out) for k in range(6)], 0.020, "iron")
    for k in range(6):
        lean = random.uniform(-0.012, 0.012)
        p = c + right * (-0.5 + k * 0.2 + lean)
        q = c + right * (-0.5 + k * 0.2 - lean) + UP * random.uniform(1.94, 1.99)
        Y.rod("rack", p, q, 0.036, 0.032)
        Y.plate("head", HEAD, 0.050, Y.basis(q + UP * 0.10, right, UP), 0.012)


def build():
    random.seed(422)
    drum()
    shells()
    for i, angle in enumerate(CHIMNEYS):
        chimney(i, angle)
    window()
    door()
    for i, (x, y, turn) in enumerate(((-0.15, -3.95, 0), (1.30, -4.42, -65), (4.42, -1.22, 0))):
        rack(i, x, y, turn)
    for o in bpy.data.objects:  # nothing below the ground
        if o.type == "MESH":
            for v in o.data.vertices:
                v.co.z = max(v.co.z, 0.0)


if __name__ == "__main__":
    build()
    points = [v.co for o in bpy.data.objects if o.type == "MESH" for v in o.data.vertices]
    print("size", [(round(min(p[i] for p in points), 2), round(max(p[i] for p in points), 2)) for i in range(3)])
    s, bg, sun, so, cam, co = T.studio(max(16, int(64 * K)))
    lamp = bpy.data.lights.new("inside", "SPOT")  # [7] the inside wall is lit in WBC2
    lamp.energy, lamp.color, lamp.shadow_soft_size, lamp.spot_size = 330, (1.0, 0.92, 0.80), 0.5, math.radians(165)  # looks down: the shells stay dark
    lo = bpy.data.objects.new("inside", lamp)
    lo.location = HOME + UP * 4.5
    bpy.context.collection.objects.link(lo)

    def shot(name, pitch, back, target, dist, size):
        p, side = math.radians(pitch), 1 if back else -1
        co.location = Vector(target) + Vector((0, side * dist * math.cos(p), dist * math.sin(p)))
        co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
        s.render.resolution_x, s.render.resolution_y = (int(x * K) for x in size)
        s.render.filepath = f"{OUT}/{name}.png"
        bpy.ops.render.render(write_still=True)

    for view in VIEWS.split(","):  # light of the Armory, cameras of ../scale/blockout.py
        if view == "game":
            sys.path.insert(0, str(FOUNDRY.parents[2] / "armory/solid"))
            import field
            guard = Path(MEDIA) / "art/dwarves/dwarf-crossbow/animation"
            clip = {k: sorted(guard.glob(f"{k}/v*/*.glb"))[-1] for k in ("walk", "idle", "jog")}
            field.battlefield((5.6, 8.6), (3.6, -3.9), (15.0, -14.0))
            field.dwarves(MEDIA, SPOTS, [(clip[k], at) for k, at in (("idle", .2), ("walk", .1), ("walk", .6), ("idle", .5), ("walk", .35), ("jog", .3), ("idle", .7), ("walk", .85))],
                          (2.9, 2.2, 2.6, -0.7, -1.6, 1.7, 1.2, -2.0))
            s.render.film_transparent = False
            bg.inputs["Strength"].default_value, sun.energy, sun.angle = 0.80, 2.6, math.radians(9)
            so.rotation_euler = (math.radians(46), 0, math.radians(-42))
            cam.type, cam.angle = "PERSP", math.radians(54)
            shot("game", 38, False, (0, 3.0, 0), 20.0 / math.tan(math.radians(27)), (2048, 1152))
        else:
            bg.inputs["Strength"].default_value, sun.energy = 0.95, 2.3
            so.rotation_euler = (math.radians(48), 0, math.radians(-28) + (math.pi if view == "back" else 0))
            cam.type, cam.ortho_scale = "ORTHO", 12.6
            shot(view, 0 if view == "front" else 38, view == "back", (0, 0, 4.2), 60, (1280, 1280))
