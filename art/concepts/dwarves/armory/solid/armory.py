"""The three options of the Dwarf Armory as solids in real materials (T362).

    blender -b --factory-startup -t 8 -P armory.py -- <a|b|c> <views: front,high,back,game> <out_dir> <warlords-media> [scale 0..1]

Codex and Antigravity had no image quota, so the options are modelled and rendered, as the
final concept of the Tower was (T340). Numbers in brackets are the parts of wbc2-details.md;
sizes and cameras are those of scale/blockout.py. Metres, front -Y, ground at 0.
Clay, iron, copper, oak and blue paint come from tower-dwarf/character/tower.py.
"""
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector, noise

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "tower-dwarf/character")]
import tower as T  # noqa: E402

KIND, VIEWS, OUT, MEDIA, *rest = sys.argv[sys.argv.index("--") + 1:]
K = float(rest[0]) if rest else 1.0
A, B, C = (KIND == k for k in "abc")
UP = Vector((0, 0, 1))
FACES, CORNERS = (0, 90, 180, 270), (45, 135, 225, 315)
random.seed(362)
LAST = None
_mesh = T.mesh


def mesh(*args, **attributes):
    global LAST
    LAST = _mesh(*args, **attributes)
    return LAST


T.mesh = mesh  # T.block builds through it, so its object is at hand
SEED = lambda: Vector([random.uniform(0, 90) for _ in range(3)])  # noqa: E731


# ---------------------------------------------------------------- materials
def over(mat, kind, colour, factor=1.0):
    """Lay a colour over a finished material; factor is a number or the name of an attribute."""
    t = mat.node_tree
    bsdf = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    old = bsdf.inputs["Base Color"].links[0].from_socket
    n = t.nodes.new("ShaderNodeMixRGB")
    n.blend_type = kind
    if isinstance(factor, str):
        a = t.nodes.new("ShaderNodeAttribute")
        a.attribute_name = factor
        t.links.new(a.outputs["Fac"], n.inputs[0])
    else:
        n.inputs[0].default_value = factor
    t.links.new(old, n.inputs[1])
    n.inputs[2].default_value = (*colour, 1)
    t.links.new(n.outputs[0], bsdf.inputs["Base Color"])
    return mat


def stone(name, dark, light, moss=0.0, blue=False):
    """Hewn stone, a tone of its own for each block; `blue`: painted, bare where it is rubbed."""
    g = T.Graph(name)
    p, tone = g.attr("position").outputs["Vector"], g.attr("tone").outputs["Fac"]
    z = g.attr("position").outputs["Vector"]
    split = g.nodes.new("ShaderNodeSeparateXYZ")
    g.links.new(z, split.inputs[0])
    z = split.outputs[2]
    big, fine, grain = g.noise(p, 1.3, 5), g.noise(p, 11, 7, 0.68), g.noise(p, 60, 4, 0.7)
    c = g.mix(g.step(g.math("ADD", g.math("MULTIPLY", tone, 0.55), g.math("MULTIPLY", fine, 0.6)), 0.25, 0.85), dark, light)
    c = g.mix(g.math("MULTIPLY", g.step(big, 0.5, 0.72), 0.35), c, tuple(v * 0.55 for v in dark))
    c = g.mix(g.math("MULTIPLY", g.step(grain, 0.58, 0.72), 0.30), c, tuple(min(1, v * 1.35) for v in light))
    c = g.mix(g.math("MULTIPLY", g.step(grain, 0.42, 0.30), 0.45), c, tuple(v * 0.4 for v in dark))
    if blue:
        coat = g.mix(g.step(big, 0.35, 0.65), (0.020, 0.070, 0.215), (0.038, 0.118, 0.325))
        coat = g.mix(g.math("MULTIPLY", g.step(fine, 0.5, 0.7), 0.35), coat, (0.014, 0.042, 0.120))
        c = g.mix(g.step(g.math("ADD", fine, g.math("MULTIPLY", grain, 0.25)), 0.735, 0.765), coat, c)
    damp = g.math("ADD", z, g.math("MULTIPLY", g.math("SUBTRACT", g.noise(p, 1.8, 5), 0.5), 1.4))
    c = g.mix(g.math("MULTIPLY", g.step(damp, 0.9, 0.0), 0.65), c, (0.055, 0.045, 0.030))
    if moss:
        c = g.mix(g.math("MULTIPLY", g.math("MULTIPLY", g.step(damp, 1.9, 0.3), g.step(fine, 0.44, 0.60)), moss), c, (0.070, 0.082, 0.030))
    c = g.mix(g.step(g.crevice(0.16), 0.72, 0.12), c, g.mix(0.8, c, (0.020, 0.015, 0.010)))
    return g.finish(c, 0.92, g.math("ADD", fine, g.math("MULTIPLY", grain, 0.4)), 0.035)


def bone():
    g = T.Graph("bone")
    p = g.attr("position").outputs["Vector"]
    c = g.mix(g.step(g.noise(p, 14, 5), 0.35, 0.7), (0.36, 0.28, 0.17), (0.58, 0.49, 0.34))
    c = g.mix(g.step(g.crevice(0.07), 0.8, 0.2), c, (0.10, 0.07, 0.04))
    return g.finish(c, 0.7, g.noise(p, 40, 4), 0.004)


def cloth():
    g = T.Graph("cloth")
    p = g.attr("position").outputs["Vector"]
    weave, stain = g.noise(p, 70, 3), g.noise(p, 2.2, 6, 0.65)
    c = g.mix(g.step(weave, 0.35, 0.65), (0.024, 0.078, 0.230), (0.040, 0.122, 0.330))
    c = g.mix(g.math("MULTIPLY", g.step(stain, 0.48, 0.72), 0.55), c, (0.020, 0.035, 0.070))
    return g.finish(c, 0.95, weave, 0.006)


GREY, WARM, PALE = ((0.140, 0.116, 0.086), (0.345, 0.292, 0.222)), ((0.150, 0.094, 0.052), (0.370, 0.250, 0.150)), ((0.36, 0.29, 0.20), (0.62, 0.52, 0.385))
M = T.M
M["wall"] = over(over(T.clay(), "MULTIPLY", (1.17, 1.10, 0.98) if A else (0.98, 1.02, 1.08)), "MIX", (0.050, 0.026, 0.012), "crease")
M["smooth"] = over(T.clay(), "MULTIPLY", (0.86, 0.79, 0.72) if A else (0.74, 0.74, 0.77))
M["foot"] = over(T.clay(), "MULTIPLY", (1.48, 1.40, 1.26))
M["panel"] = over(over(T.clay(), "MULTIPLY", (1.48, 1.40, 1.26)), "MIX", (0.050, 0.026, 0.012), "crease")
M["sand"] = stone("sand", (0.30, 0.185, 0.095), (0.60, 0.400, 0.225))
M["granite"] = stone("granite", *GREY, moss=0.55)
M["warm"] = stone("warm", *WARM)
M["rough"] = stone("rough", tuple(v * 1.15 for v in WARM[0]), tuple(v * 1.15 for v in WARM[1]), moss=0.45)
M["pale"] = stone("pale", *PALE)
M["bluestone"] = stone("bluestone", *PALE, blue=True)
M["mortar"] = stone("mortar", (0.050, 0.038, 0.026), (0.105, 0.080, 0.055))
M["door"] = over(T.wood("door", False), "MULTIPLY", (0.62, 0.60, 0.60))
M["bone"], M["cloth"] = bone(), cloth()


# ---------------------------------------------------------------- shapes
def turned(name, profile, mat, m=Matrix(), wobble=0.028, seg=256, shape=None, push=None, streak=None, **more):
    """Profile of (radius, z) turned round the axis of `m`. shape(a): factor of the radius;
    push(a, z, v): (metres outwards, crease 0..1); streak: height from which rain runs down."""
    verts, uv, crease = [], [], []
    seed = SEED()
    for r, z in profile:
        for i in range(seg + 1):
            a = 2 * math.pi * i / seg - math.pi
            q = r * (shape(a) if shape else 1)
            v = T.around(a, q, z)
            f = v + seed
            k = wobble * (noise.noise(f * 0.9) + 0.45 * noise.noise(f * 2.7)) if i not in (0, seg) else 0
            deep = 0.0
            if push:
                more_, deep = push(a, z, v)
                k += more_
            verts.append(m @ T.around(a, q + k * min(1, r * 4), z))
            uv.append((a * max(profile[0][0], 0.5) + seed.x, z, 0.0))
            crease.append(deep)
    n = seg + 1
    faces = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(profile) - 1) for i in range(seg)]
    below = [max(streak - v.z, 0.0) if streak else 99.0 for v in verts]
    tone = random.random()
    o = mesh(name, verts, faces, mat, metres=uv, height=[v.z for v in verts], below=below, crease=crease, tone=[tone] * len(verts),
             **{k: [f(v) for v in verts] for k, f in more.items()})
    o.data.set_sharp_from_angle(angle=math.radians(50))
    return o


def line(r0, r1, z0, z1, n):
    return [(r0 + (r1 - r0) * i / n, z0 + (z1 - z0) * i / n) for i in range(n + 1)]


def axis(p, q):
    """Matrix with its z from p to q and its -y kept to the front."""
    return Matrix.Translation(p) @ UP.rotation_difference((q - p).normalized()).to_matrix().to_4x4()


def octagon(a):
    s = math.pi / 4
    return math.cos(s / 2) / math.cos((a + s / 2) % s - s / 2)


def masonry(mat, radius, z0, z1, course, length, m=Matrix(), shape=None, span=(-math.pi, math.pi), swell=0.035, rough=0.030, gap=0.012, uneven=0.25):
    """Separate stones in courses on a turned surface, over dark mortar."""
    n = max(1, round((z1 - z0) / course))
    cuts = [z0] + [z0 + (z1 - z0) * (j + random.uniform(-uneven, uneven) * 0.5) / n for j in range(1, n)] + [z1]
    verts, faces, tone = [], [], []
    whole = span[1] - span[0] > 6.2
    U = (0.0, 0.0, 0.05, 0.25, 0.5, 0.75, 0.95, 1.0, 1.0)
    V = (0.0, 0.0, 0.08, 0.5, 0.92, 1.0, 1.0)
    for z, top in zip(cuts, cuts[1:]):
        r = radius((z + top) / 2)
        count = max(3 if whole else 1, round((span[1] - span[0]) * r / length))
        ends = [(i + (random.uniform(-uneven, uneven) if whole or 0 < i < count else 0)) / count for i in range(count)]
        ends.append(ends[0] + 1 if whole else 1.0)
        turn = random.random() / count if whole else 0
        for e0, e1 in zip(ends, ends[1:]):
            a0, a1 = (span[0] + (span[1] - span[0]) * (e + turn) for e in (e0, e1))
            da, dz, seed, base = gap / r, gap, SEED(), len(verts)
            lift, shade = random.uniform(-0.3, 1) * swell, random.random()
            for j, v in enumerate(V):
                for i, u in enumerate(U):
                    a, h = a0 + da + (a1 - a0 - 2 * da) * u, z + dz + (top - z - 2 * dz) * v
                    outer = i in (0, len(U) - 1) or j in (0, len(V) - 1)
                    rim = i in (1, len(U) - 2) or j in (1, len(V) - 2)
                    q = T.around(a, radius(h) * (shape(a) if shape else 1), h)
                    k = noise.noise(q * 2.6 + seed) + 0.5 * noise.noise(q * 7 + seed)
                    d = -0.07 if outer else lift + rough * k + (-0.020 if rim else 0.012)
                    if not outer and rim:
                        h += 0.35 * gap * noise.noise(q * 6 + seed)
                    verts.append(m @ T.around(a, (radius(h) if z0 <= h <= z1 else radius((z + top) / 2)) * (shape(a) if shape else 1) + d, h))
                    tone.append(shade)
            w = len(U)
            faces += [(base + j * w + i, base + j * w + i + 1, base + (j + 1) * w + i + 1, base + (j + 1) * w + i) for j in range(len(V) - 1) for i in range(w - 1)]
    o = mesh("stones", verts, faces, mat, tone=tone, height=[v.z for v in verts])
    o.data.set_sharp_from_angle(angle=math.radians(48))
    inner = turned("mortar", [(radius(z) - 0.03, z) for z in (z0 + (z1 - z0) * i / 12 for i in range(13))], "mortar", m, 0, 128, shape) if whole else None
    return o, inner


def brick(mat, size, m, rough=0.012, narrow=1.0, tone=None):
    """One hewn block: size x (across), y (depth, front -y), z, set in place by m."""
    T.block(0, Vector(), size, 0, mat, rough, 0, random.random() if tone is None else tone, narrow)
    LAST.data.transform(m)
    for key, value in (("rust", 0.35), ("edge", 1.0), ("height", 3.0), ("below", 99.0)):
        a = LAST.data.attributes.new(key, "FLOAT", "POINT")
        a.data.foreach_set("value", [value] * len(LAST.data.vertices))
    return LAST


def basis(at, right, up):
    """Local x = right, z = up, front (-y) looks at the viewer."""
    right, up = right.normalized(), up.normalized()
    return Matrix.Translation(at) @ Matrix((right, up.cross(right), up)).transposed().to_4x4()


def bar(mat, a, b, w, t, right=Vector((1, 0, 0)), rough=0.006):
    a, b = Vector(a), Vector(b)
    up = b - a
    side = (right - up * right.dot(up) / up.length_squared)
    return brick(mat, (w, t, up.length), basis((a + b) / 2, side, up), rough)


def rod(mat, a, b, r0, r1=None, seg=12):
    a, b = Vector(a), Vector(b)
    r1 = r0 if r1 is None else r1
    m, h = axis(a, b), (b - a).length
    n = max(1, int(h / 0.15))
    verts = [m @ T.around(2 * math.pi * k / seg, r0 + (r1 - r0) * j / n, h * j / n) for j in range(n + 1) for k in range(seg)]
    faces = [(j * seg + k, j * seg + (k + 1) % seg, (j + 1) * seg + (k + 1) % seg, (j + 1) * seg + k) for j in range(n) for k in range(seg)]
    faces += [tuple(reversed(range(seg))), tuple(n * seg + k for k in range(seg))]
    seed = SEED()
    grain = [m.inverted() @ v + seed for v in verts]
    o = mesh("rod", verts, faces, mat, grain=grain, tone=[random.random()] * len(verts), up=[0.4] * len(verts), rust=[0.35] * len(verts))
    o.data.set_sharp_from_angle(angle=math.radians(50))
    return o


def plate(mat, outline, thick, m, bevel=0.008):
    """A flat plate in local x, z; its face to local -y."""
    n = len(outline)
    verts = [m @ Vector((x, y, z)) for y in (-thick / 2, thick / 2) for x, z in outline]
    faces = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    o = mesh("plate", verts, faces, mat, False, rust=[0.3] * (2 * n), edge=[1.0] * (2 * n), tone=[0.5] * (2 * n), grain=verts, up=[0.3] * (2 * n))
    if bevel:
        b = o.modifiers.new("soft", "BEVEL")
        b.width, b.segments = bevel, 2
    return o


def rivets(spots, r=0.05, mat="iron", rows=4, n=12):
    verts, faces = [], []
    for at, out in spots:
        m, base = axis(Vector(at), Vector(at) + Vector(out)), len(verts)
        for j in range(rows + 1):
            t = math.pi / 2 * j / rows
            verts += [m @ T.around(2 * math.pi * k / n, r * math.cos(t), r * 0.65 * math.sin(t) - 0.004) for k in range(n)]
        faces += [(base + j * n + k, base + j * n + (k + 1) % n, base + (j + 1) * n + (k + 1) % n, base + (j + 1) * n + k) for j in range(rows) for k in range(n)]
    return mesh("rivets", verts, faces, mat, rust=[0.45] * len(verts), edge=[1.0] * len(verts))


def strap(path, normals, w, t, mat="iron", closed=False, chamfer=0.25):
    """A flat iron strap along points, thickness t along the normals."""
    n, verts, faces = len(path), [], []
    section = ((-0.5, -0.4), (-0.5, 0.55), (-0.5 + chamfer, 1), (0.5 - chamfer, 1), (0.5, 0.55), (0.5, -0.4))
    for i, (p, out) in enumerate(zip(path, normals)):
        a, b = (path[i - 1], path[(i + 1) % n]) if closed else (path[max(i - 1, 0)], path[min(i + 1, n - 1)])
        side = (b - a).cross(out).normalized()
        verts += [p + side * x * w + out * y * t for x, y in section]
    k = len(section)
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        faces += [(i * k + q, i * k + q + 1, j * k + q + 1, j * k + q) for q in range(k - 1)]
    if not closed:
        faces += [tuple(range(k)), tuple(reversed(range((n - 1) * k, n * k)))]
    o = mesh("strap", verts, faces, mat, rust=[0.42] * len(verts), edge=[1.0] * len(verts))
    o.data.set_sharp_from_angle(angle=math.radians(28))
    return o


# ---------------------------------------------------------------- parts
def dome(m, r, high, big=False):
    """[1, 4, 9] Iron half ball: bare (a), riveted plates (b), ribbed helmet (c)."""
    n = 80 if big else 40
    base = 0.10 * r
    at = lambda a, t: T.around(a, r * math.cos(t), base + r * high * math.sin(t))  # noqa: E731
    out = lambda a, t: (m.to_3x3() @ T.around(a, math.cos(t) * high, math.sin(t))).normalized()  # noqa: E731
    spot = Vector((-0.12, -0.80, 0.62)).normalized()

    def rust(v):
        d = ((m.inverted() @ v) - Vector((0, 0, base))).normalized()
        return (max(0.0, 1 - (d - spot).length / 0.62) * (0.95 if A else 0.5) + (0.30 if A else 0.42) * max(0.0, 1 - d.z / 0.16))

    profile = [(r - 0.05, 0), (r, 0.0), (r, base)] + [(r * math.cos(math.pi / 2 * i / n), base + r * high * math.sin(math.pi / 2 * i / n)) for i in range(1, n + 1)]
    flat = None
    if C:  # eight (or four) forged segments, a little flat between the ribs
        k = 8 if big else 4
        flat = lambda a: 1 - 0.022 * math.sin((a % (2 * math.pi / k)) / (2 * math.pi / k) * math.pi)  # noqa: E731
    turned("dome", profile, "iron", m, 0.006 if A else 0.012, 256 if big else 128, flat, rust=rust)
    if A:
        return
    if B:  # courses of plates with staggered seams
        rows = ((0.0, 0.42, 16), (0.42, 0.82, 12), (0.82, 1.20, 8)) if big else ((0.0, 0.62, 8), (0.62, 1.12, 6))
        w, thick, size = (0.15, 0.026, 0.032) if big else (0.085, 0.020, 0.020)
        for row, (t0, t1, count) in enumerate(rows):
            for q in range(count):
                a = 2 * math.pi * (q + 0.5 * (row % 2)) / count
                ts = [t0 + (t1 - t0) * i / 14 for i in range(15)]
                strap([m @ at(a, t) for t in ts], [out(a, t) for t in ts], w, thick, chamfer=0.08)
                rivets([(m @ at(a + s * w * 0.27 / (r * math.cos(t)), t) + out(a, t) * thick, out(a, t)) for t in ts[1::2] for s in (-1, 1)], size)
            ring = [2 * math.pi * i / 128 for i in range(128)]
            strap([m @ at(a, t1) for a in ring], [out(a, t1) for a in ring], w * 1.1, thick * 1.5, closed=True, chamfer=0.08)
            k = max(16, int(2 * math.pi * r * math.cos(t1) / 0.32))
            rivets([(m @ at(2 * math.pi * i / k, t1) + out(2 * math.pi * i / k, t1) * thick * 1.5, out(2 * math.pi * i / k, t1)) for i in range(k)], size)
    if C:
        count, w, thick = (8, 0.42, 0.13) if big else (4, 0.20, 0.07)
        for q in range(count):
            a = 2 * math.pi * (q + (0.5 if big else 0)) / count
            ts = [1.45 * i / 30 for i in range(31)]
            strap([m @ at(a, t) for t in ts], [out(a, t) for t in ts], w, thick)
            rivets([(m @ at(a, t) + out(a, t) * thick, out(a, t)) for t in ts[2::4]], 0.055 if big else 0.032)
        turned("boss", [(0.62 * r / 3.06, 0), (0.60 * r / 3.06, 0.10 * r / 3.06), (0.0, 0.17 * r / 3.06)], "iron", m @ Matrix.Translation((0, 0, base + r * high - 0.02 * r)), 0, 48, rust=lambda v: 0.4)
        ring = [2 * math.pi * i / 128 for i in range(128)]
        strap([m @ at(a, 0.03) for a in ring], [out(a, 0.0) for a in ring], w, thick * 1.1, closed=True)
        k = 40 if big else 16
        rivets([(m @ at(2 * math.pi * i / k, 0.03) + out(2 * math.pi * i / k, 0) * thick * 1.1, out(2 * math.pi * i / k, 0)) for i in range(k)], 0.055 if big else 0.032)


def window(p, out, curve, h, w, up=UP):
    """[6, 8, 11] Almond: thick copper frame round a black slot, bent to the wall."""
    out = out.normalized()
    right = up.cross(out).normalized()
    up = out.cross(right).normalized()
    on = lambda x, y, d: p + right * x + up * y + out * (d - x * x / 2 / curve)  # noqa: E731
    n, prof, high, verts, tall = 64, 8, 0.10, [], 0.62
    for i in range(n):
        (x0, y0), (x1, y1) = T.almond(i / n, w, h), T.almond(i / n, w * 0.42, h * tall)
        for j in range(prof + 1):
            s = j / prof
            if C:  # two forged plates with a sharp ridge
                bump = -0.05 if j == 0 else high * (1.15 * s * 2 if s < 0.5 else 1.15 - (2 * s - 1) * 0.9)
            else:
                bump = -0.05 if j == 0 else high * math.sin(math.pi * s) ** 0.6 if s < 0.5 else high - 0.065 * (2 * s - 1) ** 3
            x, y = x0 + (x1 - x0) * s, y0 + (y1 - y0) * s
            verts.append(on(x, y, bump + 0.010 * noise.noise((p + Vector((x, y, 0))) * 8)))
    k = prof + 1
    mesh("frame", verts, [(i * k + j, i * k + j + 1, (i + 1) % n * k + j + 1, (i + 1) % n * k + j) for i in range(n) for j in range(prof)], "copper")
    hole = [on(0, 0, 0.034)] + [on(*T.almond(i / n, w * 0.5, h * 0.70), 0.034) for i in range(n)]
    mesh("slot", hole, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], "black", False)


def layers(a, z, v):
    """[7] Wavy, broken, nearly level layers with deep creases."""
    s = z * 3.3 + 1.5 * noise.noise(v * 0.42) + 0.55 * noise.noise(v * 1.5 + Vector((9, 9, 9)))
    f = s % 1.0
    round_ = math.sin(math.pi * f) ** 0.42
    there = min(1.0, max(0.12, 0.62 + 1.5 * noise.noise(Vector((v.x * 0.9, v.y * 0.9, z * 1.5 + 40)))))
    chip = 0.018 * noise.noise(Vector((v.x * 3.2, v.y * 3.2, z * 9)))
    return 0.085 * (round_ - 0.75) * there + chip, min(1.0, (1 - round_) ** 1.6 * 1.15 * there)


def wall_r(z):
    return 3.95 - (z - 2.2) * 0.85 / 6.7


def foot_r(z):
    return 4.70 - 0.73 * z / 2.2


def panels(a):
    """[13] The skirt in flat panels: sixteen sides."""
    s = math.pi / 8
    return math.cos(s / 2) / math.cos(a % s - s / 2) / math.cos(s / 4)


def groove(a, z, v):
    s = math.pi / 8
    d = min(a % s, s - a % s) * 4.3
    k = math.exp(-(d / 0.060) ** 2)
    return -0.075 * k, 0.9 * k


def body():
    if A:
        turned("skirt", line(4.70, 3.97, 0, 2.2, 40) + [(3.90, 2.26)], "panel", Matrix(), 0.012, 512, panels, groove)
        turned("wall", line(3.97, 3.10, 2.05, 8.9, 300), "wall", Matrix(), 0.05, 512, None, layers, 8.8)
        turned("rim", [(3.05, 8.70), (3.16, 8.70), (3.24, 8.76), (3.25, 8.88), (3.17, 8.97), (2.9, 8.97)], "sand", Matrix(), 0.10)      # [3]
    if B:
        masonry("granite", foot_r, 0, 2.05, 0.41, 0.78, swell=0.05, rough=0.05)
        masonry("pale", lambda z: 4.02, 2.05, 2.27, 0.22, 0.62, swell=0.02)
        turned("wall", line(3.94, 3.10, 2.2, 8.9, 300), "wall", Matrix(), 0.05, 512, None, layers, 8.45)
        turned("hoop", [(3.0, 8.42), (3.25, 8.42), (3.28, 8.45)] + line(3.28, 3.24, 8.47, 8.93, 8) + [(3.21, 8.96), (2.9, 8.96)], "paint", Matrix(), 0, 384,
               edge=lambda v: min(v.z - 8.42, 8.96 - v.z))                                                                                # [3]
        rivets([(T.around(2 * math.pi * i / 40, 3.265, 8.69), T.around(2 * math.pi * i / 40, 1, 0)) for i in range(40)], 0.06)
    if C:
        masonry("rough", foot_r, 0, 2.2, 0.73, 1.30, swell=0.07, rough=0.08)
        masonry("warm", wall_r, 2.2, 8.55, 0.27, 0.95, swell=0.05, rough=0.035, uneven=0.4)
        masonry("pale", lambda z: 3.33, 8.55, 8.93, 0.38, 0.85, swell=0.02)                                                               # [3]
        turned("ledge", [(3.36, 8.92), (2.9, 8.94)], "pale", Matrix(), 0)
    slit = 0.20 if C else 0.07
    turned("joint", [(3.12, 8.9), (3.0 if not C else 2.75, 8.95), (3.0 if not C else 2.75, 8.96 + slit)], "black", Matrix(), 0)            # [2]
    if C:
        for i in range(32):
            a = 2 * math.pi * (i + 0.5) / 32
            brick("iron", (0.13, 0.13, slit + 0.06), Matrix.Translation(T.around(a, 2.98, 8.93 + slit / 2)) @ Matrix.Rotation(a, 4, "Z"), 0.003)
    dome(Matrix.Translation((0, 0, 8.95 + slit)), 3.06, 0.84 if C else 0.90, True)                                                        # [1]


def turret(deg):
    """[4, 5, 6] Shaft half sunk in wall and dome, its lower end melting into the wall."""
    a = math.radians(deg)
    c, out = T.around(a, 3.10, 0), T.around(a, 1, 0)
    m = Matrix.Translation(c) @ Matrix.Rotation(a, 4, "Z")
    if C:
        for z0, z1, r in ((8.05, 8.45, 0.72), (7.62, 8.05, 0.56), (7.10, 7.62, 0.40)):
            masonry("pale", lambda z, r=r: r, z0, z1, 0.5, 0.55, m, octagon, swell=0.02)
            turned("top", [(r, z1), (0, z1)], "pale", m, 0, 64, octagon)
            turned("top", [(0, z0 + 0.01), (r - 0.02, z0 + 0.01)], "pale", m, 0, 64, octagon)
        masonry("warm", lambda z: 0.79, 8.45, 10.95, 0.30, 0.62, m, octagon, swell=0.03, rough=0.02)
        masonry("pale", lambda z: 0.86, 10.95, 11.12, 0.17, 0.55, m, octagon, swell=0.01, rough=0.01)
        turned("top", [(0.88, 11.11), (0, 11.12)], "pale", m, 0, 64, octagon)
        dome(m @ Matrix.Translation((0, 0, 11.12)), 0.76, 0.92)
        front = 0.79
    else:
        prof = [(0.76 * min(1, max(0.0, (z - 6.0) / 2.9)) ** 0.62, z) for z in (6.0 + 5.02 * (i / 90) ** 1.3 for i in range(91))]
        turned("turret", prof, "smooth", m, 0.022, 128, streak=11.0)
        turned("ring", [(0.70, 10.94), (0.80, 10.94), (0.835, 10.99), (0.82, 11.06), (0.6, 11.08)], "sand" if A else "pale", m, 0.03, 128)
        dome(m @ Matrix.Translation((0, 0, 11.05)), 0.77, 0.95)
        front = 0.765
    for z in (10.25, 9.12):
        window(c + out * front + UP * z, out, 60 if C else front, 0.88, 0.37)


def pillar(deg):
    """[9, 10, 11, 12] Thick corner pillar leaning in against the wall."""
    a = math.radians(deg)
    p, q, out = T.around(a, 4.60, 0), T.around(a, 4.02, 5.9), T.around(a, 1, 0)
    m = axis(p, q) @ Matrix.Rotation(a, 4, "Z")
    top, seam = (q - p).length, (q - p).length * 0.62
    low = lambda z: 1.18 - 0.13 * z / seam  # noqa: E731
    high = lambda z: 1.02 - 0.08 * (z - seam) / (top - seam)  # noqa: E731
    shape = None
    if A:
        turned("low", line(1.18, 1.05, -0.2, seam - 0.05, 60) + [(1.03, seam), (0.98, seam + 0.02)], "foot", m, 0.045, 160)
        turned("high", line(1.02, 0.94, seam - 0.05, top, 60), "smooth", m, 0.022, 160, streak=5.9)
    if B:
        masonry("granite", low, -0.05, seam - 0.12, 0.36, 0.62, m, swell=0.045, rough=0.04)
        masonry("pale", lambda z: 1.09, seam - 0.12, seam + 0.10, 0.22, 0.5, m, swell=0.02)
        turned("shelf", [(1.10, seam + 0.09), (0.9, seam + 0.10)], "pale", m, 0, 96)
        turned("high", line(1.00, 0.94, seam, top, 60), "smooth", m, 0.025, 160, streak=5.9)
    if C:
        shape = octagon
        masonry("rough", lambda z: low(z) * 1.03, -0.05, seam - 0.12, 0.52, 0.86, m, octagon, swell=0.05, rough=0.045)
        turned("strap", [(1.0, seam - 0.13), (1.135, seam - 0.13), (1.15, seam - 0.11), (1.15, seam + 0.09), (1.135, seam + 0.11), (0.9, seam + 0.11)], "iron", m, 0, 160, octagon, rust=lambda v: 0.45)
        for i in range(8):
            t = math.pi / 4 * i
            for x in (-0.28, 0, 0.28):
                rivets([(m @ (T.around(t, 1.15 * math.cos(math.pi / 8), seam - 0.01) + Vector((math.cos(t), math.sin(t), 0)) * x), m.to_3x3() @ T.around(t, 1, 0))], 0.045)
        masonry("warm", lambda z: high(z) * 1.03, seam + 0.11, top, 0.29, 0.70, m, octagon, swell=0.03, rough=0.02)
    kind = "sand" if A else "pale"
    k = 1.07 if C else 1.0
    turned("ring", [(0.85, top - 0.08), (0.98 * k, top - 0.08), (1.03 * k, top - 0.02), (1.01 * k, top + 0.06), (0.7, top + 0.08)], kind, m, 0.035, 160, shape)
    dome(m @ Matrix.Translation((0, 0, top + 0.05)), 0.94, 0.95)
    z = 4.86
    r = high(z) * (1.03 if C else 1)
    window(p.lerp(q, z / top) + out * (r + 0.005), out, 60 if C else r, 1.0, 0.41, (q - p))


def rows(deg):
    """[8] Four windows side by side."""
    slope = Vector((0, 0, 1))
    for off in (-16, -5.3, 5.3, 16):
        a = math.radians(deg + off)
        out = T.around(a, 1, 0)
        window(T.around(a, wall_r(4.9) + (0.045 if C else 0.02), 4.9), out + UP * 0.127, 3.6, 1.0, 0.37, slope - out * 0.127)
    if C:
        a = math.radians(deg)
        masonry("pale", lambda z: wall_r(z) + 0.13, 5.52, 5.76, 0.24, 0.9, span=(a - 0.40, a + 0.40), swell=0.02)
        turned_top = [T.around(a - 0.40 + 0.80 * i / 24, wall_r(5.75) + d, 5.75) for d in (0.12, -0.1) for i in range(25)]
        mesh("lintel", turned_top, [(i, i + 1, 26 + i, 25 + i) for i in range(24)], "pale", tone=[0.6] * 50)


def buttress(deg):
    """[14] Half height buttress in the middle of a side."""
    a = math.radians(deg)
    p, q = T.around(a, 4.42, 0), T.around(a, 3.80, 2.4)
    m = axis(p, q) @ Matrix.Rotation(a, 4, "Z")
    h = (q - p).length
    if C:
        turn = Matrix.Rotation(a, 4, "Z")
        for z0, z1, depth, wide in ((0, 0.92, 1.55, 1.90), (0.90, 1.72, 1.05, 1.62), (1.70, 2.42, 0.60, 1.34)):
            brick("rough", (wide, depth, z1 - z0), Matrix.Translation(T.around(a, 5.45 - (1.55 - depth) - depth / 2, (z0 + z1) / 2)) @ turn, 0.05, 1.06)
        return
    radius = lambda z: 1.05 - 0.40 * z / h if z < h else 0.65  # noqa: E731
    cap = [(0.65 * math.cos(t), h + 0.30 * math.sin(t)) for t in (math.pi / 2 * i / 12 for i in range(1, 13))]
    if A:
        turned("buttress", line(1.05, 0.65, -0.2, h, 40) + cap, "foot", m, 0.06, 128)
    else:
        masonry("granite", radius, -0.05, h, 0.38, 0.60, m, swell=0.045, rough=0.045)
        turned("cap", [(0.68, h - 0.01)] + cap, "granite", m, 0.05, 96)


# the door leans back with the wall
LEAN = 0.20
X, HIGH, FORE = Vector((1, 0, 0)), Vector((0, math.sin(LEAN), math.cos(LEAN))), Vector((0, -math.cos(LEAN), math.sin(LEAN)))
SILL = Vector((0, -4.52, 0.85))
PATH = [(-1.10, 0), (-1.0, 1.85), (-0.55, 2.52), (0.55, 2.52), (1.0, 1.85), (1.10, 0)]


def door_at(x, h, d=0.0):
    return SILL + X * x + HIGH * h + FORE * d


def skull(x):
    """[17]"""
    m = basis(door_at(x, 1.42, 0.10), X, HIGH)
    n, r = 40, 26
    seed = SEED()
    verts = []
    for j in range(r + 1):
        t = math.pi * j / r - math.pi / 2
        for i in range(n):
            a = 2 * math.pi * i / n
            v = T.around(a, math.cos(t), math.sin(t))
            wide = 0.185 * (1 - 0.30 * max(0, -v.z) ** 1.2)
            q = Vector((v.x * wide, v.y * 0.17, v.z * 0.195))
            for sx in (-1, 1):  # sockets and nose
                q.y += 0.075 * math.exp(-((v.x - sx * 0.42) ** 2 + (v.z + 0.12) ** 2) / 0.045) * (v.y < 0)
            q.y += 0.045 * math.exp(-(v.x ** 2 / 0.012 + (v.z + 0.55) ** 2 / 0.03)) * (v.y < 0)
            q.y -= 0.03 * math.exp(-((v.z + 0.02) ** 2) / 0.02) * (v.y < 0) * (abs(v.x) > 0.2)
            verts.append(m @ (q + noise.noise_vector(q * 9 + seed) * 0.006))
    faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(r) for i in range(n)]
    mesh("skull", verts, faces, "bone")
    for sx in (-1, 1):
        plate("black", [(sx * 0.078 + 0.045 * math.cos(t), -0.025 + 0.042 * math.sin(t)) for t in (math.pi / 8 * i for i in range(16))], 0.01, m @ Matrix.Translation((0, -0.118, 0)), 0)
    plate("black", [(-0.024, -0.13), (0.024, -0.13), (0, -0.08)], 0.01, m @ Matrix.Translation((0, -0.142, 0)), 0)
    brick("bone", (0.20, 0.17, 0.085), m @ Matrix.Translation((0, -0.055, -0.185)), 0.006, 0.9)
    brick("bone", (0.17, 0.16, 0.075), m @ Matrix.Translation((0, -0.045, -0.282)), 0.006, 0.8)
    for i in range(5):
        brick("black", (0.007, 0.02, 0.075), m @ Matrix.Translation((-0.066 + i * 0.033, -0.135, -0.20)), 0)


def knocker(x):
    """[17, b] Ring hanging from a small anvil."""
    m = basis(door_at(x, 1.45, 0.10), X, HIGH)
    plate("iron", ANVIL(0.36), 0.12, m, 0.012)
    n, k, verts = 32, 10, []
    for i in range(n):
        t = 2 * math.pi * i / n
        for j in range(k):
            s = 2 * math.pi * j / k
            verts.append(m @ Vector(((0.135 + 0.026 * math.cos(s)) * math.cos(t), -0.10 + 0.026 * math.sin(s), -0.21 + (0.135 + 0.026 * math.cos(s)) * math.sin(t))))
    mesh("ring", verts, [(i * k + j, i * k + (j + 1) % k, (i + 1) % n * k + (j + 1) % k, (i + 1) % n * k + j) for i in range(n) for j in range(k)], "iron", rust=[0.2] * len(verts))


def helmet(x):
    """[17, c] Small war helmet with a nose guard."""
    m = basis(door_at(x, 1.30, 0.06), X, HIGH)
    prof = [(0.19, -0.16), (0.195, 0.0)] + [(0.195 * math.cos(t), 0.22 * math.sin(t)) for t in (math.pi / 2 * i / 14 for i in range(1, 15))]
    turned("helmet", prof, "iron", m, 0.002, 64, rust=lambda v: 0.25)
    strap([m @ T.around(2 * math.pi * i / 48, 0.196, 0.0) for i in range(48)], [m.to_3x3() @ T.around(2 * math.pi * i / 48, 1, 0) for i in range(48)], 0.055, 0.018, closed=True)
    for sx in (-1, 1):
        plate("black", [(sx * 0.03, -0.035), (sx * 0.125, -0.035), (sx * 0.115, -0.085), (sx * 0.03, -0.095)][::sx], 0.02, m @ Matrix.Translation((0, -0.192, 0)), 0)
    plate("iron", [(-0.02, -0.15), (0.02, -0.15), (0.026, 0.02), (-0.026, 0.02)], 0.03, m @ Matrix.Translation((0, -0.205, 0)), 0.004)


def ANVIL(w):
    """Outline of the emblem of the dwarves, w wide."""
    s = w / 2
    return [(-0.55 * s, -0.62 * s), (0.62 * s, -0.62 * s), (0.62 * s, -0.42 * s), (0.30 * s, -0.22 * s), (0.30 * s, 0.05 * s), (0.72 * s, 0.22 * s),
            (0.72 * s, 0.52 * s), (-0.45 * s, 0.52 * s), (-1.0 * s, 0.40 * s), (-0.62 * s, 0.14 * s), (-0.24 * s, 0.05 * s), (-0.24 * s, -0.22 * s), (-0.55 * s, -0.42 * s)]


def gate():
    """[15, 16, 17]"""
    back = {"a": "foot", "b": "granite", "c": "rough"}[KIND]
    inner = lambda x: 2.42 if abs(x) < 0.5 else 2.42 - (abs(x) - 0.5) * 1.25  # noqa: E731
    # the porch that carries the frame, back to the wall
    ring = [(-1.18, -0.85), (-1.10, 1.85), (-0.62, 2.55), (0.62, 2.55), (1.10, 1.85), (1.18, -0.85)]
    plate(back, ring, 0.95, basis(door_at(0, 0, -0.52), X, HIGH), 0.03)
    n = 8
    for i in range(n):  # [16]
        x = -0.98 + 1.96 * (i + 0.5) / n
        h = inner(abs(x))
        brick("door", (1.96 / n - (0.012 if i != n // 2 - 1 else 0.02), 0.10, h), basis(door_at(x, h / 2, 0.02 + 0.012 * (i % 2)), X, HIGH), 0.006)
    if A:
        [skull(x) for x in (-0.27, 0.27)]
    if B:
        [knocker(x) for x in (-0.30, 0.30)]
        for h in (0.45, 1.95):
            for x in (-0.46, 0.46):
                plate("iron", [(-0.40, -0.06), (0.40, -0.06), (0.40, 0.06), (-0.40, 0.06)], 0.035, basis(door_at(x, h, 0.095), X, HIGH))
                rivets([(door_at(x + d, h, 0.11), FORE) for d in (-0.32, 0, 0.32)], 0.032)
    if C:
        for h in (0.30, 0.95, 1.75, 2.25):
            wide = min(0.86, 0.5 + (2.42 - h) / 1.25)
            plate("iron", [(-wide, -0.05), (wide, -0.05), (wide, 0.05), (-wide, 0.05)], 0.04, basis(door_at(0, h, 0.10), X, HIGH))
        for x in (-0.72, -0.30, 0.30, 0.72):
            top = inner(x) - 0.05
            plate("iron", [(x - 0.045, 0), (x + 0.045, 0), (x + 0.045, top), (x - 0.045, top)], 0.04, basis(door_at(0, 0, 0.115), X, HIGH))
            rivets([(door_at(x, h, 0.135), FORE) for h in (0.30, 0.95, 1.75) if h < top], 0.035)
        [helmet(x) for x in (-0.31, 0.31)]
    # [15]
    wide, deep, step = (0.36, 0.44, 0.47) if A else (0.44, 0.52, 0.55) if B else (0.40, 0.46, 9)
    mat = "paint" if C else "bluestone"
    for (x0, h0), (x1, h1) in zip(PATH, PATH[1:]):
        d = X * (x1 - x0) + HIGH * (h1 - h0)
        length = d.length + (0.10 if h0 != h1 else 0.0) * (1 if C else 0.6)
        count = max(1, round(length / step))
        side = d.cross(FORE).normalized()
        for i in range(count):
            t = (i + 0.5) / count
            k = 1 if C else random.uniform(0.92, 1.10)
            o = brick(mat, (wide * k, deep * (1 if C else random.uniform(0.92, 1.12)), length / count - (0.0 if C else 0.012)),
                      basis(door_at(x0 + (x1 - x0) * t, h0 + (h1 - h0) * t, 0.12), side, d), 0.004 if C else 0.024, 1.0)
        if C:
            face = [(door_at(x0 + (x1 - x0) * t, h0 + (h1 - h0) * t, 0.12 + deep / 2) + side * s, FORE) for t in ([0.08, 0.36, 0.64, 0.92] if d.length > 1.2 else [0.2, 0.5, 0.8]) for s in (-0.12, 0.12)]
            rivets(face, 0.045)


def ramp():
    """[18] Broad pale slab with soft worn steps (a), worn steps (b), crisp steps between cheeks (c)."""
    if A:
        n, k, y0, length, verts = 60, 26, -4.45, 1.62, []
        for i in range(n + 1):
            t = i / n
            z = max(0.10, 0.88 * (1 - t) + 0.10 + 0.085 * math.sin(2 * math.pi * 3.5 * t + 0.5)) * (1 if t < 1 else 0)
            for j in range(k + 1):
                x = -1.16 + 2.32 * j / k
                v = Vector((x, y0 - length * min(t, 0.985), z))
                v.z = max(0, v.z - 0.03 * math.exp(-(x / 0.5) ** 2) * (z > 0) + 0.02 * noise.noise(v * 3)) if z else 0
                v.x += 0.02 * noise.noise(v * 2.5)
                verts.append(v)
        faces = [(i * (k + 1) + j, (i + 1) * (k + 1) + j, (i + 1) * (k + 1) + j + 1, i * (k + 1) + j + 1) for i in range(n) for j in range(k)]
        for j, turn in ((0, 1), (k, -1)):
            base = len(verts)
            verts += [Vector((verts[i * (k + 1) + j].x, verts[i * (k + 1) + j].y, 0)) for i in range(n + 1)]
            faces += [(i * (k + 1) + j, base + i, base + i + 1, (i + 1) * (k + 1) + j)[::turn] for i in range(n)]
        o = mesh("ramp", verts, faces, "sand", tone=[0.8] * len(verts))
        o.data.set_sharp_from_angle(angle=math.radians(50))
        return
    run = 0.36
    for i in range(4):
        h, y = 0.86 - i * 0.215, -4.62 - i * run
        stones = 3 if B else 2
        wide = 2.36 if B else 2.0
        for j in range(stones):
            w = wide / stones
            o = brick("pale", (w - 0.012, run + 0.12, h), Matrix.Translation((-wide / 2 + w * (j + 0.5), y, h / 2)), 0.014 if B else 0.006)
            if B:  # hollowed by feet
                for v in o.data.vertices:
                    if v.co.z > h * 0.8:
                        v.co.z -= 0.055 * math.exp(-(v.co.x / 0.55) ** 2)
    if C:
        for s in (-1, 1):
            for i, (y, h) in enumerate(((-4.72, 1.08), (-5.25, 0.80), (-5.78, 0.50))):
                brick("pale", (0.34, 0.54, h), Matrix.Translation((s * 1.17, y, h / 2)), 0.014)


def spear(x, y, z0, z1, side):
    lean = random.uniform(-0.02, 0.02)
    a, b = Vector((x, y, z0)), Vector((x + lean, y + 0.05, z1))
    rod("cap" if A else "post", a, b, 0.036 if A else 0.040, 0.032 if A else 0.036)
    k = 1.15 if A else 1.35
    m = basis(b, X, b - a)
    plate("iron", [(-0.035 * k, 0), (0.035 * k, 0), (0.085 * k, 0.12 * k), (0, 0.46 * k), (-0.085 * k, 0.12 * k)], 0.035, m, 0.012)


def axe(x, y, z0, z1, side):
    a, b = Vector((x, y, z0)), Vector((x, y + 0.05, z1))
    rod("post", a, b, 0.042, 0.038)
    head = [(-0.10, 0.02), (0.06, 0.02), (0.20, 0.10), (0.40, 0.16), (0.47, -0.05), (0.42, -0.42), (0.30, -0.38), (0.22, -0.20), (0.06, -0.16), (-0.10, -0.16)]
    m = basis(b + UP * -0.02, X, UP)
    plate("iron", [(px * side, pz) for px, pz in (head if side > 0 else head[::-1])], 0.055, m, 0.016)


def shield(x, y, z):
    """Tall dwarf shield leaning on the rack."""
    m = basis(Vector((x, y, z)), X, Vector((0, 0.20, 1)))
    w, h, n = 0.33, 0.50, 40
    shape = []
    for i in range(n):
        t = 2 * math.pi * i / n
        c, s = math.cos(t), math.sin(t)
        shape.append((w * math.copysign(abs(c) ** 0.5, c), h * math.copysign(abs(s) ** 0.5, s)))
    plate("post", shape, 0.05, m, 0.01)
    path = [m @ Vector((px, -0.02, pz)) for px, pz in shape]
    strap(path, [m.to_3x3() @ Vector((0, -1, 0))] * n, 0.08, 0.035, closed=True)
    turned("boss", [(0.13, 0), (0.12, 0.05), (0.07, 0.10), (0, 0.12)], "iron", m @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Translation((0, 0, 0.02)), 0, 32, rust=lambda v: 0.3)


def rack(side):
    """[19]"""
    c = Vector((side * 3.05, -5.05, 0))
    thick = 0.10 if A else 0.15
    frame = "post" if A else "door"
    L = 0.95
    for y in (-0.24, 0.24):
        bar(frame, c + Vector((-L, y, 0.16)), c + Vector((L, y, 0.16)), thick, thick, Vector((0, 1, 0)))
    bar(frame, c + Vector((-L - 0.05, 0, 1.45)), c + Vector((L + 0.05, 0, 1.45)), thick, thick * 1.1, Vector((0, 1, 0)))
    for x in (-L + 0.05, L - 0.05):
        bar(frame, c + Vector((x, 0, 0)), c + Vector((x, 0, 1.55)), thick, thick)
        bar(frame, c + Vector((x, -0.42, 0.08)), c + Vector((x, 0.42, 0.08)), thick * 0.9, thick)
        if not A:
            for z in (0.18, 1.45):
                brick("iron", (thick + 0.05, thick + 0.05, 0.16 if z > 1 else 0.12), Matrix.Translation(c + Vector((x, 0, z))), 0.002)
    if A:
        for i in range(6):
            spear(c.x - 0.68 + i * 0.272, c.y - 0.03, 0.2, 1.88 + random.uniform(-0.06, 0.06), side)
    elif B:
        for i in range(5):
            (axe if i % 2 else spear)(c.x - 0.68 + i * 0.34 - (0.1 * side if i % 2 else 0), c.y - 0.03, 0.2, 2.0 if i % 2 else 1.95, side)
    else:
        for i in range(4):
            (spear if i % 2 else axe)(c.x - 0.63 + i * 0.42 - (0 if i % 2 else 0.12 * side), c.y + 0.02, 0.2, 1.95 if i % 2 else 2.08, side)
        for x in (-0.44, 0.44):
            shield(c.x + x, c.y - 0.34, 0.60)


def banner(deg):
    """[20, c] Worn blue cloth between the turrets, under the ledge."""
    a0, n, k, seed = math.radians(deg), 44, 60, SEED()
    z1, z0, wide = 8.50, 6.75, 1.25
    rod("iron", T.around(a0 - 0.21, 3.50, 8.52), T.around(a0 + 0.21, 3.50, 8.52), 0.035)

    def on(x, z, d=0.0):
        fold = 0.045 * math.sin(x * 9 + 1.5 * noise.noise(Vector((0, 0, z)) + seed)) * (z1 - z) / 1.75
        return T.around(a0 + x / 3.5, wall_r(z) + 0.18 + fold + d, z)

    verts, faces = [], []
    for j in range(k + 1):
        for i in range(n + 1):
            x = wide * (i / n - 0.5)
            hem = z0 + 0.10 * abs(noise.noise(Vector((x * 7, 0, 0)) + seed)) + 0.16 * (abs(noise.noise(Vector((x * 3, 5, 0)) + seed)) > 0.33)
            z = z1 + (hem - z1) * j / k
            verts.append(on(x, z))
    faces = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(k) for i in range(n)]
    mesh("banner", verts, faces, "cloth")
    shape, fine = ANVIL(0.86), []
    for (xa, za), (xb, zb) in zip(shape, shape[1:] + shape[:1]):
        fine += [(xa + (xb - xa) * t / 6, za + (zb - za) * t / 6) for t in range(6)]
    # in bands, so that it follows the folds
    rows_ = 26
    lo, hi = min(z for _, z in shape), max(z for _, z in shape)
    verts, faces = [], []
    for j in range(rows_):
        for z in (lo + (hi - lo) * j / rows_, lo + (hi - lo) * (j + 1) / rows_):
            mid = lo + (hi - lo) * (j + 0.5) / rows_
            cut = sorted(xa + (xb - xa) * (mid - za) / (zb - za) for (xa, za), (xb, zb) in zip(fine, fine[1:] + fine[:1]) if (za - mid) * (zb - mid) < 0)
            verts += [on(cut[0] + (cut[-1] - cut[0]) * i / 12, 7.72 + z, 0.012) for i in range(13)]
        b = len(verts) - 26
        faces += [(b + i, b + i + 1, b + 14 + i, b + 13 + i) for i in range(12)]
    mesh("emblem", verts, faces, "emblem", False)


def build():
    g = T.Graph("emblem")
    M["emblem"] = g.finish((0.010, 0.010, 0.012), 0.9)
    body()
    for deg in FACES:
        turret(deg)
        rows(deg)
        if deg:
            buttress(deg)
    for deg in CORNERS:
        pillar(deg)
        if C:
            banner(deg)
    gate()
    ramp()
    [rack(s) for s in (-1, 1)]
    for o in bpy.data.objects:  # nothing below the ground
        if o.type == "MESH":
            for v in o.data.vertices:
                v.co.z = max(v.co.z, 0.0)


if __name__ == "__main__":
    build()
    print("triangles", sum(len(o.data.loop_triangles) or len(o.data.polygons) * 2 for o in bpy.data.objects if o.type == "MESH"))
    s, bg, sun, so, cam, co = T.studio(max(20, int(56 * K)))

    def shot(name, pitch, back, target, dist, size):
        p, side = math.radians(pitch), 1 if back else -1
        co.location = Vector(target) + Vector((0, side * dist * math.cos(p), dist * math.sin(p)))
        co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
        s.render.resolution_x, s.render.resolution_y = (int(x * K) for x in size)
        s.render.filepath = f"{OUT}/{name}.png"
        bpy.ops.render.render(write_still=True)

    for view in VIEWS.split(","):
        if view == "game":
            import field
            field.battlefield()
            field.dwarves(MEDIA)
            s.render.film_transparent = False
            bg.inputs["Strength"].default_value, sun.energy, sun.angle = 0.80, 2.6, math.radians(9)
            so.rotation_euler = (math.radians(46), 0, math.radians(-42))
            cam.type, cam.angle = "PERSP", math.radians(54)
            shot("game", 38, False, (0, 4.2, 0), 20.0 / math.tan(math.radians(27)), (2048, 1152))
        else:
            bg.inputs["Strength"].default_value, sun.energy = 0.95, 2.3
            so.rotation_euler = (math.radians(48), 0, math.radians(-28) + (math.pi if view == "back" else 0))
            cam.type, cam.ortho_scale = "ORTHO", 16.2
            shot(view, 0 if view == "front" else 38, view == "back", (0, 0, 5.0), 60, (1280, 1280))
