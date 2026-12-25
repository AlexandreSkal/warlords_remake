"""The three options of the clay Dwarf Citadel, level 1, as solids in real materials (T373).

    blender -b --factory-startup -t 8 -P citadel.py -- <a|b|c> <views: front,high,back,game> <out_dir> <warlords-media> [scale 0..1]

Codex and Antigravity had no image quota, so the options are modelled and rendered, as those of the
Armory were (T362). Clay, iron, copper, oak and blue paint come from the approved Armory and Tower,
so that the three buildings look like one base. Numbers in brackets are the parts of
wbc2-details.md; sizes are those of scale/blockout.py. Metres, front -Y, ground at 0. Everything is
built round the main body and moved at the end to its place on the 16 m plot.
"""
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector, noise

KIND, VIEWS, OUT, MEDIA, *rest = sys.argv[sys.argv.index("--") + 1:]
K = float(rest[0]) if rest else 1.0
A, B, C = (KIND == k for k in "abc")
sys.argv = [sys.argv[0], "--", VIEWS, OUT, MEDIA, str(K)]
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "armory/character"))
import character as H  # noqa: E402

Y, T, M = H.Y, H.T, H.M
UP, X = Vector((0, 0, 1)), Vector((1, 0, 0))
PLACE = Vector((0, 2.0, 0))
SPOTS = [(-2.9, -9.0), (0.2, -8.7), (3.1, -9.4), (9.2, -5.6), (9.6, 0.5), (-3.0, -5.6), (-9.8, -2.0), (3.0, -5.9)]
LOW, TOP, HIGH = 5.55, 3.65, 6.80  # main body
WING, GATE = Vector((5.18, 0.55, 0)), Vector((0, -4.48, 0))
random.seed(373)


# ---------------------------------------------------------------- materials
def tinted(name, colour, mix=None):
    m = Y.over(T.clay(), "MULTIPLY", colour)
    M[name] = Y.over(m, "MIX", mix or H.DARK, "crease")


tinted("body", (1.58, 1.46, 1.26) if A else (1.46, 1.36, 1.18))
tinted("wing", (1.52, 1.39, 1.18) if A else (1.40, 1.29, 1.10))
tinted("gate", (1.12, 1.02, 0.88))
tinted("disc", (1.62, 1.42, 1.10))
tinted("brick", (0.86, 0.42, 0.52), (0.060, 0.020, 0.012))
M["cream"] = Y.stone("cream", (0.50, 0.325, 0.140), (0.80, 0.590, 0.300))


def straw():
    """[3] Packed clay with chopped straw."""
    g = T.Graph("straw")
    p = g.attr("position").outputs["Vector"]
    turn = g.nodes.new("ShaderNodeVectorRotate")
    turn.rotation_type = "Z_AXIS"
    turn.inputs["Angle"].default_value = 0.6
    g.links.new(p, turn.inputs["Vector"])
    fibre = g.noise(g.place(turn.outputs[0], (5, 38, 5)), 1.0, 5, 0.65)
    big, fine = g.noise(p, 0.9, 5), g.noise(p, 9, 6, 0.65)
    c = g.mix(g.step(fibre, 0.34, 0.66), (0.330, 0.205, 0.082), (0.620, 0.430, 0.190))
    c = g.mix(g.math("MULTIPLY", g.step(big, 0.45, 0.70), 0.45), c, (0.270, 0.150, 0.060))
    c = g.mix(g.math("MULTIPLY", g.step(fine, 0.58, 0.72), 0.40), c, (0.150, 0.085, 0.036))
    c = g.mix(g.step(g.crevice(0.45), 0.80, 0.20), c, g.mix(0.7, c, (0.05, 0.03, 0.016)))
    return g.finish(c, 0.95, g.math("ADD", fibre, g.math("MULTIPLY", fine, 0.6)), 0.03)


M["straw"] = straw()


def flat(o):
    """Grain laid from above, for pieces that lie flat."""
    o.data.attributes["metres"].data.foreach_set("vector", [c for v in o.data.vertices for c in (v.co.x, v.co.y, 0.0)])
    return o


def dome(m, r, tall, rust=1.0):
    """[1, 8, 13] Smooth bare iron; WBC2 shows rust on the small roof dome, hardly any on the others."""
    H.Y.dome(m, r, tall)
    a = Y.LAST.data.attributes["rust"]
    a.data.foreach_set("value", [d.value * rust for d in a.data])


def dry(o):
    """No damp foot on this piece, though it stands near the ground."""
    a = o.data.attributes["height"]
    a.data.foreach_set("value", [3.0] * len(a.data))
    return o


# ---------------------------------------------------------------- openings in round walls
def lancet(y, w, h):
    """Half width of a pointed arch at height y."""
    return w / 2 * (1 - min(1, max(0, y / h)) ** 2.2) if 0 <= y <= h else 0.0


def almond(y, w, h):
    return w / 2 * max(0.0, 1 - (2 * y / h - 1) ** 2) ** 0.85 if 0 <= y <= h else 0.0


class Hole:
    """An opening at angle a (radians), sill at z; `margin`: calm wall round it, for a frame."""

    def __init__(self, deg, z, w, h, shape, margin=0.0):
        self.a, self.z, self.w, self.h, self.shape, self.margin = math.radians(deg), z, w, h, shape, margin


def carved(radius, holes, skin):
    """push() for Y.turned: the skin of the wall, cut in at the holes."""
    def push(a, z, v):
        out, deep = skin(a, z, v)
        for o in holes:
            y = z - o.z
            if not -0.4 < y < o.h + 0.4:
                continue
            x = abs(math.atan2(math.sin(a - o.a), math.cos(a - o.a))) * radius(z)
            if x > o.w + 0.5:
                continue
            if o.margin:
                near = max(0.0, min(1.0, (o.shape(min(max(y, 0.0), o.h), o.w, o.h) + o.margin + 0.18 - x) / 0.18))
                if -0.12 < y < o.h + o.margin:
                    out, deep = out * (1 - near), deep * (1 - near)
            t = max(0.0, min(1.0, (o.shape(y, o.w, o.h) - x) / 0.035 + 0.2))
            t *= max(0.0, min(1.0, y / 0.05, (o.h - y) / 0.05))  # nothing above the point
            out, deep = out - 0.32 * t, max(deep, t)
        return out, deep
    return push


def black(m, radius, holes):
    """The dark inside, behind the cut wall."""
    for o in holes:
        verts, n = [], 24
        for i in range(n + 1):
            y = o.h * i / n
            half = o.shape(y, o.w, o.h) + 0.05
            for x in (-half, -half / 2, 0, half / 2, half):
                z = o.z + y
                verts.append(m @ T.around(o.a + x / radius(z), radius(z) - 0.17, z))
        Y.mesh("inside", verts, [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for i in range(n) for j in range(4)], "black")


def outline(w, h, n=40):
    """Points of a pointed arch, from the left foot over the point to the right foot."""
    half = [(-lancet(h * i / n, w, h), h * i / n) for i in range(n + 1)]
    return half + [(-x, y) for x, y in reversed(half[:-1])]


def arch(on, w, h, band, thick, mat, point=1.35, wobble=0.012, sharp=False, back=-0.12):
    """A frame along a pointed arch: band wide, thick outwards; on(x, y, d) places it."""
    n = 40
    outer, inner = outline(w, h, n), outline(w - 2 * band, h - point * band, n)
    prof = [(0, back), (0, 0.55), (0.03, 0.85), (0.14, 1), (0.5, 1.03), (0.86, 1), (0.97, 0.85), (1, 0.55), (1, back)] if not sharp else \
        [(0, back), (0, 0.80), (0.08, 1), (0.5, 1), (0.92, 1), (1, 0.80), (1, back)]
    seed, verts, rim = Y.SEED(), [], []
    for (x0, y0), (x1, y1) in zip(outer, inner):
        for s, d in prof:
            x, y = x0 + (x1 - x0) * s, y0 + (y1 - y0) * s
            q = Vector((x, y, d)) * 1.8 + seed
            k = wobble * (noise.noise(q) + 0.6 * noise.noise(q * 4))
            verts.append(on(x + k, y, (d * thick if d > 0 else d) + k * 1.5))
            rim.append(1.0 if s in (0, 0.03, 0.97, 1) else 0.0)
    k = len(prof)
    faces = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j)[::-1] for i in range(2 * n) for j in range(k - 1)]
    faces += [tuple(range(k)), tuple(reversed(range(2 * n * k, 2 * n * k + k)))]
    c = len(verts)
    o = Y.mesh("arch", verts, faces, mat, tone=[0.6] * c, rim=rim, edge=[1.0 - r for r in rim], rust=[0.3] * c, metres=verts, height=[3.0] * c, below=[99.0] * c, crease=[0.0] * c)
    o.data.set_sharp_from_angle(angle=math.radians(50))
    return o


def on_wall(m, radius, a, z0):
    return lambda x, y, d: m @ T.around(a + x / radius(z0 + y), radius(z0 + y) + d, z0 + y)


# ---------------------------------------------------------------- skins of the clay
def smooth_clay(a, z, v):
    """[6, a] Nearly smooth, a wavy grain and a few long cracks, as in WBC2."""
    s = z * 0.95 + 1.6 * noise.noise(v * 0.33) + 0.35 * noise.noise(v * 1.6)
    f = abs(s % 1.0 - 0.5)
    there = max(0.0, min(1.0, 3.0 * noise.noise(Vector((v.x * 0.55, v.y * 0.55, math.floor(s) * 5.1 + 3)))))
    crack = math.exp(-(f / 0.022) ** 2) * there
    out, deep = H._layers(a, z * 1.5, v)
    grain = 0.012 * noise.noise(Vector((v.x * 1.6, v.y * 1.6, z * 13)) + 0.8 * noise.noise_vector(v))
    return out * 0.30 + grain - 0.045 * crack, min(1.0, 0.22 * deep + 0.8 * crack)


def layered(a, z, v):
    """[6, b] The worn layers of the Armory: thin broken beds between deep creases."""
    out, deep = H._layers(a, z, v)
    s = z * 10.5 + 3.2 * noise.noise(v * 0.55 + Vector((3, 7, 1))) + 0.9 * noise.noise(v * 2.3)
    bed, f = math.floor(s), s % 1.0
    there = max(0.0, min(1.0, 0.55 + 1.6 * noise.noise(Vector((v.x * 0.8, v.y * 0.8, bed * 3.7)))))
    lip = f ** 0.6 * (1 - max(0.0, f - 0.82) / 0.18)
    out += there * (0.050 * (lip - 0.5) + 0.026 * noise.noise(Vector((v.x * 4.5, v.y * 4.5, bed * 5.3))))
    return out, min(1.0, deep + 0.55 * there * (1 - lip) ** 3)


LIFT = 0.80


def lifts(a, z, v):
    """[6, c] Built in lifts: each one a rounded course that overhangs the one below a little."""
    q = z + 0.05 * noise.noise(v * 0.6)
    f = (q / LIFT) % 1.0
    belly = math.sin(math.pi * min(1, f * 1.02)) ** 0.35
    seam = max(0.0, 1 - min(f, 1 - f) / 0.05)
    out, deep = H._layers(a, z * 1.7, v)
    return 0.10 * (belly - 0.6) + out * 0.28, min(1.0, 0.9 * seam ** 1.5 + 0.2 * deep)


SKIN = smooth_clay if A else layered if B else lifts


def body_r(z):
    t = min(1.0, max(0.0, z / HIGH))
    return LOW + (TOP - LOW) * (t if not C else 1 - (1 - t) ** 1.45)


def rim(m, r, z, mat="sand", k=1.0):
    """[5, 9, 14] Pale line of clay under a dome."""
    rough = lambda a, h, v: (0.018 * noise.noise(v * 4) + 0.008 * noise.noise(v * 11), 0.0)  # noqa: E731
    Y.turned("rim", [(r - 0.15, z - 0.08 * k), (r + 0.02, z - 0.08 * k), (r + 0.065 * k, z - 0.04 * k), (r + 0.07 * k, z + 0.02), (r + 0.03, z + 0.06), (r - 0.2, z + 0.07)],
             mat, m, 0.02, 256, None, rough)


def foot(m, r, door=False):
    """[21] Brick red line along the ground."""
    h, d = (0.20, 0.07) if A else (0.34, 0.10) if B else (0.46, 0.16)
    chips = lambda a, z, v: (0.030 * noise.noise(v * 2.2) + 0.015 * noise.noise(v * 7) - 0.05 * max(0, noise.noise(v * 1.1) - 0.25) - 0.5 * (door and abs(a) < 0.62), 0.0)  # noqa: E731
    slope = 0.0 if not C else 0.06
    line = [(r + d, 0), (r + d, h * 0.4), (r + d - slope, h * 0.85), (r + d - slope - 0.03, h), (r - 0.25, h + 0.01)]
    dry(Y.turned("foot", line, "brick", m, 0.02, 512, None, chips))


def beams(m, radius, zs, count, holes, skip, long=0.42):
    """[C] Ends of the oak beams that tie the clay, in rows, as builders of clay leave them for the next scaffold."""
    for row, z in enumerate(zs):
        for i in range(count):
            a = 2 * math.pi * (i + 0.5 * (row % 2)) / count
            if skip(a, z) or any(abs(math.atan2(math.sin(a - o.a), math.cos(a - o.a))) * radius(z) < o.w / 2 + 0.50 and o.z - 0.45 < z < o.z + o.h + 0.45 for o in holes):
                continue
            p = T.around(a, 1, 0)
            q = T.around(a, radius(z), z)
            Y.brick("door", (0.17, long + 0.5, 0.17), m @ Matrix.Translation(q + p * (long / 2 - 0.25)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(random.uniform(-.05, .05), 4, "Y"), 0.012)


# ---------------------------------------------------------------- the building
def main_body():
    T.PART = "body"
    holes = [Hole(s * 37, 2.35, 1.08, 2.24, lancet, 0.16) for s in (-1, 1)]  # [7]
    profile = [(body_r(HIGH * i / 420), HIGH * i / 420) for i in range(421)]
    Y.turned("body", profile, "body", Matrix(), 0.05, 1536, None, carved(body_r, holes, SKIN), HIGH - 0.1)  # [6]
    black(Matrix(), body_r, holes)
    for o in holes:
        on = on_wall(Matrix(), body_r, o.a, o.z)
        if A:
            arch(on, 1.38, 2.50, 0.17, 0.11, "cream")
        if B:
            arch(on, 1.44, 2.58, 0.20, 0.17, "copper")
        if C:
            arch(on, 1.66, 2.80, 0.17, 0.12, "sand")
            arch(on, 1.40, 2.52, 0.17, 0.24, "copper", sharp=True)
        out = T.around(o.a, 1, 0)
        if C:  # a sill of oak: the ramp of level 2 starts here
            r = body_r(2.3)
            turn = Matrix.Rotation(o.a, 4, "Z")
            Y.brick("door", (1.95, 0.75, 0.15), Matrix.Translation(out * (r + 0.18) + UP * 2.24) @ turn, 0.01)
            for x in (-0.70, 0.70):
                Y.brick("door", (0.18, 0.95, 0.20), Matrix.Translation(out * (r + 0.05) + UP * 2.07 + (turn @ X) * x) @ turn, 0.012)
        if B:
            Y.brick("sand", (1.60, 0.42, 0.16), Matrix.Translation(out * (body_r(2.3) + 0.02) + UP * 2.28) @ Matrix.Rotation(o.a, 4, "Z"), 0.02)
    if C:
        gate = lambda a, z: abs(math.atan2(math.sin(a), math.cos(a))) < 0.36 or (z < 5.0 and abs(abs(math.atan2(math.sin(a), math.cos(a))) - math.radians(84)) < math.radians(30))  # noqa: E731
        beams(Matrix(), body_r, (LIFT * 2, LIFT * 4, LIFT * 6, LIFT * 8 - 0.35), 26, holes, gate)
    foot(Matrix(), LOW)


def roof():
    T.PART = "roof"
    rim(Matrix(), TOP + 0.10, HIGH - 0.25)                                                                    # [5]
    top = HIGH + 0.27
    edge = lambda v: min(abs(v.z - (HIGH - 0.24)), 0.5 if v.z < top - 0.02 else min(abs(v.xy.length - 3.72), abs(v.xy.length - 3.20)))  # noqa: E731
    out, inn = (3.72, 3.22) if A else (3.76, 3.18) if B else (3.84, 3.16)
    ring = [(3.5, HIGH - 0.24), (out - 0.02, HIGH - 0.24), (out, HIGH - 0.22)] + Y.line(out, out - 0.03, HIGH - 0.2, top - 0.03, 8) + \
        [(out - 0.05, top)] + [(out - 0.05 - (out - inn - 0.07) * i / 8, top + 0.002) for i in range(1, 9)] + [(inn, top - 0.03), (inn, HIGH - 0.1)]
    Y.turned("ring", ring, "paint", Matrix(), 0.0 if not A else 0.012, 512, edge=edge)                         # [4]
    if B:  # riveted, like the bands of the Tower
        n = 40
        Y.rivets([(T.around(2 * math.pi * i / n, out - 0.012, HIGH + 0.02), T.around(2 * math.pi * i / n, 1, 0)) for i in range(n)], 0.062)
        Y.rivets([(T.around(2 * math.pi * (i + 0.5) / n, (out + inn) / 2, top), UP) for i in range(n)], 0.062)
        for i in range(8):
            a = 2 * math.pi * (i + 0.5) / 8
            Y.brick("iron", (0.30, 0.70, 0.62), Matrix.Translation(T.around(a, (out + inn) / 2, HIGH + 0.02)) @ Matrix.Rotation(a, 4, "Z"), 0.003)
    if C:  # two hoops, and iron posts with ball heads as on the iron rings: level 3 of WBC2 has them on its roof
        lower = Y.line(3.93, 3.92, HIGH - 0.27, HIGH - 0.06, 4)
        Y.turned("hoop", [(3.6, HIGH - 0.29), (3.91, HIGH - 0.29)] + lower + [(3.90, HIGH - 0.04), (3.7, HIGH - 0.04)], "paint", Matrix(), 0, 512, edge=lambda v: 0.05)
        for i in range(16):
            a = 2 * math.pi * (i + 0.5) / 16
            p = T.around(a, (out + inn) / 2, top)
            Y.brick("iron", (0.34, 0.34, 0.10), Matrix.Translation(p + UP * 0.04) @ Matrix.Rotation(a, 4, "Z"), 0.003)
            Y.brick("iron", (0.19, 0.19, 0.36), Matrix.Translation(p + UP * 0.22) @ Matrix.Rotation(a, 4, "Z"), 0.003)
            ball("iron", p + UP * 0.48, 0.17)
        Y.rivets([(T.around(2 * math.pi * i / 48, 3.925, HIGH - 0.165), T.around(2 * math.pi * i / 48, 1, 0)) for i in range(48)], 0.045)
    floor = HIGH - 0.02
    dry(Y.turned("floor", [(3.3 * (1 - i / 40), floor + 0.05 * i / 40) for i in range(41)], "straw", Matrix(), 0.02, 256))  # [3]
    soft = lambda a, z, v: (0.012 * noise.noise(v * 3), 0.0)  # noqa: E731
    r, h = 1.80, floor + 0.44
    funnel = [(r + 0.03, floor), (r + 0.02, h - 0.06), (r - 0.03, h - 0.01), (r - 0.10, h)]                  # [2]
    if C:
        r = 2.05
        funnel = [(r + 0.05, floor), (r + 0.05, h - 0.22), (r, h - 0.18), (r - 0.28, h - 0.17), (r - 0.28, h - 0.02), (r - 0.32, h)]
    steps = 4 if not C else 3
    first = 1.30 if not C else 1.42
    for i in range(steps):
        q = first - (first - 0.74) * i / steps
        z = h - 0.075 * i
        funnel += [(q + 0.012, z), (q, z - 0.012), (q - 0.008, z - 0.068)]
    z = h - 0.075 * steps
    funnel += [(0.6, z - 0.02)]
    deep = lambda v: 0.7 * max(0.0, 1 - min(abs(v.xy.length - (first - (first - 0.74) * i / steps)) for i in range(steps)) / 0.035)  # noqa: E731
    o = flat(Y.turned("disc", funnel, "disc", Matrix(), 0.02, 256, None, soft))
    o.data.attributes["crease"].data.foreach_set("value", [deep(v.co) for v in o.data.vertices])
    lift = z
    if C:  # the small dome stands on short posts over a dark vent
        for i in range(12):
            Y.brick("iron", (0.09, 0.09, 0.34), Matrix.Translation(T.around(2 * math.pi * i / 12, 0.80, z + 0.13)) @ Matrix.Rotation(2 * math.pi * i / 12, 4, "Z"), 0.002)
        Y.turned("vent", [(0.72, z - 0.05), (0.72, z + 0.32)], "black", Matrix(), 0, 64)
        lift = z + 0.27
    dome(Matrix.Translation((0, 0, lift)), 0.76 if not C else 0.95, 0.85)                                 # [1]


def slits(m, radius, holes):
    """[11, 16] Bare black almonds (a); in the copper frames of the Armory (b, c)."""
    if A:
        return
    for o in holes:
        z = o.z + o.h / 2
        out = m.to_3x3() @ T.around(o.a, 1, 0)
        Y.window(m @ T.around(o.a, radius(z) + 0.01, z), out + UP * ((radius(0) - radius(1)) if radius(0) > radius(1) else 0), radius(z), o.h * (1.15 if B else 1.25), 0.46 if B else 0.52)


def wing(side):
    T.PART = "wing-left" if side < 0 else "wing-right"
    m = Matrix.Translation((side * WING.x, WING.y, 0))
    high = 3.95
    radius = lambda z: 2.72 - 1.16 * (min(1, max(0, z / high)) if not C else 1 - (1 - min(1, max(0, z / high))) ** 1.45)  # noqa: E731
    holes = [Hole(side * d, 2.15, 0.36 if A else 0.27, 1.45, almond, 0.0 if A else 0.22) for d in ((30, 58) if A else (34, 68))]                  # [11]
    shift = Vector((side * 31.0, 5, 0))
    skin = lambda a, z, v: SKIN(a, z, v + shift)  # noqa: E731
    Y.turned("wing", [(radius(high * i / 260), high * i / 260) for i in range(261)], "wing", m, 0.04, 768, None,
             carved(radius, holes if A else [], skin) if A else calm(radius, holes, skin), high)               # [10]
    if A:
        black(m, radius, holes)
    slits(m, radius, holes)
    if C:
        beams(m, radius, (LIFT * 2, LIFT * 4), 14, holes, lambda a, z: (math.sin(a) * side) < -0.35)
    foot(m, 2.72)
    rim(m, 1.58, high, k=1.0 if A else 1.5)                                                                   # [9]
    dome(m @ Matrix.Translation((0, 0, high + (0.04 if A else 0.08))), 1.56, 0.92, 0.30 if A else 0.45)                        # [8]


def calm(radius, holes, skin):
    """The skin, flat where a framed almond is laid on it."""
    def push(a, z, v):
        out, deep = skin(a, z, v)
        for o in holes:
            y = z - o.z - o.h / 2
            x = abs(math.atan2(math.sin(a - o.a), math.cos(a - o.a))) * radius(z)
            d = math.hypot(x / 0.30, y / (o.h * 0.72))
            if d < 1.4:
                k = max(0.0, min(1.0, (d - 1) / 0.4))
                out, deep = min(out, 0) * k + max(out, 0) * k, deep * k
        return out, deep
    return push


def gate():
    T.PART = "gate"
    m, high = Matrix.Translation(GATE), 6.0
    radius = lambda z: 1.28 - 0.28 * min(1, max(0, z / high)) + (0.0 if not C else 0.10 * (1 - min(1, max(0, z / high))) ** 3)  # noqa: E731
    four = [Hole(math.degrees(x / 1.08), 3.98, 0.15 if A else 0.16, 1.42, almond) for x in (-0.38, -0.127, 0.127, 0.38)]  # [15]
    sides = [Hole(s * (47 if A else 58), 2.35, 0.40 if A else 0.34, 1.50, almond, 0.0 if A else 0.2) for s in (-1, 1)]                      # [16]
    low = lambda a, z, v: tuple(k * q for k, q in zip(SKIN(a, z, v + Vector((0, 40, 0))), (0.6, 0.9)))  # noqa: E731
    cut = carved(radius, four + (sides if A else []), low)
    Y.turned("tower", [(radius(high * i / 380), high * i / 380) for i in range(381)], "gate", m, 0.022, 640, None,
             cut if A else calm(radius, sides, cut), high)                                                     # [12]
    black(m, radius, four + (sides if A else []))
    slits(m, radius, sides)
    foot(m, 1.28 if not C else 1.38, True)
    rim(m, 1.0, high, k=1.0 if A else 1.5)                                                                    # [14]
    dome(m @ Matrix.Translation((0, 0, high + (0.04 if A else 0.08))), 1.03, 1.10, 0.15 if A else 0.35)                        # [13]
    if C:  # one copper hood over the four slits
        on = on_wall(m, radius, 0, 3.72)
        arch(on, 1.36, 2.02, 0.13, 0.13, "copper", sharp=True)
    door()


LEAN = 0.075
HI, FORE = Vector((0, math.sin(LEAN), math.cos(LEAN))), Vector((0, -math.cos(LEAN), math.sin(LEAN)))
SILL = GATE + Vector((0, -1.36, 0))


def at_door(x, h, d=0.0):
    return SILL + X * x + HI * h + FORE * d


def door():
    T.PART = "door"
    w, h, band = (2.20, 3.62, 0.33) if A else (2.34, 3.74, 0.40) if B else (2.80, 4.05, 0.26)
    # the porch of clay that carries the frame
    n = 24
    ring = outline(w - 0.10, h - 0.08, n)
    verts = [at_door(x, y, d) for d in (0.0, -1.15) for x, y in ring]
    c = len(ring)
    o = Y.mesh("porch", verts, [(i + 1, i, c + i, c + i + 1) for i in range(c - 1)], "gate", metres=verts, height=[v.z for v in verts], below=[99.0] * (2 * c), crease=[0.0] * (2 * c))
    o.data.set_sharp_from_angle(angle=math.radians(40))
    wi, hi = w - 2 * band, h - 1.35 * band
    if C:
        wi, hi = 1.62, 2.98
    planks = 8                                                                                                # [19]
    for i in range(planks):
        x0, x1 = (-wi / 2 - 0.04 + (wi + 0.08) * q / planks for q in (i, i + 1))
        near = min(abs(x0), abs(x1)) if x0 * x1 > 0 else 0
        tall = max(0.5, hi * (1 - min(1, 2 * near / wi)) ** (1 / 2.2) + 0.05)
        gap = 0.030 if i in (planks // 2 - 1, planks // 2) else 0.012
        Y.brick("door", (x1 - x0 - gap, 0.12, tall + 0.2), Y.basis(at_door((x0 + x1) / 2, tall / 2 - 0.1, 0.02 + 0.014 * (i % 2)), X, HI), 0.006)
    if A:
        arch(at_door, w, h, band, 0.24, "cream", wobble=0.02)                                                 # [17]
    if B:  # blue blocks, as on the Armory
        path = outline(w - band, h - 0.62 * band, 40)
        pts = [Vector((x, y, 0)) for x, y in path]
        run = [0.0]
        for p, q in zip(pts, pts[1:]):
            run.append(run[-1] + (q - p).length)

        def along(s):
            i = min(len(pts) - 2, max(0, next((j for j, v in enumerate(run) if v >= s), len(run)) - 1))
            return pts[i].lerp(pts[i + 1], (s - run[i]) / (run[i + 1] - run[i]))

        for half in (0, 1):
            count, reach = 7, run[-1] / 2
            for i in range(count):
                s0, s1 = (half * reach + reach * q / count for q in (i, i + 1))
                p, q = along(s0), along(s1)
                d = X * (q.x - p.x) + HI * (q.y - p.y)
                mid = along((s0 + s1) / 2)
                k = random.uniform(0.94, 1.08)
                H.brick("bluestone", (band * k, 0.46 * random.uniform(0.94, 1.1), d.length + 0.015), Y.basis(at_door(mid.x, mid.y, 0.10), d.cross(FORE), d), 0.022)
    if C:  # three arches, one inside the other
        arch(at_door, w, h, band, 0.16, "sand", wobble=0.012)
        arch(lambda x, y, d: at_door(x, y, d - 0.02), w - 1.8 * band, h - 1.25 * band, 0.36, 0.40, "paint", wobble=0.0, sharp=True)
        path = outline(w - 1.8 * band - 0.36, h - 1.25 * band - 0.24, 40)
        Y.rivets([(at_door(x, y, 0.385), FORE) for x, y in path[3::7]], 0.05)
        for z in (0.55, 1.65):
            wide = 0.74 - (0.03 if z < 1 else 0.10)
            for s in (-1, 1):
                Y.plate("iron", [(-wide / 2 + 0.03, -0.07), (wide / 2 - 0.02, -0.07), (wide / 2 - 0.02, 0.07), (-wide / 2 + 0.03, 0.07)], 0.04, Y.basis(at_door(s * wide / 2, z, 0.115), X, HI))
                Y.rivets([(at_door(s * (0.12 + 0.18 * j), z, 0.135), FORE) for j in range(3)], 0.034)
    tip = {"a": 0.05, "b": 0.12}.get(KIND)
    if tip:                                                                                                   # [18]
        depth = 0.262 if A else 0.34
        Y.plate("black", [(-0.065, -0.10), (0.065, -0.10), (0.065, 0.10), (-0.065, 0.10)], 0.02, Y.basis(at_door(0, h - 0.13 if A else h - 0.22, depth), X, HI), 0)
    else:
        Y.plate("black", [(-0.09, -0.13), (0.09, -0.13), (0.0, 0.16)], 0.02, Y.basis(at_door(0, h - 0.62, 0.40), X, HI), 0)
    # [20]
    big = 1.0 if A else 1.35
    p = at_door(-0.22, 1.28, 0.12)
    mat = "bone" if A else "copper"
    ball(mat, p + FORE * 0.05, 0.065 * big)
    torus(mat, p + FORE * 0.05 - HI * 0.16 * big, X, HI, 0.105 * big, 0.024 * big)


def ball(mat, p, r, tall=1.0):
    n, k, verts = 20, 28, []
    for j in range(n + 1):
        t = math.pi * j / n - math.pi / 2
        verts += [Vector(p) + T.around(2 * math.pi * i / k, r * math.cos(t), r * tall * math.sin(t)) for i in range(k)]
    c = len(verts)
    return Y.mesh("ball", verts, [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(n) for i in range(k)], mat,
                  rust=[0.25] * c, edge=[1.0] * c, tone=[0.5] * c, grain=verts, up=[0.3] * c)


def torus(mat, c, right, up, big, small, n=96, k=10):
    out, verts = right.cross(up), []
    for i in range(n):
        t = 2 * math.pi * i / n
        d = right * math.cos(t) + up * math.sin(t)
        verts += [Vector(c) + d * (big + small * math.cos(2 * math.pi * j / k)) + out * small * math.sin(2 * math.pi * j / k) for j in range(k)]
    c_ = len(verts)
    return Y.mesh("torus", verts, [(i * k + j, i * k + (j + 1) % k, (i + 1) % n * k + (j + 1) % k, (i + 1) % n * k + j) for i in range(n) for j in range(k)], mat,
                  rust=[0.35] * c_, edge=[1.0] * c_)


def posts():
    """[22] Two rows of three drums before the door."""
    T.PART = "path"
    for s in (-1, 1):
        for y in (-6.75, -7.95, -9.15):
            p = Vector((s * 1.44, y, 0))
            m = Matrix.Translation(p) @ Matrix.Rotation(random.uniform(0, 6), 4, "Z")
            if not C:
                r, h = (0.31, 0.58) if A else (0.34, 0.74)
                side = [(r - 0.07, 0), (r - 0.07, h * 0.16), (r - 0.01, h * 0.20), (r, h * 0.26), (r, h * 0.52), (r - 0.05, h * 0.56), (r - 0.05, h * 0.61), (r, h * 0.65), (r, h * 0.92)]
                o = dry(Y.turned("drum", side, "body", m, 0.02, 96))
                o.data.attributes["crease"].data.foreach_set("value", [0.75 if v.co.z < h * 0.18 or 0.54 * h < v.co.z < 0.63 * h else 0.0 for v in o.data.vertices])
                dry(Y.turned("top", [(r - 0.02, h * 0.90), (r + 0.015, h * 0.91), (r + 0.015, h * 0.97), (r - 0.02, h), (0, h + 0.01)], "brick", m, 0.012, 96))
                if B:
                    Y.turned("hoop", [(r - 0.02, h * 0.70), (r + 0.02, h * 0.70), (r + 0.02, h * 0.80), (r - 0.02, h * 0.80)], "iron", m, 0, 96, rust=lambda v: 0.4)
            else:  # taller towards the gate, eight flat sides, an iron cap
                h = {-6.75: 1.25, -7.95: 1.02, -9.15: 0.80}[y]
                m = Matrix.Translation(p)
                dry(Y.turned("drum", [(0.42, 0), (0.42, 0.14), (0.36, 0.20), (0.33, h - 0.16)], "body", m, 0.012, 160, Y.octagon))
                dry(Y.turned("top", [(0.30, h - 0.17), (0.40, h - 0.16), (0.40, h - 0.03), (0.36, h), (0, h + 0.005)], "brick", m, 0.008, 160, Y.octagon))
                dome(m @ Matrix.Translation((0, 0, h)), 0.20, 0.8)
    if C:  # worn slabs of pale clay lead to the door
        for i in range(6):
            y = -6.15 - i * 0.56
            cut = random.uniform(-0.25, 0.25)
            for x0, x1 in ((-0.95, cut), (cut, 0.95)):
                Y.brick("sand", (x1 - x0 - 0.03, 0.53, 0.16), Matrix.Translation(((x0 + x1) / 2, y, 0.02)), 0.012)


def iron_ring(side):
    """[23] Six posts with ball heads and a round rail; [24, 25, 26] the banner in the middle."""
    T.PART = "ring-left" if side < 0 else "ring-right"
    c = Vector((side * 6.06, -7.3, 0))
    w, r = (0.19, 1.75) if A else (0.23, 1.72) if B else (0.24, 1.70)
    for i in range(6):
        a = math.radians(90 + 60 * i)
        p = c + T.around(a, r, 0)
        m = Matrix.Translation(p + UP * 0.86) @ Matrix.Rotation(a, 4, "Z")
        Y.brick("iron", (w, w, 1.74), m, 0.004, 0.90 if C else 1.0)
        if not A:
            Y.brick("iron", (w + 0.13, w + 0.13, 0.14), Matrix.Translation(p + UP * 0.07) @ Matrix.Rotation(a, 4, "Z"), 0.004)
        Y.turned("neck", [(w * 0.40, 1.70), (w * 0.72, 1.74), (w * 0.72, 1.78), (w * 0.4, 1.82)], "iron", Matrix.Translation(p), 0, 32, rust=lambda v: 0.3)
        ball("iron", p + UP * 1.90, 0.155 if A else 0.185)
    torus("iron", c + UP * 1.30, X, Vector((0, 1, 0)), r, 0.042 if A else 0.055)
    if C:
        torus("iron", c + UP * 0.70, X, Vector((0, 1, 0)), r, 0.045)
    # banner
    wide, tall, top = (1.45, 1.90, 4.62) if A else (1.62, 2.20, 4.74) if B else (1.50, 2.75, 5.35)
    Y.rod("cap" if A else "post", c, c + UP * (top + 0.22), 0.055 if A else 0.07, 0.045 if A else 0.055)
    ball("iron" if not A else "cap", c + UP * (top + 0.26), 0.05 if A else 0.10, 1.4)
    Y.rod("cap", c + Vector((-wide * 0.62, -0.08, top + 0.03)), c + Vector((wide * 0.62, -0.08, top + 0.03)), 0.042 if A else 0.055)
    if not A:
        for x in (-1, 1):
            ball("iron", c + Vector((x * wide * 0.62, -0.08, top + 0.03)), 0.085)
    n, k, seed = 40, 60, Y.SEED()

    def half(s):  # [24] a shield: straight above, pointed below
        return wide / 2 * (1 - max(0.0, s) ** (3.0 if not C else 6.0)) ** (0.85 if not C else 0.8)

    def on(x, s, d=0.0):
        fold = 0.045 * math.sin(x * 6 + 2 * noise.noise(Vector((0, 0, s * 2)) + seed)) * s + 0.10 * s * s
        return c + Vector((x, -0.10 - fold + d, top - tall * s))

    verts = [on(half(j / k) * (2 * i / n - 1), j / k + 0.012 * noise.noise(Vector((i * 0.5, 0, j)) + seed) * (j == k)) for j in range(k + 1) for i in range(n + 1)]
    Y.mesh("banner", verts, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(k) for i in range(n)], "cloth")
    for face in (-0.012, 0.012):                                                                              # [25]
        if B:  # the flat black anvil of our dwarves
            emblem(on, Y.ANVIL(0.95), 0.36, tall, face, "emblem")
        else:  # hammer, head up
            k = 1.0 if A else 1.45
            hammer = [(-0.26, 0.42), (-0.20, 0.45), (0.17, 0.45), (0.26, 0.40), (0.26, 0.24), (0.17, 0.26), (-0.20, 0.26), (-0.26, 0.29)]
            emblem(on, [(x * k, z * k) for x, z in hammer], 0.62 if A else 0.55, tall, face, "silver")
            emblem(on, [(-0.05 * k, 0.27 * k), (0.05 * k, 0.27 * k), (0.042 * k, -0.50 * k), (-0.042 * k, -0.50 * k)], 0.62 if A else 0.55, tall, face, "silver")
            if A:
                for x, s in ((-0.20, 0.13), (0.20, 0.13), (-0.46, 0.33), (0.46, 0.33)):
                    dot = [(x + 0.045 * math.cos(math.pi / 6 * q + 0.1), 0.045 * math.sin(math.pi / 6 * q + 0.1)) for q in range(12)]
                    emblem(on, dot, s, tall, face, "silver", 6)
    if C:  # a hem of iron rings holds the cloth in the wind
        Y.rivets([(on(sx * (half(q / 9) - 0.08), q / 9, -0.012), Vector((0, -1, 0))) for q in range(1, 8) for sx in (-1, 1)], 0.040)


def emblem(on, shape, mid, tall, face, mat, rows=28):
    """[25] A flat outline (one stretch per level) laid on the folds of the cloth; mid: its height, 0 to 1 from the top."""
    lo, hi = min(z for _, z in shape), max(z for _, z in shape)
    verts, faces = [], []
    for j in range(rows):
        q = lo + (hi - lo) * (j + 0.5) / rows
        cut = sorted(xa + (xb - xa) * (q - za) / (zb - za) for (xa, za), (xb, zb) in zip(shape, shape[1:] + shape[:1]) if (za - q) * (zb - q) < 0)
        base = len(verts)
        for z in (lo + (hi - lo) * j / rows, lo + (hi - lo) * (j + 1) / rows):
            verts += [on(cut[0] + (cut[-1] - cut[0]) * i / 12, mid - z / tall, face) for i in range(13)]
        faces += [(base + i, base + i + 1, base + 14 + i, base + 13 + i) for i in range(12)]
    Y.mesh("emblem", verts, faces, mat, False)


def build():
    g = T.Graph("emblem")
    M["emblem"] = g.finish((0.010, 0.010, 0.012), 0.9)
    g = T.Graph("silver")
    M["silver"] = g.finish((0.62, 0.61, 0.60), 0.55, metal=0.2)
    main_body()
    roof()
    [wing(s) for s in (-1, 1)]
    gate()
    posts()
    [iron_ring(s) for s in (-1, 1)]
    for o in bpy.data.objects:  # nothing below the ground; then to its place on the plot
        if o.type == "MESH":
            for v in o.data.vertices:
                v.co.z = max(v.co.z, 0.0)
            o.data.transform(Matrix.Translation(PLACE))


if __name__ == "__main__":
    build()
    points = [v.co for o in bpy.data.objects if o.type == "MESH" for v in o.data.vertices]
    print("size", [(round(min(p[i] for p in points), 2), round(max(p[i] for p in points), 2)) for i in range(3)])
    s, bg, sun, so, cam, co = T.studio(max(20, int(56 * K)))

    def shot(name, pitch, back, target, dist, size):
        p, side = math.radians(pitch), 1 if back else -1
        co.location = Vector(target) + Vector((0, side * dist * math.cos(p), dist * math.sin(p)))
        co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
        s.render.resolution_x, s.render.resolution_y = (int(x * K) for x in size)
        s.render.filepath = f"{OUT}/{name}.png"
        bpy.ops.render.render(write_still=True)

    for view in VIEWS.split(","):  # light of armory.py
        if view == "game":
            import field
            field.battlefield((8.2, 11.5), (0.0, -7.6))
            field.dwarves(MEDIA, SPOTS)
            s.render.film_transparent = False
            bg.inputs["Strength"].default_value, sun.energy, sun.angle = 0.80, 2.6, math.radians(9)
            so.rotation_euler = (math.radians(46), 0, math.radians(-42))
            cam.type, cam.angle = "PERSP", math.radians(54)
            shot("game", 38, False, (0, 1.0, 0), 20.0 / math.tan(math.radians(27)), (2048, 1152))
        else:
            bg.inputs["Strength"].default_value, sun.energy = 0.95, 2.3
            so.rotation_euler = (math.radians(48), 0, math.radians(-28) + (math.pi if view == "back" else 0))
            cam.type, cam.ortho_scale = "ORTHO", 17.6
            shot(view, 0 if view == "front" else 38, view == "back", (0, 0, 3.4), 60, (1280, 1280))
