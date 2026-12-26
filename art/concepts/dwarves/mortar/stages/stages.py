"""Sides and construction stages of the Dwarf Mortar (T471), from the solid of VA02.

    blender -b --factory-startup -t 7 -P stages.py -- <stage 1|2|3> <pictures,...> <out_dir> <warlords-media> [scale 0..1]

Every stage starts from ../character/character.py: a part is there or not, so nothing moves from one
stage to the next. New are only the insides that the finished machine hides: the open bowl, the seat of
the trunnions in the brackets, the inside of barrel and furnace. The carpentry comes from the Armory
(armory/stages/stages.py), crane and Smiths from the Tower (tower-dwarf/stages/site.py). What stands
in each stage follows WBC2 (BWMOz.RLE). Metres, front -Y, `left` is the building's own left (+X);
u, v as in the character: u to the back along the beams, v to the near beam.

Pictures: front, left, back, right   one machine without crane, stock and people: stage 3 straight
                                     on, stages 1 and 2 from 30 degrees above, one scale
          high, rear                 game angle, front and back, with the crane
          game                       the whole site on the meadow of VA02
          flat-front, flat-left ...  straight on without timber, for check_sides.py
`game` goes alone; the others can share one run, each hides what it does not show.
"""
import importlib.util
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

HERE = Path(__file__).resolve().parent
STAGE, NAMES, OUT, MEDIA, *rest = sys.argv[sys.argv.index("--") + 1:]
STAGE, VIEWS, K = int(STAGE), NAMES.split(","), float(rest[0]) if rest else 1.0


def borrow(name, path, *args):
    """Load a script that reads its command line when it is imported."""
    sys.argv = [str(path), "--", *map(str, args)]
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(name, path)
    module = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


A = borrow("armory_stages", HERE.parents[1] / "armory/stages/stages.py", STAGE, NAMES, OUT, MEDIA, K)
C = borrow("mortar", HERE.parent / "character/character.py", NAMES, OUT, MEDIA, K)
S, Y, T, M = A.S, C.Y, C.T, C.M
UP, BACK, NEAR, AXIS, HOOP, at, radius, turned, soft = C.UP, C.BACK, C.NEAR, C.AXIS, C.HOOP, C.at, C.radius, C.turned, C.soft
bar, pole = S.bar, S.pole

CASE = {1: 0.55, 2: 2.24}  # top of the open furnace
BED = 1.25                 # rammed clay in the bowl: the casting bed, brown in WBC2
DECK = {1: 1.10, 2: 3.03}  # platform of the trestle at the far beam
SMITH = 1.6                # the match draws buildings 0.625 times as large (T420): a dwarf of 2.24 m here
SIZE = 1.2                 # of the crane; its tip hangs over the middle of the barrel
CRANE = Matrix.Translation((0.903, -0.44, 0)) @ Matrix.Scale(-1, 4, Vector((1, 0, 0))) @ Matrix.Scale(SIZE, 4)
TIP = at(AXIS, 0)
# parts of the finished machine that stand in each stage; stock() lays out the others
FRAME = ("beam-near", "beam-far", "bracket-near", "bracket-far", "axle-near", "axle-far", "knob-near", "knob-far", "bowl", "hoop")
HAVE = {1: FRAME, 2: FRAME + ("barrel", "rivets", "trunnion-near", "trunnion-far")}


def placed(matrix, make, *args):
    """Run `make` round the origin, set what it built in place and return it."""
    before = set(bpy.data.objects)
    make(*args)
    new = [o for o in bpy.data.objects if o not in before]
    S.move(new, matrix)
    return new


# ---------------------------------------------------------------- the machine under work
def seat(o, side):
    """The bracket as it is before the barrel lies on it: hollow for the drum and for the egg."""
    half = [(0.68, 1.00), (0.68, 1.12)] + [(0.45 + 0.21 * (1 - t) ** 2.2, 1.14 + 0.92 * t) for t in (i / 40 for i in range(41))]
    r = 0.525
    half = [(x, z) for x, z in half if x * x + (z - C.AXLE) ** 2 > r * r]
    a = math.atan2(half[-1][1] - C.AXLE, half[-1][0])
    arc = [(r * math.cos(t), C.AXLE + r * math.sin(t)) for t in (a + (-math.pi - 2 * a) * i / 40 for i in range(1, 40))]
    T.PART = o["part"]
    raw = Y.plate("mount", half + arc + [(-x, z) for x, z in reversed(half)], 0.50, Y.basis(at(AXIS, side * 1.54), BACK, UP), 0.022)
    egg = turned("egg", [(0.0, 0.45)] + [(radius(z), z) for z in (0.45 + 4.5 * (i / 80) ** 1.6 for i in range(1, 81))] + [(0.0, 4.95)], "bowl", C.BARREL, 192, 0.0, 0.0)
    b = bmesh.new()
    b.from_mesh(egg.data)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(egg.data)
    b.free()
    m = raw.modifiers.new("egg", "BOOLEAN")
    m.operation, m.object, m.solver = "DIFFERENCE", egg, "EXACT"
    done = raw.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    verts, faces = [v.co.copy() for v in done.vertices], [tuple(p.vertices) for p in done.polygons]
    new = Y.mesh("mount", verts, faces, "mount", False, rust=[0.0] * len(verts), edge=[1.0] * len(verts), tone=[0.5] * len(verts))
    new.data.set_sharp_from_angle(angle=math.radians(40))
    for old in (o, raw, egg):
        bpy.data.objects.remove(old)


def only(o, keep):
    """Delete the points of `o` that keep() refuses."""
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.delete(b, geom=[v for v in b.verts if not keep(v.co)], context="VERTS")
    b.to_mesh(o.data)
    b.free()


def weld():
    """The turned iron closes at the back, where its first and last column left a line in the light."""
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and o["part"] in ("barrel", "bowl"):
            b = bmesh.new()
            b.from_mesh(o.data)
            bmesh.ops.remove_doubles(b, verts=b.verts, dist=2e-4)
            b.to_mesh(o.data)
            b.free()


def copy(o):
    new = o.copy()
    new.data = o.data.copy()
    bpy.context.collection.objects.link(new)
    return new


def open_bowl():
    """[8] Its thick edge and the bed of rammed clay inside, where the barrel will stand."""
    T.PART = "bowl"
    r = radius(HOOP)
    turned("bowl edge", soft([(r, HOOP), (r, HOOP + 0.02), (r - 0.13, HOOP + 0.02), (radius(BED) - 0.14, BED - 0.05)], 0.012), "dome iron", C.BARREL, 256, 0.55)
    n, m, verts = 128, 24, [TIP + UP * BED]
    for j in range(1, m + 1):
        for k in range(n):
            v = T.around(math.tau * k / n, (radius(BED) - 0.10) * j / m, BED)
            verts.append(TIP + v + UP * (0.045 * noise.noise(v * 2.6) + 0.022 * noise.noise(v * 9)))
    faces = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
    faces += [(1 + j * n + k, 1 + (j + 1) * n + k, 1 + (j + 1) * n + (k + 1) % n, 1 + j * n + (k + 1) % n) for j in range(m - 1) for k in range(n)]
    Y.mesh("bed", verts, faces, "drum", metres=[(v.x, v.y, 0) for v in verts], height=[9.0] * len(verts), below=[99.0] * len(verts), crease=[0.0] * len(verts), tone=[0.5] * len(verts))


def neck(part):
    """The barrel before its mouth: thick edge and dark inside."""
    T.PART = part
    line = [(radius(4.98), 4.98), (radius(4.98) - 0.004, 5.0), (0.815, 5.0)]
    turned("neck", soft(line, 0.012) + [(0.80, 4.6), (0.80, 3.3)], "bowl", C.BARREL, 256, 0.1)
    turned("deep", [(0.82, 3.35), (0.0, 3.35)], "black", C.BARREL, 64)


def open_case(o, top):
    """[15] The case of the furnace up to `top`: iron plate, open, with its floor."""
    deps = bpy.context.evaluated_depsgraph_get()
    b = bmesh.new()
    b.from_mesh(o.evaluated_get(deps).data)
    bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, top), plane_no=(0, 0, 1), clear_outer=True)
    o.modifiers.clear()
    b.to_mesh(o.data)
    b.free()
    T.PART = "furnace"
    end = lambda z: C.B2 if z < 1.22 else C.B2 + (C.B1 + 0.03 - C.B2) * (z - 1.22) / 0.66 if z < 1.88 else C.B1 + 0.03 - 0.03 * (z - 1.88) / 0.42  # noqa: E731
    ring = lambda z, t: [at(C.B0 + t, -C.WIDE + t, z), at(end(z) - t, -C.WIDE + t, z), at(end(z) - t, C.WIDE - t, z), at(C.B0 + t, C.WIDE - t, z)]  # noqa: E731
    rows = [ring(top, 0.0), ring(top, 0.075)] + [ring(z, 0.075) for z in (1.88, 1.22) if z < top] + [ring(0.22, 0.075)]
    verts = [v for r in rows for v in r]
    faces = [(j * 4 + i, j * 4 + (i + 1) % 4, j * 4 + 4 + (i + 1) % 4, j * 4 + 4 + i) for j in range(len(rows) - 1) for i in range(4)]
    faces.append(tuple(len(verts) - 4 + i for i in range(4)))
    Y.mesh("inside", verts, faces, "dome iron", False, rust=[0.45] * len(verts), edge=[1.0] * len(verts), tone=[0.5] * len(verts))


def unfinished():
    """Take the finished machine down to this stage; returns the parts that wait."""
    waits = {}
    for o in list(bpy.context.scene.objects):
        part = o["part"]
        if part == "furnace":
            if min(v.co.z for v in o.data.vertices) > 2:
                waits.setdefault("lid", []).append(o)
            else:
                open_case(o, CASE[STAGE])
        elif part == "rivets" and STAGE == 1:
            high = copy(o)
            only(o, lambda p: p.z < HOOP)
            only(high, lambda p: p.z > HOOP)
            waits["egg"] = waits.get("egg", []) + [high]
        elif part in HAVE[STAGE]:
            if part.startswith("bracket"):
                seat(o, 1 if part.endswith("near") else -1)
        elif part == "barrel" or part.startswith("trunnion"):
            waits.setdefault("egg", []).append(o)
        elif part == "mouth" and not o.name.startswith("lip") or o.name.startswith("ember"):
            bpy.data.objects.remove(o)  # the bore belongs to the barrel, the fire comes last
        elif part in ("mouth", "spikes"):
            waits.setdefault("lip", []).append(o)
        elif part in ("grate", "large-knobs") or part.startswith("collar"):
            waits.setdefault("lid", []).append(o)
        else:
            waits.setdefault(part, []).append(o)
    if STAGE == 1:
        open_bowl()
        before = set(bpy.data.objects)
        neck("stock")
        waits["egg"] += [o for o in bpy.data.objects if o not in before]
    else:
        neck("barrel")
    return waits


# ---------------------------------------------------------------- timber
def trestle(u0, u1, v0, v1, deck, inner, rail=True):
    """A bay of scaffold outside a beam; its planks reach in to v = inner."""
    s = 1 if v1 > 0 else -1
    v0, v1, inner = abs(v0), abs(v1), abs(inner)
    p = lambda u, v, z: at(u, s * v, z)  # noqa: E731
    for u in (u0, u1):
        for v in (v0, v1):
            pole("post", p(u, v, 0), p(u, v, deck + (1.10 if rail and v == v1 else -0.05) + random.uniform(0, 0.12)), 0.080, r2=0.064)
            S.lashing(p(u, v, deck - 0.16), UP, 0.12)
            if deck > 2:
                S.lashing(p(u, v, 1.45), UP, 0.12)
        pole("post", p(u, inner + 0.06, deck - 0.09), p(u, v1 + 0.20, deck - 0.09), 0.055)
        if deck > 2:
            pole("post", p(u, v0 - 0.12, 1.45), p(u, v1 + 0.20, 1.45), 0.055)
            pole("post", p(u, v0, 1.55), p(u, v1, 2.75), 0.042)
    for z, v in [(deck - 0.19, v1 + 0.09), (deck - 0.19, v0 + 0.09)] + [(deck + 0.92, v1 + 0.09)] * rail + [(1.38, v1 + 0.09)] * (deck > 2):
        pole("post", p(u0 - 0.24, v, z), p(u1 + 0.24, v, z), 0.052)
    if deck > 2:
        pole("post", p(u0, v1 + 0.11, 0.30), p(u1, v1 + 0.11, 1.30), 0.042)
        pole("post", p(u1, v1 + 0.11, 1.50), p(u0, v1 + 0.11, deck - 0.30), 0.042)
    n = round((v1 + 0.12 - inner) / 0.25)
    for k in range(n):
        e = random.uniform(-0.06, 0.06)
        v = inner + 0.125 + (v1 + 0.12 - inner) * k / n
        bar("cap", p(u0 - 0.18 + e, v, deck), p(u1 + 0.18 + e, v, deck), 0.235, 0.055, NEAR)


def works():
    """What holds the parts until all of it is tied together, and where the Smiths stand."""
    for u in (AXIS - 0.33, AXIS + 0.33):  # crib and wedges under the bowl
        bar("post", at(u, -0.98, 0.19), at(u, 0.98, 0.19), 0.30, 0.38, BACK)
        for s in (-1, 1):
            bar("cap", at(u, s * 0.42, 0.44), at(u, s * 0.80, 0.55), 0.24, 0.12, BACK)
    for u in (0.24, 3.10):  # the two beams kept apart
        bar("post", at(u, -1.06, 0.55), at(u, 1.06, 0.55), 0.24, 0.24, BACK)
    trestle(0.78, 2.62, -2.38, -3.14, DECK[STAGE], -1.80 if STAGE == 2 else -2.28)
    if STAGE == 1:
        for s, places in ((1, (0.62, 2.35, 4.75)), (-1, (3.35, 4.75))):  # stakes keep the beams in line
            for u in places:
                bar("post", at(u, s * 1.94, 0), at(u, s * 1.94, 1.32), 0.15, 0.15, BACK)
                bar("post", at(u, s * 2.62, 0.03), at(u, s * 2.0, 1.02), 0.11, 0.11, BACK)
        return
    A.ladder(at(4.05, -2.80, 0), at(2.86, -2.80, DECK[2] + 0.95), NEAR)
    A.ladder(at(-1.62, 0, 0), at(0.62, 0, 5.12), NEAR)  # against the open neck
    trestle(3.30, 4.90, 2.12, 2.80, 1.05, 2.02, False)


# ---------------------------------------------------------------- crane, stock and people
def sling(objects, top):
    """Three ropes from the load to the hook, and the rope of the crane."""
    T.PART = "crane"
    end = Vector((*TIP.xy, 8.65 * SIZE))
    hook = Vector((*TIP.xy, top + 1.25))
    pole("rope", end, hook, 0.032, 8)
    S.ring(hook - UP * 0.09, NEAR, 0.10, 0.024, "iron")
    for d in (90, 210, 330):
        pole("rope", TIP + S.polar(d, objects, top), hook - UP * 0.17, 0.024, 8)


def crane(waits):
    """The one treadwheel crane: a tub of rivets in stage 1, the mouth with its spikes in stage 2."""
    new = placed(CRANE, S.crane)
    bpy.context.view_layer.update()
    tub = []
    for o in new:
        ps = [o.matrix_world @ v.co for v in o.data.vertices]
        far = max((p - TIP).xy.length for p in ps)
        if far < 0.60 and min(p.z for p in ps) < 8.2 * SIZE:
            if max(p.z for p in ps) > 8.2 * SIZE or o.name.startswith(("heap", "pole")) or STAGE == 2:
                bpy.data.objects.remove(o)  # rope and clay of the Tower
            else:
                tub.append(o)
    if STAGE == 2:
        lift = 1.65
        S.move(waits.pop("lip"), Matrix.Translation(UP * lift))
        for o in bpy.context.scene.objects:
            if o.type == "MESH" and o["part"] in ("mouth", "spikes"):
                o["part"] = "crane"
        sling(1.00, 5.29 + lift)
        return
    lift = 1.15
    S.move(tub, Matrix.Translation(UP * lift))
    bottom = 2.05 * SIZE + lift
    T.PART = "crane"
    rivet_heap(Vector((*TIP.xy, bottom + 0.36 * SIZE)), 0.36, 0.14, 130)
    sling(0.36, bottom + 0.44 * SIZE)


def rivet_heap(p, r, high, count):
    """Loose rivets, in a tub."""
    turned("coal", [(r, -0.02), (r * 0.55, high * 0.55), (0.0, high * 0.8)], "bowl", Matrix.Translation(p), 48, 0.0, 0.01)
    spots = []
    for _ in range(count):
        q = S.polar(random.uniform(0, 360), r * math.sqrt(random.random()) * 0.95, 0)
        spots.append((p + q + UP * (high * 0.85 * (1 - q.length / r) + 0.01), Vector((random.uniform(-1, 1), random.uniform(-1, 1), 1.2)).normalized()))
    Y.rivets(spots, 0.060, "stud", 5, 16)


def tub(x, y):
    """Rivets on the ground."""
    for i in range(16):
        d = 360 * (i + 0.5) / 16
        p = Vector((x, y, 0))
        bar("cap", p + S.polar(d, 0.40, 0.02), p + S.polar(d, 0.48, 0.62), 0.185, 0.045, S.polar(d + 90, 1, 0))
    for z, q in ((0.14, 0.445), (0.48, 0.490)):
        S.ring(Vector((x, y, z)), UP, q, 0.022, "iron", 32)
    rivet_heap(Vector((x, y, 0.50)), 0.42, 0.18, 170)


def brazier(x, y):
    """Coals in an iron pan on legs: rivets go in cold and come out red."""
    p = Vector((x, y, 0))
    turned("pan", soft([(0.0, 0.62), (0.34, 0.64), (0.60, 0.92), (0.64, 0.92), (0.62, 0.88), (0.50, 0.74)], 0.02), "mount", Matrix.Translation(p), 64, 0.5)
    for d in (30, 150, 270):
        bar("iron", p + S.polar(d, 0.62, 0), p + S.polar(d, 0.36, 0.68), 0.07, 0.04, S.polar(d + 90, 1, 0), 0)
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and o.data.materials[0].name == "iron" and "rust" not in o.data.attributes:
            o.data.attributes.new("rust", "FLOAT", "POINT")
    turned("coals", [(0.55, 0.84), (0.30, 0.93), (0.0, 0.96)], "ember", Matrix.Translation(p), 48, 0.0, 0.02)
    for _ in range(46):
        q = S.polar(random.uniform(0, 360), 0.52 * math.sqrt(random.random()), 0)
        Y.brick("bowl", (0.13, 0.11, 0.10), Matrix.Translation(p + q + UP * (0.95 - 0.13 * q.length)) @ Matrix.Rotation(random.uniform(0, 3), 4, "Z") @ Matrix.Rotation(random.uniform(0, 1), 4, "X"), 0.02)


def timbers(x, y, wide, high, long, w, h, mat):
    """Timbers along x in a straight pile, on two sleepers."""
    for j in range(wide):
        for k in range(high):
            e = random.uniform(-.07, .07)
            bar(mat, (x - long / 2 + e, y + j * (w + .04), .17 + h * (k + .5)), (x + long / 2 + e, y + j * (w + .04), .17 + h * (k + .5)), h * .96, w, UP, rough=.010)
    for f in (-0.32, 0.32):
        bar("post", (x + long * f, y - w, .08), (x + long * f, y + wide * (w + .04), .08), .15, .16)


def rests(x, y, w, d, h=.24, n=2):
    """Sleepers under something round or flat."""
    for i in range(n):
        q = y + d * ((i + 0.5) / n - 0.5) * 1.3
        bar("post", (x - w / 2, q, h / 2), (x + w / 2, q, h / 2), h, .22, UP)


def ground(group, x, y, low, z, turn=0.0, middle=None):
    """Set a part down: its height `low` comes to `z`."""
    c = middle or TIP
    S.move(group, Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Translation(-c - UP * low))
    for o in group:
        o["part"] = "stock"


def stock(waits):
    """What waits for its turn, in straight rows; they are the parts of the machine itself."""
    T.PART = "stock"
    if STAGE == 1:
        ground(waits.pop("egg"), 7.6, 0.6, HOOP, 0.26, 45)
        rests(7.6, 0.6, 3.5, 2.2, .26, 3)
        timbers(-8.6, -6.2, 4, 2, 3.2, .34, .28, "post")
        timbers(-4.2, -7.4, 5, 3, 3.0, .42, .10, "cap")
        for k in range(5):  # plates for the case of the furnace
            Y.brick("oxblood", (1.62, 1.86, 0.075), Matrix.Translation((4.7 + random.uniform(-.03, .03), -6.2, 0.24 + 0.085 * k)), 0.004)
        rests(4.7, -6.2, 1.9, 1.5, .20)
        brazier(0.4, -6.6)
        tub(1.9, -7.2)
    else:
        ground(waits.pop("band"), 7.7, 1.4, 3.02, 0.26)
        rests(7.7, 1.4, 3.6, 2.2, .26, 3)
        ground(waits.pop("mantle"), 7.7, -3.2, 3.73, 0.26)
        rests(7.7, -3.2, 3.5, 2.2, .26, 3)
        ground(waits.pop("lid"), 3.0, -7.0, 2.27, 0.62, -45, at((C.B0 + C.B1) / 2, 0))
        for x in (2.45, 3.55):
            for y in (-7.45, -6.55):
                bar("post", (x, y, 0), (x, y, 0.62), .20, .20, (1, 0, 0))
        n = 0
        for s, side in ((-1, "far"), (1, "near")):  # hoses on boards, bends to the back
            for i in range(3):
                x = -7.6 + 0.92 * n
                u = C.B0 + 0.30 + 0.53 * i
                group = waits.pop(f"hose-{side}-{i}")
                lay = Y.basis(Vector((x, -7.9, 0.29)), Vector((s, 0, 0)), Vector((0, 1, 0))) @ Y.basis(at(u, s * 0.9), NEAR * s, UP).inverted()
                S.move(group, lay)
                for o in group:
                    o["part"] = "stock"
                n += 1
        for y in (-7.6, -6.9, -6.1):
            bar("cap", (-8.2, y, .06), (-2.4, y, .06), .10, .40, UP)
        brazier(0.2, -6.4)
        tub(5.6, -7.0)
    for group in waits.values():
        for o in group:
            bpy.data.objects.remove(o)


def job(p, to, frame, clip="Attack"):
    """A Smith at p who looks at `to`."""
    return p[0], p[1], p[2], math.degrees(math.atan2(to[0] - p[0], p[1] - to[1])), clip, frame


def crew():
    """Everyone has a job."""
    walk = (*(CRANE @ Vector((7.5, .7, 0))).xy, .16, 270, "Walk", 8)
    trestle_man = job(at(1.75, -2.72, DECK[STAGE] + .03), at(AXIS, 0), 10)
    if STAGE == 1:
        return [walk, trestle_man, job(at(1.0, 3.0), at(1.5, 1.8), 14), job(at(4.4, 3.1), at(4.4, 1.0), 9),
                job((-1.3, -7.0, 0), (0.4, -6.6), 11), job((5.0, -2.0, 0), (7.4, .4), 16), job((4.6, -8.1, 0), (4.7, -6.2), 12), job((-6.2, -4.6, 0), (-8.2, -5.8), 10)]
    return [walk, trestle_man, job(at(4.1, 2.5, 1.09), at(4.1, 0), 14), job((-1.4, -6.7, 0), (0.2, -6.4), 11), job((5.2, 1.9, 0), (7.7, 1.4), 9),
            job((5.3, -4.2, 0), (7.7, -3.2), 16), job((1.4, -7.8, 0), (3.0, -7.0), 12), job((-5.3, -9.2, 0), (-5.3, -7.0), 10)]


# ---------------------------------------------------------------- put together
def main():
    assert VIEWS == ["game"] or "game" not in VIEWS
    C.build()
    weld()
    random.seed(471)
    if STAGE < 3:
        waits = unfinished()
        T.PART = "works"
        works()
        if any(v in ("game", "high", "rear") for v in VIEWS):
            crane(waits)
        if VIEWS == ["game"]:
            stock(waits)
            S.JOBS = {STAGE: crew()}
            S.people()
            for i in range(len(S.JOBS[STAGE])):
                bpy.data.objects[f"smith{i}"].scale = (SMITH,) * 3
        else:
            [bpy.data.objects.remove(o) for group in waits.values() for o in group]
    s, bg, sun, so, cam, co = T.studio(max(16, int(40 * K)))
    deps = bpy.context.evaluated_depsgraph_get()
    for name in ("SIZE", "BODY"):  # with and without its timber
        low, high = Vector((99, 99, 99)), Vector((-99, -99, -99))
        for o in bpy.context.scene.objects:
            if o.type == "MESH" and o.get("part") not in ("crane", "stock", None) and not (name == "BODY" and o["part"] == "works"):
                for v in o.evaluated_get(deps).data.vertices:
                    p = o.matrix_world @ v.co
                    low, high = Vector(map(min, low, p)), Vector(map(max, high, p))
        print(name, STAGE, *(round(v, 2) for v in (*low, *high)))

    def shot(name, pitch, turn, target, dist, size):
        p, t = math.radians(pitch), math.radians(turn)
        co.location = Vector(target) + dist * Vector((math.sin(t) * math.cos(p), -math.cos(t) * math.cos(p), math.sin(p)))
        co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
        s.render.resolution_x, s.render.resolution_y = (int(v * K) for v in size)
        s.render.filepath = f"{OUT}/{name}.png"
        bpy.ops.render.render(write_still=True)

    if VIEWS == ["game"]:  # light and camera of VA02
        import field
        field.battlefield((9.5, 13.5), (-2.6, -3.0), (-15.0, -13.5), 22, 42000)
        s.render.film_transparent = False
        bg.inputs["Strength"].default_value, sun.energy, sun.angle = 0.80, 2.6, math.radians(9)
        so.rotation_euler = (math.radians(46), 0, math.radians(-42))
        cam.type, cam.angle = "PERSP", math.radians(54)
        shot("game", 38, 0, (0, 0.5, 0), 20.0 / math.tan(math.radians(27)), (2048, 1152))
        return
    turns = {"front": 0, "left": 90, "back": 180, "right": 270}
    bg.inputs["Strength"].default_value, sun.energy = 0.95, 2.3
    cam.type = "ORTHO"
    for view in VIEWS:
        for o in bpy.context.scene.objects:
            if o.type == "MESH":
                o.hide_render = o["part"] == "crane" and view not in ("high", "rear") or o["part"] == "works" and view.startswith("flat")
        turn = turns.get(view.split("-")[-1], 180 if view == "rear" else 0)
        so.rotation_euler = (math.radians(48), 0, math.radians(-28 + turn))
        if view in ("high", "rear"):
            cam.ortho_scale = 17.0
            shot(view, 38, turn, (-3.3, 0, 4.3), 60, (2048, 1536))
        else:
            flat = STAGE == 3 or view.startswith("flat")
            cam.ortho_scale = 8.8  # one scale for all stages
            shot(view, 0 if flat else 30, turn, (0, 0, 2.65 if flat else 2.2), 60, (2048, 2048))


if __name__ == "__main__":
    main()
