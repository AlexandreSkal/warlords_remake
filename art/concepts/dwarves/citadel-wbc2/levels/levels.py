"""Final concept of the clay Dwarf Citadel and its levels 2 to 5, from option A (VA01) (T382).

    blender -b --factory-startup -t 12 -P levels.py -- <level 1..5> <views: front,high,back,game> <out_dir> <warlords-media> [scale 0..1]

Level 1 is ../solid/citadel.py, option a, with what VA01 had wrong put right. Each other level is the
one below, raised on the same plot: only what BKD1 to BKD4 change is built here. Numbers in brackets
are the parts of ../wbc2-details.md. Metres, front -Y, ground at 0; built round the main body and
moved at the end to its place on the 16 m plot. Every object keeps its part in o["part"].
"""
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

LEVEL, VIEWS, OUT, MEDIA, *rest = sys.argv[sys.argv.index("--") + 1:]
LEVEL, K = int(LEVEL), float(rest[0]) if rest else 1.0
sys.argv = [sys.argv[0], "--", "a", VIEWS, OUT, MEDIA, str(K)]
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "solid"))
import citadel as C  # noqa: E402

Y, T, M, H = C.Y, C.T, C.M, C.H
UP, X, HIGH = C.UP, C.X, C.HIGH
FLOOR = HIGH - 0.02
at = Matrix.Translation


# ---------------------------------------------------------------- what is refined in level 1
def cream():
    """[7, 17] Pale worn clay with brown stains that run down, as in WBC2."""
    g = T.Graph("cream")
    p = g.attr("position").outputs["Vector"]
    big, fine, grain = g.noise(p, 1.9, 5), g.noise(p, 9, 7, 0.68), g.noise(p, 55, 4, 0.7)
    run = g.noise(g.place(p, (7, 7, 0.9)), 1.0, 5, 0.62)
    c = g.mix(g.step(fine, 0.30, 0.70), (0.560, 0.370, 0.165), (0.800, 0.600, 0.315))
    c = g.mix(g.math("MULTIPLY", g.step(run, 0.50, 0.68), 0.60), c, (0.330, 0.165, 0.058))
    c = g.mix(g.math("MULTIPLY", g.step(big, 0.55, 0.70), 0.55), c, (0.270, 0.130, 0.046))
    c = g.mix(g.math("MULTIPLY", g.step(grain, 0.42, 0.30), 0.45), c, (0.130, 0.070, 0.030))
    c = g.mix(g.step(g.crevice(0.16), 0.72, 0.12), c, g.mix(0.8, c, (0.030, 0.018, 0.010)))
    return g.finish(c, 0.92, g.math("ADD", fine, g.math("MULTIPLY", grain, 0.4)), 0.035)


M["cream"] = cream()
M["deck"] = Y.stone("deck", (0.370, 0.170, 0.060), (0.640, 0.345, 0.135))
_clay = C.smooth_clay


def clay(a, z, v):
    """[6] The clay of VA01 with the fine wavy grain of WBC2 a little deeper."""
    out, deep = _clay(a, z, v)
    s = z * 8.5 + 2.6 * noise.noise(v * 0.7 + Vector((5, 1, 9))) + 0.8 * noise.noise(v * 2.6)
    f = s % 1.0
    there = max(0.0, min(1.0, 0.45 + 1.5 * noise.noise(Vector((v.x * 0.9, v.y * 0.9, math.floor(s) * 2.9)))))
    groove = there * math.exp(-((f - 0.5) / 0.16) ** 2)
    return out - 0.020 * groove, min(1.0, deep + 0.22 * groove)


C.SKIN = clay


def new(run, *args):
    """The objects that `run` makes."""
    old = set(bpy.data.objects)
    run(*args)
    return [o for o in bpy.data.objects if o not in old]


def roof():
    """[1-5] As VA01; the edge of the disc shows clay, not stretched grain."""
    made = new(C.roof)
    for o in made:
        if o.name.startswith("disc"):
            a = o.data.attributes["metres"]
            for v, d in zip(o.data.vertices, a.data):
                if v.co.xy.length > 1.72:
                    d.vector = (math.atan2(v.co.x, -v.co.y) * 1.8, v.co.z, 0.0)
    return made


_emblem = C.emblem


def emblem(on, shape, mid, tall, face, mat, rows=28):
    """[25] The hammer a little larger and its handle thicker, to read from the game camera."""
    if len(shape) == 8:
        shape = [(x * 1.25, 0.10 + z * 1.25 - 0.06) for x, z in shape]
    elif len(shape) == 4:
        shape = [(x * 1.7, z * 1.15 + 0.04) for x, z in shape]
    _emblem(on, shape, mid, tall, face, mat, rows)


C.emblem = emblem


# ---------------------------------------------------------------- pieces of the levels
def ball(m, r, tall=0.95, rust=0.8):
    """An iron dome; the higher the level, the more rust."""
    H.Y.dome(m, r, tall, r > 1.7)
    a = Y.LAST.data.attributes["rust"]
    a.data.foreach_set("value", [d.value * rust for d in a.data])


def tower(m, radius, high, holes, mat, dome, tall=1.0, rust=0.8, foot=True, z0=0.0, seg=640):
    """[27, 31, 40] A round clay tower with bare slits, a pale rim and an iron ball."""
    n = int((high - z0) * 64)
    shift = m.to_translation() * 5.3
    skin = lambda a, z, v: tuple(k * q for k, q in zip(clay(a, z, v + shift), (0.75, 0.95)))  # noqa: E731
    Y.turned("tower", [(radius(z0 + (high - z0) * i / n), z0 + (high - z0) * i / n) for i in range(n + 1)], mat, m, 0.03, seg, None, C.carved(radius, holes, skin), high)
    C.black(m, radius, holes)
    if foot:
        C.foot(m, radius(0))
    C.rim(m, radius(high), high)
    if dome:
        ball(m @ at((0, 0, high + 0.04)), dome, tall, rust)


def taper(r0, r1, high, z0=0.0):
    return lambda z: r0 + (r1 - r0) * min(1, max(0, (z - z0) / (high - z0)))


# corner towers and bridges: (side, front or back) -> place, angle of the door in the main body
DOORS = {"front": 37, "back": 140}
SPOT = {"front": (6.2, -7.3), "back": (6.2, 4.2)}
SILL = 2.35


def bridge_line(side, end):
    """From the door of the main body to the wall of the tower, on the ground."""
    a = math.radians(DOORS[end])
    p = Vector((side * math.sin(a), -math.cos(a), 0)) * C.body_r(SILL)
    q = Vector((side * SPOT[end][0], SPOT[end][1], 0))
    return p, q, (q - p).normalized()


def corner(side, end):
    """[27, 28] A domed tower at each corner with a row of slits; its pale door looks at the main body."""
    T.PART = f"corner-{end}-{'left' if side < 0 else 'right'}"
    big = LEVEL > 2
    high = {"front": 4.25 if big else 3.35, "back": 5.8 if big else 4.5}[end]
    radius = taper(1.70 if big else 1.60, 1.24 if big else 1.14, high)
    p, q, along = bridge_line(side, end)
    sill = SILL if big else 1.12
    door = Hole(math.degrees(math.atan2(-along.x, along.y)), sill, 0.92, 1.62 if big else 1.72, C.lancet, 0.14)
    slit = 0.92 if big else 0.80
    turns = (-30, -8, 14, 36) if end == "front" else (-62, -40, -18)  # seen from the front, towards the middle
    holes = [Hole(-side * d, high - 0.42 - slit, 0.21, slit, C.almond) for d in turns]
    m = at(q)
    tower(m, radius, high, holes + [door], "wing", 1.30 if big else 1.19, 0.98, 0.75)
    C.arch(C.on_wall(m, radius, door.a, sill), 1.20, door.h + 0.24, 0.15, 0.11, "cream")


Hole = C.Hole


def bridge(side, end):
    """[29] Level 2: a ramp of slabs down to the tower. Level 3: a level bridge. [36] Level 4: on a solid wall."""
    T.PART = f"bridge-{end}-{'left' if side < 0 else 'right'}"
    p, q, along = bridge_line(side, end)
    z1 = SILL if LEVEL > 2 else 1.12
    a = p - along * 0.30 + UP * SILL
    b = q - along * (1.42 if LEVEL > 2 else 1.44) + UP * z1
    b += (b - a).normalized() * 0.12
    across = along.cross(UP)
    run = b - a
    up = across.cross(run).normalized()
    if up.z < 0:
        up = -up
    n = max(3, round(run.length / (0.46 if LEVEL == 2 else 1.25)))
    gap = 0.030 if LEVEL == 2 else 0.012
    for i in range(n):
        mid = a + run * (i + 0.5) / n
        Y.brick("deck", (0.98, 0.26, run.length / n - gap), Y.basis(mid - up * 0.13, across, run), 0.010)
    for s in (-1, 1):
        o = across * s * 0.54
        Y.rod("cream", a + o + up * 0.10, b + o + up * 0.10, 0.125, seg=20)
        Y.bar("deck", a + o - up * 0.16, b + o - up * 0.16, 0.17, 0.30, across)
    if LEVEL > 3:
        wall(p - along * 0.5, q - along * 0.9, across)


def wall(p, q, across):
    """[36] Smooth clay under a bridge, a little wider below, with the brick red line along its foot."""
    top, long = SILL - 0.22, (q - p).length
    n, k = int(long * 30), 70
    for s in (-1, 1):
        verts, metres, crease = [], [], []
        for j in range(k + 1):
            z = top * j / k
            for i in range(n + 1):
                v = p.lerp(q, i / n) + UP * z
                out, deep = clay(0.0, z, v + across * s * 3)
                verts.append(v + across * s * (0.60 + 0.13 * (1 - j / k) + 0.8 * out))
                metres.append((long * i / n + s * 7, z, 0.0))
                crease.append(deep)
        faces = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i)[::s] for j in range(k) for i in range(n)]
        c = len(verts)
        Y.mesh("wall", verts, faces, "body", metres=metres, height=[v.z for v in verts], below=[top - v.z for v in verts], crease=crease, tone=[0.5] * c)
        line = [(0.70, 0.0), (0.83, 0.0), (0.83, 0.10), (0.81, 0.19), (0.70, 0.21)]
        verts = [p.lerp(q, i / n) + UP * z + across * s * (x + 0.03 * noise.noise((p.lerp(q, i / n) + UP * z) * 2.4)) for i in range(n + 1) for x, z in line]
        c, w = len(verts), len(line)
        faces = [(i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j) for i in range(n) for j in range(w - 1)]
        Y.mesh("foot", verts, faces, "brick", metres=verts, height=[3.0] * c, below=[99.0] * c, crease=[0.0] * c, tone=[0.5] * c)


def back_doors():
    """[29] The two doors at the back of the main body, for the bridges to the back towers."""
    T.PART = "body"
    for s in (-1, 1):
        o = Hole(s * DOORS["back"], SILL, 1.08, 2.24, C.lancet, 0.16)
        C.arch(C.on_wall(Matrix(), C.body_r, o.a, o.z), 1.38, 2.50, 0.17, 0.11, "cream")


def body():
    """[6, 7] The main body of level 1; from level 2 with two doors more, at the back."""
    carved, black = C.carved, C.black
    more = [Hole(s * DOORS["back"], SILL, 1.08, 2.24, C.lancet, 0.16) for s in (-1, 1)] if LEVEL > 1 else []
    C.carved = lambda radius, holes, skin: carved(radius, holes + more, skin)
    C.black = lambda m, radius, holes: black(m, radius, holes + more)
    C.main_body()
    C.carved, C.black = carved, black


CUT = 3.07  # [35] the wing domes end in a flat upright edge at this distance from the middle


def wing(side):
    """[10] Level 3: as high as the roof ring, leaning inwards. [35] Level 4: its dome opens to the roof."""
    T.PART = "wing-left" if side < 0 else "wing-right"
    top, middle = (1.95, 4.63) if LEVEL == 3 else (2.30, 4.10)
    high = 7.12
    radius = taper(2.72, top, high)
    m = at((side * C.WING.x, C.WING.y, 0))
    holes = [Hole(side * d, 3.05, 0.38, 2.45, C.almond) for d in (30, 58)]  # [11]
    shift = Vector((side * 31.0, 5, 0))
    lean = lambda z: -side * (C.WING.x - middle) * min(1, z / high)  # noqa: E731

    def shell():
        skin = lambda a, z, v: clay(a, z, v + shift)  # noqa: E731
        Y.turned("wing", [(radius(high * i / 460), high * i / 460) for i in range(461)], "wing", m, 0.04, 768, None, C.carved(radius, holes, skin), high)
        C.black(m, radius, holes)
        C.foot(m, 2.72)
        C.rim(m, top, high)

    for o in new(shell):
        for v in o.data.vertices:
            v.co.x += lean(v.co.z)
            if LEVEL > 3 and v.co.z > FLOOR - 0.3 and v.co.x * side < CUT - 0.10:
                v.co.x = side * (CUT - 0.10)
    c = Vector((side * middle, C.WING.y, high + 0.05))
    if LEVEL == 3:
        ball(at(c - UP * 0.01), top - 0.02, 0.88, 0.45)
        return
    r, reach = top - 0.02, middle - CUT

    def half(name, r, mat, wobble):
        prof = [(r * math.cos(math.pi / 2 * i / 90), r * math.sin(math.pi / 2 * i / 90)) for i in range(91)]
        spots = lambda v: 0.42 + 0.35 * max(0.0, noise.noise(v * 0.9))  # noqa: E731
        o = Y.turned(name, prof, mat, at(c), wobble, 256, rust=spots)
        b = bmesh.new()
        b.from_mesh(o.data)
        bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(side * CUT, 0, 0), plane_no=(-side, 0, 0), clear_outer=True)
        b.to_mesh(o.data)
        b.free()

    half("dome", r, "dome iron", 0.006)
    half("inside", r - 0.13, "black", 0.0)
    ring = math.sqrt(r * r - reach * reach)
    verts, n = [], 96
    for i in range(n + 1):  # the forged edge of the opening
        t = math.pi * i / n
        d = Vector((0, math.cos(t), math.sin(t)))
        for q, x in ((-0.17, 0.10), (-0.17, -0.05), (-0.15, -0.07), (0.03, -0.07), (0.05, -0.05), (0.05, 0.10)):
            verts.append(Vector((side * (CUT + x), c.y, c.z)) + d * (ring + q))
    faces = [(i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + (j + 1) % 6, i * 6 + 6 + j)[::side] for i in range(n) for j in range(6)]
    o = Y.mesh("edge", verts, faces, "iron", rust=[0.45] * len(verts), edge=[1.0] * len(verts))
    o.data.set_sharp_from_angle(angle=math.radians(35))
    # its floor, a step above the roof
    pts = [(side * max(CUT - 0.12, middle + (top - 0.05) * math.cos(2 * math.pi * i / 128)), C.WING.y + (top - 0.05) * math.sin(2 * math.pi * i / 128), high) for i in range(128)]
    Y.mesh("sill", [Vector(q) for q in pts], [tuple(range(128))[::side]], "straw", False, metres=pts, height=[3.0] * 128, below=[99.0] * 128, crease=[0.0] * 128, tone=[0.5] * 128)


def slim(front):
    """[12] The gate tower; [30] its twin behind. From level 3 [31] slimmer, one storey higher, with four more slits."""
    T.PART = "gate" if front else "back-tower"
    m = at((0, C.GATE.y if front else -C.GATE.y, 0))
    turn = 0 if front else 180
    if LEVEL > 2:
        high, top, dome = (8.40, 0.76, 0.79) if front else (7.60, 0.96, 1.00)
    else:
        high, top, dome = 6.0, 1.0, 1.03
    radius = taper(1.28, top, high)
    holes = [Hole(turn + math.degrees(x / 1.08), 3.98, 0.15, 1.42, C.almond) for x in (-0.38, -0.127, 0.127, 0.38)]  # [15]
    if front:
        holes += [Hole(s * 47, 2.35, 0.40, 1.50, C.almond) for s in (-1, 1)]  # [16]
    if LEVEL > 2:
        holes += [Hole(turn + d, high - 1.42, 0.21, 0.96, C.almond) for d in (-57, -19, 19, 57)]
    tower(m, radius, high, holes, "gate", dome, 1.10, 0.3 if front else 0.6, foot=not front)
    if front:
        C.foot(m, 1.28, True)
        C.door()


def iron_crown():
    """[32] Level 3: the iron ring of level 1 stands on the roof, round the disc."""
    T.PART = "crown"
    r = 2.12
    for i in range(6):
        a = math.radians(90 + 60 * i)
        p = T.around(a, r, FLOOR)
        Y.brick("iron", (0.17, 0.17, 1.30), at(p + UP * 0.64) @ Matrix.Rotation(a, 4, "Z"), 0.004)
        Y.turned("neck", [(0.07, 1.26), (0.13, 1.30), (0.13, 1.34), (0.07, 1.38)], "iron", at(p), 0, 32, rust=lambda v: 0.3)
        C.ball("iron", p + UP * 1.46, 0.155)
    C.torus("iron", Vector((0, 0, FLOOR + 1.0)), X, Vector((0, 1, 0)), r, 0.048)


def bare_roof():
    """Ring and floor of the roof [3-5], without disc and small dome [1, 2]."""
    for o in roof():
        if o.name.startswith(("disc", "dome")):
            bpy.data.objects.remove(o)


def low_dome():
    """[37] Level 4: the disc is raised to a drum under a broad low dome."""
    T.PART = "crown"
    tower(Matrix(), taper(1.96, 1.92, FLOOR + 0.98, FLOOR - 0.05), FLOOR + 0.98, [], "disc", 0, foot=False, z0=FLOOR - 0.05)
    r, z = 1.97, FLOOR + 1.02
    spots = lambda v: 0.40 + 0.35 * max(0.0, noise.noise(v * 0.9))  # noqa: E731
    Y.turned("dome", [(r - 0.05, z), (r, z)] + [(r * math.cos(math.pi / 2 * i / 80), z + 0.05 + 1.12 * math.sin(math.pi / 2 * i / 80)) for i in range(81)], "dome iron", Matrix(), 0.008, 256, rust=spots)


def keep():
    """[38-41] Level 5: a second storey, a great rusty dome and an iron pole with a ball."""
    T.PART = "crown"
    high = 10.05
    radius = taper(2.58, 1.86, high, FLOOR - 0.05)
    holes = [Hole(turn + s * d, 8.62, 0.25, 1.05, C.almond) for turn in (0, 180) for s in (-1, 1) for d in (32, 47, 62, 77)]
    tower(Matrix(), radius, high, holes, "wing", 1.88, 1.0, 1.0, False, FLOOR - 0.05, 1024)
    T.PART = "pole"
    Y.turned("collar", [(0.34, 11.98), (0.34, 12.14), (0.20, 12.22), (0.10, 12.24)], "iron", Matrix(), 0, 48, rust=lambda v: 0.5)
    Y.rod("iron", (0, 0, 11.9), (0, 0, 14.05), 0.125, 0.105, 20)
    C.ball("iron", (0, 0, 14.25), 0.31)


def tall_posts():
    """[33] Level 3: the path posts are three drums high, narrow, with a red top."""
    T.PART = "path"
    for s in (-1, 1):
        for y in (-6.75, -7.95, -9.15):
            m = at((s * 1.44, y, 0)) @ Matrix.Rotation(random.uniform(0, 6), 4, "Z")
            side, step = [], 0.74
            for i in range(3):
                r, z = 0.37 - 0.035 * i, step * i
                side += [(r - 0.06, z), (r, z + 0.05), (r, z + 0.17), (r - 0.04, z + 0.22), (r - 0.11, z + 0.36), (r - 0.13, z + 0.60), (r - 0.10, z + step - 0.02)]
            fine = [tuple(p[j] + (q[j] - p[j]) * k / 5 for j in (0, 1)) for p, q in zip(side, side[1:]) for k in range(5)] + [side[-1]]
            o = C.dry(Y.turned("drum", fine, "gate", m, 0.02, 96))
            o.data.attributes["crease"].data.foreach_set("value", [max(0.0, 0.8 - abs((v.co.z + 0.04) % step - 0.04) * 9) for v in o.data.vertices])
            for i in range(3):  # the thick band of each drum is brick red
                r, z = 0.37 - 0.035 * i, step * i
                C.dry(Y.turned("band", [(r - 0.02, z + 0.04), (r + 0.012, z + 0.06), (r + 0.012, z + 0.16), (r - 0.02, z + 0.18)], "brick", m, 0.012, 96))
            z = step * 3
            C.dry(Y.turned("top", [(0.17, z - 0.04), (0.29, z), (0.29, z + 0.09), (0.26, z + 0.12), (0, z + 0.13)], "brick", m, 0.012, 96))


def build():
    g = T.Graph("silver")
    M["silver"] = g.finish((0.62, 0.61, 0.60), 0.55, metal=0.2)
    random.seed(373)
    body()
    random.seed(3821)
    if LEVEL < 4:
        roof()
    else:
        bare_roof()
    for s in (-1, 1):
        random.seed(3830 + s)
        (C.wing if LEVEL < 3 else wing)(s)
    random.seed(3840)
    slim(True) if LEVEL > 2 else C.gate()
    random.seed(3850)
    (C.posts if LEVEL < 3 else tall_posts)()
    if LEVEL == 1:
        [C.iron_ring(s) for s in (-1, 1)]
    else:
        random.seed(3860)
        back_doors()
        slim(False)
        for i, (end, s) in enumerate((e, s) for e in ("front", "back") for s in (-1, 1)):
            random.seed(3870 + i)
            corner(s, end)
            bridge(s, end)
    random.seed(3890)
    {3: iron_crown, 4: low_dome, 5: keep}.get(LEVEL, lambda: None)()
    for o in bpy.data.objects:  # nothing below the ground; then to its place on the plot
        if o.type == "MESH":
            for v in o.data.vertices:
                v.co.z = max(v.co.z, 0.0)
            o.data.transform(Matrix.Translation(C.PLACE))


def wider(meadow):
    """More grass behind and beside, for the taller picture of level 5: the same meadow, turned and moved."""
    tile = bpy.data.collections.new("meadow")
    for o in meadow:
        tile.objects.link(o)
    for x, y, turn in ((-62, 0, 0), (62, 0, 0), (-62, 80, math.pi), (0, 80, math.pi), (62, 80, math.pi)):
        e = bpy.data.objects.new("more", None)
        e.instance_type, e.instance_collection = "COLLECTION", tile
        e.location, e.rotation_euler.z = (x, y, -0.02), turn
        bpy.context.collection.objects.link(e)


if __name__ == "__main__":
    import time
    start = time.time()
    build()
    print("built in", round(time.time() - start), "s")
    points = [v.co for o in bpy.data.objects if o.type == "MESH" for v in o.data.vertices]
    print("size", [(round(min(p[i] for p in points), 2), round(max(p[i] for p in points), 2)) for i in range(3)])
    s, bg, sun, so, cam, co = T.studio(max(20, int(64 * K)))
    METRE = 1280 / 17.6  # pixels to the metre in the sheet, the same at every level

    def shot(name, pitch, back, target, dist, size):
        p, side = math.radians(pitch), 1 if back else -1
        co.location = Vector(target) + Vector((0, side * dist * math.cos(p), dist * math.sin(p)))
        co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
        s.render.resolution_x, s.render.resolution_y = (int(x * K) for x in size)
        s.render.filepath = f"{OUT}/{name}.png"
        bpy.ops.render.render(write_still=True)

    for view in VIEWS.split(","):  # light and cameras of citadel.py; level 5 needs a taller picture, at the same scale
        if view == "game":
            import field
            meadow = new(field.battlefield, (8.2, 11.5), (0.0, -7.6))
            if LEVEL == 5:
                wider(meadow)
            field.dwarves(MEDIA, C.SPOTS)
            s.render.film_transparent = False
            bg.inputs["Strength"].default_value, sun.energy, sun.angle = 0.80, 2.6, math.radians(9)
            so.rotation_euler = (math.radians(46), 0, math.radians(-42))
            cam.type, cam.angle, cam.sensor_fit = "PERSP", math.radians(54), "HORIZONTAL"
            size = (2048, 1152)
            if LEVEL == 5:  # the same camera and scale, with more picture above
                size = (2048, 1400)
                cam.shift_y = (1400 - 1152) / 2 / 2048
            shot("game", 38, False, (0, 1.0, 0), 20.0 / math.tan(math.radians(27)), size)
            cam.shift_y = 0
        else:
            bg.inputs["Strength"].default_value, sun.energy = 0.95, 2.3
            so.rotation_euler = (math.radians(48), 0, math.radians(-28) + (math.pi if view == "back" else 0))
            tall = 1480 if LEVEL == 5 else 1280
            cam.type, cam.sensor_fit, cam.ortho_scale = "ORTHO", "HORIZONTAL", 17.6
            shot(view, 0 if view == "front" else 38, view == "back", (0, 0, 5.4 if LEVEL == 5 else 3.4), 60, (1280, tall))
