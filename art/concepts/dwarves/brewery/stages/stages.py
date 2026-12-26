"""Sides and construction stages of the Dwarf Brewery (T472), from the solid of VA02.

    blender -b --factory-startup -t 8 -P stages.py -- <stage 1|2|3> <pictures,...> <out_dir> <warlords-media> [scale 0..1]

Every stage starts from ../character/character.py: a part is there or not, and the walls under work are
the finished walls only up to a height, with a thickness and an inside. So nothing moves from one stage
to the next. Ladder and shutters, crane and Smiths come from the Armory (armory/stages/stages.py) and the
Tower (tower-dwarf/stages/site.py). What stands in each stage follows WBC2 (BPBRz.RLE).
Front -Y, `left` is the building's own left (+X). The building and its timber are made in the units of
character.py and then FIT times as large, in metres; crane, stock and Smiths are in metres at once.

Pictures: front, left, back, right   without crane, stock, people, barrels and rail: stage 3 straight on,
                                     stages 1 and 2 from 30 degrees above, one scale
          high, rear                 game angle, front and back, with the crane
          game                       the whole site on the meadow of VA02
          flat-front, flat-left ...  straight on without timber, for check_sides.py
          props                      stage 3: barrels and rail alone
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
C = borrow("brewery", HERE.parent / "character/character.py", NAMES, OUT, MEDIA, K)
S, Y, T, F, P = A.S, C.Y, C.T, C.F, C.P
UP, FIT, HOME, TOWER, TURRET, at, axes = C.UP, C.FIT, C.HOME, C.TOWER, C.TURRET, C.at, C.axes
bar, pole = S.bar, S.pole

THICK = {"hall-wall": 0.62, "tower-wall": 0.52, "turret-wall": None}  # the turret is solid clay
LOW, LIFT, HIGH = 1.30, 0.17, 3.37   # lowest top of the hall in stage 1, one layer of clay, its top under the stone rim
TOP = {"tower-wall": {1: 2.12, 2: 4.02}, "turret-wall": {1: 1.45, 2: 2.45}}
FLOOR = 0.08
SMITH = 1.6                          # a dwarf of 2.24 m beside a building in art metres (T420)
DECK = 3.84                          # trestles, just over the stone rim
TRESTLES = (-80, 97)                 # degrees round the hall: left of the door, between the windows and the tower
SHUTTERS = (180, -126)
CRANE = Matrix.Translation((-9.6, 2.5, 0)) @ Matrix.Scale(-1, 4, Vector((1, 0, 0))) @ Matrix.Scale(1.18, 4) @ Matrix.Translation((-5.0, -0.7, 0))
PROPS = ("barrel", "rail")
HAVE = {1: ("door-sill", "rail-0", "rail-1", "rail-2"),
        2: ("door-sill", "rail-0", "rail-1", "rail-2", "stone-rim", "tower-window-1", "tower-window-blind") + tuple(f"hall-window-{i}" for i in range(6))}


def placed(matrix, make, *args):
    """Run `make` round the origin and set what it built in place."""
    before = set(bpy.data.objects)
    make(*args)
    S.move([o for o in bpy.data.objects if o not in before], matrix)


# ---------------------------------------------------------------- walls under work
def tower_radius(z):
    return 1.66 + 0.19 * (1 - min(z, 5.3) / 5.3) ** 1.6


RADIUS = {"hall-wall": C.radius, "tower-wall": tower_radius, "turret-wall": lambda z: 0.60 - 0.05 * z / 4.12}
AXIS = {"hall-wall": HOME, "tower-wall": TOWER, "turret-wall": TURRET}


def turn(a, deg):
    return (a - math.radians(deg) + math.pi) % math.tau - math.pi


def layers(deg):
    """Stage 1: whole layers of clay, low at the front and higher to the back."""
    d = (deg + 180) % 360 - 180
    if -62 < d < 62:
        return 0
    if -100 < d < 100:
        return 1
    return 2 if -150 < d < 150 else 3


def hall_top(a):
    if STAGE == 2:
        return HIGH + 0.02 * noise.noise(T.around(a, 5, 3))
    d = turn(a, C.DOOR)
    if abs(d) < 1 and abs(6.35 * math.sin(d)) < C.HALF + 0.12:
        return 0.10
    top = LOW + LIFT * layers(math.degrees(a)) + 0.035 * noise.noise(T.around(a, 3.0, 7)) + 0.02 * noise.noise(T.around(a, 14.0, 3))
    for deg, z in C.WINDOWS:  # the wall goes up round the openings
        u = abs(turn(a, deg)) * C.radius(z)
        if u < 0.238:
            top = min(top, z - 0.648 * math.sqrt(1 - (u / 0.238) ** (1 / 0.85)))
    return top


def wall_top(part):
    if part == "hall-wall":
        return hall_top
    z = TOP[part][STAGE]
    return lambda a: z + 0.03 * noise.noise(T.around(a, 2.0, z)) + 0.02 * noise.noise(T.around(a, 9.0, z))


def raise_wall(o, gone):
    """The finished surface of `o`, a turned mesh, only up to its height of this stage, closed above with rough clay, with an inside and real openings."""
    part, old = o["part"], o.data
    home, radius, thick, top = AXIS[part], RADIUS[part], THICK[part], wall_top(part)
    rows = next(i for i, v in enumerate(old.vertices) if v.co.z > old.vertices[0].co.z + 1e-6)  # columns of one row
    n, count = rows, len(old.vertices) // rows
    seg = n - 1
    co = [v.co - home for v in old.vertices]
    values = {k: [Vector(d.vector) if k == "metres" else d.value for d in old.attributes[k].data] for k in ("metres", "height", "below", "crease", "tone")}
    tops = [top(math.tau * (i % seg) / seg - math.pi) for i in range(n)]
    keep = min(count, 1 + next((j for j in range(count) if co[j * n].z > max(tops)), count))
    lip, down = 12, round(max(tops) / 0.035) if thick else 0
    m = keep + lip + down
    verts, data = [], {k: [] for k in values}
    for i in range(n):
        a, t = math.tau * (i % seg) / seg - math.pi, tops[i]
        last = next(j for j in range(count) if j == count - 1 or co[(j + 1) * n + i].z > t - 0.03)
        for j in range(keep):
            q = min(j, last) * n + i
            verts.append(home + co[q])
            for k in values:
                data[k].append(values[k][q])
        rim = co[last * n + i]
        end = T.around(a, radius(t) - thick, t) if thick else Vector((0, 0, t))
        tone = values["tone"][0]

        def put(p, metres, crease=0.0):
            verts.append(home + p)
            for k, v in (("metres", metres), ("height", p.z), ("below", 99.0), ("crease", crease), ("tone", tone)):
                data[k].append(v)
        for j in range(lip):
            f = j / (lip - 1)
            p = rim.lerp(end, f)
            p.z = t - 0.045 * (1 - f) ** 6 - 0.05 * (f ** 6 if thick else 0) + (0.05 * noise.noise(p * 4.5) + 0.03 * noise.noise(p * 12)) * min(1, 4 * f) * (0 if t < 0.2 else 1)
            put(p, Vector((p.x, p.y, 0)))
        for j in range(down):
            z = (t - 0.05) * (1 - (j + 1) / down)
            w = T.around(a, radius(z), z)
            push, deep = C.W.beds(a, z, w + Vector((40, 0, 0)))
            put(T.around(a, radius(z) - thick - 0.5 * push * min(1.0, (j + 1) / 5), z), Vector((a * radius(0), z + 20, 0)), 0.6 * deep)
    faces = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(seg) for j in range(m - 1)]
    mat = next(k for k, v in T.M.items() if v == old.materials[0])
    name = o.name
    bpy.data.objects.remove(o)
    new = Y.mesh(name, verts, faces, mat, **data)
    new.data.set_sharp_from_angle(angle=math.radians(50))
    if part == "hall-wall":  # it ends inside the wall of the tower
        gone = gone + [lambda c: (c - TOWER).xy.length < tower_radius(c.z) - 0.25]
    if gone:
        P.cut(new, [f.index for f in new.data.polygons if any(g(f.center) for g in gone)])


def reveal(part, spot, line, edge, closed, inner=True):
    """Clay all round an opening, from the outside of the wall to its inside.
    spot(x, y, s): point of the opening, s along the way out; line: its outline; edge: (wider, out of the wall) at the outside."""
    home, radius, thick = AXIS[part], RADIUS[part], THICK[part]
    prof = edge + [(-0.01, -0.06 + (0.06 - thick) * k / 10) for k in range(1, 11)] + [(0.01, -thick - 0.02), (0.05, -thick - 0.035), (0.09, -thick + 0.01)]
    middle = sum((Vector(q) for q in line), Vector((0, 0))) / len(line)
    verts, uv, n = [], [], len(line)
    for i, (x, y) in enumerate(line):
        p = Vector(line[i - 1] if i or closed else line[0])
        q = Vector(line[(i + 1) % n] if closed or i < n - 1 else line[-1])
        d = (q - p).normalized()
        out = Vector((-d.y, d.x))
        if out.dot(Vector((x, y)) - middle) < 0:
            out = -out
        for grow, off in prof:
            e = Vector((x, y)) + out * (grow + 0.012 * noise.noise(Vector((x * 3, y * 3, off * 2 + 5))))
            low, high = -1.6, 1.2
            for _ in range(22):  # where the way out crosses the wall
                s = (low + high) / 2
                v = spot(e.x, e.y, s) - home
                low, high = (low, s) if v.xy.length > radius(max(0.0, v.z)) + off else (s, high)
            v = spot(e.x, e.y, s)
            v.z = max(0.0, v.z)
            verts.append(v)
            uv.append(Vector((off + 7, i * 0.05, 0)))
    m = len(prof)
    faces = [(i * m + j, (i + 1) % n * m + j, (i + 1) % n * m + j + 1, i * m + j + 1) for i in range(n if closed else n - 1) for j in range(m - 1)]
    o = Y.mesh("reveal", verts, faces, "ochre", metres=uv, height=[v.z for v in verts], below=[99.0] * len(verts), crease=[0.0] * len(verts), tone=[0.5] * len(verts))
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(o.data)
    b.free()


def almond_reveal(part, p, out, h, w):
    out = out.normalized()
    right = UP.cross(out).normalized()
    up = out.cross(right)
    ts = [math.tau * i / 72 for i in range(72)]
    line = [(math.copysign(w * 0.36 * abs(math.sin(t)) ** 1.7, math.sin(t)), h * 0.40 * math.cos(t)) for t in ts]
    reveal(part, lambda x, y, s: p + right * x + up * y + out * s, line, [(0.05, -0.02), (0.02, -0.03), (0.0, -0.06)], True)


def openings(o, gone):
    """Takes the place of cut_where(): the walls of this stage; the random numbers go on as in the finished building."""
    state, part = random.getstate(), o["part"]
    if STAGE == 1:
        raise_wall(o, [])
    else:
        if part == "hall-wall":
            raise_wall(o, gone)
            for w in C.WINDOWS:
                almond_reveal(part, *C.hall_window(*w), 1.6, 0.66)
            a, spring, rise = C.HALF + 0.12, C.SPRING, C.RISE + 0.12
            line = [(-a, spring * k / 24) for k in range(24)] + [(-a * math.cos(math.pi * k / 70), spring + rise * math.sin(math.pi * k / 70)) for k in range(71)] + [(a, spring * (1 - k / 24)) for k in range(1, 25)]
            reveal(part, C.door_at, line, [(0.12, -0.03), (0.09, 0.035), (0.045, 0.05), (0.0, 0.015), (-0.01, -0.05)], False)
        elif part == "tower-wall":
            r = tower_radius
            lower = at(TOWER, 28, r(3.45), 3.45), axes(28)[1], 0.86, 0.40
            p = at(TOWER, 50, r(2.70), 2.70)
            blind = C.almond_hole(p, axes(50)[1], 0.78, 0.37)
            raise_wall(o, [C.almond_hole(*lower), lambda c: (c - p).dot(axes(50)[1]) > -0.25 and blind(c)])  # [17] is filled: the inside stays whole
            almond_reveal(part, *lower)
        else:
            raise_wall(o, [])
    T.PART = part
    random.setstate(state)


def unfinished():
    """Take the finished building down to this stage; returns the parts that wait on the ground."""
    waits = {}
    for o in list(bpy.context.scene.objects):
        part, mat = o["part"], o.data.materials[0].name if o.data.materials else ""
        if part in THICK:
            continue
        if mat == T.M["black"].name or part in ("hollow", "cap", "belt", "hall-pole", "tower-roof", "tower-pole", "turret-lip") or o.name.startswith("bed"):
            bpy.data.objects.remove(o)  # openings are real ones now; roofs are still shingles in a pile
        elif part not in HAVE[STAGE]:
            waits.setdefault(part, []).append(o)
    return waits


def new_parts():
    """What the finished building hides: beaten earth in the hall, clay in the foot of the tower."""
    T.PART = "floor"
    placed(Matrix.Translation(HOME), S.disc, "earth", FLOOR, 5.84, 0.05)
    placed(Matrix.Translation(TOWER), S.disc, "earth", 1.05 if STAGE == 1 else 1.9, 1.42, 0.06)


# ---------------------------------------------------------------- timber, in units of character.py
def boards(p, q, wide, count=2, mat="cap"):
    """Planks side by side from p to q."""
    side, d = (q - p).cross(UP).normalized(), (q - p).normalized()
    for k in range(count):
        e, s = random.uniform(-.14, .14), side * (k - (count - 1) / 2) * (wide + .03)
        bar(mat, p + s + d * e, q + s + d * e, wide, 0.08, side)


def horse(p, d, z, foot, half=0.6):
    """Two posts and a bar that carry a gangway which runs along d."""
    side = d.cross(UP).normalized()
    for n in (-half, half):
        q = Vector((p.x, p.y, 0)) + side * n
        pole("post", q + UP * foot, q + UP * (z + 0.42), 0.08, r2=0.065)
        S.lashing(q + UP * (z - 0.10), UP, 0.12)
    q = Vector((p.x, p.y, z - 0.10))
    pole("post", q - side * (half + .2), q + side * (half + .2), 0.06)


def works_1():
    """Two shutters with the next layer of clay, a gangway behind the wall under work, planks through the door, stones for the rim on the floor (first WBC2 stage)."""
    S.THICK, S.LIFT = THICK["hall-wall"] - 0.06, LIFT
    S.top_at = lambda deg: LOW + LIFT * layers(deg)
    before = set(bpy.data.objects)
    for deg in SHUTTERS:
        placed(Matrix.Translation(HOME), S.shutter, deg, lambda z: C.radius(z) + 0.05)
    for o in set(bpy.data.objects) - before:
        if o.name.startswith("fresh"):
            o.data.materials[0] = T.M["ochre"]
    z = 1.02
    for a, b in ((196, 158), (-106, -146)):
        p, q = at(HOME, a, 4.35, z), at(HOME, b, 4.35, z)
        for f in (0.10, 0.90):
            horse(p.lerp(q, f), q - p, z, FLOOR)
        boards(p, q, 0.44)
    d = (at(HOME, 196, 4.35) - at(HOME, 0, 0)).normalized()
    foot = at(HOME, 196, 4.35, z) - d * 0.45
    boards(foot - d * 2.9 + UP * (FLOOR + 0.05 - z), foot + UP * 0.02, 0.40)
    boards(at(HOME, C.DOOR, 8.6, 0.05), at(HOME, C.DOOR, 6.7, 0.24), 0.46, 3)
    boards(at(HOME, C.DOOR, 6.8, 0.26), at(HOME, C.DOOR, 4.2, 0.17), 0.46, 3)
    for x, y in ((-1.9, -2.4), (-0.9, -2.9), (0.2, -2.3), (1.3, -2.8), (-0.6, -1.5), (0.8, -1.3), (2.3, -1.9), (2.9, -0.6), (1.9, 0.2)):
        P.cushion("rim", HOME + Vector((x, y, FLOOR + 0.20)), (0.795, 0.64, 0.42), random.uniform(-40, 40), 0.24)


def trestle(deg, ladder):
    """A bay of scaffold beside the hall; its deck reaches over the slope of the wall to the stone rim."""
    right, out = axes(deg)
    p = lambda u, r, z: HOME + right * u + out * r + UP * z  # noqa: E731
    w, near, far = 1.15, 6.62, 7.62
    for u in (-w, w):
        for r in (near, far):
            pole("post", p(u, r, 0), p(u, r, DECK + (1.2 if r == far and not ladder else -.05) + random.uniform(0, .12)), 0.085, r2=0.066)
            S.lashing(p(u, r, 1.95), UP, 0.125)
            S.lashing(p(u, r, DECK - 0.17), UP, 0.125)
        pole("post", p(u, near - .18, 1.95), p(u, far + .2, 1.95), 0.058)
        pole("post", p(u, 4.55, DECK - 0.10), p(u, far + .22, DECK - 0.10), 0.066)  # lies on the stones
        pole("post", p(u, near + .06, 0.4), p(u, far - .05, 1.8), 0.045)
        pole("post", p(u, 5.75, 2.35), p(u, near + .05, 1.75), 0.045)
    for z, r in [(1.84, far + .1), (DECK - 0.20, far + .1), (DECK - 0.20, near - .1)] + [(DECK + 0.95, far + .1)] * (not ladder):
        pole("post", p(-w - .24, r, z), p(w + .24, r, z), 0.055)
    pole("post", p(-w, far + .11, 0.3), p(w, far + .11, 1.8), 0.045)
    pole("post", p(w, far + .11, 2.1), p(-w, far + .11, DECK - .3), 0.045)
    for k in range(10):
        e, r = random.uniform(-.06, .06), 5.20 + 0.268 * k
        bar("cap", p(-w - .16 + e, r, DECK), p(w + .16 + e, r, DECK), 0.25, 0.055, out)
    if ladder:
        A.ladder(p(0, 8.75, 0), p(0, 7.72, DECK + 1.0), right)


def works_2():
    """Two trestles with a gangway across the hall, centring in the door, one ladder outside and one inside, planks on the tower (second WBC2 stage)."""
    for deg in TRESTLES:
        trestle(deg, deg > 0)
    a, b = at(HOME, TRESTLES[0], 5.7, DECK + 0.10), at(HOME, TRESTLES[1], 5.7, DECK + 0.10)
    boards(a, b, 0.46)
    d = (b - a).normalized()
    for f in (0.27, 0.50, 0.73):  # props on the floor of the hall
        horse(a.lerp(b, f), d, DECK + 0.06, FLOOR, 0.52)
    side = d.cross(UP).normalized()
    for f in (0.27, 0.73):
        q = a.lerp(b, f)
        q.z = 0
        pole("post", q - side * 0.52 + UP * 0.5, q + side * 0.52 + UP * 3.2, 0.045)
    # centring: the clay over the door rests on it until it is hard
    right, high, fore = axes(C.DOOR)[0], C.HIGH, C.FORE
    r, spring, rise = C.HALF - 0.02, C.SPRING, C.RISE - 0.02
    p = lambda x, h, e=0.0: C.door_at(x, h, -0.36 + e)  # noqa: E731
    line = [(-r * math.cos(math.pi * k / 8), spring + rise * math.sin(math.pi * k / 8)) for k in range(9)]
    for e in (-0.17, 0.17):
        for (x, z), (u, v) in zip(line, line[1:]):
            bar("post", p(x, z, e), p(u, v, e), 0.08, 0.17, fore)
    for k in range(17):  # laggings under the clay
        f = math.pi * (k + 0.5) / 17
        x, z = -(r + .06) * math.cos(f), spring + (rise + .06) * math.sin(f)
        bar("cap", p(x, z, -0.26), p(x, z, 0.26), 0.055, r * math.pi / 17 * .74, high * math.sin(f) + right * math.cos(f) * -1)
    bar("post", p(-r - .02, spring - .07), p(r + .02, spring - .07), 0.15, 0.36, high)
    for x in (-r + .06, 0, r - .06):
        bar("post", p(x, 0.12), p(x, spring - .14), 0.15, 0.28, right)
    bar("post", p(0, spring), p(0, spring + rise), 0.13, 0.26, right)
    A.ladder(at(HOME, -21, 8.05), at(HOME, -21, 5.05, 4.75), axes(-21)[0])
    A.ladder(at(HOME, 176, 3.05, FLOOR), at(HOME, 176, 4.22, 4.75), axes(176)[0])
    for deg, z in ((70, 4.17), (160, 4.26)):  # as the cross on the tower of the third WBC2 stage
        q = axes(deg)[1] * 2.05
        boards(TOWER - q + UP * z, TOWER + q + UP * z, 0.36, 1, "rail")


# ---------------------------------------------------------------- stock and people, in metres
def timbers(x, y, wide, high, long, w, h, mat):
    """Timbers along x in a straight pile, on two sleepers."""
    for j in range(wide):
        for k in range(high):
            e = random.uniform(-.07, .07)
            bar(mat, (x - long / 2 + e, y + j * (w + .04), .17 + h * (k + .5)), (x + long / 2 + e, y + j * (w + .04), .17 + h * (k + .5)), h * .96, w, UP, rough=.010)
    for f in (-0.32, 0.32):
        bar("post", (x + long * f, y - w, .08), (x + long * f, y + wide * (w + .04), .08), .15, .16)


def heap(at_, radius, height):
    S.heap(at_, radius, height, "ochre")


def trough(x, y):
    bar("cap", (x - .92, y, .10), (x + .92, y, .10), .05, .92)
    for s in (-1, 1):
        bar("cap", (x - .96, y + s * .47, .25), (x + .96, y + s * .47, .25), .40, .05)
        bar("cap", (x + s * .94, y - .45, .25), (x + s * .94, y + .45, .25), .40, .05)
    heap((x, y, .22), .46, .16)


def sleepers(x, y, w, d):
    """Two of them along x, d apart."""
    for k in (-0.5, 0.5):
        bar("post", (x - w / 2, y + k * d, .09), (x + w / 2, y + k * d, .09), .18, .20, UP)


def lay(group, to, turned=Matrix()):
    """Set parts of the building down at `to`, turned; the lowest point on the height of `to`."""
    S.move(group, turned)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ v.co for o in group for v in o.data.vertices]
    low, high = (Vector([f(p[i] for p in pts) for i in range(3)]) for f in (min, max))
    S.move(group, Matrix.Translation(Vector(to) - Vector(((low.x + high.x) / 2, (low.y + high.y) / 2, low.z))))
    for o in group:
        o["part"] = "stock"


def flat(right, out):
    """What stands on a wall, on its back with its foot to the front."""
    out = out.normalized()
    return Matrix((right, out.cross(right), out)).to_4x4()


def shingle_pile(x, y, nx):
    """Golden shingles in straight stacks, for the roofs."""
    for i in range(nx):
        for j in range(2):
            for k in range(8):
                q = Vector((x + .40 * i, y + .56 * j, .20 + .055 * k)) + Vector((random.uniform(-.02, .02), random.uniform(-.025, .025), 0))
                bar("golden", q - Vector((0, .25, 0)), q + Vector((0, .25, 0)), .05, .34, UP)
    for j in range(2):
        bar("post", (x - .35, y + .56 * j, .08), (x + .40 * nx - .05, y + .56 * j, .08), .16, .14)


def frames(waits, names, x, y, step):
    """Copper frames of windows side by side on boards."""
    for k, (name, deg, lean) in enumerate(names):
        right, out = axes(deg)
        lay(waits[name], (x + step * k, y, .17), flat(right, out + UP * lean))
    n = len(names)
    for j in range(4):
        bar("cap", (x - .5, y - .42 + .28 * j, .12), (x + step * (n - 1) + .5, y - .42 + .28 * j, .12), .05, .25)
    for f in (0, 1):
        bar("post", (x - .2 + (step * (n - 1) + .4) * f, y - .6, .05), (x - .2 + (step * (n - 1) + .4) * f, y + .6, .05), .09, .14)


def stock(waits):
    """What waits for its turn, in straight rows; most are parts of the building itself."""
    T.PART = "stock"
    if STAGE == 1:
        heap((-12.6, -4.4, 0), 1.75, 1.35)
        trough(-9.9, -7.0)
        stones = [o for o in waits["stone-rim"]]
        for i, o in enumerate(stones[:24]):
            c = sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices) - HOME * FIT
            lay([o], (-5.2 + .74 * (i % 6), -9.6 + .62 * (i // 6 % 2), .18 + .355 * (i // 12)), Matrix.Rotation(-math.atan2(c.x, -c.y), 4, "Z"))
        sleepers(-3.35, -9.3, 4.6, .55)
        timbers(2.6, -9.7, 4, 2, 3.6, .34, .26, "rail")
        timbers(7.6, -9.9, 5, 3, 3.2, .42, .10, "cap")
        frames(waits, [(f"hall-window-{i}", a, C.slant(z)) for i, (a, z) in enumerate(C.WINDOWS)], 8.6, -4.4, .92)
        shingle_pile(9.2, -1.6, 9)
    else:
        heap((-12.8, -4.2, 0), 1.35, 1.0)
        trough(-10.3, -7.0)
        right = axes(C.DOOR)[0]
        lay(waits["door-arch"], (-5.0, -9.2, .16), flat(right, C.FORE))
        for y in (-10.0, -8.6):
            bar("post", (-6.9, y, .08), (-3.1, y, .08), .16, .20)
        lay(waits["door"] + waits["knocker-left"] + waits["knocker-right"], (0.2, -9.2, .64), flat(right, C.FORE))
        for y in (-10.0, -8.5):
            bar("post", (-1.4, y, .55), (1.8, y, .55), .16, .16)
            for x in (-1.0, 1.4):
                for s in (-1, 1):
                    bar("post", (x, y + s * .34, 0), (x, y + s * .06, .48), .10, .10)
        shingle_pile(3.6, -9.6, 8)
        ring = waits["timber-ring"] + [o for i in range(6) for o in waits[f"spoke-{i}"]]  # put together on the ground first
        lay(ring, (10.6, -5.6, .22))
        for y in (-7.4, -5.6, -3.8):
            half = math.sqrt(2.95 ** 2 - (y + 5.6) ** 2)
            bar("post", (10.6 - half, y, .11), (10.6 + half, y, .11), .22, .24, UP)
        lay(waits["iron-ball"], (9.2, -0.7, .24))
        for s in (-1, 1):
            bar("post", (8.6, -0.7 + s * .30, .16), (9.8, -0.7 + s * .30, .16), .32, .18, UP)
        for i in (0, 1):
            lay(waits[f"barrel-{i}"], (11.0 + 1.15 * i, -0.7, 0))
        frames(waits, [("tower-window-0", -12, 0), ("turret-window", 20, 0)], 7.6, -9.4, .62)
        timbers(12.4, -9.9, 4, 2, 3.0, .30, .20, "rail")
    for group in waits.values():
        for o in group:
            if o["part"] != "stock":
                bpy.data.objects.remove(o)


def job(p, to, frame, clip="Attack"):
    """A Smith at p who looks at `to`."""
    x, y, z = p
    return x, y, z, math.degrees(math.atan2(to[0] - x, y - to[1])), clip, frame


def crew():
    """Everyone has a job."""
    h = lambda deg, r, z=0.0: at(HOME, deg, r, z) * FIT  # noqa: E731
    wheel = CRANE @ Vector((7.5, .7, 0))
    walk = (wheel.x, wheel.y, .17, 270, "Walk", 8)
    if STAGE == 1:
        return [walk, job((-10.4, -4.9, 0), (-12.6, -4.4), 14), job(h(178, 4.35, 1.08), h(179, 5.6), 10), job(h(-126, 4.35, 1.08), h(-126, 5.6), 16),
                job(h(48, 4.4, FLOOR), h(50, 3.0), 12), job((-3.4, -7.5, 0), (-3.4, -9.2), 11), job((2.6, -7.5, 0), (2.6, -9.2), 9), job((7.8, -6.9, 0), (7.6, -8.6), 14),
                job((10.9, -3.0, 0), (10.9, -4.4), 15)]
    return [walk, job(h(TRESTLES[0], 6.9, DECK + .04), h(TRESTLES[0], 5.0), 10), job(h(TRESTLES[1], 6.5, DECK + .04), h(TRESTLES[1], 4.8), 14),
            job((-10.6, -5.0, 0), (-12.6, -4.2), 16), job((-7.7, -8.6, 0), (-6.2, -8.9), 11), job((2.7, -8.0, 0), (1.2, -8.9), 9), job((6.7, -4.6, 0), (8.3, -5.2), 12), job((9.4, 1.1, 0), (9.2, -0.7), 14)]


# ---------------------------------------------------------------- put together
def main():
    if STAGE < 3:
        C.cut_where = openings
    C.build()
    random.seed(472)
    if STAGE < 3:
        waits = unfinished()
        placed(Matrix.Scale(FIT, 4), new_parts)

        def works():
            T.PART = "works"
            (works_1 if STAGE == 1 else works_2)()
        placed(Matrix.Scale(FIT, 4), works)
        if any(v in ("game", "high", "rear") for v in VIEWS):
            placed(CRANE, S.crane)
        if VIEWS == ["game"]:
            stock(waits)
            S.JOBS = {STAGE: crew()}
            S.people()
            for i in range(len(S.JOBS[STAGE])):
                bpy.data.objects[f"smith{i}"].scale = (SMITH,) * 3
        else:
            [bpy.data.objects.remove(o) for group in waits.values() for o in group]
    assert VIEWS == ["game"] or "game" not in VIEWS
    s, bg, sun, so, cam, co = T.studio(max(16, int(40 * K)))
    bpy.context.view_layer.update()
    prop = lambda part: part.startswith(PROPS)  # noqa: E731
    for name in ("SIZE", "BODY"):
        low, high = Vector((99, 99, 99)), Vector((-99, -99, -99))
        for o in bpy.context.scene.objects:
            part = o.get("part")
            if o.type == "MESH" and part not in ("crane", "stock", None) and not prop(part) and not (name == "BODY" and part == "works"):
                for v in o.data.vertices:
                    p = o.matrix_world @ v.co
                    low, high = Vector(map(min, low, p)), Vector(map(max, high, p))
        print(name, STAGE, *(round(v, 2) for v in (*low, *high)))

    def shot(name, pitch, turned, target, dist, size):
        p, t = math.radians(pitch), math.radians(turned)
        co.location = Vector(target) + dist * Vector((math.sin(t) * math.cos(p), -math.cos(t) * math.cos(p), math.sin(p)))
        co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
        s.render.resolution_x, s.render.resolution_y = (int(v * K) for v in size)
        s.render.filepath = f"{OUT}/{name}.png"
        bpy.ops.render.render(write_still=True)

    if VIEWS == ["game"]:  # light and camera of VA02
        import field
        step = at(HOME, C.DOOR, 7.3) * FIT
        field.battlefield((14.0, 18.0), (step.x, step.y), (-15.5, -13.5), 22, 42000)
        s.render.film_transparent = False
        bg.inputs["Strength"].default_value, sun.energy, sun.angle = 0.80, 2.6, math.radians(9)
        so.rotation_euler = (math.radians(46), 0, math.radians(-42))
        cam.type, cam.angle = "PERSP", math.radians(54)
        shot("game", 38, 0, (0, 1.8, 0), 20.0 / math.tan(math.radians(27)), (2048, 1152))
        return
    turns = {"front": 0, "left": 90, "back": 180, "right": 270}
    bg.inputs["Strength"].default_value, sun.energy = 0.95, 2.3
    cam.type = "ORTHO"
    for view in VIEWS:
        site = view in ("high", "rear")
        for o in bpy.context.scene.objects:
            if o.type == "MESH":
                part = o["part"]
                o.hide_render = (not prop(part) if view == "props" else prop(part) and not site or part == "crane" and not site or part == "works" and view.startswith("flat"))
        turned = turns.get(view.split("-")[-1], 180 if view == "rear" else 0)
        so.rotation_euler = (math.radians(48), 0, math.radians(-28 + turned))
        if view == "props":
            cam.ortho_scale = 9.6
            shot(view, 38, 0, (1.4, -3.4, 0.4), 60, (2048, 1152))
        elif site:
            cam.ortho_scale = 25.0
            shot(view, 38, turned, (-3.4, 0, 3.6), 60, (2048, 1536))
        else:
            straight = STAGE == 3 or view.startswith("flat")
            cam.ortho_scale = 14.8  # one scale for all stages
            shot(view, 0 if straight else 30, turned, (0, 0, 3.7 if straight else 1.9), 60, (2048, 2048))


if __name__ == "__main__":
    main()
