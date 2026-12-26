"""Sides and construction stages of the Dwarf Workshop (T429), from the solid of VA02.

    blender -b --factory-startup -t 10 -P stages.py -- <stage 1|2|3> <pictures,...> <out_dir> <warlords-media> [scale 0..1]

Every stage starts from ../character/character.py: a part is there or not, and what is under work is
the finished surface itself, cut at a height. So nothing moves from one stage to the next. cut() and
the carpentry come from the Armory (armory/stages/stages.py), crane, shutters and Smiths from the
Tower (tower-dwarf/stages/site.py). What stands in each stage follows WBC2 (BPWSz.RLE).
Metres, front -Y, `left` is the building's own left (+X).

Pictures: front, left, back, right   one building without crane, stock, racks and people: stage 3
                                     straight on, stages 1 and 2 from 30 degrees above, one scale
          high, rear                 game angle, front and back, with the crane
          game                       the whole site on the meadow of VA02
          flat-front, flat-left ...  straight on without timber, for check_sides.py
          racks                      the three racks alone (stage 3)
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
C = borrow("workshop", HERE.parent / "character/character.py", NAMES, OUT, MEDIA, K)
S, Y, T = A.S, C.Y, C.T
UP, HOME, AT, RIM = C.UP, C.HOME, C.AT, C.RIM
polar, bar, pole = S.polar, S.bar, S.pole

WALL, INNER, FLOOR = 1.90, 2.55, 1.06  # lowest top of the drum in stage 1, inside of the drum, its floor
S.THICK, S.LIFT = 0.37, 0.17
S.top_at = lambda deg: WALL + S.LIFT * (0, 1, 2, 1)[int((deg - 20) % 360 // 90) % 4]
PIPE = {1: 1.48, 2: 5.96}      # top of the chimneys, between two rows of rivets
DECK = 4.72                    # trestles, level with the upper rim
TRESTLES = (268, 80)           # degrees round the drum: beside the window, beside the ramp
SMITH = 1.6                    # the match draws buildings 0.625 times as large (T420): a dwarf of 2.24 m here
CRANE = AT @ Matrix.Scale(-1, 4, Vector((1, 0, 0))) @ Matrix.Translation((2.2, 0, 0)) @ Matrix.Scale(1.30, 4)
ARCH = (1.24, 2.12, 1.10)      # hole of the door in the clay: half its width, where it bends, its rise
# parts of the finished building that stand in each stage; the chimneys only up to PIPE
HAVE = {1: ("foot-roll", "foot-step", "ramp"), 2: ("foot-roll", "foot-step", "ramp", "upper-rim")}


def placed(matrix, make, *args):
    """Run `make` round the origin and set what it built in place."""
    before = set(bpy.data.objects)
    make(*args)
    S.move([o for o in bpy.data.objects if o not in before], matrix)


# ---------------------------------------------------------------- the building under work
def in_door(x, z):
    a, spring, rise = ARCH
    return abs(x) < a and FLOOR - 0.02 < z < spring + rise * math.sqrt(1 - (x / a) ** 2)


def spots(v):
    """Where a point of the drum lies on the wall of the door (x across) and of the window (x along the wall)."""
    a = math.atan2(v.x, -v.y)
    turn = lambda deg: (a - math.radians(deg) + math.pi) % math.tau - math.pi  # noqa: E731
    d = turn(C.DOOR)
    return (math.hypot(v.x, v.y) * math.sin(d) if abs(d) < 1 else 9.0), turn(C.WINDOW) * 2.92


def drum(o):
    """The finished wall, hollow: in stage 1 its first layers with the two openings begun, in stage 2 all of it with both open."""
    o.data.transform(AT.inverted())
    seg = 900

    def top(i):
        a = math.tau * i / seg - math.pi
        if STAGE == 2:
            return 4.25
        t = S.top_at(math.degrees(a)) + 0.035 * noise.noise(T.around(a, 3.0, 7)) + 0.02 * noise.noise(T.around(a, 14.0, 3))
        x, u = spots(T.around(a, 2.74, 0))
        if abs(x) < ARCH[0]:
            return FLOOR + 0.02
        return min(t, 1.65) if abs(u) < 1.20 else t

    o = A.cut(o, seg, top, lambda z: INNER, 0.9)
    if STAGE == 2:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        gone = []
        for f in bm.faces:
            c = f.calc_center_median()
            x, u = spots(c)
            if in_door(x, c.z) or C.in_window(u, c.z):
                gone.append(f)
        bmesh.ops.delete(bm, geom=gone, context="FACES")
        bm.to_mesh(o.data)
        bm.free()
        T.PART = "drum"
        a, spring, rise = ARCH
        n = 60
        door = [(-a, FLOOR - 0.02 + (spring - FLOOR) * k / 20) for k in range(20)] + [(-a * math.cos(math.pi * k / n), spring + rise * math.sin(math.pi * k / n)) for k in range(n + 1)] + [(a, spring - (spring - FLOOR + 0.02) * k / 20) for k in range(1, 21)]
        w = [(-1.2 + 2.4 * k / 30, 1.65) for k in range(30, 0, -1)] + [(-1.2, 1.65 + 0.75 * k / 12) for k in range(12)]
        w += [(-1.2 * math.cos(math.pi * k / n), 2.40 + 0.65 * math.sin(math.pi * k / n)) for k in range(n + 1)] + [(1.2, 2.40 - 0.75 * k / 12) for k in range(1, 12)]
        reveal(door, False, lambda x, r: polar(C.DOOR + math.degrees(math.asin(x / r)), r, 0))
        reveal(w, True, lambda x, r: polar(C.WINDOW + math.degrees(x / 2.92), r, 0))
    o.data.transform(AT)


def reveal(line, closed, at):
    """Worn clay edge all round an opening, from the outside of the wall to its inside."""
    middle = Vector((0, 2.2))
    prof = [(0.10, 2.90), (0.075, 2.955), (0.035, 2.965), (0.0, 2.935), (-0.02, 2.87)] + [(-0.02, 2.87 - 0.27 * k / 8) for k in range(1, 9)] + [(0.0, 2.545), (0.05, 2.52), (0.10, 2.56)]
    verts, uv, n = [], [], len(line)
    for i, (x, z) in enumerate(line):
        p, q = Vector(line[i - 1] if i or closed else line[0]), Vector(line[(i + 1) % n] if closed or i < n - 1 else line[-1])
        d = (q - p).normalized()
        out = Vector((-d.y, d.x))
        if out.dot(Vector((x, z)) - middle) < 0:
            out = -out
        for grow, r in prof:
            e = Vector((x, z)) + out * (grow + 0.02 * noise.noise(Vector((x * 3, z * 3, r * 2))))
            v = at(e.x, r + 0.015 * noise.noise(Vector((x * 4, z * 4, r * 3))))
            verts.append(HOME + v + UP * e.y)
            uv.append(Vector((r + 7, i * 0.07, 0)))
    m = len(prof)
    faces = [(i * m + j, (i + 1) % n * m + j, (i + 1) % n * m + j + 1, i * m + j + 1) for i in range(n if closed else n - 1) for j in range(m - 1)]
    o = Y.mesh("reveal", verts, faces, "drum", metres=uv, height=[v.z for v in verts], below=[99.0] * len(verts), crease=[0.0] * len(verts), tone=[0.5] * len(verts))
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(o.data)
    b.free()


def length(group, low, high, part):
    """A copy of one chimney between two heights, open above; what lies wholly inside stays whole."""
    made = []
    for source in group:
        zs = [v.co.z for v in source.data.vertices]
        if max(zs) <= low or min(zs) >= high:
            continue
        o = source.copy()
        o.data = source.data.copy()
        o["part"] = part
        bpy.context.collection.objects.link(o)
        made.append(o)
        if o.name.startswith("pipe"):
            n = 193
            rows = len(o.data.vertices) // n
            axis = sum((o.data.vertices[i].co for i in range(192)), Vector()) / 192
            above = 0
            for j in range(rows):
                z = o.data.vertices[j * n].co.z
                if z > high:
                    above += 1
                for i in range(n):
                    v = o.data.vertices[j * n + i]
                    if z < low:
                        v.co.z = low
                    elif z > high:  # lip, then down the inside
                        d = Vector((v.co.x - axis.x, v.co.y - axis.y, 0))
                        a = math.tau * i / 192 - math.pi
                        r, h = ((0.800, high - .012), (0.788, high), (0.752, high), (0.740, high - .012))[above - 1] if above < 5 else (0.740, max(low + .05, high - .012 - 0.14 * (above - 4)))
                        d = T.around(a, r, 0)
                        v.co = Vector((axis.x, axis.y, 0)) + d + UP * h
            o.data.set_sharp_from_angle(angle=math.radians(50))
        elif o.name.startswith("rivets"):
            b = bmesh.new()
            b.from_mesh(o.data)
            bmesh.ops.delete(b, geom=[v for v in b.verts if not low < v.co.z < high], context="VERTS")
            b.to_mesh(o.data)
            b.free()
    return made


def scatter(curls):
    """Shavings all over the floor, as in WBC2: the curls of the finished building, each moved as it is."""
    size = 54
    for copy in range(3):
        o = curls.copy()
        o.data = curls.data.copy()
        o["part"] = "floor"
        bpy.context.collection.objects.link(o)
        vs = o.data.vertices
        for k in range(len(vs) // size):
            mine = [vs[i] for i in range(k * size, (k + 1) * size)]
            mid = sum((v.co for v in mine), Vector()) / size
            turn = Matrix.Rotation(random.uniform(0, math.tau), 3, "Z")
            to = HOME + polar(random.uniform(0, 360), 2.45 * math.sqrt(random.random()), 0)
            low = min(v.co.z for v in mine) - mid.z
            to.z = FLOOR - low - 0.01 + random.uniform(0, 0.05)
            for v in mine:
                v.co = to + turn @ (v.co - mid)


def unfinished():
    """Take the finished building down to this stage; returns the parts that wait on the ground."""
    waits = {}
    for o in list(bpy.context.scene.objects):
        if o["part"] in HAVE[STAGE] or o["part"] == "drum" or o.name.startswith("floor"):
            continue
        waits.setdefault(o["part"], []).append(o)
    drum(next(o for o in bpy.context.scene.objects if o["part"] == "drum"))
    for i in (0, 1):
        group = waits[f"chimney-{i}"] + waits[f"rivets-{i}"] + waits[f"band-{i}"] + waits[f"mouth-{i}"]
        length(group, 0, PIPE[STAGE], f"chimney-{i}")
        if STAGE == 1:  # the foot of the chimney is filled, over the roll that runs through it
            T.PART = f"chimney-{i}"
            placed(Matrix.Translation(HOME + C.axes(C.CHIMNEYS[i])[1] * 3.50), S.disc, "earth", 1.16, 0.76, 0.05)
        cuts = (1.48, 3.40, 5.32) if STAGE == 1 else (5.96, 99)
        for k, (low, high) in enumerate(zip(cuts, cuts[1:])):
            waits[f"length-{i}-{k}"] = length(group, low, high, "stock")
    T.PART = "ramp"  # threshold behind the ramp; the porch hides its place in the finished building
    right, out = C.axes(C.DOOR)
    Y.brick("ramp", (2.42, 0.62, 1.10), Y.basis(HOME + out * 2.84 + UP * 0.55, right, UP), 0.016, tone=0.8)
    scatter(next(o for o in waits["shavings"] if o.name.startswith("curls")))
    return waits


# ---------------------------------------------------------------- timber
def boards(p, q, z, wide, count=2, mat="cap"):
    """Planks side by side from p to q."""
    p, q = Vector((p.x, p.y, z)), Vector((q.x, q.y, z))
    side, d = (q - p).cross(UP).normalized(), (q - p).normalized()
    for k in range(count):
        e, s = random.uniform(-.14, .14), side * (k - (count - 1) / 2) * (wide + .03)
        bar(mat, p + s + d * e, q + s + d * e, wide, 0.08, side)


def works_1():
    """Two shutters with the next layer of clay, and the gangway over the drum of the first WBC2 stage."""
    for deg in (171, 266):
        placed(AT, S.shutter, deg, lambda z: 2.92)
    a, b = HOME + polar(330, 2.75, 0), HOME + polar(140, 2.35, 0)
    d = (b - a).normalized()
    side, z = d.cross(UP), 2.80
    for at in (a + d * .95, b - d * .55):  # two light frames carry it
        for s in (-0.52, 0.52):
            pole("post", Vector((at.x, at.y, FLOOR)) + side * s, Vector((at.x, at.y, z + 0.62)) + side * s, 0.07, r2=0.055)
            S.lashing(Vector((at.x, at.y, z - 0.10)) + side * s, UP, 0.11)
        pole("post", Vector((at.x, at.y, z - 0.10)) - side * 0.72, Vector((at.x, at.y, z - 0.10)) + side * 0.72, 0.055)
    boards(a, b, z, 0.40)
    # blocks of the door frame, dressed on the floor of the drum, as in WBC2
    for x, y in ((0.55, -1.75), (1.25, -1.45), (1.75, -0.85)):
        Y.brick("cream", (0.55, 0.46, 0.34), AT @ Matrix.Translation((x, y, FLOOR + 0.20)) @ Matrix.Rotation(random.uniform(-.3, .5), 4, "Z"), 0.03)


def trestle(deg, ladder):
    """A bay of scaffold beside the drum, its deck level with the upper rim."""
    out, t = polar(deg, 1, 0), polar(deg + 90, 1, 0)
    p = lambda u, d, z: HOME + t * u + out * d + UP * z  # noqa: E731
    w = 1.0
    for u in (-w, w):
        for d in (3.46, 4.36):
            pole("post", p(u, d, 0), p(u, d, DECK + (1.12 if d > 4 and not ladder else -.05) + random.uniform(0, .12)), 0.080, r2=0.062)
            S.lashing(p(u, d, 2.25), UP, 0.12)
            S.lashing(p(u, d, DECK - 0.16), UP, 0.12)
        for z in (2.25, DECK - 0.10):
            pole("post", p(u, 3.30, z), p(u, 4.56, z), 0.055)
        pole("post", p(u, 3.50, 0.5), p(u, 4.36, 2.1), 0.042)
    for z, d in [(2.15, 4.45), (DECK - 0.19, 4.45), (DECK - 0.19, 3.38)] + [(DECK + 0.92, 4.45)] * (not ladder):
        pole("post", p(-w - .24, d, z), p(w + .24, d, z), 0.052)
    pole("post", p(-w, 4.47, 0.4), p(w, 4.47, 2.1), 0.042)
    pole("post", p(w, 4.47, 2.4), p(-w, 4.47, DECK - .3), 0.042)
    for k in range(5):
        e = random.uniform(-.06, .06)
        bar("cap", p(-w - .16 + e, 3.36 + 0.255 * k, DECK), p(w + .16 + e, 3.36 + 0.255 * k, DECK), 0.235, 0.055, out)
    if ladder:
        A.ladder(p(0, 5.40, 0), p(0, 4.45, DECK + 0.95), t)


def centring(deg, a, foot, spring, rise, r, posts):
    """Bent boards on props: the clay over an opening rests on them until it is hard."""
    right, out = C.axes(deg)
    p = lambda x, z, d=0.0: HOME + out * (r + d) + right * x + UP * z  # noqa: E731
    line = [(-a * math.cos(math.pi * k / 8), spring + rise * math.sin(math.pi * k / 8)) for k in range(9)]
    for d in (-0.13, 0.13):
        for (x, z), (u, v) in zip(line, line[1:]):
            bar("post", p(x, z, d), p(u, v, d), 0.07, 0.15, out)
    n = 13
    for k in range(n):  # laggings under the clay
        f = math.pi * (k + 0.5) / n
        x, z = -(a + .06) * math.cos(f), spring + (rise + .06) * math.sin(f)
        bar("cap", p(x, z, -0.20), p(x, z, 0.20), 0.05, a * math.pi / n * .72, Vector(right * math.cos(f) * -1 + UP * math.sin(f)))
    bar("post", p(-a - .02, spring - .06), p(a + .02, spring - .06), 0.13, 0.32, UP)
    for x in posts:
        bar("post", p(x, foot), p(x, spring - .13), 0.13, 0.26, right)
    bar("post", p(0, spring), p(0, spring + rise), 0.11, 0.24, right)


def works_2():
    """Two trestles with the gangway across the drum, centring in the door and the window, a ladder outside and one inside (WBC2, second stage)."""
    for deg in TRESTLES:
        trestle(deg, deg == 80)
    a, b = HOME + polar(TRESTLES[0], 4.0, 0), HOME + polar(TRESTLES[1], 4.0, 0)
    z = DECK + 0.10
    boards(a, b, z, 0.42)
    d = (b - a).normalized()
    side, mid = d.cross(UP), (a + b) / 2
    for f in (-1.25, 1.25):  # props on the floor of the drum
        q = mid + d * f
        for s in (-0.42, 0.42):
            pole("post", q + side * s + UP * FLOOR, q + side * s + UP * (z - 0.13), 0.07)
        pole("post", q - side * 0.62 + UP * (z - 0.10), q + side * 0.62 + UP * (z - 0.10), 0.055)
        pole("post", q - side * 0.42 + UP * 1.6, q + side * 0.42 + UP * 3.6, 0.042)
    centring(C.DOOR, 1.12, FLOOR, 2.10, 1.00, 2.52, (-1.05, 1.05))
    centring(C.WINDOW, 1.08, 1.68, 2.38, 0.55, 2.62, (-1.0, 0, 1.0))
    A.ladder(HOME + polar(0, 4.75, 0), HOME + polar(0, 3.12, 5.45), polar(90, 1, 0))
    A.ladder(HOME + polar(168, 1.15, FLOOR), HOME + polar(168, 2.46, 5.45), polar(78, 1, 0))


# ---------------------------------------------------------------- stock and people
def timbers(x, y, wide, high, long, w, h, mat):
    """Timbers along x in a straight pile, on two sleepers."""
    for j in range(wide):
        for k in range(high):
            e = random.uniform(-.07, .07)
            bar(mat, (x - long / 2 + e, y + j * (w + .04), .17 + h * (k + .5)), (x + long / 2 + e, y + j * (w + .04), .17 + h * (k + .5)), h * .96, w, UP, rough=.010)
    for f in (-0.32, 0.32):
        bar("post", (x + long * f, y - w, .08), (x + long * f, y + wide * (w + .04), .08), .15, .16)


def trough(x, y):
    bar("cap", (x - .92, y, .10), (x + .92, y, .10), .05, .92)
    for s in (-1, 1):
        bar("cap", (x - .96, y + s * .47, .25), (x + .96, y + s * .47, .25), .40, .05)
        bar("cap", (x + s * .94, y - .45, .25), (x + s * .94, y + .45, .25), .40, .05)
    S.heap((x, y, .22), .46, .16, "drum")


def rests(x, y, w, h=.20):
    """Two sleepers under something round or flat."""
    for k in (-0.32, 0.32):
        bar("post", (x - w / 2, y + k * w, h / 2), (x + w / 2, y + k * w, h / 2), h, .20, UP)


def stock(waits):
    """What waits for its turn, in straight rows; they are the parts of the building itself."""
    T.PART = "stock"
    lay = {}
    axis = [HOME + C.axes(a)[1] * 3.50 for a in C.CHIMNEYS]
    if STAGE == 1:
        S.heap((-8.6, -4.6, 0), 1.75, 1.35, "drum")
        trough(-6.6, -7.2)
        A.pile(-3.6, -8.1, 5, 2, 2, (.56, .50, .40), "cream")
        timbers(3.0, -8.3, 4, 2, 4.0, .34, .28, "post")
        timbers(10.6, -4.6, 5, 3, 3.2, .42, .10, "cap")
        for n, (i, k) in enumerate(((0, 0), (0, 1), (1, 0), (1, 1))):  # lengths of the chimneys
            x, low = 7.0 + 2.05 * n, (1.48, 3.40)[k]
            lay[f"length-{i}-{k}"] = Matrix.Translation(Vector((x, 0.6, .20 - low)) - axis[i])
            rests(x, 0.6, 1.7)
    else:
        S.heap((-12.4, -3.4, 0), 1.35, 1.0, "drum")
        across = C.axes(C.DOOR)[1]
        for part, s in (("front-shell", 1), ("back-shell", -1)):
            lay[part] = Matrix.Translation(Vector((-8.0, -5.6, .42 - RIM)) - HOME + across * s * .35)
        for d in range(0, 180, 45):
            bar("post", Vector((-8.0, -5.6, .11)) + polar(d, 3.2, 0), Vector((-8.0, -5.6, .11)) - polar(d, 3.2, 0), .22, .28)
        right, out = C.axes(C.DOOR)
        flat = Y.basis(Vector((0, 0, 0)), Vector((1, 0, 0)), Vector((0, 1, 0)))  # on its back, its foot to the front
        lift = Y.basis(HOME + out * 3.05, right, UP).inverted()
        lay["door-frame"] = Matrix.Translation((-2.2, -9.0, .52)) @ flat @ lift
        lay["door"] = lay["skulls"] = Matrix.Translation((2.6, -9.7, .74)) @ flat @ lift
        for x in (-3.7, -2.2, -0.7):
            bar("post", (x, -9.2, .07), (x, -5.5, .07), .14, .20)
        for y in (-8.3, -7.0):
            bar("post", (1.1, y, .56), (4.1, y, .56), .16, .16)
            for x in (1.4, 3.8):
                for s in (-1, 1):
                    bar("post", (x, y + s * .34, 0), (x, y + s * .06, .52), .10, .10)
        for i, x in enumerate((8.2, 10.9)):
            lay[f"length-{i}-0"] = Matrix.Translation(Vector((x, 0.8, .20 - PIPE[2])) - axis[i])
            rests(x, 0.8, 1.7)
        A.pile(7.6, -4.2, 4, 2, 2, (.50, .48, .33), "cream")  # the sixteen blocks of the window
        timbers(12.2, -4.0, 3, 2, 3.0, .42, .10, "cap")
    for part, group in list(waits.items()):
        for o in group:
            key = o.name.split(".")[0] if part == "dome" else part
            if key in lay:
                o["part"] = "stock"
                S.move([o], lay[key])
                if part == "door-frame":
                    continue
            else:
                bpy.data.objects.remove(o)


def job(x, y, z, to, frame, clip="Attack"):
    """A Smith at x, y who looks at `to`."""
    return x, y, z, math.degrees(math.atan2(to[0] - x, y - to[1])), clip, frame


def crew():
    """Everyone has a job."""
    h = lambda deg, r: tuple((HOME + polar(deg, r, 0)).xy)  # noqa: E731
    walk = (*(CRANE @ Vector((7.5, .7, 0))).xy, .17, 270, "Walk", 8)
    if STAGE == 1:
        return [walk, job(-6.5, -4.9, 0, (-8.6, -4.6), 14), job(*h(287, 4.75), 0, h(270, 2.9), 9), job(-2.4, -6.1, 0, (-2.4, -8.0), 11),
                job(3.2, -5.9, 0, (3.2, -8.0), 10), job(8.0, -1.6, 0, (8.0, .6), 16), job(*h(75, 1.0), FLOOR, h(35, 1.9), 12), job(12.0, -1.5, 0, (11.1, .6), 9)]
    return [walk, job(*h(268, 3.95), DECK + .03, h(268, 0), 10), job(*h(73, 3.95), DECK + .03, h(73, 0), 14), job(-4.9, -7.6, 0, (-3.4, -7.6), 11),
            job(5.6, -7.9, 0, (3.8, -7.9), 9), job(8.2, -1.5, 0, (8.2, .8), 16), job(-5.3, -3.4, 0, (-7.0, -4.8), 12), job(12.0, -1.7, 0, (12.0, -3.6), 14)]


# ---------------------------------------------------------------- put together
def main():
    if STAGE < 3:
        C.open_window = lambda o, r: o  # cut() needs whole columns; drum() opens it later
    C.build()
    random.seed(429)
    if STAGE < 3:
        waits = unfinished()
        T.PART = "works"
        (works_1 if STAGE == 1 else works_2)()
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
    if STAGE == 3:  # [7] the inside wall is lit, as in VA02
        lamp = bpy.data.lights.new("inside", "SPOT")
        lamp.energy, lamp.color, lamp.shadow_soft_size, lamp.spot_size = 330, (1.0, 0.92, 0.80), 0.5, math.radians(165)
        lo = bpy.data.objects.new("inside", lamp)
        lo.location = HOME + UP * 4.5
        bpy.context.collection.objects.link(lo)
    away = lambda o: o.get("part") in ("crane", "stock", None) or o["part"].startswith("rack")  # noqa: E731
    for name in ("SIZE", "BODY"):
        low, high = Vector((99, 99, 99)), Vector((-99, -99, -99))
        deps = bpy.context.evaluated_depsgraph_get()
        for o in bpy.context.scene.objects:
            if o.type == "MESH" and not away(o) and not (name == "BODY" and o["part"] == "works"):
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
        field.battlefield((11.5, 15.0), (3.6, -3.9), (15.0, -14.0))
        s.render.film_transparent = False
        bg.inputs["Strength"].default_value, sun.energy, sun.angle = 0.80, 2.6, math.radians(9)
        so.rotation_euler = (math.radians(46), 0, math.radians(-42))
        cam.type, cam.angle = "PERSP", math.radians(54)
        shot("game", 38, 0, (0, 3.0, 0), 20.0 / math.tan(math.radians(27)), (2048, 1152))
        return
    turns = {"front": 0, "left": 90, "back": 180, "right": 270}
    bg.inputs["Strength"].default_value, sun.energy = 0.95, 2.3
    cam.type = "ORTHO"
    for view in VIEWS:
        for o in bpy.context.scene.objects:
            if o.type == "MESH":
                part = o["part"]
                o.hide_render = (part.startswith("rack") != (view == "racks") or part == "crane" and view not in ("high", "rear")
                                 or part == "works" and view.startswith("flat"))
        turn = turns.get(view.split("-")[-1], 180 if view == "rear" else 0)
        so.rotation_euler = (math.radians(48), 0, math.radians(-28 + turn))
        if view == "racks":
            cam.ortho_scale = 7.2
            shot(view, 12, 0, (1.75, -3, 1.42), 60, (2048, 1024))
        elif view in ("high", "rear"):
            cam.ortho_scale = 21.5
            shot(view, 38, turn, (-4.4, 0, 4.2), 60, (2048, 1536))
        else:
            flat = STAGE == 3 or view.startswith("flat")
            cam.ortho_scale = 11.8  # one scale for all stages
            shot(view, 0 if flat else 30, turn, (0, 0, 4.5 if flat else 2.3), 60, (2048, 2048))


if __name__ == "__main__":
    main()
