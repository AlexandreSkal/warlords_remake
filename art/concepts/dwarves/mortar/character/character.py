"""Final concept of the Dwarf Mortar: option A (VA01) as a solid in real materials (T469).

    blender -b --factory-startup -t 8 -P character.py -- <views: front,high,back,game> <out_dir> <warlords-media> [scale 0..1]

Metres, ground at 0; places, sizes and cameras of ../scale/blockout.py: u runs from the front ends of the
beams to the back, v from the middle to the near beam. Numbers in brackets are the parts of
../wbc2-details.md. Iron, wood, blue paint, steel and light are those of the Workshop and the Foundry
(../../workshop/character/character.py), so that all look like one base. Every object keeps the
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
WORKSHOP = Path(__file__).resolve().parents[2] / "workshop/character/character.py"
spec = importlib.util.spec_from_file_location("workshop_character", WORKSHOP)
W = importlib.util.module_from_spec(spec)
spec.loader.exec_module(W)
Y, T, M = W.Y, W.T, W.M
UP = Vector((0, 0, 1))
DWARF = 2.24  # metres of a dwarf beside a building (T420)
SPOTS = [(-4.6, -3.4), (-1.6, -5.0), (1.8, -4.6), (4.6, -2.2), (-5.6, 0.6), (6.2, 1.8), (-7.6, -1.6), (3.6, -6.6)]
H = math.sqrt(0.5)
BACK, NEAR = Vector((H, H, 0)), Vector((H, -H, 0))
ORIGIN = Vector((-1.8, -1.75, 0))  # middle between the front ends of the beams
AXIS, AXLE, TEETH, HOOP = 1.65, 2.3, 10, 1.7  # u of the barrel, height of its axle, points of each zigzag, height of the hoop
B0, B1, B2, WIDE, TOP = 3.37, 5.0, 5.35, 0.76, 2.4  # furnace: front, end of the top, end of the shoulder, half width, height


def at(u, v, z=0.0):
    return ORIGIN + BACK * u + NEAR * v + UP * z


BARREL = Matrix.Translation(at(AXIS, 0))


# ---------------------------------------------------------------- materials
def brass():
    """[3, 6, 19] Smooth yellow sheet, browner clouds and small dark spots of tarnish."""
    g = T.Graph("brass")
    p, edge = g.attr("position").outputs["Vector"], g.attr("edge").outputs["Fac"]
    cloud, fine, speck = g.noise(p, 1.6, 5, 0.6), g.noise(p, 9, 7, 0.68), g.noise(p, 30, 5, 0.7)
    c = g.mix(g.step(cloud, 0.34, 0.66), (0.500, 0.310, 0.066), (0.780, 0.550, 0.180))
    c = g.mix(g.math("MULTIPLY", g.step(fine, 0.54, 0.72), 0.55), c, (0.300, 0.165, 0.040))
    spot = g.step(g.math("ADD", g.math("MULTIPLY", fine, 0.5), g.math("MULTIPLY", speck, 0.5)), 0.575, 0.625)
    c = g.mix(g.math("MULTIPLY", spot, 0.75), c, (0.105, 0.062, 0.026))
    c = g.mix(g.math("MULTIPLY", g.step(g.math("ADD", edge, g.math("MULTIPLY", fine, 0.05)), 0.055, 0.025), 0.55), c, (0.130, 0.072, 0.026))
    c = g.mix(g.step(g.crevice(0.10), 0.7, 0.15), c, g.mix(0.75, c, (0.03, 0.018, 0.008)))
    rough = g.math("ADD", 0.34, g.math("ADD", g.math("MULTIPLY", fine, 0.16), g.math("MULTIPLY", spot, 0.25)))
    return g.finish(c, rough, g.math("SUBTRACT", fine, g.math("MULTIPLY", spot, 0.4)), 0.005, g.math("SUBTRACT", 0.72, g.math("MULTIPLY", spot, 0.5)))


def knob_copper():
    """[14, 17, 19] Copper kept bright by hands."""
    g = T.Graph("knob copper")
    p = g.attr("position").outputs["Vector"]
    a, b = g.noise(p, 7, 5), g.noise(p, 34, 4)
    c = g.mix(g.step(a, 0.35, 0.65), (0.540, 0.205, 0.075), (0.830, 0.390, 0.185))
    c = g.mix(g.math("MULTIPLY", g.step(b, 0.55, 0.7), 0.40), c, (0.230, 0.080, 0.030))
    c = g.mix(g.step(g.crevice(0.08), 0.72, 0.2), c, g.mix(0.75, c, (0.06, 0.02, 0.01)))
    return g.finish(c, 0.30, a, 0.004, 0.80)


def oxblood():
    """[15] Dark red-brown paint over iron plate, dull, rubbed and sooty."""
    g = T.Graph("oxblood")
    p = g.attr("position").outputs["Vector"]
    cloud, fine, speck = g.noise(p, 1.9, 6, 0.62), g.noise(p, 10, 7, 0.68), g.noise(p, 32, 5, 0.7)
    c = g.mix(g.step(cloud, 0.34, 0.68), (0.092, 0.026, 0.017), (0.200, 0.062, 0.038))
    c = g.mix(g.math("MULTIPLY", g.step(fine, 0.50, 0.70), 0.45), c, (0.045, 0.017, 0.012))
    chip = g.step(g.math("ADD", g.math("MULTIPLY", fine, 0.55), g.math("MULTIPLY", speck, 0.45)), 0.605, 0.630)
    c = g.mix(g.math("MULTIPLY", chip, 0.8), c, (0.060, 0.050, 0.048))
    split = g.nodes.new("ShaderNodeSeparateXYZ")
    g.links.new(p, split.inputs[0])
    low = g.math("ADD", split.outputs[2], g.math("MULTIPLY", g.math("SUBTRACT", fine, 0.5), 1.0))
    c = g.mix(g.math("MULTIPLY", g.step(low, 0.65, 0.0), 0.75), c, (0.042, 0.028, 0.018))
    c = g.mix(g.step(g.crevice(0.20), 0.72, 0.12), c, g.mix(0.75, c, (0.010, 0.006, 0.005)))
    return g.finish(c, 0.60, g.math("SUBTRACT", g.math("MULTIPLY", fine, 0.6), g.math("MULTIPLY", chip, 0.5)), 0.008, 0.15)


def hose():
    """[18] Black ribbed pipe, dusty in the grooves, a dull shine on the ribs."""
    g = T.Graph("hose")
    p, groove = g.attr("position").outputs["Vector"], g.attr("crease").outputs["Fac"]
    fine = g.noise(p, 12, 6, 0.66)
    c = g.mix(g.step(fine, 0.35, 0.68), (0.026, 0.026, 0.028), (0.072, 0.070, 0.070))
    c = g.mix(g.math("MULTIPLY", groove, 0.85), c, (0.008, 0.007, 0.006))
    c = g.mix(g.step(g.crevice(0.10), 0.7, 0.1), c, g.mix(0.7, c, (0.004, 0.004, 0.004)))
    return g.finish(c, 0.38, fine, 0.004, 0.45)


def bare_steel():
    """[2] Pale worn steel, scratched, with a few brown stains at the foot of a spike."""
    g = T.Graph("bare steel")
    p = g.attr("position").outputs["Vector"]
    fine, scratch = g.noise(p, 5, 6, 0.62), g.noise(g.place(p, (60, 60, 9)), 1.0, 3)
    c = g.mix(g.step(fine, 0.32, 0.68), (0.330, 0.310, 0.285), (0.600, 0.575, 0.535))
    c = g.mix(g.math("MULTIPLY", g.step(scratch, 0.56, 0.70), 0.30), c, (0.190, 0.165, 0.145))
    c = g.mix(g.step(g.crevice(0.12), 0.85, 0.35), c, (0.130, 0.080, 0.050))
    return g.finish(c, 0.33, scratch, 0.002, 0.80)


def ember():
    """[16] Coals behind the grate."""
    g = T.Graph("ember")
    p = g.attr("position").outputs["Vector"]
    c = g.mix(g.step(g.noise(p, 6.5, 4), 0.36, 0.64), (0.80, 0.170, 0.010), (1.0, 0.36, 0.035))
    g.put(g.bsdf.inputs["Emission Color"], c)
    g.bsdf.inputs["Emission Strength"].default_value = 1.5
    return g.finish(c, 1.0)


M["brass"], M["knob"], M["oxblood"], M["hose"], M["ember"] = brass(), knob_copper(), oxblood(), hose(), ember()
M["egg iron"] = W.tinted("dome iron", (1.38, 1.38, 1.42))
M["lip"] = W.tinted("dome iron", (0.80, 0.80, 0.83))
M["bowl"] = W.tinted("dome iron", (0.36, 0.32, 0.30))
M["mount"] = W.tinted("dome iron", (1.12, 1.12, 1.16))
M["spike"] = bare_steel()
M["timber"] = Y.over(W.tinted("plank", (1.62, 1.66, 1.36)), "MIX", (0.085, 0.036, 0.013), "crease")


# ---------------------------------------------------------------- shapes
def radius(z):
    """The egg [5, 8]: half an ellipse below its widest place, a slower curve up to the neck."""
    if z < 2.2:
        return 1.71 * math.sqrt(max(0.0, 1 - ((2.2 - z) / 1.75) ** 2))
    return 1.71 * (1 - 0.0759 * (z - 2.2) ** 1.75)


def turned(name, profile, mat, m, seg=128, rust=0.30, wobble=0.002, **more):
    value = rust if callable(rust) else lambda v: rust
    return Y.turned(name, profile, mat, m, wobble, seg, rust=value, **{"edge": lambda v: 1.0, **more})


def soft(corners, r=0.025, n=4):
    """A profile with every inner corner rounded off by r."""
    out = [corners[0]]
    for a, b, c in zip(corners, corners[1:], corners[2:]):
        a, b, c = Vector(a), Vector(b), Vector(c)
        p = b + (a - b).normalized() * min(r, (a - b).length * 0.45)
        q = b + (c - b).normalized() * min(r, (c - b).length * 0.45)
        out += [tuple((1 - t) ** 2 * p + 2 * t * (1 - t) * b + t * t * q) for t in (i / n for i in range(n + 1))]
    return out + [corners[-1]]


def zigzag(top, deep):
    """Height of an edge with TEETH points; one of them hangs right in front."""
    return lambda a: top - deep * (1 - abs(((a * TEETH / math.tau + 0.5) % 1) * 2 - 1))


def sheet(name, mat, low, high, grow, thick, n=1200, rows=60):
    """Bent sheet metal on the barrel between two edges, with its thickness at both of them."""
    verts, edge = [], []
    lean = math.cos(math.atan(0.45 / (math.pi * 1.5 / TEETH)))  # the zigzag cuts the height at a slant
    for j in range(-1, rows + 2):
        k = min(rows, max(0, j))
        inside = j < 0 or j > rows
        for i in range(n):
            a = math.tau * i / n - math.pi
            z0, z1 = low(a), high(a)
            z = z0 + (z1 - z0) * k / rows
            near = min(z - z0, z1 - z) * lean
            r = radius(z) + (grow - thick if inside else grow - 0.010 * max(0.0, 1 - near / 0.012) ** 2)
            v = T.around(a, r, z)
            verts.append(BARREL @ v + (v - UP * z).normalized() * 0.006 * noise.noise(v * 2.2))
            edge.append(near)
    faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(rows + 2) for i in range(n)]
    o = Y.mesh(name, verts, faces, mat, edge=edge, rust=[0.2] * len(verts), tone=[0.5] * len(verts))
    o.data.set_sharp_from_angle(angle=math.radians(50))


def barrel():
    T.PART = "barrel"  # [5] bare iron; rust gathers over the hoop and runs down a little from the blue points
    def rust(v):
        q = v - at(AXIS, 0)
        a = math.atan2(q.x, -q.y)
        run = max(0.0, noise.noise(Vector((math.sin(a) * 9, math.cos(a) * 9, q.z * 0.5))))
        return -0.22 + 0.42 * max(0.0, 1 - (q.z - HOOP) / 0.35) + 0.55 * run * max(0.0, 1 - abs(q.z - 2.9) / 0.9) + 0.20 * noise.noise(v * 0.9)
    turned("egg", [(radius(z), z) for z in (HOOP + (4.98 - HOOP) * i / 160 for i in range(161))], "egg iron", BARREL, 640, rust, 0.006)
    T.PART = "bowl"  # [8]
    turned("bowl", [(0.0, 0.45)] + [(radius(z), z) for z in (0.45 + (HOOP - 0.45) * (i / 90) ** 2 for i in range(1, 91))], "bowl", BARREL, 480, 0.0, 0.006)
    T.PART = "band"  # [4] goes on under the mantle
    sheet("band", "paint", zigzag(3.5, 0.48), lambda a: zigzag(4.15, 0.42)(a) + 0.07, 0.030, 0.045)
    T.PART = "mantle"  # [3]
    sheet("mantle", "brass", zigzag(4.15, 0.42), lambda a: 4.97, 0.058, 0.035, rows=90)
    T.PART = "hoop"  # [6]
    ring = [(radius(HOOP) + 0.010 + 0.062 * math.cos(t), HOOP + 0.062 * math.sin(t)) for t in (math.tau * i / 24 for i in range(25))]
    turned("hoop", ring, "brass", BARREL, 480)
    T.PART = "rivets"  # [7]
    spots = []
    for z in (HOOP - 0.15, HOOP + 0.15):
        slope = (radius(z - 0.02) - radius(z + 0.02)) / 0.04
        for i in range(24):
            d = T.around(math.tau * i / 24, 1, 0)
            spots.append((BARREL @ (d * radius(z) + UP * z), (d + UP * slope).normalized()))
    Y.rivets(spots, 0.066, "stud", 7, 24)


def mouth():
    T.PART = "mouth"  # [1]
    line = [(1.00, 4.88), (1.17, 4.93), (1.18, 5.27), (0.84, 5.29), (0.82, 5.0)]
    turned("lip", soft(line, 0.075, 8), "lip", BARREL, 480, -0.10, 0.006)
    turned("bore", [(0.82, 5.02), (0.80, 4.6), (0.80, 3.3)], "bowl", BARREL, 256, -0.3)
    turned("deep", [(0.82, 3.35), (0.0, 3.35)], "black", BARREL, 64)
    T.PART = "spikes"  # [2]
    for i in range(12):
        d = T.around(math.tau * (i + 0.5) / 12, 1, 0)
        p = BARREL @ (d * 1.13 + UP * 5.10)
        long = 0.62 * random.uniform(0.98, 1.02)
        line = [(0.132 * (1 - t) ** 0.94 + 0.007, long * t) for t in (k / 30 for k in range(30))] + [(0.006, long), (0.0, long + 0.006)]
        turned("spike", line, "spike", Y.axis(p, p + d + UP * 0.05), 40, 0.3, 0.004)


def mounts():
    for s, side in ((1, "near"), (-1, "far")):
        T.PART = f"trunnion-{side}"  # [9] drum, large disc, small disc
        foot, out = at(AXIS, 0, AXLE), NEAR * s
        line = [(0.52, 1.28), (0.52, 1.88), (0.60, 1.90), (0.60, 2.06), (0.385, 2.07), (0.365, 2.06), (0.360, 2.17), (0.0, 2.17)]
        turned("trunnion", soft(line, 0.030), "dome iron", Y.axis(foot, foot + out), 160, lambda v: -0.12 + 0.35 * max(0.0, 1 - (v.z - 1.7) / 0.5), 0.004)
        T.PART = f"bracket-{side}"  # [10] slim below the drum, flared to its foot
        half = [(0.68, 1.00), (0.68, 1.12)] + [(0.45 + 0.21 * (1 - t) ** 2.2, 1.14 + 0.92 * t) for t in (i / 16 for i in range(17))] + [(0.44, 2.30)]
        o = Y.plate("mount", half + [(-x, z) for x, z in reversed(half)], 0.50, Y.basis(at(AXIS, s * 1.54), BACK, UP), 0.022)
        o.data.set_sharp_from_angle(angle=math.radians(40))
        for v in o.data.attributes["rust"].data:
            v.value = 0.0
        T.PART = f"axle-{side}"  # [13]
        c = at(1.35, 0, 0.50)
        turned("axle", soft([(0.40, 1.78), (0.40, 2.10), (0.0, 2.11)], 0.035), "mount", Y.axis(c, c + out), 128, 0.05, 0.005)
        T.PART = f"knob-{side}"  # [14]
        turned("knob", [(0.15, 1.08), (0.15, 1.13)] + [(0.13 * math.cos(t), 1.14 + 0.13 * math.sin(t)) for t in (math.pi / 2 * i / 12 for i in range(13))],
               "knob", Matrix.Translation(at(2.64, s * 1.46)), 48)


def section(v0, v1, z0, z1, r=0.035, step=0.035):
    """A squared timber across its length, its corners worn round; always the same number of points."""
    out, nv, nz = [], 22, 26
    for (a, b, n) in (((v0, z0), (v1, z0), nv), ((v1, z0), (v1, z1), nz), ((v1, z1), (v0, z1), nv), ((v0, z1), (v0, z0), nz)):
        for i in range(n):
            t = i / n
            p = Vector((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            c = Vector((min(v1 - r, max(v0 + r, p.x)), min(z1 - r, max(z0 + r, p.y))))
            d = p - c
            out.append(c + d.normalized() * r if d.length > r else p)
    return out


def beams():
    """[11, 12] Two heavy timbers, each of one piece: end block, notch, thick part under the bracket, slight bend, straight."""
    for s, side in ((1, "near"), (-1, "far")):
        T.PART = f"beam-{side}"
        parts = [(0.0, 0.42, lambda u: 0.92, 1.05, 1.85), (0.42, 0.80, lambda u: 0.62, 1.13, 1.77),
                 (0.80, 5.30, lambda u: 1.05 + 0.07 * min(1, (u - 0.80) / 1.7) - 0.14 * max(0.0, u - 2.55) / 2.75, 1.05, 1.85)]
        seed = Y.SEED()
        pith = Vector((1.38 + random.uniform(-0.08, 0.08), 0.42 + random.uniform(-0.08, 0.08)))
        verts, grain, crease, rows = [], [], [], 0

        def row(u, line, shrink=1.0, end=0.0, near_end=1.0):
            nonlocal rows
            mid = sum(line, Vector((0, 0))) / len(line)
            for p in line:
                q = mid + (p - mid) * shrink
                f = Vector((q.x, q.y, u)) + seed
                split = 0.0
                if end:  # yearly rings and a few splits that start at the heart
                    d = q - pith
                    ring = 0.5 + 0.5 * math.sin((d.length + 0.02 * noise.noise(f * 5)) * math.tau / 0.052)
                    a = math.atan2(d.y, d.x)
                    crack = max(0.0, 1 - abs(noise.noise(Vector((math.cos(a) * 2.3, math.sin(a) * 2.3, seed.x)))) / 0.030) * min(1.0, d.length / 0.10)
                    split = min(1.0, 0.20 + 0.38 * ring + 0.9 * crack)
                    f = Vector((q.x * 0.35, q.y * 0.35, u)) + seed
                w = q + Vector((noise.noise(f * Vector((2, 2, 0.6)).length), noise.noise(f * 2.1 + Vector((7, 7, 7))))) * 0.007
                nick = 0.030 * max(0.0, noise.noise(Vector((q.x * 3, q.y * 3, u * 4)) + seed) - 0.25)
                w += (mid - q) * nick
                verts.append(at(u, s * w.x, max(0.0, w.y)))
                grain.append(f)
                crease.append(split)
            rows += 1

        for u0, u1, top, v0, v1 in parts:
            r = 0.035
            for k in range(1, 25):  # front face, from its middle outwards
                row(u0, section(v0, v1, 0.0, top(u0), r), 0.965 * (k - 1) / 23, 1.0)
            n = max(4, round((u1 - u0) / 0.045))
            for k in range(n + 1):
                u = u0 + 0.022 + (u1 - u0 - 0.044) * k / n
                row(u, section(v0, v1, 0.0, top(u), r))
            for k in range(24, 0, -1):
                row(u1, section(v0, v1, 0.0, top(u1), r), 0.965 * (k - 1) / 23, 1.0)
        m = len(verts) // rows
        faces = [(j * m + i, (j + 1) * m + i, (j + 1) * m + (i + 1) % m, j * m + (i + 1) % m)[::s] for j in range(rows - 1) for i in range(m)]
        o = Y.mesh("beam", verts, faces, "timber", grain=grain, crease=crease, tone=[0.35 if s > 0 else 0.6] * len(verts))
        o.data.set_sharp_from_angle(angle=math.radians(60))


def pipe(points, r, pitch=0.066):
    """A ribbed hose along a smooth line through `points`."""
    P = [points[0] * 2 - points[1]] + points + [points[-1] * 2 - points[-2]]
    fine = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for i in range(60):
            t = i / 60
            fine.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    run = [0.0]
    for a, b in zip(fine, fine[1:]):
        run.append(run[-1] + (b - a).length)
    n, k, line = round(run[-1] / 0.0075), 0, []
    for i in range(n + 1):
        want = run[-1] * i / n
        while k < len(run) - 2 and run[k + 1] < want:
            k += 1
        line.append(fine[k].lerp(fine[k + 1], min(1.0, (want - run[k]) / (run[k + 1] - run[k]))))
    verts, crease, seg = [], [], 40
    for i, p in enumerate(line):
        d = (line[min(n, i + 1)] - line[max(0, i - 1)]).normalized()
        x = BACK
        y = d.cross(x).normalized()
        rib = abs(math.sin(math.pi * run[-1] * i / n / pitch)) ** 0.55
        for q in range(seg):
            a = math.tau * q / seg
            verts.append(p + (x * math.cos(a) + y * math.sin(a)) * r * (0.885 + 0.115 * rib))
            crease.append((1 - rib) ** 0.8)
    faces = [(i * seg + q, i * seg + (q + 1) % seg, (i + 1) * seg + (q + 1) % seg, (i + 1) * seg + q) for i in range(n) for q in range(seg)]
    Y.mesh("hose", verts, faces, "hose", crease=crease)


def grate(u0, u1, half, z, high):
    """[16] One iron plate, five by four round holes cut through it, coals below."""
    nu, nv, r, seg = 5, 4, 0.069, 40
    a, b = (u1 - u0) / nu, 2 * half / nv
    verts, faces = [], []
    for i in range(nu):
        for j in range(nv):
            u, v, base = u0 + a * (i + 0.5), -half + b * (j + 0.5), len(verts)
            for k in range(seg):
                t = math.tau * (k + 0.5) / seg
                x, y = math.cos(t), math.sin(t)
                far = min(a / 2 / max(1e-6, abs(x)), b / 2 / max(1e-6, abs(y)))
                verts += [at(u + x * far, v + y * far, z + high), at(u + x * (r + 0.008), v + y * (r + 0.008), z + high), at(u + x * r, v + y * r, z + high - 0.008), at(u + x * r, v + y * r, z - 0.01)]
            for k in range(seg):
                p, q = base + 4 * k, base + 4 * ((k + 1) % seg)
                faces += [(p + e, q + e, q + e + 1, p + e + 1) for e in range(3)]
            for su in (-1, 1):  # the corners of the cell, left open by the fan
                for sv in (-1, 1):
                    t = math.atan2(sv * b, su * a) % math.tau
                    k = int((t / math.tau * seg - 0.5) // 1) % seg
                    verts.append(at(u + su * a / 2, v + sv * b / 2, z + high))
                    faces.append((base + 4 * k, len(verts) - 1, base + 4 * ((k + 1) % seg)))
    o = Y.mesh("grate", verts, faces, "mount", False, rust=[0.3] * len(verts))
    o.data.set_sharp_from_angle(angle=math.radians(40))
    m = 0.055  # border, a little proud
    for p, q in (((u0 - m / 2, -half - m), (u0 - m / 2, half + m)), ((u1 + m / 2, -half - m), (u1 + m / 2, half + m)), ((u0, -half - m / 2), (u1, -half - m / 2)), ((u0, half + m / 2), (u1, half + m / 2))):
        c, d = at(*p, z + high / 2 + 0.006), at(*q, z + high / 2 + 0.006)
        Y.plate("mount", [(-(d - c).length / 2, -high / 2 - 0.02), ((d - c).length / 2, -high / 2 - 0.02), ((d - c).length / 2, high / 2 + 0.006), (-(d - c).length / 2, high / 2 + 0.006)], m, Y.basis((c + d) / 2, d - c, UP), 0.010)
    Y.mesh("ember", [at(u0, -half, z + 0.012), at(u1, -half, z + 0.012), at(u1, half, z + 0.012), at(u0, half, z + 0.012)], [(3, 2, 1, 0)], "ember")


def furnace():
    T.PART = "furnace"  # [15] one case, its lower shoulder falls to the back; a lid a little wider than the case
    outline = [(B0, 0.0), (B2, 0.0), (B2, 1.22), (B1 + 0.03, 1.88), (B1, TOP - 0.10), (B0, TOP - 0.10)]
    mid = (B0 + B2) / 2
    Y.plate("oxblood", [(u - mid, z) for u, z in outline], 2 * WIDE, Y.basis(at(mid, 0), BACK, UP), 0.035)
    lid = [(B0 - 0.01, TOP - 0.13), (B1 + 0.045, TOP - 0.13), (B1 + 0.045, TOP), (B0 - 0.01, TOP)]
    Y.plate("oxblood", [(u - mid, z) for u, z in lid], 2 * WIDE + 0.07, Y.basis(at(mid, 0), BACK, UP), 0.028)
    T.PART = "grate"
    grate(B0 + 0.13, B1 - 0.47, 0.44, TOP, 0.055)
    T.PART = "large-knobs"  # [17]
    ball = [(0.235, TOP - 0.01), (0.235, TOP + 0.035), (0.205, TOP + 0.055)] + [(0.205 * math.cos(t), TOP + 0.075 + 0.205 * math.sin(t)) for t in (-0.1 + (math.pi / 2 + 0.1) * i / 24 for i in range(25))]
    for v in (-0.43, 0.43):
        turned("knob", ball, "knob", Matrix.Translation(at(B1 - 0.19, v)), 96)
    for s, side in ((1, "near"), (-1, "far")):
        for i in range(3):
            u = B0 + 0.30 + 0.53 * i
            T.PART = f"hose-{side}-{i}"  # [18] over the edge of the lid, down beside the case, behind the beam
            line = [(0.62, 2.20), (0.80, 2.38), (0.97, 2.37), (1.08, 2.18), (1.10, 1.86), (1.05, 1.50), (0.95, 1.15), (0.905, 0.80), (0.90, 0.10)]
            pipe([at(u, s * v, z) for v, z in line], 0.172)
            T.PART = f"collar-{side}-{i}"  # [19] brass, a copper ring where the hose begins
            p, d = at(u, s * 0.66, 2.24), (NEAR * s * 0.74 + UP * 0.67).normalized()
            turned("collar", soft([(0.215, -0.10), (0.215, 0.17), (0.17, 0.18)], 0.02), "brass", Y.axis(p, p + d), 72)
            turned("collar", soft([(0.17, 0.165), (0.238, 0.165), (0.238, 0.245), (0.16, 0.250)], 0.022), "knob", Y.axis(p, p + d), 72)


def build():
    random.seed(469)
    barrel()
    mouth()
    mounts()
    beams()
    furnace()


if __name__ == "__main__":
    build()
    points = [v.co for o in bpy.data.objects if o.type == "MESH" for v in o.data.vertices]
    print("SIZE", [(round(min(p[i] for p in points), 2), round(max(p[i] for p in points), 2)) for i in range(3)], len(points))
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
            field.battlefield((5.4, 8.4), (-2.6, -3.0), (-15.0, -13.5), 22, 42000)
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
            cam.type, cam.ortho_scale = "ORTHO", 9.2
            shot(view, 0 if view == "front" else 38, view == "back", (0, 0, 2.7 if view == "front" else 2.0), 60, (1280, 1152))
