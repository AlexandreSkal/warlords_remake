"""Final concept of the Dwarf College: option A (VA01) as a solid in real materials (T482).

    blender -b --factory-startup -t 8 -P character.py -- <views: front,high,back,game> <out_dir> <warlords-media> [scale 0..1]

Metres, front -Y, ground at 0; places, sizes and cameras of ../scale/blockout.py. Numbers in brackets
are the parts of ../wbc2-details.md. Clay, iron, wood, paint and light are those of the Brewery and the
Trading Post (../../brewery/character/character.py), so that all look like one base. Every object keeps
the name of its part in o["part"], for the four sides, the stages and the high detail model.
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
BREWERY = Path(__file__).resolve().parents[2] / "brewery/character/character.py"
spec = importlib.util.spec_from_file_location("brewery_character", BREWERY)
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)
P, W, F, Y, T, M = B.P, B.W, B.F, B.Y, B.T, B.M
at, axes = B.at, B.axes
UP, HOME = Vector((0, 0, 1)), Vector()
DWARF = 2.24  # metres of a dwarf beside a building (T420)
SPOTS = [(-4.8, -3.4), (-1.6, -5.4), (3.0, -5.2), (5.6, -3.4), (-6.0, 0.4), (6.0, 0.6), (-7.8, -2.0), (8.4, -2.4)]
WALL = [(2.2, 0), (2.12, 1), (1.98, 2.3), (1.82, 3.6), (1.62, 4.8), (1.45, 5.7), (1.45, 12.5)]  # (radius, height)
TURN, SMALL = 2.42, 0.66  # turrets: distance from the axis, radius
DOOR, HALF, SPRING, RISE = 47, 1.02, 1.45, 1.15  # degrees from the front; half the opening, where the arch begins, its rise
LEAN = math.radians(6.2)

M["shaft"] = P.clay((1.78, 1.50, 1.18))
M["turret"] = P.clay((1.40, 0.90, 0.74))
M["rib"] = W.tinted("wood", (0.50, 0.44, 0.40))
M["knob"] = Y.over(M["steel"].copy(), "MULTIPLY", (1.45, 1.36, 1.15))
M["star"] = Y.over(M["gold"].copy(), "MULTIPLY", (1.30, 1.10, 0.72))
M["tan"] = Y.over(M["ramp"].copy(), "MULTIPLY", (0.62, 0.54, 0.48))  # [17, 18]
M["pale"] = Y.over(M["pale clay"].copy(), "MULTIPLY", (0.84, 0.76, 0.66))  # [19]


def corner_radius(z):
    for (r0, z0), (r1, z1) in zip(WALL, WALL[1:]):
        if z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return WALL[-1][0]


def radius(z):
    """[3, 11] The line of the guide with its corners rounded off."""
    return sum(corner_radius(max(0.0, z) + d * 0.1) if z + d * 0.1 > 0 else 2 * 2.2 - corner_radius(-z - d * 0.1) for d in range(-4, 5)) / 9


def slant(z):
    return (radius(z - 0.1) - radius(z + 0.1)) / 0.2


# ---------------------------------------------------------------- tower
SCRATCHES = [(a, z, turn, long) for a, z, turn, long in (  # [11] degrees, height, slope, half length
    (22, 5.15, 0.75, 0.42), (31, 5.05, 0.75, 0.50), (40, 5.12, -0.70, 0.34), (8, 4.85, 0.35, 0.30), (-52, 5.00, -0.65, 0.45),
    (-60, 4.80, 0.60, 0.36), (128, 5.05, 0.70, 0.46), (138, 4.90, 0.70, 0.40), (-118, 5.05, -0.75, 0.48), (-172, 4.95, 0.70, 0.44), (-180, 5.05, -0.60, 0.36))]


def skin(a, z, v):
    """[3, 11] Fine wavy layers, stronger below the collar; one level crack in the shaft, long scratches under the collar."""
    out, deep = W.beds(a, z * 1.45, v * 1.45)
    k = 0.52 if z < 5.6 else 0.40
    out, deep = out * k, deep * min(1.0, k * 1.8)
    line = z - 10.32 - 0.05 * noise.noise(Vector((v.x * 1.3, v.y * 1.3, 4))) - 0.02 * noise.noise(v * 6)
    if abs(line) < 0.10:
        there = max(0.0, min(1.0, 0.75 + 1.3 * noise.noise(Vector((v.x * 0.9, v.y * 0.9, 9)))))
        c = there * math.exp(-(line / 0.020) ** 2)
        out, deep = out - 0.045 * c, max(deep, 0.95 * c)
    if 4.2 < z < 5.7:
        for angle, high, turn, long in SCRATCHES:
            x = ((math.degrees(a) - angle + 180) % 360 - 180) * math.pi / 180 * 1.6
            if abs(x) < long:
                c = math.exp(-((z - high - turn * x - 0.03 * math.sin(x * 7)) / 0.017) ** 2) * min(1.0, (long - abs(x)) / 0.12)
                out, deep = out - 0.024 * c, max(deep, 0.50 * c)
    return out, deep


SMALL_WINDOWS = [(54, 10.95), (54, 9.0), (-54, 8.8), (126, 9.0), (-126, 10.95), (-126, 8.8)]  # [9] the last three are a guess
LARGE_WINDOWS = [-18, -88, 92, 162, -152]  # [12] the last two are a guess


def openings():
    for i, (a, z) in enumerate(SMALL_WINDOWS):
        yield f"shaft-window-{i}", at(HOME, a, 1.45, z), axes(a)[1], 1.45, 1.0, 0.46
    for i, a in enumerate(LARGE_WINDOWS):
        yield f"large-window-{i}", at(HOME, a, radius(4.2), 4.2), (axes(a)[1] + UP * slant(4.2)).normalized(), radius(4.2), 1.45, 0.60


def lip(r, z, thick, seg):
    """[2, 6] Raised rim of pale clay over a black joint."""
    ring = [(r + thick * math.cos(t), z + thick * 0.9 * math.sin(t)) for t in (math.pi + math.tau * i / 20 for i in range(21))]
    return ring, seg


def tower():
    T.PART = "wall"
    n = 640
    o = Y.turned("wall", [(radius(12.46 * i / n), 12.46 * i / n) for i in range(n + 1)], "shaft", Matrix(), 0.030, 660, None, skin, 12.40)
    below = [max(0.0, (12.40 if v.co.z > 5.6 else 5.55) - v.co.z) for v in o.data.vertices]  # rain also runs from the collar
    o.data.attributes["below"].data.foreach_set("value", below)
    B.cut_where(o, [in_door] + [B.almond_hole(p, out, h, w) for _, p, out, _, h, w in openings()])
    for name, p, out, r, h, w in openings():
        T.PART = name
        Y.window(p - out * 0.02, out, r, h, w)
    T.PART = "great-lip"  # [2]
    Y.turned("lip", lip(1.44, 12.47, 0.085, 0)[0], "pale clay", Matrix(), 0.012, 200)
    Y.turned("joint", [(1.47, 12.50), (1.45, 12.57), (1.0, 12.57)], "black", Matrix(), 0, 128)
    T.PART = "great-dome"  # [1]
    Y.dome(Matrix.Translation((0, 0, 12.56)), 1.48, 1.01, True)


# ---------------------------------------------------------------- collar and turrets
def collar():
    """[10] Upright flat ribs all around, on one level line."""
    many = 28
    for i in range(many):
        T.PART = f"rib-{i}"
        a = (i + 0.5) * 360 / many + random.uniform(-0.8, 0.8)
        top = 7.3 + random.uniform(-0.10, 0.08)
        F.beam(at(HOME, a, 1.49, 5.47), at(HOME, a + random.uniform(-0.6, 0.6), 1.52, top), 0.215 * random.uniform(0.92, 1.05), 0.14, axes(a)[0], 1.0, "rib", 0.012)


def under(x):
    """Height of the cut end of a turret, x outwards from its axis."""
    return 7.95 + 0.6 * x / SMALL


def turret(i, c):
    right, out = axes(c)
    p = at(HOME, c, TURN)
    T.PART = f"turret-{i}"  # [4]
    z0, z1, thick = 7.95, 10.46, 0.09
    n = 130
    inner = SMALL - thick
    line = [(0.0, 9.3), (inner, 9.3), (inner, 8.8), (inner, 8.3), (inner, z0 + 0.02), (inner + 0.03, z0), (SMALL - 0.03, z0)] + [(SMALL, z0 + 0.03 + (z1 - z0 - 0.03) * k / n) for k in range(n + 1)]

    def smoother(a, z, v):
        o, d = W.beds(a, z * 1.7, (v + p) * 1.7)
        return o * 0.22, d * 0.45
    o = Y.turned("tube", line, "turret", Matrix.Translation(p), 0.010, 260, None, smoother, z1)
    for v in o.data.vertices:  # the lower end is cut aslant, short at the outside
        low = under((v.co - p).dot(out))
        v.co.z = low + (v.co.z - z0) / (z1 - z0) * (z1 - low)
    q = at(p, c, SMALL, 9.7)
    B.cut_where(o, [B.almond_hole(q, out, 0.82, 0.39)])
    T.PART = f"turret-window-{i}"  # [7]
    Y.window(q - out * 0.02, out, SMALL, 0.82, 0.39)
    T.PART = f"turret-lip-{i}"  # [6]
    Y.turned("lip", lip(0.65, 10.47, 0.055, 0)[0], "pale clay", Matrix.Translation(p), 0.008, 112)
    Y.turned("joint", [(0.665, 10.50), (0.655, 10.55), (0.4, 10.55)], "black", Matrix.Translation(p), 0, 64)
    T.PART = f"turret-dome-{i}"  # [5]
    Y.dome(Matrix.Translation(p + UP * 10.54), 0.67, 1.18)
    T.PART = f"strut-{i}"  # [8]
    Y.rod("rib", at(HOME, c, 1.30, 9.35), at(HOME, c, TURN - SMALL + 0.06, 9.35), 0.11, 0.11, 20)
    T.PART = f"fan-{i}"  # [10] these spread outwards, reach into the open end and carry the turret
    for k in (-2, -1, 0, 1, 2):
        side, deep = k * 0.235, 0.30 - 0.10 * abs(k)
        foot = at(HOME, c + k * 14.5, 1.62, 5.50)
        head = p + right * side + out * deep + UP * (under(deep) + 0.35)
        F.beam(foot, head, 0.20, 0.125, (axes(c + k * 14.5)[0] + right).normalized(), 0.88, "rib", 0.012)


# ---------------------------------------------------------------- door
def door_at(x, h, d=0.0):
    """[14] The door leans back with the wall. x: along it, h: up along it, d: out of it."""
    right, out = axes(DOOR)
    c, s = math.cos(LEAN), math.sin(LEAN)
    return out * 2.02 + right * x + (UP * c - out * s) * h + (out * c + UP * s) * d


HIGH = (door_at(0, 1) - door_at(0, 0)).normalized()


def arch(x, grow=0.0):
    """Height of the opening at x: a tall arch, almost pointed."""
    return SPRING + (RISE + grow) * (1 - min(1.0, abs(x) / (HALF + grow)) ** 1.6)


def in_door(c):
    d = c - door_at(0, 0)
    x, h = d.dot(axes(DOOR)[0]), d.dot(HIGH)
    return d.dot(axes(DOOR)[1]) > -1.2 and abs(x) < HALF + 0.15 and h < arch(x, 0.15)


def frame():
    """[14] Nine long flat stones bent along the arch, one of them on its top."""
    g, broad, deep = 0.20, 0.42, 0.62
    a = HALF + g
    line = [Vector((-a, -0.06 + (SPRING + 0.06) * i / 60)) for i in range(60)]
    line += [Vector((x, arch(x, g))) for x in (-a * math.cos(math.pi * i / 300) for i in range(301))]
    line += [Vector((a, SPRING - (SPRING + 0.06) * i / 60)) for i in range(1, 61)]
    run = [0.0]
    for p, q in zip(line, line[1:]):
        run.append(run[-1] + (q - p).length)

    def on(s):
        s = max(0.0, min(run[-1], s))
        k = next((k for k in range(len(run) - 1) if run[k + 1] >= s), len(run) - 2)
        return line[k].lerp(line[k + 1], (s - run[k]) / max(1e-9, run[k + 1] - run[k]))
    n = 9
    for i in range(n):
        s0, s1 = run[-1] * i / n, run[-1] * (i + 1) / n
        long, k = s1 - s0 - 0.030, random.uniform(0.96, 1.06)
        o = Y.brick("arch", (long, deep * random.uniform(0.95, 1.05), broad * k), Matrix(), 0.020)
        for v in o.data.vertices:
            x, y, z = v.co
            s = (s0 + s1) / 2 + x
            c = (on(s - 0.10) + on(s + 0.10)) / 2 if 0.1 < s < run[-1] - 0.1 else on(s)
            t = (on(s + 0.16) - on(s - 0.16)).normalized()
            c = c + Vector((-t.y, t.x)) * z
            v.co = door_at(c.x, c.y, 0.09 - y)


def door():
    right, out = axes(DOOR)
    edge = [-HALF * 1.06 + 2.12 * HALF * i / 40 for i in range(41)]
    T.PART = "door"  # [15] one leaf of upright planks
    Y.plate("black", [(x, arch(x / 1.06) + 0.05) for x in edge] + [(HALF * 1.06, -0.2), (-HALF * 1.06, -0.2)], 0.05, Y.basis(door_at(0, 0, -0.12), right, HIGH), 0)
    n = 7
    for i in range(n):
        x0, x1 = -HALF + 2 * HALF * i / n + 0.022, -HALF + 2 * HALF * (i + 1) / n - 0.022
        top = [x0 + (x1 - x0) * k / 8 for k in range(9)]
        Y.plate("leaf", [(x, arch(x) + 0.03) for x in top] + [(x1, -0.05), (x0, -0.05)], 0.11, Y.basis(door_at(0, 0, 0.018 * (i % 2)), right, HIGH), 0.012)
    T.PART = "door-frame"
    frame()
    T.PART = "knob"  # [16]
    c = door_at(0.62, 1.15, 0.06)
    Y.turned("rose", [(0.085, 0.0), (0.085, 0.03), (0.045, 0.05), (0.040, 0.10)], "knob", Y.axis(c, c + door_at(0, 0, 1) - door_at(0, 0)), 0, 32)
    B.sphere("ball", door_at(0.62, 1.15, 0.22), 0.095, "knob", 0.0)
    T.PART = "door-sill"  # [17]
    Y.brick("tan", (2.42, 0.95, 0.17), Y.basis(out * 2.23 + UP * 0.055, right, UP), 0.016)


def stars():
    """[13] Six raised stars of eight thin points, in an arc that follows the arch."""
    for i in range(6):
        T.PART = f"star-{i}"
        t = math.radians(162 - 28.8 * i)
        z = 2.98 + 1.32 * math.sin(t)
        a = DOOR + math.degrees(1.14 * math.cos(t) / radius(z))
        right, out = axes(a)
        up = (UP - out * slant(z)).normalized()
        out = right.cross(up).normalized()
        c, turn = at(HOME, a, radius(z), z), random.uniform(-0.12, 0.12)
        ring = []
        for d, k in ((-0.08, 1.0), (0.055, 1.0)):
            for j in range(16):
                r = (0.275 if j % 2 == 0 else 0.095) * k
                s = math.pi * j / 8 + turn
                ring.append(c + right * r * math.sin(s) + up * r * math.cos(s) + out * (d + (0.035 if j % 2 and d > 0 else 0)))
        faces = [(j, (j + 1) % 16, 16 + (j + 1) % 16, 16 + j) for j in range(16)] + [(16 + j, 16 + (j + 1) % 16, 32) for j in range(16)]
        o = Y.mesh("star", ring + [c + out * 0.135], faces, "star", False, tone=[0.5] * 33)
        o.data.validate()
        m = o.modifiers.new("soft", "BEVEL")
        m.width, m.segments = 0.006, 2


# ---------------------------------------------------------------- at the foot
def slabs():
    """[18] Short thick slabs that lean against the wall, square ends, wider below."""
    for i, a in enumerate((-20, -62, -105, -148, 170, 128, 96)):
        T.PART = f"slab-{i}"
        right, out = axes(a)
        k, high = random.uniform(0.96, 1.05), random.uniform(1.34, 1.46)
        o = Y.brick("tan", (0.84 * k, 1.0, high), Matrix(), 0.020, 0.86)
        for v in o.data.vertices:
            x, y, z = v.co
            t, d = z / high + 0.5, 0.5 - y  # 0..1 up; 0 at the wall, 1 outside
            foot, head = 2.92, 2.30
            inside, outside = Vector((1.72, -0.06 + t * (high - 0.10))), Vector((foot + (head - foot) * t, -0.06 + t * high))
            q = inside.lerp(outside, d)
            v.co = right * x + out * q.x + UP * q.y


def rails():
    """[19] Two pairs of low posts with a knob, one short bar in each."""
    for i, ends in enumerate((((1.39, -2.7), (2.0, -3.43)), ((2.62, -1.49), (3.24, -2.14)))):
        T.PART = f"rail-{i}"
        line = [(0.225, 0.0), (0.222, 0.06), (0.195, 0.25), (0.165, 0.45), (0.145, 0.60), (0.142, 0.64), (0.178, 0.67), (0.190, 0.72), (0.178, 0.79), (0.130, 0.86), (0.070, 0.895), (0.0, 0.905)]
        ps = [Vector((x, y, 0)) for x, y in ends]
        for p in ps:
            rough = lambda a, z, v: (0.010 * noise.noise(v * 5) + 0.005 * noise.noise(v * 14), 0.0)  # noqa: E731
            Y.turned("post", line, "pale", Matrix.Translation(p), 0.012, 56, None, rough)
        Y.rod("pale", ps[0] + UP * 0.52, ps[1] + UP * 0.52, 0.065, 0.065, 20)


def build():
    random.seed(482)
    tower()
    collar()
    for i, c in enumerate((0, 90, 180, 270)):
        turret(i, c)
    door()
    stars()
    slabs()
    rails()
    for o in bpy.data.objects:  # nothing below the ground
        if o.type == "MESH":
            for v in o.data.vertices:
                v.co.z = max(v.co.z, 0.0)


if __name__ == "__main__":
    build()
    points = [v.co for o in bpy.data.objects if o.type == "MESH" for v in o.data.vertices]
    print("size", [(round(min(p[i] for p in points), 2), round(max(p[i] for p in points), 2)) for i in range(3)], len(points))
    print("parts", sorted({o["part"] for o in bpy.data.objects if "part" in o}))
    s, bg, sun, so, cam, co = T.studio(max(16, int(64 * K)))

    def shot(name, pitch, back, target, dist, size):
        p, side = math.radians(pitch), 1 if back else -1
        co.location = Vector(target) + Vector((0, side * dist * math.cos(p), dist * math.sin(p)))
        co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
        s.render.resolution_x, s.render.resolution_y = (int(x * K) for x in size)
        s.render.filepath = f"{OUT}/{name}.png"
        bpy.ops.render.render(write_still=True)

    for view in VIEWS.split(","):  # light of the Brewery, cameras of ../scale/blockout.py
        if view == "game":
            sys.path.insert(0, str(BREWERY.parents[2] / "armory/solid"))
            import field
            step = axes(DOOR)[1] * 2.9
            field.battlefield((3.8, 6.4), (step.x, step.y), (15.0, -14.0), 22, 42000)
            field.dwarves(MEDIA, SPOTS)
            for o in bpy.data.objects:  # field.py makes them 1.40 m
                if o.type == "EMPTY" and o.name.startswith("dwarf"):
                    o.scale *= DWARF / 1.40
                    o.location.z *= DWARF / 1.40
            s.render.film_transparent = False
            bg.inputs["Strength"].default_value, sun.energy, sun.angle = 0.80, 2.6, math.radians(9)
            so.rotation_euler = (math.radians(46), 0, math.radians(-42))
            cam.type, cam.angle = "PERSP", math.radians(54)
            shot("game", 38, False, (0, 7.2, 0), 20.0 / math.tan(math.radians(27)), (2048, 1152))
        else:
            bg.inputs["Strength"].default_value, sun.energy = 0.95, 2.3
            so.rotation_euler = (math.radians(48), 0, math.radians(-28) + (math.pi if view == "back" else 0))
            cam.type, cam.ortho_scale = "ORTHO", 15.6
            shot(view, 0 if view == "front" else 38, view == "back", (0, 0, 7.1 if view == "front" else 6.6), 60, (1000, 1600))
