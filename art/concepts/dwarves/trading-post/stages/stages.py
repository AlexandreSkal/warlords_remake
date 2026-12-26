"""Sides and construction stages of the Dwarf Trading Post (T470), from the solid of VA02.

    blender -b --factory-startup -t 8 -P stages.py -- <stage 1|2|3> <pictures,...> <out_dir> <warlords-media> [scale 0..1]

Every stage starts from ../character/character.py: a part is there or not, and the walls under work are
the finished walls only up to a height, with a thickness and an inside. So nothing moves from one stage
to the next. Ladder and piles come from the Armory (armory/stages/stages.py), crane and Smiths from the
Tower (tower-dwarf/stages/site.py). What stands in each stage follows WBC2 (BPTPz.RLE).
Front -Y, `left` is the building's own left (+X). The building and its timber are made in the units of
character.py and then FIT times as large, in metres; crane, stock and Smiths are in metres at once.

Pictures: front, left, back, right   without crane, stock and people: stage 3 straight on, stages 1 and 2
                                     from 30 degrees above, one scale
          high, rear                 game angle, front and back, with the crane
          game                       the whole site on the meadow of VA02
          flat-front, flat-left ...  straight on without timber, for check_sides.py
          front-clear, yard          stage 3: the building without the wares of its yard, and they alone
`game` goes alone; the others can share one run, each hides what it does not show.
"""
import importlib.util
import math
import random
import sys
from pathlib import Path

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
C = borrow("trading_post", HERE.parent / "character/character.py", NAMES, OUT, MEDIA, K)
S, Y, T, F = A.S, C.Y, C.T, C.F
UP, FIT, WALL, LONG, DOOR, wing, yard = C.UP, C.FIT, C.WALL, C.LONG, C.DOOR, C.wing, C.yard
bar, pole = S.bar, S.pole

THICK = 0.50                     # of a clay wall
LOW, LIFT, HIGH = 0.95, 0.17, 3.50  # lowest top in stage 1, one layer of clay, top in stage 2 (hidden by the finished roof)
ARCH = (1.10, 1.25, 1.10)        # hole of the door: half its width, where it bends, its rise
SMITH = 1.6                      # a dwarf of 2.24 m beside a building in art metres (T420)
CRANE = Matrix.Translation((-12.2, 1.4, 0)) @ Matrix.Scale(-1, 4, Vector((1, 0, 0))) @ Matrix.Scale(1.30, 4) @ Matrix.Translation((-5.0, -0.7, 0))
WARES = ("banner-post", "banner", "slabs", "cart", "cart-wheels", "awning", "awning-pole", "cask-0", "cask-1", "cask-2", "jars", "fence")
# where a layer more is on the wall in stage 1, metres along each wall
LAYERS = {"yard-wall-left": [(5.0, 8.3, 1)], "outer-wall-left": [(1.5, 6.0, 1), (2.6, 4.9, 2)], "gable-left": [],
          "yard-wall-right": [(6.9, 10.6, 1), (7.6, 9.9, 2)], "outer-wall-right": [(3.0, 9.5, 1), (6.0, 8.5, 2)], "gable-right": [(-1.0, 1.0, 1)]}
HAVE = {1: ("turret-foot", "cart", "cart-wheels", "jars") + tuple(f"pillar-{s}-{k}" for s in ("left", "right") for k in ("gable-0", "gable-2", "yard")),
        2: ("turret-foot", "turret-wall", "turret-bars", "cart", "cart-wheels", "jars", "fence", "awning", "awning-pole", "window-left", "window-right",
            "beam-ends-left", "beam-ends-right") + tuple(f"pillar-{s}-{k}" for s in ("left", "right") for k in ("gable-0", "gable-1", "gable-2", "yard", "back"))}


def placed(matrix, make, *args):
    """Run `make` round the origin and set what it built in place."""
    before = set(bpy.data.objects)
    make(*args)
    S.move([o for o in bpy.data.objects if o not in before], matrix)


# ---------------------------------------------------------------- walls under work
finished_wall = C.clay_wall


def in_door(x, z):
    a, spring, rise = ARCH
    return abs(x) < a and z < spring + rise * math.sqrt(1 - (x / a) ** 2)


def open_wall(name, mat, at, out, length, top, hole=None, step=0.030, rough=0.85, streak=3.25):
    """Takes the place of clay_wall(): the same surface, but only as high as this stage, with a worn round top and an inside."""
    if name == "arch":  # the gable comes with the roof; the random numbers go on as in the finished building
        Y.SEED()
        return None
    part = T.PART
    kind, side = part.rsplit("-", 1)
    end = LONG[side] - 0.05
    start = {"yard-wall": 1.90, "outer-wall": -WALL, "gable": -WALL - 0.05}[kind]
    along = lambda x: start + x  # noqa: E731  metres along the wing, across it for the gable
    door = part == "yard-wall-right"

    def high(x):
        if STAGE == 2:
            t = HIGH
        else:
            a = along(x)
            if door and abs(a - DOOR) < ARCH[0]:
                return 0.06
            t = LOW + LIFT * max([0] + [n for lo, hi, n in LAYERS[part] if lo < a < hi])
        v = at(x, 1.0)
        return t + 0.035 * noise.noise(v * 1.1) + 0.02 * noise.noise(v * 4.5)

    def gone(a, z):
        if STAGE == 1:
            return False
        return door and in_door(a - DOOR, z) or kind == "yard-wall" and C.in_window(a - C.WINDOWS[side], z)

    o = finished_wall(name, mat, at, out, length, high, lambda x, z: gone(along(x), z), step, rough, streak)
    if STAGE == 2:  # no dark line along the top: its streaks come with the eaves
        for v, d in zip(o.data.vertices, o.data.attributes["below"].data):
            d.value = max(d.value, 0.75 + 12 * (v.co.z - 2.5)) if v.co.z > 2.5 else d.value
    state = random.getstate()
    nx, room = max(2, round(length / step)), WALL - THICK
    edge = [v.co.copy() for v in o.data.vertices[-(nx + 1):]]

    def inside(x):
        """The inner face opposite x: straight across, but drawn in at both ends, where walls meet."""
        w0, w1 = max(0.0, 1 - x / 1.2), max(0.0, 1 - (length - x) / 1.2)
        a = along(x) + THICK * ((-w0 if kind == "yard-wall" else w0) - w1)
        if kind == "gable":
            return a, wing(side, end - THICK, a)
        return a, wing(side, a, room if kind == "yard-wall" else -room)
    lip, down = 12, 60
    rows, metres, height, crease, holes = [], [], [], [], []
    for j in range(lip + down):
        row = []
        for i in range(nx + 1):
            x = length * i / nx
            a, foot = inside(x)
            t = high(x)
            if j < lip:
                f = j / (lip - 1)
                p = edge[i].lerp(foot + UP * edge[i].z, f)
                p.z = edge[i].z + 0.075 * math.sin(math.pi * f) ** 0.6 + min(1.0, 5 * f, 5 * (1 - f)) * (0.05 * noise.noise(p * 4.5) + 0.03 * noise.noise(p * 12))
                metres.append(Vector((p.x, p.y, 0)))
                crease.append(0.0)
            else:
                z = t * (1 - (j - lip + 1) / down)
                p = foot + UP * z
                push, deep = C.W.beds(0, z, p + Vector((40, 0, 0)))
                p = p - out * 0.5 * push * min(1.0, (j - lip) / 4)
                metres.append(Vector((a, z + 20, 0)))
                crease.append(0.6 * deep)
                if j < lip + down - 1 and i < nx and gone(a + step / 2, z - t / down / 2):
                    holes.append(j * nx + i)
            height.append(p.z)
            row.append(p)
        rows.append(row)
    n = C.grid("inside", mat, rows, dict(metres=metres, height=height, below=[99.0] * len(height), crease=crease))
    if holes:
        C.cut(n, holes)
    for m in (o, n):
        m.data.set_sharp_from_angle(angle=math.radians(50))
    if STAGE == 2 and kind == "yard-wall":
        w = [(0.66 - 1.32 * k / 24, 1.26) for k in range(24)] + [(-0.66 * math.cos(math.pi * k / 50), 1.35 + 0.66 * math.sin(math.pi * k / 50)) for k in range(51)]
        reveal(side, C.WINDOWS[side], w, True)
        if door:
            r, spring, rise = ARCH
            line = [(-r, spring * k / 20) for k in range(20)] + [(-r * math.cos(math.pi * k / 60), spring + rise * math.sin(math.pi * k / 60)) for k in range(61)]
            reveal(side, DOOR, line + [(r, spring * (1 - k / 20)) for k in range(1, 21)], False)
    random.setstate(state)
    return o


def reveal(side, a, line, closed):
    """Worn clay edge all round an opening, from the outside of the wall to its inside."""
    middle, room = Vector((0, 1.4)), WALL - THICK
    prof = [(0.10, 1.97), (0.075, 2.04), (0.035, 2.055), (0.0, 2.025), (-0.02, 1.96)] + [(-0.02, 1.96 + (room - 1.96) * k / 8) for k in range(1, 9)] + [(0.0, room - .015), (0.05, room - .035), (0.10, room + .01)]
    verts, uv, n = [], [], len(line)
    for i, (x, z) in enumerate(line):
        p = Vector(line[i - 1] if i or closed else line[0])
        q = Vector(line[(i + 1) % n] if closed or i < n - 1 else line[-1])
        d = (q - p).normalized()
        out = Vector((-d.y, d.x))
        if out.dot(Vector((x, z)) - middle) < 0:
            out = -out
        for grow, deep in prof:
            e = Vector((x, z)) + out * (grow + 0.02 * noise.noise(Vector((x * 3, z * 3, deep * 2))))
            deep += (C.lean(max(0.0, e.y)) - WALL) * max(0.0, (deep - room) / THICK) + 0.015 * noise.noise(Vector((x * 4, z * 4, deep * 3)))
            verts.append(wing(side, a + e.x, deep, max(0.0, e.y)))
            uv.append(Vector((deep + 7, i * 0.07, 0)))
    m = len(prof)
    faces = [(i * m + j, (i + 1) % n * m + j, (i + 1) % n * m + j + 1, i * m + j + 1) for i in range(n if closed else n - 1) for j in range(m - 1)]
    Y.mesh("reveal", verts, faces, "house", metres=uv, height=[v.z for v in verts], below=[99.0] * len(verts), crease=[0.0] * len(verts))


def floor():
    """Beaten earth in both wings, up to the fold where they meet, and out to the sill of the door."""
    T.PART = "floor"
    room = WALL - THICK + 0.06
    for side in ("left", "right"):
        rows = []
        for i in range(31):
            n = -room + 2 * room * i / 30
            row = [wing(side, n + (LONG[side] - 0.05 - THICK + 0.06 - n) * j / 90, n) for j in range(91)]
            rows.append([p + UP * (0.07 + 0.04 * noise.noise(p * 1.3) + 0.02 * noise.noise(p * 5)) for p in row])
        C.grid("floor", "earth", rows, {})


def unfinished():
    """Take the finished building down to this stage; returns the parts that wait on the ground."""
    waits = {}
    for o in list(bpy.context.scene.objects):
        part = o["part"]
        if "wall-" in part and not part.startswith("turret") or part in ("gable-left", "gable-right"):
            continue
        if part in HAVE[STAGE]:
            if part.startswith("window") and o.data.materials[0].name == T.M["black"].name:
                bpy.data.objects.remove(o)  # the opening is a real one now
            continue
        waits.setdefault(part, []).append(o)
    if STAGE == 2:
        for o in waits["slabs"][5:]:  # the row has begun at the wall
            o["part"] = "slabs-laid"
        waits["slabs"] = waits["slabs"][:5]
    return waits


def new_parts():
    """What the roof hides later: floor, tie beams, top of the turret."""
    floor()
    t = wing("left", 3.8, 2.4)
    if STAGE == 1:
        T.PART = "turret-foot"
        Y.turned("top", [(0.74, 1.05), (0.60, 1.09), (0.3, 1.10), (0.0, 1.10)], "pillar", Matrix.Translation(t), 0.02, 120, None, lambda a, z, v: (0.03 * noise.noise(v * 5), 0.0), 1.1)
        return
    T.PART = "ties"
    room = WALL - THICK + 0.10
    for side, across in (("left", (7.05,)), ("right", (7.75, 10.35))):
        for x in across:
            F.beam(wing(side, x, room, 2.72), wing(side, x, -room, 2.72), 0.42, 0.34, C.ALONG[side], 1.0, "rail", 0.014)
        for n in (-1.0, 1.0):
            F.beam(wing(side, LONG[side] - THICK + 0.05, n, 2.98), wing(side, across[0] - 0.35, n, 2.98), 0.30, 0.24, C.INNER[side], 1.0, "rail", 0.012)
    T.PART = "turret-wall"
    Y.turned("top", [(0.70, 3.27), (0.68, 3.33), (0.60, 3.36), (0.3, 3.37), (0.0, 3.37)], "gable", Matrix.Translation(t), 0.02, 120, None, lambda a, z, v: (0.02 * noise.noise(v * 6), 0.0), 3.0)


# ---------------------------------------------------------------- timber
def boards(p, q, wide, count=2, mat="cap"):
    """Planks side by side from p to q."""
    side, d = (q - p).cross(UP).normalized(), (q - p).normalized()
    for k in range(count):
        e, s = random.uniform(-.14, .14), side * (k - (count - 1) / 2) * (wide + .03)
        bar(mat, p + s + d * e, q + s + d * e, wide, 0.08, side)


def shutter(side, kind, a0, a1, top):
    """Boards on both faces of a wall: the mould the next layer of clay is rammed in."""
    s = 1 if kind == "yard" else -1
    faces = (s * (WALL - THICK - 0.06), s * (WALL + 0.17))
    low, high = top - 0.40, top + 0.46
    for f, o in zip(faces, (-s, s)):
        for k in range(4):
            z = low + 0.11 + 0.215 * k
            e = random.uniform(-.05, .05)
            bar("cap", wing(side, a0 + e, f, z), wing(side, a1 + e, f, z), 0.205, 0.05)
        for k in range(4):
            a = a0 + 0.12 + (a1 - a0 - 0.24) * k / 3
            bar("post", wing(side, a, f + o * 0.065, low - 0.05), wing(side, a, f + o * 0.065, high + 0.10), 0.11, 0.08, C.ALONG[side])
    for k in range(3):  # ties keep both sides apart
        a = a0 + 0.35 + (a1 - a0 - 0.7) * k / 2
        bar("post", wing(side, a, faces[0] - s * 0.16, high + 0.05), wing(side, a, faces[1] + s * 0.16, high + 0.05), 0.09, 0.09)
    rows = []  # clay of the new layer, still under the rammer
    for i in range(41):
        row = [wing(side, a0 + 0.04 + (a1 - a0 - 0.08) * i / 40, faces[0] + (faces[1] - faces[0]) * (0.06 + 0.88 * j / 10), top + 0.17) for j in range(11)]
        rows.append([p + UP * (0.08 * noise.noise(p * 3) + 0.05 * noise.noise(p * 9)) for p in row])
    n = 41 * 11
    C.grid("fresh", "house", rows, dict(metres=[Vector((p.x, p.y, 0)) for r in rows for p in r], height=[9.0] * n, below=[99.0] * n, crease=[0.0] * n))


def horse(side, a, z, foot, half=0.55):
    """Two posts and a bar that carry a gangway along a wing."""
    for n in (-half, half):
        pole("post", wing(side, a, n, foot), wing(side, a, n, z + 0.45), 0.075, r2=0.06)
        S.lashing(wing(side, a, n, z - 0.10), UP, 0.115)
    pole("post", wing(side, a, -half - .2, z - 0.10), wing(side, a, half + .2, z - 0.10), 0.055)


def works_1():
    """A gangway along each wing, a ramp of planks from the yard to the wall, three shutters (first WBC2 stage)."""
    for side, a0, a1 in (("left", 3.6, 8.7), ("right", 5.6, 10.6)):
        z = 1.62
        for f in (0.12, 0.88):
            horse(side, a0 + (a1 - a0) * f, z, 0.05)
        boards(wing(side, a0, 0, z), wing(side, a1, 0, z), 0.40)
    boards(wing("right", 6.62, 5.0, 0.06), wing("right", 6.62, 0.55, 1.72), 0.40)
    pole("post", wing("right", 6.1, WALL + 0.45, 1.0), wing("right", 7.14, WALL + 0.45, 1.0), 0.055)
    for a in (6.2, 7.04):
        pole("post", wing("right", a, WALL + 0.45, 0), wing("right", a, WALL + 0.45, 1.2), 0.06)
    shutter("right", "yard", 7.65, 8.75, LOW + 2 * LIFT)
    shutter("left", "outer", 2.7, 4.8, LOW + 2 * LIFT)
    shutter("right", "outer", 6.1, 8.4, LOW + 2 * LIFT)


DECK = HIGH + 0.14


def trestle(side, a):
    """A bay of scaffold behind a wing, its deck level with the top of the wall."""
    p = lambda u, d, z: wing(side, a + u, -WALL - d, z)  # noqa: E731
    out, t, w = -C.INNER[side], C.ALONG[side], 1.0
    for u in (-w, w):
        for d in (0.38, 1.34):
            pole("post", p(u, d, 0), p(u, d, DECK + (1.12 if d > 1 else -.05) + random.uniform(0, .12)), 0.080, r2=0.062)
            S.lashing(p(u, d, 1.85), UP, 0.12)
            S.lashing(p(u, d, DECK - 0.16), UP, 0.12)
        for z in (1.85, DECK - 0.10):
            pole("post", p(u, 0.24, z), p(u, 1.54, z), 0.055)
    for z, d in ((1.75, 1.43), (DECK - 0.19, 1.43), (DECK - 0.19, 0.30), (DECK + 0.92, 1.43)):
        pole("post", p(-w - .24, d, z), p(w + .24, d, z), 0.052)
    pole("post", p(-w, 1.45, 0.3), p(w, 1.45, 1.7), 0.042)
    pole("post", p(w, 1.45, 2.0), p(-w, 1.45, DECK - .3), 0.042)
    for k in range(5):
        e = random.uniform(-.06, .06)
        bar("cap", p(-w - .16 + e, 0.32 + 0.255 * k, DECK), p(w + .16 + e, 0.32 + 0.255 * k, DECK), 0.235, 0.055, out)
    A.ladder(p(w + 1.35, 0.86, 0), p(w + 0.10, 0.86, DECK + 0.95), out)


BAYS = {"left": 2.6, "right": 6.6}


def works_2():
    """A trestle behind each wing with a gangway across it, the centring of the door, two ladders in the yard (second WBC2 stage)."""
    for side, a in BAYS.items():
        trestle(side, a)
        boards(wing(side, a, -WALL - 1.35, DECK + 0.10), wing(side, a, WALL + 0.35, DECK + 0.10), 0.42)
        boards(wing(side, a, -WALL - 0.2, HIGH + 0.10), wing(side, a, -WALL + 0.45, HIGH + 0.10), 0.3, 3)
    p = lambda x, z, d=0.0: wing("right", DOOR + x, WALL - 0.25 + d, z)  # noqa: E731
    r, spring, rise = ARCH[0] - 0.09, ARCH[1], ARCH[2] - 0.09
    out, right = C.INNER["right"], C.ALONG["right"]
    line = [(-r * math.cos(math.pi * k / 8), spring + rise * math.sin(math.pi * k / 8)) for k in range(9)]
    for d in (-0.13, 0.13):
        for (x, z), (u, v) in zip(line, line[1:]):
            bar("post", p(x, z, d), p(u, v, d), 0.07, 0.15, out)
    for k in range(13):  # laggings under the clay
        f = math.pi * (k + 0.5) / 13
        bar("cap", p(-r * math.cos(f), spring + (rise + .04) * math.sin(f), -0.22), p(-r * math.cos(f), spring + (rise + .04) * math.sin(f), 0.22), 0.05, r * math.pi / 13 * .72, UP * math.sin(f) - right * math.cos(f))
    bar("post", p(-r, spring - .06), p(r, spring - .06), 0.13, 0.32, UP)
    for x in (-r + .06, r - .06):
        bar("post", p(x, 0.05), p(x, spring - .13), 0.13, 0.26, right)
    bar("post", p(0, spring), p(0, spring + rise), 0.11, 0.24, right)
    for side, a in (("left", 8.55), ("right", 6.62)):
        A.ladder(wing(side, a, WALL + 1.45), wing(side, a, WALL + 0.16, HIGH + 0.75), C.ALONG[side])


# ---------------------------------------------------------------- stock and people, in metres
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


def rests(x, y, w, d, h=.20):
    """Two sleepers under something."""
    for k in (-0.32, 0.32):
        bar("post", (x - w / 2, y + k * d, h / 2), (x + w / 2, y + k * d, h / 2), h, .20, UP)


def middle(group):
    pts = [o.matrix_world @ v.co for o in group for v in o.data.vertices]
    low, high = (Vector([f(p[i] for p in pts) for i in range(3)]) for f in (min, max))
    return Vector(((low.x + high.x) / 2, (low.y + high.y) / 2, low.z))


def lay(group, to, turn=Matrix()):
    """Set parts of the building down at `to`, turned by `turn`; its lowest point on the height of `to`."""
    S.move(group, turn)
    bpy.context.view_layer.update()
    S.move(group, Matrix.Translation(Vector(to) - middle(group)))
    for o in group:
        o["part"] = "stock"


def flat(side):
    """What stands on the wall of the yard, on its back with its foot to the front."""
    right, out = C.RIGHT[side], C.INNER[side]
    return Matrix((right, UP, out)).to_4x4()


def stock(waits):
    """What waits for its turn, in straight rows; most are parts of the building itself."""
    T.PART = "stock"
    S.heap((-11.4, -4.6, 0), 1.75, 1.35, "drum")
    trough(-8.6, -7.3)
    per = 4 if STAGE == 1 else 5
    for i, o in enumerate(waits["slabs"]):
        lay([o], (7.2 + 0.78 * (i % per), -9.2 + 0.78 * (i // per), 0.0), Matrix.Rotation(math.radians(-45), 4, "Z"))
    if STAGE == 1:
        A.pile(-5.6, -8.4, 5, 2, 2, (.50, .44, .32), "cream")
        timbers(12.0, -7.4, 4, 2, 4.0, .34, .28, "rail")
        timbers(11.9, -4.0, 5, 3, 3.2, .42, .10, "cap")
        timbers(0.2, -4.4, 3, 2, 2.6, .30, .12, "rail")
        for k in range(4):  # timber on the cart, as in WBC2
            c, f = yard(3.35, -12.1) * FIT, Vector((-0.57, -0.82, 0)).normalized()
            side = Vector((-f.y, f.x, 0)) * (-0.36 + 0.24 * k)
            bar("rail", c + side - f * 0.95 + UP * 0.80, c + side + f * 1.75 + UP * (1.36 + 0.03 * (k % 2)), 0.17, 0.12, UP)
    else:
        dome = waits["turret-dome"]
        lay(dome, (-7.3, -4.9, 0.20))
        rests(-7.3, -4.9, 2.0, 1.4)
        tusks = [waits["tusk-left"], waits["tusk-right"]]
        for x, group in zip((-4.6, -2.6), tusks):
            lay(group, (x, -8.7, 0.18), flat("right"))
        for y in (-9.5, -8.0):
            bar("post", (-5.7, y, .09), (-1.5, y, .09), .18, .20)
        door = [o for o in waits["door"] if o.data.materials[0].name != T.M["black"].name] + waits["skull"]
        lay(door, (12.4, -7.0, 0.62), flat("right"))
        for y in (-7.8, -6.3):
            bar("post", (10.9, y, .53), (13.9, y, .53), .16, .16)
            for x in (11.3, 13.5):
                for s in (-1, 1):
                    bar("post", (x, y + s * .34, 0), (x, y + s * .06, .47), .10, .10)
        for i, side in enumerate(("left", "right")):
            x = 11.1 + 2.2 * i
            group = [o for o in waits[f"chimney-{side}"] if o.data.materials[0].name != T.M["black"].name]
            lay(group, (x, -3.9, 0.20), Matrix.Rotation(math.radians(45), 4, "Z"))
            rests(x, -3.9, 1.5, 1.3)
        timbers(12.6, -0.9, 6, 2, 4.4, .17, .17, "rail")     # rafters
        for j in range(3):  # painted boards of the band
            F.beam((11.2, 1.3 + .33 * j, .20), (13.6, 1.3 + .33 * j, .20), C.BAND * FIT, .075, Vector((0, 1, 0)), 1.0, "paint", 0.005)
        for x in (11.7, 13.1):
            bar("post", (x, 1.0, .08), (x, 2.25, .08), .15, .16)
        for i in range(6):  # shingles for the roof
            for j in range(2):
                for k in range(7):
                    q = Vector((4.4 + .34 * i, -9.6 + .42 * j, .20 + .055 * k)) + Vector((random.uniform(-.015, .015), random.uniform(-.02, .02), 0))
                    bar("shingle", q - Vector((0, .19, 0)), q + Vector((0, .19, 0)), .05, .29, UP)
        for y in (-9.6, -9.18):
            bar("post", (4.1, y, .08), (6.35, y, .08), .15, .14)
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
    at = lambda side, a, n, z=0.0: wing(side, a, n, z) * FIT  # noqa: E731
    wheel = CRANE @ Vector((7.5, .7, 0))
    walk = (wheel.x, wheel.y, .17, 270, "Walk", 8)
    if STAGE == 1:
        return [walk, job((-9.0, -5.2, 0), (-11.4, -4.6), 14), job(at("left", 7.0, 3.1), at("left", 7.0, 1.9), 9), job(at("right", 8.3, 3.2), at("right", 8.2, 1.9), 12),
                job((-4.5, -6.6, 0), (-4.5, -8.3), 11), job((11.6, -5.6, 0), (11.6, -7.2), 10), job(at("right", 9.6, 0.0, 1.68), at("right", 8.2, 1.7), 16), job((-0.2, -6.0, 0), (0.1, -4.4), 15)]
    return [walk, job(at("left", BAYS["left"], -0.6, DECK + .15), at("left", BAYS["left"], 1.8), 10), job(at("right", BAYS["right"], -0.6, DECK + .15), at("right", BAYS["right"], 1.8), 14),
            job((-9.0, -4.0, 0), (-7.3, -4.9), 16), job((-3.6, -6.5, 0), (-3.6, -8.4), 11), job((9.9, -6.4, 0), (12.0, -6.8), 9), job(at("right", 4.4, 4.0), at("right", 4.7, 1.9), 12), job((11.9, -2.3, 0), (12.6, -0.6), 14)]


# ---------------------------------------------------------------- put together
def main():
    if STAGE < 3:
        C.clay_wall = open_wall
    C.build()
    random.seed(470)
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
    for name in ("SIZE", "BODY"):
        low, high = Vector((99, 99, 99)), Vector((-99, -99, -99))
        for o in bpy.context.scene.objects:
            if o.type == "MESH" and o.get("part") not in ("crane", "stock", None) and not (name == "BODY" and o["part"] == "works"):
                for v in o.data.vertices:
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
        field.battlefield((14.5, 18.5), (1.0, -8.0), (13.0, -17.0), 22, 42000)
        s.render.film_transparent = False
        bg.inputs["Strength"].default_value, sun.energy, sun.angle = 0.80, 2.6, math.radians(9)
        so.rotation_euler = (math.radians(46), 0, math.radians(-42))
        cam.type, cam.angle = "PERSP", math.radians(54)
        shot("game", 38, 0, (0, 2.0, 0), 20.0 / math.tan(math.radians(27)), (2048, 1152))
        return
    turns = {"front": 0, "left": 90, "back": 180, "right": 270}
    bg.inputs["Strength"].default_value, sun.energy = 0.95, 2.3
    cam.type = "ORTHO"
    for view in VIEWS:
        for o in bpy.context.scene.objects:
            if o.type == "MESH":
                part = o["part"]
                o.hide_render = (part == "crane" and view not in ("high", "rear") or part == "works" and view.startswith("flat")
                                 or part in WARES and view == "front-clear" or part not in WARES and view == "yard")
        turn = turns.get(view.replace("-clear", "").split("-")[-1], 180 if view == "rear" else 0)
        so.rotation_euler = (math.radians(48), 0, math.radians(-28 + turn))
        if view == "yard":
            cam.ortho_scale = 11.5
            shot(view, 38, 0, (0.3, -5.0, 1.2), 60, (2048, 1536))
        elif view in ("high", "rear"):
            cam.ortho_scale = 28.5
            shot(view, 38, turn, (-3.6, 0, 3.0), 60, (2048, 1536))
        else:
            straight = STAGE == 3 or view.startswith("flat")
            cam.ortho_scale = 19.2  # one scale for all stages
            shot(view, 0 if straight else 30, turn, (0, 0, 2.7 if straight else 1.3), 60, (2048, 2048))


if __name__ == "__main__":
    main()
