"""Sides and construction stages of the Dwarf Armory (T376), from the solid of VA02.

    blender -b --factory-startup -t 10 -P stages.py -- <stage 1|2|3> <pictures,...> <out_dir> <warlords-media> [scale 0..1]

Every stage starts from ../character/character.py: a part is there or not, and what is under
work is the finished surface itself, cut at a height. So nothing moves from one stage to the
next. The crane, the shutters and the Smiths come from the Tower (tower-dwarf/stages/site.py).
Metres, front -Y, `left` is the building's own left (+X).

Pictures: front, left, back, right   one building without crane, stock and people: stage 3
                                     straight on, stages 1 and 2 from 30 degrees above
          high, rear                 game angle, front and back, with the crane
          game                       the whole site on the meadow of VA02
          flat-front, flat-left ...  straight on without timber, for check_sides.py
          racks                      the two weapon racks alone (stage 3)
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
STAGE, VIEWS, OUT, MEDIA, *rest = sys.argv[sys.argv.index("--") + 1:]
K = float(rest[0]) if rest else 1.0
STAGE, VIEWS, NAMES = int(STAGE), VIEWS.split(","), VIEWS
clips = [str(Path(MEDIA) / f"art/dwarves/dwarven-smith/animation/{c}/v001/{c.title()}.glb") for c in ("attack", "walk")]


def borrow(name, path, *args):
    """Load a script that reads its command line when it is imported."""
    sys.argv = [str(path), "--", *map(str, args)]
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(name, path)
    module = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


C = borrow("character", HERE.parent / "character/character.py", NAMES, OUT, MEDIA, K)
S = borrow("tower_site", HERE.parents[1] / "tower-dwarf/stages/site.py", STAGE, NAMES, OUT, K, *clips)
Y, T = C.Y, C.T
UP, polar, bar, pole = Y.UP, S.polar, S.bar, S.pole

WALL = {1: 1.30, 2: 5.95}      # lowest top of the unfinished wall
PILLAR = {1: 1.75, 2: 5.55}    # tops of the four pillars
BUTTRESS = {1: 1.15}
SILL, FLOOR = 0.85, {1: 0.06, 2: 0.80}
S.THICK, S.LIFT = 0.62, 0.17
GAP = 0.236                    # half of the doorway in the wall, radians
DECK = 3.90                    # platform of the scaffold, between the gate and the windows
CRANE, SHIFT = 1.30, Vector((1.7, 0, 0))


# ---------------------------------------------------------------- walls under work
def top_at(deg):
    """Whole layers, up and down once round the building."""
    return WALL[STAGE] + S.LIFT * (0, 1, 2, 1)[int((deg - 24) % 360 // 90)]


S.top_at = top_at


def cut(o, seg, top, inner=None, floor=0.0, gap=None):
    """The finished surface of `o`, a turned mesh of seg + 1 columns, only up to top(column).

    Closed above with rough clay; inner(z) is the radius of its inside, None for a solid one.
    gap(column): height where the wall begins above an opening, or None.
    """
    old, n = o.data, seg + 1
    rows = len(old.vertices) // n
    co = [v.co.copy() for v in old.vertices]
    values = {a.name: [Vector(d.vector) if a.data_type == "FLOAT_VECTOR" else d.value for d in a.data]
              for a in old.attributes if a.domain == "POINT" and a.data_type in ("FLOAT", "FLOAT_VECTOR") and a.name != "position"}
    keep = min(rows, 2 + max(next((j for j in range(rows) if co[j * n + i].z > top(i)), rows) for i in range(n)))
    lip, down, under = 10, 24 if inner else 0, 6 if inner else 0
    verts, data, m = [], {k: [] for k in values}, keep + lip + down + under
    middle = sum((co[(keep - 1) * n + i] for i in range(seg)), Vector()) / seg

    def at(i, z):
        """Point and values of column i at the height z."""
        j = next((j for j in range(1, rows) if co[j * n + i].z >= z), rows - 1)
        a, b = co[(j - 1) * n + i], co[j * n + i]
        f = min(1, max(0, (z - a.z) / (b.z - a.z))) if b.z > a.z else 0
        return a.lerp(b, f), {k: v[(j - 1) * n + i] * (1 - f) + v[j * n + i] * f for k, v in values.items()}

    def put(p, like, metres=None):
        verts.append(p)
        for k, v in like.items():
            data[k].append(metres if k == "metres" and metres else 99.0 if k == "below" and metres else 0.0 if k == "crease" and metres else v)

    for i in range(n):
        i_ = i % seg
        t, low = top(i_), (gap(i_) if gap else None) or 0.0
        rim, like = at(i_, t - 0.03)
        for j in range(keep):
            p = co[j * n + i]
            if low < p.z < t - 0.03:
                put(p, {k: v[j * n + i] for k, v in values.items()})
            else:
                put(*(at(i_, low) if p.z <= low and low else (p, {k: v[j * n + i] for k, v in values.items()}) if p.z <= low else (rim, like)))
        a = math.atan2(rim.x, -rim.y)
        end = T.around(a, inner(t), t) if inner else Vector((middle.x, middle.y, t))
        for j in range(lip):
            f = 0.03 + 0.97 * j / (lip - 1)
            p = rim.lerp(end, f)
            p.z = t + (0.05 * noise.noise(p * 4.5) + 0.03 * noise.noise(p * 12)) * (1 if j else 0.4)
            put(p, like, Vector((p.x, p.y, 0)))
        bottom = low or floor
        for j in range(down):
            z = t - 0.03 + (bottom - t + 0.03) * j / (down - 1)
            p = T.around(a, inner(z) + 0.03 * noise.noise(T.around(a, 3, z) * 1.7), z)
            put(p, like, Vector((a * 3, z + 20, 0)))
        if under:
            first, last = verts[-(keep + lip + down)], verts[-1]
            for j in range(under):
                p = last.lerp(first, (j + 1) / under)
                put(p, like, Vector((a * 3, 30 + 0.1 * j, 0)))
    faces = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(seg) for j in range(m - 1)]
    T.PART = o["part"]
    new = Y.mesh(o.name, verts, faces, next(k for k, v in T.M.items() if v == old.materials[0]), **data)
    new.data.set_sharp_from_angle(angle=math.radians(50))
    bpy.data.objects.remove(o)
    return new


def rough(level):
    return lambda i: level + 0.04 * noise.noise(Vector((i * 0.09, level, 3)))


def wavy(seg):
    def top(i):
        a = 2 * math.pi * i / seg - math.pi
        return top_at(math.degrees(a)) + 0.035 * noise.noise(T.around(a, 3.0, 7)) + 0.02 * noise.noise(T.around(a, 14.0, 3))
    return top


def arch(seg):
    """Underside of the doorway above column i, None beside it."""
    def low(i):
        x = abs(2 * math.pi * i / seg - math.pi)
        if x > GAP:
            return None
        x *= 4.1
        return SILL + 0.98 * (2.42 if x < 0.5 else 2.42 - (x - 0.5) * 1.25)
    return low


def unfinished():
    """Take the finished building down to this stage; returns the parts that wait on the ground."""
    parts, door = {}, []
    for o in bpy.context.scene.objects:
        parts.setdefault(o["part"], []).append(o)
    drop = lambda group: [bpy.data.objects.remove(o) for o in group]  # noqa: E731
    for i in range(4):
        drop(parts[f"turret-{i}"])
        if STAGE == 1:
            drop(parts[f"windows-{i}"])
        for o in parts[f"pillar-{i}"]:
            if o.name.startswith("low") and STAGE == 1 or o.name.startswith("high") and STAGE == 2:
                cut(o, 256 if STAGE == 1 else 160, rough(PILLAR[STAGE] + 0.05 * (i % 2)))
            elif STAGE == 1 or o.name.startswith(("ring", "dome")):
                bpy.data.objects.remove(o)
        if i and STAGE == 1:
            cut(parts[f"buttress-{i}"][0], 128, rough(BUTTRESS[1]))
    drop(parts["rack-left"] + parts["rack-right"] + parts["rim"] + parts["dome"])
    if STAGE == 1:
        drop(parts["wall"])
        seg, top = 1536, wavy(1536)
        cut(parts["skirt"][0], seg, lambda i: SILL if abs(2 * math.pi * i / seg - math.pi) < GAP + 0.03 else top(i), lambda z: 3.72, 0.0)
    else:
        cut(parts["wall"][0], 768, wavy(768), lambda z: Y.wall_r(max(z, 2.2)) - S.THICK, FLOOR[2] - 0.05, arch(768))
        # the skirt keeps its surface; only the doorway is open
        skirt = parts["skirt"][0]
        b = bmesh.new()
        b.from_mesh(skirt.data)
        bmesh.ops.delete(b, geom=[f for f in b.faces if all(abs(math.atan2(v.co.x, -v.co.y)) < GAP for v in f.verts)], context="FACES")
        b.to_mesh(skirt.data)
        b.free()
    for o in parts["gate"]:
        kind = o.data.materials[0].name
        if STAGE == 2 and kind == T.M["bluestone"].name:
            continue
        if o.name.startswith("plate") and kind == T.M["foot"].name or STAGE == 1:
            bpy.data.objects.remove(o)
        else:
            door.append(o)
    T.PART = "gate"
    frame = Y.basis(Y.door_at(0, 0, -0.52), Y.X, Y.HIGH)
    Y.brick("sand", (2.28, 1.40, 0.965), Matrix.Translation((0, -3.79, 0.4825)), 0.016, tone=0.5)  # threshold behind the ramp
    if STAGE == 2:
        o = Y.plate("foot", [(-1.18, -0.02), (-1.10, 1.85), (-0.62, 2.55), (0.62, 2.55), (1.10, 1.85), (1.18, -0.02),
                         (0.99, -0.02), (0.99, 1.80), (0.52, 2.40), (-0.52, 2.40), (-0.99, 1.80), (-0.99, -0.02)], 0.95, frame, 0.02)
        for key, kind, value in (("metres", "vector", lambda v: tuple(v)), ("height", "value", lambda v: v.z), ("below", "value", lambda v: 99.0)):
            a = o.data.attributes.new(key, "FLOAT_VECTOR" if kind == "vector" else "FLOAT", "POINT")
            for d, v in zip(a.data, o.data.vertices):
                setattr(d, kind, value(v.co))
    T.PART = "floor"
    S.disc("earth", FLOOR[STAGE], 3.80 if STAGE == 1 else 3.36, 0.05)
    return door


# ---------------------------------------------------------------- timber
def mould(deg):
    """Staves and rope round a pillar: its next layer of clay is rammed inside."""
    a = math.radians(deg)
    p, q = T.around(a, 4.42, 0), T.around(a, 3.93, 5.9)
    m = Y.axis(p, q) @ Matrix.Rotation(a, 4, "Z")
    r, n, low, high = 1.24, 20, PILLAR[1] - 0.50, PILLAR[1] + 0.62
    for i in range(n):
        f = 2 * math.pi * (i + 0.5) / n
        bar("cap", m @ T.around(f, r + 0.06, low + random.uniform(-.03, .03)), m @ T.around(f, r - 0.02, high + random.uniform(-.04, .04)),
            2 * math.pi * r / n * 0.99, 0.055, m.to_3x3() @ Vector((math.cos(f), math.sin(f), 0)))
    for z in (low + 0.18, low + 0.56, high - 0.17):
        for d in (-0.035, 0.035):
            S.ring(m @ Vector((0, 0, z + d)), (q - p).normalized(), r + 0.10 - 0.08 * (z - low), 0.026, "rope", 64)
    verts = [m @ Vector((0, 0, high - 0.42))]
    k, rings = 48, 8
    for j in range(1, rings + 1):
        for i in range(k):
            v = m @ T.around(2 * math.pi * i / k, (r - 0.03) * j / rings, high - 0.42)
            v.z += 0.10 * noise.noise(v * 3) + 0.06 * noise.noise(v * 9)
            verts.append(v)
    faces = [(0, 1 + i, 1 + (i + 1) % k) for i in range(k)]
    faces += [(1 + j * k + i, 1 + (j + 1) * k + i, 1 + (j + 1) * k + (i + 1) % k, 1 + j * k + (i + 1) % k) for j in range(rings - 1) for i in range(k)]
    Y.mesh("fresh", verts, faces, "foot", metres=[(v.x, v.y, 0) for v in verts], height=[9.0] * len(verts), below=[99.0] * len(verts))


def ladder(a, b, side):
    a, b, side = Vector(a), Vector(b), Vector(side).normalized()
    for s in (-0.23, 0.23):
        pole("post", a + side * s, b + side * s, 0.045)
    up = (b - a).normalized()
    for i in range(1, int((b - a).length / 0.31)):
        c = a + up * 0.31 * i
        pole("cap", c - side * 0.28, c + side * 0.28, 0.028)


def works_1():
    """Two pillars in their moulds, two planks from pillar to pillar on the other side (WBC2, first stage)."""
    for deg in (45, 135):
        mould(deg)
    for k in (-0.24, 0.24):
        a, b = polar(315, 4.27, PILLAR[1] + 0.13), polar(225, 4.27, PILLAR[1] + 0.13)
        d = (b - a).normalized()
        bar("cap", a - d * 0.7 + Vector((k, 0, 0)), b + d * (0.7 + k) + Vector((k, 0, 0)), 0.42, 0.075, (1, 0, 0))


def works_2():
    """The same bay of scaffold between two pillars, on every side but the gate; shutters and a gangway on top."""
    for deg in Y.FACES[1:]:
        out, t = polar(deg, 1, 0), polar(deg + 90, 1, 0)
        p = lambda u, d, z: t * u + out * d + UP * z  # noqa: B023, E731
        for u in (-1.62, 1.62):
            pole("post", p(u, 5.32, 0), p(u, 5.30, 5.45 + random.uniform(-.15, .2)), 0.085, r2=0.065)
            pole("post", p(u, 3.45, DECK - 0.09), p(u, 5.62, DECK - 0.09), 0.065)
            S.lashing(p(u, 5.31, DECK - 0.02), UP, 0.125)
            pole("post", p(u, 5.24, DECK - 1.25), p(u, 4.25, DECK - 0.12), 0.05)
        pole("post", p(0, 3.45, DECK - 0.09), p(0, 5.50, DECK - 0.09), 0.055)
        for z, r in ((DECK - 0.20, 0.065), (DECK + 0.92, 0.05)):
            pole("post", p(-2.0, 5.42, z), p(2.0, 5.42, z), r)
            for u in (-1.62, 1.62):
                S.lashing(p(u, 5.35, z), UP, 0.125)
        for k in range(6):
            e = random.uniform(-.06, .06)
            d = 4.02 + 0.225 * k
            wide = 1.92 if d > 4.4 else 1.80
            bar("cap", p(-wide + e, d, DECK - 0.01), p(wide + e, d, DECK - 0.01), 0.21, 0.05, out)
        pole("post", p(-1.75, 5.44, 0.9), p(1.75, 5.44, DECK - 0.45), 0.045)
        if deg in (90, 270):
            s = 1 if deg == 90 else -1  # both ladders start at the front
            ladder(p(-s * 3.75, 4.92, 0), p(-s * 2.02, 4.92, DECK + 0.95), out)
            ladder(p(s * 1.50, 4.72, DECK), p(s * 1.50, 3.42, 7.05), t)
    for deg in (69 - 24, 249 - 24):
        S.shutter(deg, Y.wall_r)
    # centering: the arch of the gate rests on it until the clay is hard
    at = lambda x, h: Y.door_at(x, h, 0.02)  # noqa: E731
    for s in (-1, 1):
        bar("post", at(s * 0.84, 0.02), at(s * 0.84, 1.78), 0.15, 0.30)
        bar("post", at(s * 0.88, 1.74), at(s * 0.44, 2.30), 0.13, 0.30)
        bar("post", at(s * 0.80, 1.05), at(s * 0.10, 1.74), 0.09, 0.12)
    bar("post", at(-0.56, 2.32), at(0.56, 2.32), 0.13, 0.30, (0, 0, 1))
    bar("post", at(-0.94, 1.76), at(0.94, 1.76), 0.13, 0.26, (0, 0, 1))
    # upper floor, half of its boards laid
    r = Y.wall_r(4.3) - S.THICK - 0.03
    for k in (-2.2, -1.1, 0, 1.1, 2.2):
        half = math.sqrt((r + 0.2) ** 2 - k * k)
        bar("post", (k, -half, 4.28), (k, half, 4.28), 0.24, 0.20)
    for i in range(12):
        y = 2.85 - i * 0.255
        half = math.sqrt(r * r - max(abs(y - .12), abs(y + .12)) ** 2) - 0.03
        bar("cap", (-half, y, 4.43), (half - random.uniform(0, .1), y, 4.43), 0.055, 0.235)
    # gangway across the wall, as in WBC2
    d, side = polar(120, 1, 0), polar(30, 1, 0)
    z = max(top_at(120), top_at(300)) + 0.12
    for k in (-0.26, 0.26):
        bar("cap", side * k - d * 4.1 + UP * z, side * k + d * 4.1 + UP * z, 0.46, 0.085, side)
    for e in (-1.6, 1.6):
        bar("post", d * e - side * 0.62 + UP * (z - 0.13), d * e + side * 0.62 + UP * (z - 0.13), 0.16, 0.16)
        for k in (-0.5, 0.5):
            pole("post", d * e + side * k + UP * 4.3, d * e + side * k + UP * (z - 0.1), 0.075)


# ---------------------------------------------------------------- crane, stock and people
def crane():
    """The one treadwheel crane of the Tower, larger: this building is twice as wide."""
    before = set(bpy.data.objects)
    S.crane()
    S.move([o for o in bpy.data.objects if o not in before], Matrix.Translation(SHIFT) @ Matrix.Scale(CRANE, 4))


def pile(x, y, nx, ny, nz, size, mat, gap=0.03):
    """Pieces lying in rows; size: along x, along y, high."""
    for k in range(nz):
        for j in range(ny):
            for i in range(nx):
                q = Vector((x + i * (size[0] + gap), y + j * (size[1] + gap), 0.17 + size[2] * (k + 0.5)))
                Y.brick(mat, size, Matrix.Translation(q + Vector((random.uniform(-.02, .02), 0, 0))), 0.012)
    for f in (0.2, 0.8):
        bar("post", (x + ((nx - 1) * (size[0] + gap)) * f, y - size[1] / 2 - 0.1, 0.09), (x + ((nx - 1) * (size[0] + gap)) * f, y + (ny - 1) * (size[1] + gap) + size[1] / 2 + 0.1, 0.09), 0.14, 0.16)


def beams(x, y, wide, high, long, w, h, mat):
    """Timbers along x, on two sleepers."""
    for j in range(wide):
        for k in range(high):
            e = random.uniform(-.09, .09)
            bar(mat, (x - long / 2 + e, y + j * (w + .05), .17 + h * (k + .5)), (x + long / 2 + e, y + j * (w + .05), .17 + h * (k + .5)), h * .96, w, UP, rough=.012)
    for f in (-0.32, 0.32):
        bar("post", (x + long * f, y - w, .08), (x + long * f, y + wide * (w + .05), .08), .15, .16)


def frames(x, y, count, h, w):
    """Copper window frames laid on boards."""
    for i in range(count):
        Y.window(Vector((x + i * (w + 0.24), y, 0.17)), UP, 60, h, w, Vector((0, 1, 0)))
        bpy.data.objects.remove(Y.LAST)  # the black slot belongs to the wall
    for j in range(5):
        bar("cap", (x - 0.45, y + (j - 2) * 0.24, .06), (x + (count - 1) * (w + 0.24) + 0.45, y + (j - 2) * 0.24, .06), .05, .22)


def stock(door):
    """What waits for its turn, in straight rows; they are the parts of the building itself."""
    T.PART = "stock"
    S.heap((-9.3, -4.6, 0), 1.75, 1.35, "smooth")
    x, y = -6.6, -6.9  # mixing trough beside the clay
    bar("cap", (x - .92, y, .10), (x + .92, y, .10), .05, .92)
    for s in (-1, 1):
        bar("cap", (x - .96, y + s * .47, .25), (x + .96, y + s * .47, .25), .40, .05)
        bar("cap", (x + s * .94, y - .45, .25), (x + s * .94, y + .45, .25), .40, .05)
    S.heap((x, y, .22), .46, .16, "smooth")
    beams(8.4, -6.9, 5 if STAGE == 1 else 3, 3 if STAGE == 1 else 2, 3.0, .34, .28, "post")
    beams(8.4, -4.2, 4, 4 if STAGE == 1 else 2, 3.0, .42, .08, "cap")
    if STAGE == 1:
        pile(2.4, -8.1, 6, 2, 2, (.46, .40, .32), "sand")  # blocks of the door frame, before their paint
        frames(-3.9, -7.9, 6, 1.0, 0.41)
    else:
        lay = Y.basis(Vector((3.5, -8.7, 0.50)), Y.X, Vector((0, 1, 0))) @ Y.basis(Y.door_at(0, 0, 0), Y.X, Y.HIGH).inverted()
        for o in door:
            o["part"] = "stock"
        S.move(door, lay)
        for yy in (-8.3, -6.8):
            bar("post", (2.3, yy, .34), (4.7, yy, .34), .16, .16)
            for xx in (2.5, 4.5):
                bar("post", (xx, yy - .28, 0), (xx, yy, .30), .10, .10)
                bar("post", (xx, yy + .28, 0), (xx, yy, .30), .10, .10)
        frames(-3.9, -7.9, 6, 0.88, 0.37)
        for i in range(4):  # iron balls of the pillars
            yy = -1.2 + i * 2.35
            Y.dome(Matrix.Translation((-8.3, yy, 0.30)), 0.94, 0.95)
            for s in (-1, 1):
                bar("post", (-9.35, yy + s * .55, .15), (-7.25, yy + s * .55, .15), .28, .18)
        Y.dome(Matrix.Translation((-13.6, 3.4, 0.50)), 3.06, 0.90, True)
        for d in range(0, 180, 45):
            bar("post", Vector((-13.6, 3.4, .25)) + polar(d, 3.35, 0), Vector((-13.6, 3.4, .25)) - polar(d, 3.35, 0), .24, .24)


# (x, y, z, faces: degrees, 0 is the front, clip, frame): everyone has a job.
GROUND = [(-7.75, -5.75, 0, 233, "Attack", 14), (6.35, -6.2, 0, 90, "Attack", 11), (11.45, .91, .17, 90, "Walk", 8)]
S.JOBS = {1: GROUND + [(4.62, -4.62, 0, 225, "Attack", 12), (5.6, 3.3, 0, 270, "Attack", 9), (-4.55, -4.75, 0, 135, "Attack", 16), (3.7, -6.75, 0, 0, "Attack", 10)],
          2: GROUND + [(-0.62, -5.32, .53, 180, "Attack", 10), (*polar(12, 3.14, 0)[:2], top_at(12) + .03, 102, "Attack", 12),
                       (4.85, 0.3, DECK + .02, 270, "Attack", 9), (5.35, -7.4, 0, 270, "Attack", 16)]} if STAGE < 3 else {}


# ---------------------------------------------------------------- put together
def main():
    C.build()
    for o in bpy.context.scene.objects:  # VA02 left the outer edge of the buttresses 7 cm in the air
        if o["part"].startswith("buttress"):
            for v in o.data.vertices[:129]:
                v.co.z = 0.0
    random.seed(376)
    if STAGE < 3:
        door = unfinished()
        T.PART = "works"
        (works_1 if STAGE == 1 else works_2)()
        if any(v in ("game", "high", "rear") for v in VIEWS):
            crane()
        if VIEWS == ["game"]:
            stock(door)
            S.people()
        else:
            [bpy.data.objects.remove(o) for o in door]
    assert VIEWS == ["game"] or "game" not in VIEWS
    s, bg, sun, so, cam, co = T.studio(max(16, int(36 * K)))
    low, high = Vector((9, 9, 9)), Vector((-9, -9, -9))
    deps = bpy.context.evaluated_depsgraph_get()
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and o.get("part") not in ("crane", "stock", None):
            for v in o.evaluated_get(deps).data.vertices:
                p = o.matrix_world @ v.co
                low, high = Vector(map(min, low, p)), Vector(map(max, high, p))
    print("SIZE", STAGE, *(round(v, 2) for v in (*low, *high)))

    def shot(name, pitch, turn, target, dist, size):
        p, t = math.radians(pitch), math.radians(turn)
        co.location = Vector(target) + dist * Vector((math.sin(t) * math.cos(p), -math.cos(t) * math.cos(p), math.sin(p)))
        co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
        s.render.resolution_x, s.render.resolution_y = (int(v * K) for v in size)
        s.render.filepath = f"{OUT}/{name}.png"
        bpy.ops.render.render(write_still=True)

    if VIEWS == ["game"]:  # light and camera of VA02
        import field
        field.battlefield((9.0, 14.0))
        s.render.film_transparent = False
        bg.inputs["Strength"].default_value, sun.energy, sun.angle = 0.80, 2.6, math.radians(9)
        so.rotation_euler = (math.radians(46), 0, math.radians(-42))
        cam.type, cam.angle = "PERSP", math.radians(54)
        shot("game", 38, 0, (0, 4.2, 0), 20.0 / math.tan(math.radians(27)), (2048, 1152))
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
        side = view.split("-")[-1]
        turn = turns.get(side, 180 if view == "rear" else 0)
        so.rotation_euler = (math.radians(48), 0, math.radians(-28 + turn))
        if view == "racks":
            cam.ortho_scale = 8.6
            shot(view, 12, 0, (0, -5.05, 1.05), 60, (2048, 1024))
        elif view in ("high", "rear"):
            cam.ortho_scale = 21.0
            shot(view, 38, turn, (3.9, 0, 3.6 if STAGE == 1 else 4.0), 60, (1792, 1536))
        else:
            flat = STAGE == 3 or view.startswith("flat")
            cam.ortho_scale = 13.6  # one scale for all stages
            shot(view, 0 if flat else 30, turn, (0, 0, 5.95 if flat else {1: 0.75, 2: 3.0}[STAGE]), 60, (2048, 2048))


if __name__ == "__main__":  # the clay Citadel borrows its carpentry (T392)
    main()
