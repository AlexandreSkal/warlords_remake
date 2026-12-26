"""Sides and construction stages of the Dwarf College (T485), from the solid of VA02.

    blender -b --factory-startup -t 8 -P stages.py -- <stage 1|2|3> <pictures,...> <out_dir> <warlords-media> [scale 0..1]

Every stage starts from ../character/character.py: a part is there or not, and the wall under work is
the finished wall only up to a height, with a thickness and an inside. So nothing moves from one stage
to the next. Cutting the wall, planks and stock come from the Brewery (brewery/stages/stages.py), ladder,
shutters, crane and Smiths from the Armory and the Tower behind it. What stands follows WBC2 (BPCLz.RLE).
Metres, front -Y, `left` is the building's own left (+X).

Pictures: front, left, back, right   without crane, stock, people and rails: stage 3 straight on,
                                     stages 1 and 2 from 30 degrees above, one scale
          high, rear                 game angle, front and back, with the crane
          game                       the whole site on the meadow of VA02
          flat-front, flat-left ...  straight on without timber, for check_sides.py; stage 3 without its door
          props                      stage 3: the rails alone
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


R = borrow("brewery_stages", HERE.parents[1] / "brewery/stages/stages.py", STAGE, NAMES, OUT, MEDIA, K)
C = borrow("college", HERE.parent / "character/character.py", NAMES, OUT, MEDIA, K)  # last: its materials count
A, S, Y, T = R.A, R.S, C.Y, C.T
UP, HOME, at, axes, bar, pole = C.UP, C.HOME, C.at, C.axes, S.bar, S.pole
boards, lay, flat, job = R.boards, R.lay, R.flat, R.job

THICK = 0.50
LOW, LIFT = 2.20, 0.17       # stage 1: lowest top of the wall, one layer of clay
HIGH = 7.70                  # stage 2: into the shaft, under its windows
FLOOR = 0.08
POST = 3.95                  # four posts on the axes, inside the 8 x 8 m of the cells
SIDE = POST / math.sqrt(2)   # from the axis to a side of the scaffold; its sides look at the corners of the cells
DECK = {1: 1.60, 2: 6.05}
CRANE = Matrix.Translation((-5.6, 1.9, 0)) @ Matrix.Scale(-1, 4, Vector((1, 0, 0))) @ Matrix.Scale(1.35, 4) @ Matrix.Translation((-5.0, -0.7, 0))
HAVE = {1: ("door-sill", "slab-"), 2: ("door-sill", "slab-", "large-window-")}
DOOR = ("door", "door-frame", "knob")

R.THICK["wall"], R.RADIUS["wall"], R.AXIS["wall"] = THICK, C.radius, HOME


# ---------------------------------------------------------------- the wall under work
def layers(deg):
    """Stage 1: whole layers of clay, lowest at the door."""
    d = abs((deg - C.DOOR + 180) % 360 - 180)
    return 0 if d < 68 else 1 if d < 122 else 2


def wall_top(part):
    def top(a):
        ripple = 0.03 * noise.noise(T.around(a, 2.5, 7)) + 0.02 * noise.noise(T.around(a, 9.0, 3))
        if STAGE == 2:
            return HIGH + ripple
        d = a - math.radians(C.DOOR)
        if math.cos(d) > 0 and abs(2.1 * math.sin(d)) < C.HALF + 0.15:  # the way in; the clay over the door comes later
            return 0.10
        return LOW + LIFT * layers(math.degrees(a)) + ripple
    return top


R.wall_top = wall_top
finished_cut = C.B.cut_where


def openings(o, gone):
    """Takes the place of cut_where(): the wall of this stage; the random numbers go on as in the finished building."""
    if o["part"] != "wall":
        return finished_cut(o, gone)
    state, before = random.getstate(), set(bpy.data.objects)
    if STAGE == 1:
        R.raise_wall(o, [])
    else:
        R.raise_wall(o, gone)
        for name, p, out, _, h, w in C.openings():
            if name.startswith("large"):
                R.almond_reveal("wall", p, out, h, w)
        a = C.HALF + 0.15
        line = [(-a, C.SPRING * k / 24) for k in range(24)]
        line += [(x, C.arch(x, 0.15)) for x in (-a * math.cos(math.pi * k / 70) for k in range(71))]
        line += [(a, C.SPRING * (1 - k / 24)) for k in range(1, 25)]
        R.reveal("wall", C.door_at, line, [(0.12, -0.03), (0.09, 0.035), (0.045, 0.05), (0.0, 0.015), (-0.01, -0.05)], False)
    for n in set(bpy.data.objects) - before:
        if n.name.startswith("reveal"):
            n.data.materials[0] = T.M["shaft"]
    T.PART = "wall"
    random.setstate(state)


def unfinished():
    """Take the finished building down to this stage; returns the parts that wait on the ground."""
    waits, black = {}, T.M["black"].name
    for o in list(bpy.context.scene.objects):
        part, mat = o["part"], o.data.materials[0].name if o.data.materials else ""
        if part == "wall" or part.startswith(HAVE[STAGE]) and mat != black:
            continue
        if mat == black or part == "great-lip" or part.startswith("turret-lip") or part[:-1] == "turret-":
            bpy.data.objects.remove(o)  # openings are real ones now; turrets and lips are still clay
        else:
            waits.setdefault(part, []).append(o)
    return waits


# ---------------------------------------------------------------- timber
def side(deg):
    """Point of a side of the scaffold: u along it to the right, d out from the axis."""
    right, out = axes(deg)
    return lambda u, d, z: right * u + out * d + UP * z


def ledger(deg, z, r=0.060, slope=0.0):
    p = side(deg)
    pole("post", p(-SIDE - .28, SIDE + .10, z - slope), p(SIDE + .28, SIDE + .10, z + slope), r)
    for s in (-1, 1):
        S.lashing(at(HOME, deg + 45 * s, POST + .04, z + slope * s), UP, 0.135)


def deck(deg, z, rows, u0, u1, struts):
    """Planks between the wall and a side of the scaffold; its bearers are let into the clay."""
    p = side(deg)
    for u in struts:
        pole("post", p(u, 0.95 if STAGE == 2 else 1.75, z - .09), p(u, SIDE + .30, z - .09), 0.055)
    n = len(rows)
    for k, d in enumerate(rows):
        e = random.uniform(-.06, .06)
        bar("cap", p(u0 + e, d, z), p(u1 + e, d, z), (rows[-1] - rows[0]) / (n - 1) - .018, 0.055, axes(deg)[1])


def posts(high):
    for deg in (0, 90, 180, 270):
        pole("post", at(HOME, deg, POST), at(HOME, deg, POST - .05, high + random.uniform(-.2, .25)), 0.095, r2=0.072)


def works_1():
    """Four posts with their bars, two planks across the wall (first WBC2 stage), two shutters with the next layer of clay."""
    posts(4.2)
    for deg in (45, 135, -135, -45):
        ledger(deg, 3.15, slope=0.10 if deg in (45, -135) else -0.10)
    z = DECK[1]
    for deg in (135, -135, -45):
        ledger(deg, z - .16)
    deck(-45, z, (2.32, 2.57, 2.82), -2.1, 2.35, (-1.7, 0, 1.7))
    deck(-135, z + .012, (2.32, 2.57, 2.82), -2.4, 2.1, (-1.7, 0, 1.7))
    S.THICK, S.LIFT = THICK - 0.06, LIFT
    S.top_at = lambda deg: LOW + LIFT * layers(deg)
    shutters(-45, -135)
    top = LOW + .08
    a, b = at(HOME, C.DOOR + 63, 1.80, top), at(HOME, C.DOOR - 63, 1.80, top)
    d = (b - a).normalized()
    boards(a - d * .55, b + d * .55, 0.34, 2, "rail")
    boards(at(HOME, C.DOOR, 3.9, 0.05), at(HOME, C.DOOR, 2.55, 0.20), 0.42, 3)
    boards(at(HOME, C.DOOR, 2.75, 0.21), at(HOME, C.DOOR, 0.5, 0.15), 0.42, 3)


def shutters(*angles):
    before = set(bpy.data.objects)
    for deg in angles:
        S.shutter(deg, lambda z: C.radius(z) + 0.05)
    for o in set(bpy.data.objects) - before:
        if o.name.startswith("fresh"):
            o.data.materials[0] = T.M["shaft"]


def works_2():
    """The scaffold all around, a deck on three sides, one long ladder, centring in the door (second WBC2 stage)."""
    z = DECK[2]
    posts(7.9)
    for deg in (45, 135, -135, -45):
        ledger(deg, 3.15, slope=0.10 if deg in (45, -135) else -0.10)
        ledger(deg, z - .16)
        if deg != -45:
            ledger(deg, z + .98, 0.050)
    for deg in (0, 90, 180, 270):  # from the wall to each post
        pole("post", at(HOME, deg, 1.15, z - .20), at(HOME, deg, POST + .25, z - .20), 0.058)
        pole("post", at(HOME, deg, 1.45, 3.35), at(HOME, deg, POST + .25, 3.35), 0.052)
    for deg, s in ((135, 1), (-135, -1)):  # braces, one in each field of the back
        p = side(deg)
        pole("post", p(-s * (SIDE - .1), SIDE + .16, 0.5), p(s * (SIDE - .1), SIDE + .16, 3.0), 0.048)
        pole("post", p(s * (SIDE - .1), SIDE + .16, 3.4), p(-s * (SIDE - .1), SIDE + .16, z - .3), 0.048)
    rows = (1.66, 1.92, 2.18, 2.44, 2.70)
    deck(-135, z, rows, -2.45, 2.45, (-0.9, 0, 0.9))
    deck(-45, z + .012, rows, -1.50, 2.45, (-0.9, 0, 0.9, 1.9))
    deck(135, z + .012, rows, -2.45, 1.50, (-1.9, -0.9, 0, 0.9))
    S.THICK, S.LIFT, S.top_at = THICK - 0.06, LIFT, lambda deg: HIGH
    shutters(-45)
    p = side(-45)
    A.ladder(p(-1.15, 4.55, 0), p(-1.15, 2.78, z + 1.0), axes(-45)[0])
    # centring: the clay over the door rests on it until it is hard
    right, high = axes(C.DOOR)[0], C.HIGH
    fore = right.cross(high).normalized()
    r = C.HALF + 0.10
    q = lambda x, h, e=0.0: C.door_at(x, h, -0.30 + e)  # noqa: E731
    low = lambda x: C.arch(x, 0.08)  # noqa: E731
    line = [(x, low(x) - .07) for x in (-r + .06 + (2 * r - .12) * k / 8 for k in range(9))]
    for e in (-0.14, 0.14):
        for (x, z0), (u, v) in zip(line, line[1:]):
            bar("post", q(x, z0, e), q(u, v, e), 0.08, 0.15, fore)
    n = 16
    for k in range(n):  # laggings under the clay
        x0, x1 = -r + 2 * r * k / n, -r + 2 * r * (k + 1) / n
        a, b = Vector((x0, low(x0))), Vector((x1, low(x1)))
        m, t = (a + b) / 2, (b - a)
        bar("cap", q(m.x, m.y, -0.22), q(m.x, m.y, 0.22), t.length * .80, 0.05, right * t.x + high * t.y)
    spring = C.SPRING
    bar("post", q(-r, spring - .07), q(r, spring - .07), 0.14, 0.32, high)
    for x in (-r + .08, 0, r - .08):
        bar("post", q(x, 0.12), q(x, spring - .14), 0.14, 0.26, right)
    bar("post", q(0, spring), q(0, spring + C.RISE - .02), 0.12, 0.24, right)


# ---------------------------------------------------------------- stock and people
def pieces(mat, x, y, nx, ny, nz, size):
    """Hewn blocks in rows on two sleepers; size: along x, along y, high."""
    for i in range(nx):
        for j in range(ny):
            for k in range(nz):
                q = Vector((x + i * (size[0] + .04), y + j * (size[1] + .04), .17 + size[2] * (k + .5)))
                Y.brick(mat, size, Matrix.Translation(q) @ Matrix.Rotation(random.uniform(-.03, .03), 4, "Z"), 0.014)
    long, deep = (nx - 1) * (size[0] + .04), (ny - 1) * (size[1] + .04)
    for f in (.15, .85):
        bar("post", (x + long * f, y - size[1] * .7, .08), (x + long * f, y + deep + size[1] * .7, .08), .15, .16)


def clay(x, y, r, h):
    S.heap((x, y, 0), r, h, "shaft")
    x, y = x + r + 1.35, y - 1.75  # mixing trough beside it
    bar("cap", (x - .92, y, .10), (x + .92, y, .10), .05, .92)
    for s in (-1, 1):
        bar("cap", (x - .96, y + s * .47, .25), (x + .96, y + s * .47, .25), .40, .05)
        bar("cap", (x + s * .94, y - .45, .25), (x + s * .94, y + .45, .25), .40, .05)
    S.heap((x, y, .22), .46, .16, "shaft")


def stock(waits):
    """What waits for its turn, in straight rows; most are parts of the building itself."""
    T.PART = "stock"
    if STAGE == 1:
        clay(-9.0, -3.4, 1.65, 1.30)
        R.timbers(-2.9, -6.6, 5, 3, 1.85, .215, .14, "rib")
        R.frames(waits, [(f"large-window-{i}", a, C.slant(4.2)) for i, a in enumerate(C.LARGE_WINDOWS)], 0.2, -6.1, 0.92)
        pieces("tan", 6.0, -5.6, 5, 2, 2, (.62, .52, .36))  # stones of the door frame, before their paint
        R.timbers(7.6, -2.9, 4, 2, 3.2, .34, .26, "rail")
        R.timbers(7.9, 0.2, 4, 3, 3.0, .42, .09, "cap")
    else:
        clay(-9.2, -3.0, 1.30, 1.0)
        right, fore = axes(C.DOOR)[0], (C.door_at(0, 0, 1) - C.door_at(0, 0)).normalized()
        lay(waits["door-frame"], (-2.7, -6.2, .16), flat(right, fore))
        for y in (-7.0, -5.5):
            bar("post", (-4.4, y, .08), (-1.0, y, .08), .16, .20)
        lay(waits["door"] + waits["knob"], (0.9, -6.2, .64), flat(right, fore))
        for y in (-6.9, -5.5):
            bar("post", (-0.4, y, .55), (2.2, y, .55), .16, .16)
            for x in (-0.1, 1.9):
                for s in (-1, 1):
                    bar("post", (x, y + s * .34, 0), (x, y + s * .06, .48), .10, .10)
        for i in range(6):  # stars on their board
            a = C.DOOR + math.degrees(1.14 * math.cos(math.radians(162 - 28.8 * i)) / 2.0)
            lay(waits[f"star-{i}"], (3.75 + .68 * (i % 3), -6.75 + .68 * (i // 3), .17), flat(*axes(a)))
        for j in range(5):
            bar("cap", (3.30, -7.0 + .29 * j, .12), (5.55, -7.0 + .29 * j, .12), .05, .27)
        for x in (3.6, 5.2):
            bar("post", (x, -7.15, .05), (x, -5.7, .05), .09, .14)
        R.frames(waits, [(f"shaft-window-{i}", a, 0) for i, (a, _) in enumerate(C.SMALL_WINDOWS)], 6.6, -6.2, .68)
        R.timbers(8.4, -4.6, 6, 3, 1.85, .215, .14, "rib")
        lay(waits["great-dome"], (7.6, -1.0, .34))
        for y in (-2.0, -1.0, 0.0):
            half = math.sqrt(1.75 ** 2 - (y + 1.0) ** 2)
            bar("post", (7.6 - half, y, .17), (7.6 + half, y, .17), .32, .22, UP)
        for i in range(4):  # the domes of the turrets
            x, y = 10.6 + 1.6 * (i % 2), -1.8 + 1.7 * (i // 2)
            lay(waits[f"turret-dome-{i}"], (x, y, .20))
            for s in (-1, 1):
                bar("post", (x - .75, y + s * .36, .10), (x + .75, y + s * .36, .10), .20, .16, UP)
    for group in waits.values():
        for o in group:
            if o["part"] != "stock":
                bpy.data.objects.remove(o)


def crew():
    """Everyone has a job."""
    h = lambda deg, r, z=0.0: at(HOME, deg, r, z)  # noqa: E731
    wheel, z = CRANE @ Vector((7.5, .7, 0)), DECK[STAGE] + .04
    walk = (wheel.x, wheel.y, .19, 270, "Walk", 8)
    if STAGE == 1:
        return [walk, job((-6.9, -3.6, 0), (-9.0, -3.4), 14), job(h(-45, 2.68, z), HOME, 10), job(h(-135, 2.68, z), HOME, 16), job(h(-12, 4.15), HOME, 12),
                job((-2.9, -4.7, 0), (-2.9, -6.4), 9), job((4.6, -4.5, 0), (4.0, -6.0), 15), job((7.3, -3.9, 0), (7.3, -5.4), 11), job((5.2, -1.6, 0), (6.6, -2.6), 14)]
    return [walk, job((-7.3, -3.2, 0), (-9.2, -3.0), 16), job(side(-45)(.45, 2.35, z), HOME, 10), job(h(135, 2.35, z), HOME, 14), job(h(C.DOOR, 3.55), HOME, 12),
            job((-5.1, -5.7, 0), (-3.7, -6.1), 11), job((2.8, -4.7, 0), (4.4, -6.3), 9), job((5.4, -1.9, 0), (7.0, -1.2), 14), job((11.4, -3.6, 0), (11.4, -1.8), 15)]


# ---------------------------------------------------------------- put together
def main():
    if STAGE < 3:
        C.B.cut_where = openings
    C.build()
    random.seed(485)
    if STAGE < 3:
        waits = unfinished()
        T.PART = "floor"
        S.disc("earth", FLOOR, C.radius(0) - THICK + 0.03, 0.05)
        T.PART = "works"
        (works_1 if STAGE == 1 else works_2)()
        if any(v in ("game", "high", "rear") for v in VIEWS):
            R.placed(CRANE, S.crane)
        if VIEWS == ["game"]:
            stock(waits)
            S.JOBS = {STAGE: crew()}
            S.people()
            for i in range(len(S.JOBS[STAGE])):
                bpy.data.objects[f"smith{i}"].scale = (R.SMITH,) * 3
        else:
            [bpy.data.objects.remove(o) for group in waits.values() for o in group]
    assert VIEWS == ["game"] or "game" not in VIEWS
    s, bg, sun, so, cam, co = T.studio(max(16, int(40 * K)))
    bpy.context.view_layer.update()
    prop = lambda part: part.startswith("rail-")  # noqa: E731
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

    if VIEWS == ["game"]:  # light and camera of VA02, moved 1.9 m to the front for the stock
        import field
        step = axes(C.DOOR)[1] * 2.9
        field.battlefield((12.0, 15.5), (step.x, step.y), (15.0, -14.0), 22, 42000)
        s.render.film_transparent = False
        bg.inputs["Strength"].default_value, sun.energy, sun.angle = 0.80, 2.6, math.radians(9)
        so.rotation_euler = (math.radians(46), 0, math.radians(-42))
        cam.type, cam.angle = "PERSP", math.radians(54)
        shot("game", 38, 0, (0, 5.3, 0), 20.0 / math.tan(math.radians(27)), (2048, 1152))
        return
    turns = {"front": 0, "left": 90, "back": 180, "right": 270}
    bg.inputs["Strength"].default_value, sun.energy = 0.95, 2.3
    cam.type = "ORTHO"
    for view in VIEWS:
        site, bare = view in ("high", "rear"), view.startswith("flat")
        for o in bpy.context.scene.objects:
            if o.type == "MESH":
                part = o["part"]
                o.hide_render = not prop(part) if view == "props" else prop(part) or part == "crane" and not site or bare and part in ("works", *DOOR)
        turned = turns.get(view.split("-")[-1], 180 if view == "rear" else 0)
        so.rotation_euler = (math.radians(48), 0, math.radians(-28 + turned))
        if view == "props":
            cam.ortho_scale = 4.6
            shot(view, 38, 0, (2.3, -2.45, 0.42), 60, (2048, 1152))
        elif site:
            cam.ortho_scale = 21.0
            shot(view, 38, turned, (-3.3, 0, 4.9), 60, (2048, 1536))
        else:
            straight = STAGE == 3 or bare
            cam.ortho_scale = 16.4  # one scale for all stages
            shot(view, 0 if straight else 30, turned, (0, 0, 7.1 if straight else 2.0 if STAGE == 1 else 4.0), 60, (2048, 2048))


if __name__ == "__main__":
    main()
