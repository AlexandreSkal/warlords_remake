"""Sides of the clay Citadel at its five levels and its construction stages (T392), from the solid of T382.

    blender -b --factory-startup -t 10 -P stages.py -- <level 1..5> <stage 1|2|3> <pictures,...> <out_dir> <warlords-media> [scale 0..1]

Everything starts from ../levels/levels.py, the solid of the approved concepts. Stages 1 and 2, only
of level 1, are the finished surface itself, cut at a height: nothing moves from one stage to the
next. cut() and the carpentry come from the Armory (armory/stages/stages.py), crane, shutters and
Smiths from the Tower (tower-dwarf/stages/site.py). Metres, front -Y, `left` is the building's own
left (+X). Works are built round the main body, stock and people on the 16 m plot.

Pictures: front, left, back, right   one building without props, crane, stock and people: stage 3
                                     straight on, stages 1 and 2 from 30 degrees above, one scale
          high, rear                 game angle, front and back, with the crane
          game                       the whole site on the meadow of the concepts
          flat-front, flat-left ...  straight on without timber, for check_sides.py
          props                      iron rings with banners and path posts alone (stage 3)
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
LEVEL, STAGE, NAMES, OUT, MEDIA, *rest = sys.argv[sys.argv.index("--") + 1:]
LEVEL, STAGE, VIEWS, K = int(LEVEL), int(STAGE), NAMES.split(","), float(rest[0]) if rest else 1.0
assert STAGE == 3 or LEVEL == 1, "only level 1 is built from nothing"


def borrow(name, path, *args):
    """Load a script that reads its command line when it is imported."""
    sys.argv = [str(path), "--", *map(str, args)]
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(name, path)
    module = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


A = borrow("armory_stages", HERE.parents[1] / "armory/stages/stages.py", STAGE, NAMES, OUT, MEDIA, K)
L = borrow("levels", HERE.parent / "levels/levels.py", LEVEL, NAMES, OUT, MEDIA, K)
C, S, Y, T = L.C, A.S, A.Y, A.T
UP, X, PLACE, polar, bar, pole = C.UP, C.X, C.PLACE, S.polar, S.bar, S.pole

WALL = {1: 1.35, 2: 5.25}        # lowest top of the main wall
WINGS = {1: 1.10, 2: 3.74}       # tops of the two wings
GATE = {1: 1.62, 2: 5.56}        # top of the gate tower
S.THICK, S.LIFT = 0.70, 0.17
DOOR, HEAD = 0.76, 3.12          # half width and height of the doorway
DECK, SILL = 3.75, 2.12          # platforms: at the back, and under the two windows
CRANE, SHIFT = 1.5, Vector((2.7, 3.2, 0))
PROPS = ("ring-left", "ring-right", "path")


# ---------------------------------------------------------------- walls under work
def top_at(deg):
    """Whole layers, up and down once round; they change behind the gate, the wings and once at the back."""
    return WALL[STAGE] + S.LIFT * (0, 1, 2, 1)[(0 if deg % 360 < 96 else 1 if deg % 360 < 180 else 2 if deg % 360 < 264 else 3)]


S.top_at = top_at


def shift(o, by):
    o.data.transform(Matrix.Translation(by))
    return o


def opening(seg, radius, y=0.0):
    """Underside of the doorway above column i of a wall, None beside it."""
    def low(i):
        a = 2 * math.pi * i / seg - math.pi
        x = abs(radius * math.sin(a))
        return HEAD * (1 - x / DOOR) ** (1 / 2.2) if x < DOOR and abs(a) < math.pi / 2 else None
    return low


def lower(o, centre, seg, level, radius, thick, doorway=0.0):
    """Cut a round wall standing at `centre` down to level(degrees), hollow; doorway: radius at which it is measured."""
    shift(o, -centre)
    low = opening(seg, doorway) if doorway else lambda i: None

    def top(i):
        a = 2 * math.pi * i / seg - math.pi
        z = level(math.degrees(a)) + 0.035 * noise.noise(T.around(a, 3.0, 7) + centre) + 0.02 * noise.noise(T.around(a, 14.0, 3) + centre)
        return 0.12 if STAGE == 1 and low(i) is not None else z

    return shift(A.cut(o, seg, top, lambda z: radius(z) - thick, 0.0, low if STAGE == 2 and doorway else None), centre)


def trim(o):
    """Take away what stands inside the main wall, below the gate tower: seen now that it is open above."""
    b = bmesh.new()
    b.from_mesh(o.data)
    top = WALL[2] - 0.05 if STAGE == 2 else 99  # the back of the gate tower stands on the wall only when it is high
    gone = [f for f in b.faces if all(v.co.z < top and v.co.xy.length < C.body_r(v.co.z) - 0.32 for v in f.verts)]
    bmesh.ops.delete(b, geom=gone, context="FACES")
    b.to_mesh(o.data)
    b.free()


def unfinished():
    """Take the finished building down to this stage; returns the parts that wait on the ground."""
    parts, waits = {}, {"door": [], "ring": []}
    for o in list(bpy.context.scene.objects):
        parts.setdefault(o["part"], []).append(shift(o, -PLACE))
    drop = bpy.data.objects.remove
    named = lambda o, *names: o.name.startswith(names)  # noqa: E731
    for o in parts["body"]:
        if named(o, "body"):
            lower(o, Vector(), 1536, top_at, C.body_r, S.THICK, 5.0)
        elif STAGE == 1 and not named(o, "foot"):
            drop(o)
    for side, name in ((-1, "wing-left"), (1, "wing-right")):
        at = Vector((side * C.WING.x, C.WING.y, 0))
        radius = lambda z: 2.72 - 1.16 * z / 3.95  # noqa: E731
        for o in parts[name]:
            if named(o, "wing"):
                step = lambda d, s=side: WINGS[STAGE] + (0.0 if d * s < 40 or STAGE == 2 else S.LIFT)  # noqa: E731
                trim(lower(o, at, 768, step, radius, 0.50))
            elif named(o, "foot") or STAGE == 2 and named(o, "inside"):
                trim(o)
            else:
                drop(o)
    for o in parts["gate"]:
        if named(o, "tower"):
            trim(lower(o, C.GATE, 640, lambda d: GATE[STAGE], lambda z: 1.28 - 0.28 * z / 6, 0.36, 1.2))
        elif named(o, "foot") or STAGE == 2 and named(o, "inside"):
            trim(o)
        else:
            drop(o)
    for o in parts["door"]:
        if STAGE == 2 and named(o, "porch", "arch", "plate"):
            continue
        waits["door"].append(o) if STAGE == 2 else drop(o)
    for o in parts["roof"]:
        waits["ring"].append(o) if named(o, "ring") else drop(o)
    for name in PROPS[:2]:  # WBC2: first the posts, then the rail; the banner comes last
        c = Vector((-6.06 if name == "ring-left" else 6.06, -7.3, 0))
        for o in parts[name]:
            middle = sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)
            if named(o, "torus") and STAGE == 2:
                continue
            if (middle - c).xy.length < 1.2:
                drop(o)
    T.PART = "floor"
    S.disc("earth", 0.06, C.LOW - 0.35, 0.05)
    for s in (-1, 1):
        shift(S.disc("earth", 0.05, 2.45, 0.05), Vector((s * C.WING.x, C.WING.y, 0)))
    T.PART = "gate"
    Y.brick("cream", (DOOR * 2 - 0.02, 1.62, 0.24), Matrix.Translation((0, -5.02, 0.12)), 0.016, tone=0.5)  # threshold
    return waits


# ---------------------------------------------------------------- timber
def plank(a, b, w=0.36, t=0.075, across=UP):
    bar("cap", a, b, w, t, across)


def works_1():
    """Shutters for the next layer; beams across the walls, as in the first stage of WBC2; a ladder."""
    for deg in (44, 214):
        S.shutter(deg, C.body_r)
    for x in (-2.35, -1.75, 1.75, 2.35):  # they rest on the wall in front and behind
        reach = math.sqrt(4.95 ** 2 - x * x)
        z0, z1 = top_at(0 if x > 0 else 359) + 0.13, top_at(179 if x > 0 else 181) + 0.13
        bar("post", (x, -reach, z0), (x, reach, z1), 0.34, 0.20, X)
    for k in range(4):
        y = -0.6 + 0.40 * k
        plank((-2.75, y, 1.90), (2.75 + 0.1 * (k % 2), y, 1.90), 0.37, 0.07, (0, 1, 0))
    for s in (-1, 1):  # boards over the wings
        for k in range(3):
            y = 0.05 + 0.42 * k
            plank((s * 5.1, y, WINGS[1] + 0.32), (s * 7.42, y + 0.05 * (k - 1), WINGS[1] + 0.26), 0.38, 0.07, (0, 1, 0))
    A.ladder((-3.9, -5.0, 0), (-3.35, -4.0, 2.25), (0.86, -0.5, 0))


def works_2():
    """Three bays of scaffold at the back, a low deck under each window, boards on the wings, a gangway."""
    ends, r = (134, 164.7, 195.3, 226), 5.55
    for d in ends:
        pole("post", polar(d, r, 0), polar(d, r - 0.03, 5.55 + random.uniform(-.15, .2)), 0.085, r2=0.065)
    for q, (d, e) in enumerate(zip(ends, ends[1:])):
        t = (polar(e, 1, 0) - polar(d, 1, 0)).normalized()
        out = polar((d + e) / 2, 1, 0)
        for z, w in ((DECK - 0.09, 0.062), (DECK + 0.95, 0.05)):
            pole("post", polar(d, r + 0.09, z) - t * 0.22, polar(e, r + 0.09, z) + t * 0.22, w)
            for f in (d, e):
                S.lashing(polar(f, r + 0.03, z), UP, 0.125)
        for k in range(5):
            far = C.body_r(DECK) + 0.02 + 0.215 * k
            half = far * math.tan(math.radians((e - d) / 2)) + (0.07 if q % 2 else -0.04)
            mid = out * far + UP * (DECK + 0.055 + 0.012 * (q % 2))
            plank(mid - t * half, mid + t * half, 0.20, 0.05, out)
        if q != 1:
            pole("post", polar(d, r + 0.08, 0.7), polar(e, r + 0.08, DECK - 0.4), 0.045)
    for d in ends:
        pole("post", polar(d, C.body_r(DECK) - 0.35, DECK - 0.03), polar(d, r + 0.18, DECK - 0.03), 0.055)
    for f in (-1, 1):
        a = polar(180 + f * 7, 5.62, 0)
        if f > 0:
            A.ladder(a + X * 0.2, polar(187, 5.20, DECK + 0.95), X)
    for s in (-1, 1):  # deck for the window frames, below the sill: nothing stands before the window
        out, t = polar(s * 37, 1, 0), polar(s * 37 + 90, 1, 0)
        p = lambda u, d, z: t * u + out * d + UP * z  # noqa: B023, E731
        for u in (-1.15, 1.15):
            pole("post", p(u, 6.02, 0), p(u, 5.98, SILL + 0.10), 0.08)
            pole("post", p(u, 4.6, SILL - 0.09), p(u, 6.20, SILL - 0.09), 0.06)
            S.lashing(p(u, 6.0, SILL - 0.06), UP, 0.12)
        pole("post", p(-1.4, 6.08, SILL - 0.20), p(1.4, 6.08, SILL - 0.20), 0.055)
        pole("post", p(-1.12, 6.08, 0.45), p(1.12, 6.08, SILL - 0.35), 0.045)
        for k in range(5):
            e = random.uniform(-.05, .05)
            plank(p(-1.38 + e, 5.06 + 0.225 * k, SILL), p(1.38 + e, 5.06 + 0.225 * k, SILL), 0.21, 0.05, out)
        A.ladder(p(-s * 0.55, 6.75, 0), p(-s * 0.55, 6.10, SILL + 0.55), t)
        for k, (y0, y1) in enumerate(((-0.35, -0.10), (0.25, 0.30), (0.95, 0.62))):  # [WBC2] boards over the open wings
            plank((s * 3.75, y0 + 0.2, WINGS[2] + 0.06 + 0.08 * (k % 2)), (s * (7.05 - 0.1 * k), y1 + 0.2, WINGS[2] + 0.06 + 0.08 * (k % 2)), 0.36, 0.07, (0, 1, 0))
    for k in range(5):  # boards keep the rain out of the hollow gate tower
        half = math.sqrt(0.80 ** 2 - (0.30 * (k - 2)) ** 2) + 0.12
        plank(C.GATE + Vector((-half, 0.30 * (k - 2), GATE[2] + 0.07)), C.GATE + Vector((half, 0.30 * (k - 2), GATE[2] + 0.07)), 0.28, 0.06, (0, 1, 0))
    for deg in (48, 214):
        S.shutter(deg, C.body_r)
    at = lambda x, h: C.at_door(x, h, 0.0)  # noqa: E731  centering: the pale arch rests on it until it is hard
    for s in (-1, 1):
        bar("post", at(s * 0.66, 0.02), at(s * 0.62, 1.62), 0.13, 0.26)
        bar("post", at(s * 0.60, 1.56), at(s * 0.12, 2.78), 0.12, 0.26)
        bar("post", at(s * 0.58, 0.95), at(s * 0.06, 1.62), 0.08, 0.12)
    bar("post", at(-0.74, 1.62), at(0.74, 1.62), 0.12, 0.24, UP)
    r = C.body_r(4.0) - S.THICK - 0.03  # upper floor, half of its boards laid
    for k in (-2.6, -1.3, 0, 1.3, 2.6):
        half = math.sqrt((r + 0.2) ** 2 - k * k)
        bar("post", (k, -half, 3.98), (k, half, 3.98), 0.24, 0.20)
    for i in range(14):
        y = 3.2 - i * 0.255
        half = math.sqrt(max(0.2, r * r - max(abs(y - .12), abs(y + .12)) ** 2)) - 0.03
        plank((-half, y, 4.13), (half - random.uniform(0, .1), y, 4.13), 0.055, 0.235)
    d, side = polar(118, 1, 0), polar(28, 1, 0)  # gangway across the walls, as in WBC2
    z = max(top_at(118), top_at(298)) + 0.12
    for k in (-0.26, 0.26):
        bar("cap", side * k - d * 4.25 + UP * z, side * k + d * 4.25 + UP * z, 0.46, 0.085, side)
    for e in (-1.7, 1.7):
        bar("post", d * e - side * 0.62 + UP * (z - 0.13), d * e + side * 0.62 + UP * (z - 0.13), 0.16, 0.16)
        for k in (-0.5, 0.5):
            pole("post", d * e + side * k + UP * 4.0, d * e + side * k + UP * (z - 0.1), 0.075)


# ---------------------------------------------------------------- crane, stock and people, on the plot
def crane():
    """The one treadwheel crane of the Tower, larger: it reaches from beside the plot to the wall."""
    before = set(bpy.data.objects)
    S.crane()
    S.move([o for o in bpy.data.objects if o not in before], Matrix.Translation(SHIFT) @ Matrix.Scale(CRANE, 4))


def arcs(ring, spots):
    """The blue roof ring in curved pieces, as it comes from the paint shop; spots: middle of each piece."""
    span = math.radians(25)
    for x, y in spots:
        o = ring.copy()
        o.data = ring.data.copy()
        bpy.context.collection.objects.link(o)
        o["part"] = "stock"
        b = bmesh.new()
        b.from_mesh(o.data)
        bmesh.ops.delete(b, geom=[f for f in b.faces if any(v.co.y > -0.5 for v in f.verts)], context="FACES")
        for s in (-1, 1):
            normal = Vector((s * math.cos(span), math.sin(span), 0))
            cut = bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, 0), plane_no=normal, clear_outer=True)
            edges = [e for e in cut["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
            bmesh.ops.contextual_create(b, geom=edges)
        b.to_mesh(o.data)
        b.free()
        o.matrix_world = Matrix.Translation((x, y + 3.45, 0.17 - (C.HIGH - 0.24)))
        for f in (-0.9, 0.9):
            bar("post", (x + f, y - 0.40, 0.08), (x + f, y + 0.55, 0.08), 0.15, 0.16)
    bpy.data.objects.remove(ring)


def cradle(x, y, r, rust, big=False):
    """An iron dome waiting on timbers."""
    C.dome(Matrix.Translation((x, y, 0.34)), r, 0.92, rust)
    for d in (45, 135):
        bar("post", Vector((x, y, .17)) + polar(d, r + 0.3, 0), Vector((x, y, .17)) - polar(d, r + 0.3, 0), .24, .32)


def stock(waits):
    """What waits for its turn, in straight rows; they are the parts of the building itself."""
    T.PART = "stock"
    S.heap((-12.4, -2.4, 0), 2.1, 1.6, "body")
    x, y = -10.6, -6.4  # mixing trough beside the clay
    bar("cap", (x - .92, y, .10), (x + .92, y, .10), .05, .92)
    for s in (-1, 1):
        bar("cap", (x - .96, y + s * .47, .25), (x + .96, y + s * .47, .25), .40, .05)
        bar("cap", (x + s * .94, y - .45, .25), (x + s * .94, y + .45, .25), .40, .05)
    S.heap((x, y, .22), .46, .16, "body")
    A.beams(11.4, -6.4, 5 if STAGE == 1 else 3, 3 if STAGE == 1 else 2, 3.4, .34, .28, "post")
    A.beams(11.4, -3.2, 4, 4 if STAGE == 1 else 2, 3.4, .42, .08, "cap")
    if STAGE == 1:  # the pale blocks of WBC2, for the frames of door and windows
        A.pile(3.0, -10.4, 6, 2, 2, (.50, .44, .34), "cream")
        A.pile(-5.4, -10.4, 6, 2, 1, (.50, .44, .34), "cream")
        [bpy.data.objects.remove(o) for o in waits["ring"]]
        return
    lay = Y.basis(Vector((4.4, -11.2, 0.50)), X, Vector((0, 1, 0))) @ Y.basis(C.at_door(0, 0, 0), X, C.HI).inverted()
    for o in waits["door"]:
        o["part"] = "stock"
    S.move(waits["door"], lay)
    for yy in (-10.8, -8.7):
        bar("post", (3.4, yy, .34), (5.4, yy, .34), .16, .16)
        for xx in (3.6, 5.2):
            bar("post", (xx, yy - .28, 0), (xx, yy, .30), .10, .10)
            bar("post", (xx, yy + .28, 0), (xx, yy, .30), .10, .10)
    arcs(waits["ring"][0], [(x, y) for x in (-6.3, -2.6) for y in (-11.0, -10.2, -9.4)])
    cradle(-12.2, 3.4, 1.56, 0.30)
    cradle(-12.2, 7.6, 1.56, 0.30)
    cradle(-9.9, 1.3, 1.03, 0.15)
    cradle(-15.3, 1.2, 0.76, 0.85)


# (x, y, z, faces: degrees, 0 is the front, clip, frame) on the plot: everyone has a job.
wheel = SHIFT + CRANE * Vector((7.5, .7, 0))
GROUND = [(-10.4, -3.6, 0, 240, "Attack", 14), (9.2, -5.7, 0, 90, "Attack", 11), (wheel.x, wheel.y, .21, 90, "Walk", 8), (-9.4, -7.4, 0, 215, "Attack", 9)]
S.JOBS = {1: GROUND + [(2.6, -2.55, 0, 150, "Attack", 12), (-5.75, -3.55, 0, 70, "Attack", 16), (4.6, -8.9, 0, 0, "Attack", 10), (1.0, 1.1, 1.94, 270, "Walk", 8)],
          2: GROUND + [(0.10, -4.75, 0, 180, "Attack", 10), (*(polar(37, 5.72, 0) + PLACE + X * 0.3)[:2], SILL + .03, 217, "Attack", 12),
                       (*(polar(-14, 3.62, 0) + PLACE)[:2], top_at(346) + .03, 270, "Attack", 9), (6.5, -9.6, 0, 270, "Attack", 16)]} if STAGE < 3 else {}


# ---------------------------------------------------------------- put together
def main():
    L.build()
    random.seed(392)
    if STAGE < 3:
        waits = unfinished()
        T.PART = "works"
        (works_1 if STAGE == 1 else works_2)()
        for o in bpy.context.scene.objects:  # from the main body to the plot
            if not any(o in group for group in waits.values()):
                shift(o, PLACE)
        if any(v in ("game", "high", "rear") for v in VIEWS):
            crane()
        if VIEWS == ["game"]:
            stock(waits)
            S.people()
        else:
            [bpy.data.objects.remove(o) for group in waits.values() for o in group]
    assert VIEWS == ["game"] or "game" not in VIEWS
    s, bg, sun, so, cam, co = T.studio(max(16, int(40 * K)))
    low, high = Vector((99, 99, 99)), Vector((-99, -99, -99))
    deps = bpy.context.evaluated_depsgraph_get()
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and o.get("part") not in ("crane", "stock", None):
            for v in o.evaluated_get(deps).data.vertices:
                p = o.matrix_world @ v.co
                low, high = Vector(map(min, low, p)), Vector(map(max, high, p))
    print("SIZE", *(round(v, 2) for v in (*low, *high)))

    def shot(name, pitch, turn, target, dist, size):
        p, t = math.radians(pitch), math.radians(turn)
        co.location = Vector(target) + dist * Vector((math.sin(t) * math.cos(p), -math.cos(t) * math.cos(p), math.sin(p)))
        co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
        s.render.resolution_x, s.render.resolution_y = (int(v * K) for v in size)
        s.render.filepath = f"{OUT}/{name}.png"
        bpy.ops.render.render(write_still=True)

    if VIEWS == ["game"]:  # light, camera and scale of the concepts, with more picture above for the crane
        import field
        L.wider(L.new(field.battlefield, (13.0, 18.0), (0.0, -11.5)))
        s.render.film_transparent = False
        bg.inputs["Strength"].default_value, sun.energy, sun.angle = 0.80, 2.6, math.radians(9)
        so.rotation_euler = (math.radians(46), 0, math.radians(-42))
        cam.type, cam.angle, cam.sensor_fit = "PERSP", math.radians(54), "HORIZONTAL"
        cam.shift_y = (1400 - 1152) / 2 / 2048
        shot("game", 38, 0, (0, 1.0, 0), 20.0 / math.tan(math.radians(27)), (2048, 1400))
        return
    turns = {"front": 0, "left": 90, "back": 180, "right": 270}
    bg.inputs["Strength"].default_value, sun.energy = 0.95, 2.3
    cam.type, cam.sensor_fit = "ORTHO", "HORIZONTAL"
    for view in VIEWS:
        site = view in ("high", "rear")
        for o in bpy.context.scene.objects:
            if o.type == "MESH":
                part = o["part"]
                o.hide_render = (not site and (part in PROPS) != (view == "props") or part == "crane" and not site
                                 or part == "works" and view.startswith("flat"))
        side = view.split("-")[-1]
        turn = turns.get(side, 180 if view == "rear" else 0)
        so.rotation_euler = (math.radians(48), 0, math.radians(-28 + turn))
        if view == "props":
            cam.ortho_scale = 17.6
            shot(view, 12, 0, (0, -5.5, 2.2), 60, (2048, 880))
        elif site:
            cam.ortho_scale = 27.0
            shot(view, 38, turn, (4.4, 0, 4.2), 60, (1792, 1536))
        else:  # one scale and one frame for the five levels, 17.6 m; the stages from above
            flat = STAGE == 3 or view.startswith("flat")
            cam.ortho_scale = 17.6
            shot(view, 0 if flat else 30, turn, (0, 0, 7.3 if flat else {1: 0.7, 2: 2.4}[STAGE]), 60, (2048, 2048))


if __name__ == "__main__":
    main()
