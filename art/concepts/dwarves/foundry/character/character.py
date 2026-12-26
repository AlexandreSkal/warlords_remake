"""Final concept of the Dwarf Foundry: option A (VA01) as a solid in real materials (T418).

    blender -b --factory-startup -t 8 -P character.py -- <views: front,high,back,game> <out_dir> <warlords-media> [scale 0..1]

Metres, front -Y, ground at 0; places, sizes and cameras of ../scale/blockout.py. Numbers in brackets
are the parts of ../wbc2-details.md. Clay, iron and light are those of the Armory
(../../armory/character/character.py), so that both look like one base. Every object keeps the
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
ARMORY = Path(__file__).resolve().parents[2] / "armory/character/character.py"
spec = importlib.util.spec_from_file_location("armory_character", ARMORY)
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
Y, T, M = A.Y, A.T, A.M
UP = Vector((0, 0, 1))
U, V = Vector((0.8, -0.6, 0)), Vector((0.6, 0.8, 0))  # wheel, arch and saw frame look along U
D = Vector((-3.47, 0.4, 0))    # middle of the furnace
F = Vector((0.55, -3.25, 0))   # middle of the front beam of the table
C = F - 0.75 * U + 5.2 * UP    # middle of the wheel
G = Vector((3.75, 0.95, 0))    # middle of the barred arch
E = Vector((5.95, 3.75, 0))    # between the two front legs of the saw
B = E - 2.75 * U + 4.35 * UP   # middle of the blade
ROLL = 45                      # steps round a roll; 71 closes it on the inside, for a drum without its dome (T421)
SPOTS = [(-4.6, -6.6), (-1.6, -7.8), (3.0, -6.0), (5.4, -3.2), (7.6, 0.2), (-7.4, -4.6), (-9.0, -0.6), (9.8, 3.2)]


# ---------------------------------------------------------------- materials
def timber(name, k=1.0):
    """[2, 15, 18] Warm orange-brown planks: grain and splits along the wood, grey where the weather bleached it."""
    g = T.Graph(name)
    p, tone = g.attr("grain").outputs["Vector"], g.attr("tone").outputs["Fac"]
    fibre = g.noise(g.place(p, (42, 42, 1.7)), 1.0, 6, 0.6)
    split = g.noise(g.place(p, (12, 12, 0.6)), 1.0, 3)
    broad = g.noise(g.place(p, (3, 3, 0.8)), 1.0, 4)
    dirt = g.noise(g.attr("position").outputs["Vector"], 1.7, 6, 0.65)
    c = g.mix(g.step(fibre, 0.32, 0.68), tuple(v * k for v in (0.260, 0.098, 0.028)), tuple(v * k for v in (0.600, 0.262, 0.088)))
    c = g.mix(g.math("MULTIPLY", g.step(broad, 0.42, 0.7), 0.45), c, tuple(v * k for v in (0.235, 0.092, 0.032)))
    c = g.mix(g.math("MULTIPLY", tone, 0.42), c, tuple(v * k for v in (0.330, 0.150, 0.058)))
    c = g.mix(g.math("MULTIPLY", g.step(dirt, 0.50, 0.72), 0.32), c, (0.090, 0.046, 0.022))
    crack = g.step(split, 0.345, 0.315)
    c = g.mix(g.math("MULTIPLY", crack, 0.85), c, (0.020, 0.011, 0.006))
    split_z = g.nodes.new("ShaderNodeSeparateXYZ")
    g.links.new(g.attr("position").outputs["Vector"], split_z.inputs[0])
    damp = g.math("ADD", split_z.outputs[2], g.math("MULTIPLY", g.math("SUBTRACT", dirt, 0.5), 1.0))
    c = g.mix(g.math("MULTIPLY", g.step(damp, 0.75, 0.0), 0.75), c, (0.045, 0.030, 0.018))
    c = g.mix(g.step(g.crevice(0.16), 0.72, 0.15), c, g.mix(0.75, c, (0.016, 0.010, 0.006)))
    height = g.math("SUBTRACT", g.math("MULTIPLY", fibre, 0.55), g.math("MULTIPLY", crack, 0.8))
    return g.finish(c, 0.86, height, 0.02)


def crag():
    """[6, 22] Pale grey rock, pinkish where it catches the light, black in the cracks."""
    g = T.Graph("crag")
    p, crack, tone = g.attr("position").outputs["Vector"], g.attr("crease").outputs["Fac"], g.attr("tone").outputs["Fac"]
    big, fine, grain = g.noise(p, 0.9, 5), g.noise(p, 6, 8, 0.70), g.noise(p, 38, 5, 0.72)
    c = g.mix(g.step(g.math("ADD", g.math("MULTIPLY", tone, 0.5), g.math("MULTIPLY", fine, 0.6)), 0.30, 0.82), (0.285, 0.260, 0.242), (0.570, 0.515, 0.480))
    c = g.mix(g.math("MULTIPLY", g.step(big, 0.45, 0.70), 0.45), c, (0.560, 0.480, 0.440))
    c = g.mix(g.math("MULTIPLY", g.step(grain, 0.56, 0.70), 0.35), c, (0.680, 0.610, 0.570))
    c = g.mix(g.math("MULTIPLY", g.step(grain, 0.44, 0.31), 0.45), c, (0.110, 0.102, 0.096))
    vein = g.noise(g.place(p, (3.4, 3.4, 0.9)), 1.0, 7, 0.68)  # hair cracks that run down the slope
    line = g.step(g.math("ABSOLUTE", g.math("SUBTRACT", vein, 0.5), 0.0), 0.016, 0.004)
    c = g.mix(g.math("MULTIPLY", line, 0.70), c, (0.030, 0.027, 0.025))
    c = g.mix(crack, c, (0.018, 0.016, 0.015))
    c = g.mix(g.step(g.crevice(0.35), 0.60, 0.08), c, g.mix(0.70, c, (0.02, 0.018, 0.016)))
    height = g.math("SUBTRACT", g.math("ADD", fine, g.math("MULTIPLY", grain, 0.45)), g.math("MULTIPLY", line, 0.5))
    return g.finish(c, 0.92, height, 0.07)


def roll_clay():
    """[11, 13] Pale ochre-yellow clay, dark in its pits."""
    g = T.Graph("roll")
    p = g.attr("position").outputs["Vector"]
    big, fine, pit = g.noise(p, 1.4, 5), g.noise(p, 9, 7, 0.66), g.noise(g.place(p, (1, 1, 1.6)), 15, 3, 0.6)
    c = g.mix(g.step(fine, 0.32, 0.68), (0.400, 0.240, 0.105), (0.660, 0.440, 0.215))
    c = g.mix(g.math("MULTIPLY", g.step(big, 0.45, 0.70), 0.45), c, (0.360, 0.205, 0.090))
    c = g.mix(g.math("MULTIPLY", g.step(pit, 0.345, 0.315), 0.85), c, (0.090, 0.048, 0.022))
    c = g.mix(g.attr("crease").outputs["Fac"], c, (0.060, 0.034, 0.017))
    low = g.nodes.new("ShaderNodeSeparateXYZ")
    g.links.new(p, low.inputs[0])
    damp = g.math("ADD", low.outputs[2], g.math("MULTIPLY", g.math("SUBTRACT", fine, 0.5), 0.6))
    c = g.mix(g.math("MULTIPLY", g.step(damp, 0.38, 0.0), 0.70), c, (0.075, 0.050, 0.028))
    c = g.mix(g.step(g.crevice(0.22), 0.72, 0.12), c, g.mix(0.75, c, (0.03, 0.02, 0.012)))
    return g.finish(c, 0.90, g.math("ADD", fine, g.math("MULTIPLY", g.step(pit, 0.31, 0.36), 0.5)), 0.03)


def steel():
    """[4, 10] Bolt and rivet heads, rubbed bright."""
    g = T.Graph("steel")
    p = g.attr("position").outputs["Vector"]
    fine = g.noise(p, 17, 5, 0.65)
    c = g.mix(g.step(fine, 0.35, 0.65), (0.34, 0.33, 0.32), (0.62, 0.61, 0.59))
    c = g.mix(g.math("MULTIPLY", g.step(fine, 0.56, 0.68), 0.6), c, (0.22, 0.12, 0.07))
    c = g.mix(g.step(g.crevice(0.07), 0.75, 0.2), c, (0.05, 0.035, 0.028))
    return g.finish(c, 0.42, fine, 0.004, 0.65)




def rusty():
    """[1, 5, 16] The old iron of the saw and of the hub: dark, with brown rust in soft clouds, brighter only at the edges of the rust."""
    g = T.Graph("rusty iron")
    p, spot = g.attr("position").outputs["Vector"], g.attr("rust").outputs["Fac"]
    cloud, fine, speck = g.noise(p, 1.3, 7, 0.62), g.noise(p, 12, 7, 0.68), g.noise(p, 34, 5, 0.7)
    c = g.mix(g.step(cloud, 0.35, 0.68), (0.080, 0.080, 0.086), (0.170, 0.168, 0.172))
    c = g.mix(g.math("MULTIPLY", g.step(speck, 0.52, 0.70), 0.45), c, (0.040, 0.036, 0.036))
    r = g.math("ADD", g.math("MULTIPLY", spot, 0.20), g.math("ADD", g.math("MULTIPLY", cloud, 0.55), g.math("MULTIPLY", fine, 0.45)))
    rust = g.step(r, 0.56, 0.74)
    brown = g.mix(g.step(fine, 0.36, 0.66), (0.070, 0.030, 0.015), (0.205, 0.082, 0.034))
    brown = g.mix(g.math("MULTIPLY", g.step(speck, 0.58, 0.72), 0.5), brown, (0.300, 0.125, 0.048))
    c = g.mix(g.math("MULTIPLY", rust, 0.90), c, brown)
    c = g.mix(g.step(g.crevice(0.14), 0.7, 0.15), c, g.mix(0.7, c, (0.015, 0.010, 0.008)))
    return g.finish(c, g.math("ADD", 0.42, g.math("MULTIPLY", rust, 0.40)), g.math("ADD", fine, g.math("MULTIPLY", speck, 0.4)), 0.008, g.math("SUBTRACT", 0.90, g.math("MULTIPLY", rust, 0.75)))


M["rusty"] = rusty()
M["paint"] = Y.over(M["paint"], "MULTIPLY", (1.45, 1.40, 1.35))
M["wood"], M["plank"], M["crag"], M["roll"], M["steel"] = timber("wood"), timber("plank", 1.12), crag(), roll_clay(), steel()
M["furnace"] = Y.over(Y.over(T.clay(), "MULTIPLY", (1.52, 1.16, 0.88)), "MIX", (0.040, 0.018, 0.009), "crease")
M["gate stone"] = Y.stone("gate stone", (0.50, 0.400, 0.340), (0.86, 0.745, 0.660))


# ---------------------------------------------------------------- shapes
def beam(p, q, w, t, right=V, narrow=1.0, mat="wood", rough=0.010):
    """Squared timber from p to q: w along `right`, t across it. narrow: width at q against the width at p."""
    p, q = Vector(p), Vector(q)
    up = q - p
    side = right - up * right.dot(up) / up.length_squared
    return Y.brick(mat, (w, t, up.length), Y.basis((p + q) / 2, side, up), rough, narrow)


def round_bar(mat, pts, r, seg=14, closed=False, rust=0.3):
    """A round bar along points."""
    n, verts = len(pts), []
    for i, p in enumerate(pts):
        a, b = (pts[i - 1], pts[(i + 1) % n]) if closed else (pts[max(0, i - 1)], pts[min(n - 1, i + 1)])
        d = (b - a).normalized()
        x = d.cross(U if abs(d.dot(U)) < 0.9 else UP).normalized()
        y = d.cross(x)
        for k in range(seg):
            s = math.tau * k / seg
            verts.append(p + (x * math.cos(s) + y * math.sin(s)) * r * (1 + 0.05 * noise.noise(p * 5)))
    faces = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) % n * seg + (k + 1) % seg, (i + 1) % n * seg + k) for i in range(n if closed else n - 1) for k in range(seg)]
    if not closed:
        faces += [tuple(reversed(range(seg))), tuple((n - 1) * seg + k for k in range(seg))]
    o = Y.mesh("bar", verts, faces, mat, rust=[rust] * len(verts), edge=[1.0] * len(verts))
    o.data.set_sharp_from_angle(angle=math.radians(50))


def bolts(spots, r=0.12):
    Y.rivets(spots, r, "steel", 6, 20)


def dome_z(r):
    return 4.1 + 4.1 * math.sqrt(max(0.0, 1 - (r / 2.98) ** 2))


def roll(z, r, thick, mat="roll"):
    """[11, 13] Thick round roll with small pits."""
    def pits(a, h, v):
        q = Vector((v.x, v.y, v.z * 1.5)) * 3.4
        d, _ = noise.voronoi(q)
        deep = max(0.0, 1 - d[0] / 0.24) ** 0.7 if noise.noise(q * 0.7 + Vector((5, 5, 5))) > -0.05 else 0.0
        return 0.030 * noise.noise(v * 2.1) - 0.045 * deep, 0.85 * deep
    prof = [(r + thick * math.cos(t), z + thick * math.sin(t)) for t in (-1.9 + 3.95 * i / 44 for i in range(ROLL))]
    Y.turned("roll", prof, mat, Matrix.Translation(D), 0.05, 900, None, pits)


def wrinkles(a, z, v):
    """[12] Short wavy creases, broken again and again: clay laid on by hand, not planks."""
    q = v + noise.noise_vector(v * 0.9) * 0.28
    s = z * 4.6 + 1.0 * noise.noise(q * 0.6) + 0.95 * noise.noise(q * 2.4 + Vector((9, 9, 9))) + 0.35 * noise.noise(q * 5.5)
    row, f = math.floor(s), s % 1.0
    there = max(0.05, min(1.0, 0.50 + 2.4 * noise.noise(Vector((v.x * 1.9, v.y * 1.9, z * 1.9 + row * 0.7)))))
    fat = math.sin(math.pi * f) ** 0.45
    lump = 0.048 * noise.noise(v * 2.8) + 0.024 * noise.noise(v * 8)
    return 0.095 * (fat - 0.75) * there + lump, min(1.0, (1 - fat) ** 1.5 * 1.1 * there)


def furnace():
    m = Matrix.Translation(D)
    T.PART = "drum"  # [12]
    Y.turned("wall", Y.line(3.15, 3.10, 0.0, 4.0, 330), "furnace", m, 0.05, 900, None, wrinkles, 3.75)
    T.PART = "foot-rim"
    roll(0.38, 3.12, 0.40)
    T.PART = "upper-rim"
    roll(4.0, 3.08, 0.34)
    T.PART = "dome"  # [7, 8]
    seed = Vector((3, 1, 4))

    def rust(v):
        q = v - D
        a, r = math.atan2(q.x, -q.y), math.hypot(q.x, q.y)
        if r < 1.38:  # rays from the middle, most on the left half
            ray = noise.noise(Vector((math.sin(a) * 6, math.cos(a) * 6, 0.25 * r)) + seed) + 0.5 * noise.noise(Vector((math.sin(a) * 15, math.cos(a) * 15, 0)) + seed)
            return max(0.0, 0.55 - 0.55 * math.sin(a) + 1.1 * ray) * min(1.0, 0.45 + r)
        right = max(0.0, 1 - (q - Vector((1.9, -1.6, 6.3))).length / 1.9)
        return 0.22 + 0.75 * right + 0.45 * max(0.0, 1 - (v.z - 4.2) / 0.6) + 0.25 * noise.noise(v * 0.9 + seed)

    prof = [(2.98 * math.cos(math.pi / 2 * i / 150), 4.1 + 4.1 * math.sin(math.pi / 2 * i / 150)) for i in range(151)]
    Y.turned("dome", [(2.98, 3.95)] + prof, "dome iron", m, 0.007, 512, rust=rust)
    T.PART = "ring"  # [9]
    r0, r1, n = 1.41, 1.86, 16
    line = [(r1 + 0.02, dome_z(r1 + 0.02) - 0.03)] + [(r1 + (r0 - r1) * i / n, dome_z(r1 + (r0 - r1) * i / n) + 0.045) for i in range(n + 1)] + [(r0 - 0.02, dome_z(r0 - 0.02) - 0.03)]
    Y.turned("ring", line, "paint", m, 0.004, 384, edge=lambda v: 0.022 + min(abs((v - D).xy.length - r0), abs(r1 - (v - D).xy.length)))
    T.PART = "ring-rivets"  # [10]
    spots = []
    for r, count in ((1.20, 14), (2.07, 20)):
        for i in range(count):
            a = math.tau * (i + 0.5) / count
            slope = 4.1 / 2.98 * (r / 2.98) / math.sqrt(1 - (r / 2.98) ** 2)
            spots.append((D + T.around(a, r, dome_z(r) - 0.005), (T.around(a, slope, 1)).normalized()))
    Y.rivets(spots, 0.105, "steel", 6, 20)


LUMPS = [(0.70, 3.00, 2.30, 7.35), (1.75, 2.30, 1.95, 6.0), (2.50, 1.75, 1.60, 4.7), (3.05, 1.50, 1.62, 3.55), (1.0, 0.4, 1.6, 4.3),
         (0.62, -2.05, 1.12, 1.85), (0.10, -3.45, 0.85, 1.25), (1.5, -0.9, 1.2, 1.9)]


def rock():
    """[6, 22] One crag, cracked along its slope, its foot running out under the table."""
    T.PART = "rock"
    objects = []
    for x, y, r, h in LUMPS:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1, location=(x, y, 0))
        o = bpy.context.object
        o.scale = (r, r, h)
        for v in o.data.vertices:  # blunt top, straighter flanks than a ball
            v.co.xy *= 1 - 0.16 * max(0.0, v.co.z) ** 2 + 0.05 * abs(v.co.z)
        objects.append(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.join()
    o = bpy.context.object
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for kind, values in (("REMESH", {"mode": "VOXEL", "voxel_size": 0.055}), ("SMOOTH", {"factor": 0.5, "iterations": 22})):
        k = o.modifiers.new(kind, kind)
        for key, value in values.items():
            setattr(k, key, value)
        bpy.ops.object.modifier_apply(modifier=k.name)
    verts, crease, tone = [], [], []
    for v in o.data.vertices:
        p = v.co.copy()
        wander = noise.noise_vector(p * 0.5) * 0.7 + noise.noise_vector(p * 1.6) * 0.16
        push, crack, shade = 0.10 * noise.noise(p * 0.8), 0.0, 0.5
        for scale, tall, tilt, wide, deep in ((0.62, 0.40, 0.34, 0.030, 0.13), (1.45, 0.42, 0.150, 0.034, 0.050), (3.6, 0.5, 0.048, 0.05, 0.012)):
            q = (p + wander) * scale
            q.z *= tall
            d, at = noise.voronoi(q)
            face = noise.cell_vector(at[0] * 7.3) * 2 - Vector((1, 1, 1))  # each piece has a flat face of its own
            gap = d[1] - d[0]
            push += tilt * max(-0.55, min(0.55, face.dot(q - at[0]) + 0.4 * face.x))
            line = math.exp(-(gap / wide) ** 2) * max(0.0, min(1.0, 0.75 + 1.6 * noise.noise(p * 0.9 + Vector((scale, 0, 7)))))
            push -= deep * line
            crack = max(crack, line * (1.0 if scale < 1 else 0.8 if scale < 3 else 0.35))
            shade += 0.28 * face.y
        push += 0.030 * noise.noise(p * 4.5) + 0.014 * noise.noise(p * 11)
        push *= max(0.35, min(1.0, 0.25 + p.z / 2.6))  # the low rocks are small
        out = v.normal.copy()
        out.z *= 0.5  # outwards more than upwards, so that the hump stays round
        p += out * push
        # room for the wheel, and for the opening of the arch
        w = p - C
        ahead, off = w.dot(U), math.hypot(w.dot(V), w.z)
        if off < 3.5 and p.z > 1.95 and ahead > -0.72 - 0.06 * noise.noise(p * 3):
            p -= U * (ahead + 0.72 + 0.06 * noise.noise(p * 3)) * min(1.0, (3.5 - off) / 0.25, (p.z - 1.95) / 0.2)
        w = p - G
        if abs(w.dot(V)) < 1.42 and p.z < 2.85 and w.dot(U) > -0.18:
            p -= U * (w.dot(U) + 0.18)
        verts.append(p)
        crease.append(min(1.0, crack))
        tone.append(max(0.0, min(1.0, shade)))
    faces = [tuple(f.vertices) for f in o.data.polygons if any(verts[i].z > 0 for i in f.vertices)]  # no underside
    bpy.data.objects.remove(o)
    keep = {i: k for k, i in enumerate(sorted({i for f in faces for i in f}))}
    Y.mesh("rock", [verts[i] for i in keep], [tuple(keep[i] for i in f) for f in faces], "crag", crease=[crease[i] for i in keep], tone=[tone[i] for i in keep])


def wheel():
    face = Y.axis(C, C + U)  # its z looks out of the wheel
    rust = lambda k: lambda v: k + 0.25 * noise.noise(v * 1.6)  # noqa: E731
    T.PART = "axle"  # [14]
    Y.turned("axle", [(0.80, -3.2), (0.80, -0.95), (0.90, -0.93), (0.92, -0.88), (0.92, -0.62), (0.90, -0.57), (0.80, -0.55)], "dome iron", face, 0.012, 128, rust=rust(0.35))
    T.PART = "hub"  # [16]
    Y.turned("hub", [(0.70, -0.60), (0.86, -0.58), (0.86, 0.36), (0.93, 0.38), (0.95, 0.42), (0.95, 0.62), (0.92, 0.66), (0.62, 0.68), (0.56, 0.72), (0.51, 0.70), (0.50, 0.64), (0.50, -0.1)],
             "rusty", face, 0.010, 128, rust=rust(1.25))
    Y.turned("hole", [(0.52, 0.02), (0.0, 0.02)], "black", face, 0, 48)
    out = face.to_3x3()
    Y.rivets([(face @ T.around(math.tau * i / 12, 0.78, 0.665), out @ UP) for i in range(12)], 0.055, "iron", 5, 16)
    T.PART = "paddles"  # [15] two boards each, broad side across the way of turning
    for i in range(12):
        a = math.tau * (i + 0.5) / 12 + random.uniform(-0.02, 0.02)
        d = V * math.cos(a) + UP * math.sin(a)
        last = 0.0
        for s, w in ((-1, random.uniform(0.44, 0.50)), (1, 0)):
            w = w or 0.95 - last
            last = w
            at = -0.475 + w / 2 if s < 0 else 0.475 - w / 2
            tip = 3.07 + random.uniform(-0.02, 0.02)
            beam(C + d * 0.80 + U * at * 0.94, C + d * tip + U * at, w - 0.012, 0.115 + 0.012 * s, U, 1.0, "plank", 0.005)
    T.PART = "hoop"  # [17]
    round_bar("iron", [C + U * 0.60 + (V * math.cos(math.tau * i / 96) + UP * math.sin(math.tau * i / 96)) * 1.5 for i in range(96)], 0.105, 16, True, 0.45)


def table():
    T.PART = "table"  # [18] planks along the table, a slot for the paddles in the middle
    for k, (u, w) in enumerate(((-0.37, 0.32), (-0.70, 0.33), (-1.03, 0.32), (-1.31, 0.23))):
        for s in (-1, 1):
            beam(F + s * 1.74 * V + u * U + 2.50 * UP, F + s * (3.18 + random.uniform(-0.05, 0.05)) * V + u * U + 2.50 * UP, w - 0.012, 0.13, U, 1.0, "plank")
    for t in (-2.85, -1.84, 1.84, 2.85):  # ties that carry the planks
        beam(F + t * V - 1.45 * U + 2.33 * UP, F + t * V + 0.05 * U + 2.33 * UP, 0.24, 0.20, V)
    T.PART = "table-beams"  # [19, 20]
    beam(F - 3.25 * V - 1.56 * U + 2.52 * UP, F + 3.2 * V - 1.56 * U + 2.52 * UP, 0.30, 0.44, U)
    beam(F - 3.25 * V + 2.55 * UP, F + 3.25 * V + 2.55 * UP, 0.36, 0.56, U)
    bolts([(F + t * V + 0.175 * U + 2.56 * UP, U) for t in (-2.75, 0.1, 2.75)])
    T.PART = "table-legs"  # [21]
    for t in (-1, 1):
        beam(F + t * 3.13 * V + 0.12 * U - 0.05 * UP, F + t * 2.72 * V - 0.03 * U + 2.30 * UP, 0.86, 0.70, V, 0.84, rough=0.014)
    beam(F + 0.1 * V - 0.02 * U - 0.05 * UP, F + 0.1 * V - 0.02 * U + 2.30 * UP, 0.36, 0.34, V)


def arch():
    """[23, 24] Seven rough blocks: a tall one at each side and five in the round."""
    T.PART = "arch"
    for s in (-1, 1):
        o = Y.brick("gate stone", (0.50, 0.78, 1.40), Y.basis(G + s * 1.20 * V + 0.70 * UP, V, UP), 0.028, 0.97)
        o.data.update()
    for i in range(5):
        a = math.pi * (i + 0.5) / 5
        out = V * math.cos(a) + UP * math.sin(a)
        side = UP * math.cos(a) - V * math.sin(a)
        k = random.uniform(0.96, 1.06)
        # wedge: wider outside than inside, so that no gap opens between the blocks
        o = Y.brick("gate stone", (0.86, 0.78 * random.uniform(0.95, 1.05), 0.47 * k), Y.basis(G + out * 1.21 + 1.42 * UP, -side, out), 0.034, 1.40)
    T.PART = "grate"
    top = lambda t: 1.42 + math.sqrt(max(0.0, 1.05 ** 2 - t * t))  # noqa: E731
    edge = [(-1.05, 0.0)] + [(-1.05 * math.cos(math.pi * i / 24), 1.42 + 1.05 * math.sin(math.pi * i / 24)) for i in range(25)] + [(1.05, 0.0)]
    m = Y.basis(G - 0.16 * U, V, UP)
    Y.plate("black", edge, 0.02, m, 0)
    for i in range(5):
        t = -0.76 + i * 0.38
        beam(G + V * t + 0.10 * U, G + V * t + 0.10 * U + top(t) * UP, 0.125, 0.10, V, 1.0, "iron", 0.004)
    for z in (0.35, 0.80, 1.25, 1.70, 2.12):
        w = 1.05 if z < 1.42 else math.sqrt(1.05 ** 2 - (z - 1.42) ** 2)
        beam(G - V * w + z * UP + 0.17 * U, G + V * w + z * UP + 0.17 * U, 0.125, 0.09, UP, 1.0, "iron", 0.004)
    Y.rivets([(G + V * (-0.76 + i * 0.38) + z * UP + 0.212 * U, U) for i in range(5) for z in (0.35, 0.80, 1.25, 1.70, 2.12) if z < top(-0.76 + i * 0.38) - 0.15], 0.036)


def saw():
    T.PART = "saw-blade"  # [1] one plate, its teeth cut out of it, all slanted the same way
    teeth, per = 20, 18
    n = teeth * per
    radii = [0.0, 0.30, 0.7, 1.1, 1.45, 1.75, 1.93]
    half = 0.062

    def outer(i):
        f = (i % per) / per
        return 1.97 + 0.50 * ((f / 0.80) ** 1.25 if f <= 0.80 else 1 - (f - 0.80) / 0.20)

    verts, rust = [], []
    for s in (-1, 1):
        for j in range(len(radii) + 5):
            for i in range(n):
                k = (j - len(radii) + 1) / 5
                r = radii[j] if j < len(radii) else 1.93 + (outer(i) - 1.93) * k
                a = math.tau * i / n + (0.055 * k * k if j >= len(radii) else 0)
                thick = half if j < len(radii) else half * (1 - 0.72 * k * ((outer(i) - 1.97) / 0.50))
                p = B + (U * math.cos(a) + UP * math.sin(a)) * r + V * s * thick
                verts.append(p + V * 0.012 * noise.noise(p * 0.8))
                rust.append(0.35 + 0.75 * math.cos(a) * r / 2 + 0.5 * noise.noise(p * 1.1))
    rows, faces = len(radii) + 5, []
    for q in (0, 1):
        for j in range(rows - 1):
            for i in range(n):
                f = (q * rows * n + j * n + i, q * rows * n + j * n + (i + 1) % n, q * rows * n + (j + 1) * n + (i + 1) % n, q * rows * n + (j + 1) * n + i)
                faces.append(f[::-1] if q else f)
    last = (rows - 1) * n
    faces += [(last + i, last + (i + 1) % n, rows * n + last + (i + 1) % n, rows * n + last + i) for i in range(n)]
    o = Y.mesh("blade", verts, faces, "rusty", rust=rust, edge=[1.0] * len(verts))
    o.data.set_sharp_from_angle(angle=math.radians(28))
    T.PART = "saw-shaft"  # [5]
    m = Y.axis(B - 2.9 * V, B)
    Y.turned("shaft", [(0.33, 0), (0.33, 2.52), (0.44, 2.54), (0.46, 2.58), (0.46, 2.80), (0.42, 2.85), (0.0, 2.86)], "rusty", m, 0.012, 72, rust=lambda v: 1.25)
    m = Y.axis(B + 0.05 * V, B + V)
    Y.turned("nut", [(0.46, 0), (0.46, 0.06), (0.42, 0.10), (0.20, 0.10), (0.18, 0.13), (0.18, 0.20), (0.0, 0.21)], "rusty", m, 0.006, 48, rust=lambda v: 1.0)
    T.PART = "saw-frame"  # [2] the blade turns in the slot, closed at the front end
    for s in (-1, 1):
        q = E + s * 0.46 * V
        beam(q - 3.98 * U + 4.12 * UP, q + 0.42 * U + 4.12 * UP, 0.42, 0.52, V)
    beam(E - 0.80 * V + 0.02 * U + 4.40 * UP, E + 0.80 * V + 0.02 * U + 4.40 * UP, 0.42, 0.30, U)
    T.PART = "saw-legs"  # [3]
    for back, lean in ((0.0, 0.42), (-3.48, -0.20)):
        for s in (-1, 1):
            beam(E + s * 0.66 * V + (back + lean) * U - 0.05 * UP, E + s * 0.45 * V + back * U + 3.88 * UP, 0.56, 0.62, V, 0.88, rough=0.013)
    T.PART = "saw-bolts"
    bolts([(E + s * 0.665 * V + back * U + 4.13 * UP, s * V) for back in (0.0, -3.48) for s in (-1, 1)])
    bolts([(E + s * 0.46 * V + 0.415 * U + 4.12 * UP, U) for s in (-1, 1)], 0.10)


def build():
    random.seed(418)
    furnace()
    rock()
    wheel()
    table()
    arch()
    saw()
    for o in bpy.data.objects:  # nothing below the ground
        if o.type == "MESH":
            for v in o.data.vertices:
                v.co.z = max(v.co.z, 0.0)


def touching():
    """Points of still parts inside the space that the wheel and the blade sweep when they turn."""
    found = {}
    for o in bpy.data.objects:
        part = o.get("part")
        if o.type != "MESH" or part in ("axle", "hub", "paddles", "hoop", "saw-blade", "saw-shaft"):
            continue
        for v in o.data.vertices:
            w, b = v.co - C, v.co - B
            for name, along, off, half, reach in (("wheel", w.dot(U), math.hypot(w.dot(V), w.z), 0.48, 3.10), ("blade", b.dot(V), math.hypot(b.dot(U), b.z), 0.08, 2.48)):
                if abs(along) < half and off < reach:
                    found[name, part] = found.get((name, part), 0) + 1
    return found


if __name__ == "__main__":
    build()
    print("size on the ground", [(round(min(q), 2), round(max(q), 2)) for q in zip(*[v.co.xy for o in bpy.data.objects if o.type == "MESH" for v in o.data.vertices if v.co.z < 0.1])])
    print("size touching", touching())
    points = [v.co for o in bpy.data.objects if o.type == "MESH" for v in o.data.vertices]
    print("size", [(round(min(p[i] for p in points), 2), round(max(p[i] for p in points), 2)) for i in range(3)])
    s, bg, sun, so, cam, co = T.studio(max(16, int(64 * K)))

    def shot(name, pitch, back, target, dist, size):
        p, side = math.radians(pitch), 1 if back else -1
        co.location = Vector(target) + Vector((0, side * dist * math.cos(p), dist * math.sin(p)))
        co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
        s.render.resolution_x, s.render.resolution_y = (int(x * K) for x in size)
        s.render.filepath = f"{OUT}/{name}.png"
        bpy.ops.render.render(write_still=True)

    for view in VIEWS.split(","):  # light of the Armory, cameras of ../scale/blockout.py
        if view == "game":
            sys.path.insert(0, str(ARMORY.parents[1] / "solid"))
            import field
            smith = Path(MEDIA) / "art/dwarves/dwarven-smith/animation"
            clip = {k: smith / v for k, v in {"walk": "walk/v001/Walk.glb", "idle": "idle/v001/Idle.glb", "look": "idle-inspect/v001/IdleInspect.glb",
                                              "hit": "attack/v001/Attack.glb", "jog": "jog/v001/Jog.glb"}.items()}
            field.battlefield((8.0, 11.0), (4.4, -0.2), (15.0, -9.5))
            field.dwarves(MEDIA, SPOTS, [(clip[k], at) for k, at in (("hit", .25), ("walk", .1), ("look", .5), ("walk", .6), ("hit", .45), ("jog", .3), ("walk", .35), ("idle", .4))],
                          (2.4, 1.3, 2.6, -2.3, -1.9, 1.7, 1.2, -1.6))
            s.render.film_transparent = False
            bg.inputs["Strength"].default_value, sun.energy, sun.angle = 0.80, 2.6, math.radians(9)
            so.rotation_euler = (math.radians(46), 0, math.radians(-42))
            cam.type, cam.angle = "PERSP", math.radians(54)
            shot("game", 38, False, (0, 4.2, 0), 20.0 / math.tan(math.radians(27)), (2048, 1152))
        else:
            bg.inputs["Strength"].default_value, sun.energy = 0.95, 2.3
            so.rotation_euler = (math.radians(48), 0, math.radians(-28) + (math.pi if view == "back" else 0))
            cam.type, cam.ortho_scale = "ORTHO", 17.0
            shot(view, 0 if view == "front" else 38, view == "back", (0, 0, 3.6), 60, (1280, 1280))
