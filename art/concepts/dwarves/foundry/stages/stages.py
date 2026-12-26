"""Sides and construction stages of the Dwarf Foundry (T421), from the solid of VA02.

    blender -b --factory-startup -t 10 -P stages.py -- <stage 1|2|3> <pictures,...> <out_dir> <warlords-media> [scale 0..1]

Every stage starts from ../character/character.py: a part is there or not, and what is under work is
the finished surface itself, cut at a height. So nothing moves from one stage to the next. cut() and
the carpentry come from the Armory (armory/stages/stages.py), crane, shutters and Smiths from the
Tower (tower-dwarf/stages/site.py). What stands in each stage follows WBC2 (BPFOz.RLE).
Metres, front -Y, `left` is the building's own left (+X).

Pictures: front, left, back, right   one building without crane, stock and people: stage 3
                                     straight on, stages 1 and 2 from 30 degrees above, one scale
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
C = borrow("foundry", HERE.parent / "character/character.py", NAMES, OUT, MEDIA, K)
S, Y, T = A.S, C.Y, C.T
UP, U, V, D, F, G, E, B = C.UP, C.U, C.V, C.D, C.F, C.G, C.E, C.B
X, polar, bar, pole = Vector((1, 0, 0)), S.polar, S.bar, S.pole

WALL = 1.45                    # lowest top of the drum in stage 1; in stage 2 it has its full height
INNER, FLOOR = 2.62, 0.10      # inside of the drum
S.THICK, S.LIFT = 0.50, 0.17
S.top_at = lambda deg: WALL + S.LIFT * (0, 1, 2, 1)[int((deg - 20) % 360 // 90) % 4]
RIM = 4.36                     # top of the upper roll
TRESTLES = (330, 210)          # the two free corners of the plot, degrees round the drum
CRANE = Matrix.Translation(D) @ Matrix.Scale(-1, 4, X) @ Matrix.Translation((1.7, 0, 0)) @ Matrix.Scale(1.30, 4)
# parts of the finished building that stand in each stage
HAVE = {1: ("foot-rim", "drum", "rock", "table-legs", "saw-frame", "saw-legs", "saw-bolts"),
        2: ("foot-rim", "drum", "upper-rim", "rock", "table", "table-beams", "table-legs", "arch", "saw-shaft", "saw-frame", "saw-legs", "saw-bolts")}


def placed(matrix, make, *args):
    """Run `make` round the origin and set what it built in place."""
    before = set(bpy.data.objects)
    make(*args)
    S.move([o for o in bpy.data.objects if o not in before], matrix)


# ---------------------------------------------------------------- the building under work
def drum(o):
    """The finished wall, hollow; in stage 1 only its first layers."""
    o.data.transform(Matrix.Translation(-D))
    seg = 900

    def top(i):
        a = 2 * math.pi * i / seg - math.pi
        return S.top_at(math.degrees(a)) + 0.035 * noise.noise(T.around(a, 3.0, 7)) + 0.02 * noise.noise(T.around(a, 14.0, 3))

    A.cut(o, seg, top if STAGE == 1 else lambda i: 3.97, lambda z: INNER).data.transform(Matrix.Translation(D))


def rock(o):
    """Room for the hollow drum; in stage 1 the crag is still low, its foot is the finished one."""
    tone, crease = o.data.attributes["tone"].data, o.data.attributes["crease"].data
    ups = [max(0.0, v.normal.z) for v in o.data.vertices]
    for i, v in enumerate(o.data.vertices):
        p = v.co
        if STAGE == 1 and p.z > 1.9:
            f = min(1.0, (p.z - 1.9) / 1.2) * min(1.0, 1.6 * ups[i])
            q = Vector((p.x, p.y, 0)) * 1.15
            d, at = noise.voronoi(q)
            face = noise.cell_vector(at[0] * 7.3) * 2 - Vector((1, 1, 1))  # broken faces where the next stones will lie
            line = math.exp(-((d[1] - d[0]) / 0.045) ** 2)
            up = p.z - 1.9  # the same hump, lower
            p.z = 1.9 + 0.34 * up + 0.30 * (1 - math.exp(-up / 0.45))
            p.z += f * (0.13 * face.z + 0.26 * max(-0.6, min(0.6, face.dot(q - at[0]))) - 0.13 * line + 0.05 * noise.noise(p * 5))
            crease[i].value = max(crease[i].value * (1 - 0.6 * f), 0.9 * f * line)
            tone[i].value = max(0.0, min(1.0, tone[i].value + 0.25 * f * face.y))
        w = Vector((p.x - D.x, p.y - D.y, 0))
        if w.length < 2.95:
            p += w.normalized() * (2.95 - w.length)
    o.data.update()


def unfinished():
    """Take the finished building down to this stage; returns the parts that wait on the ground."""
    waits = {}
    for o in list(bpy.context.scene.objects):
        part = o["part"]
        if part in HAVE[STAGE] and not o.name.startswith("nut"):
            continue
        waits.setdefault(part, []).append(o)
    if STAGE == 2:  # the dark of the tunnel is there before its bars
        waits["grate"] = [o for o in waits["grate"] if o.data.materials[0].name != T.M["black"].name]
    parts = {o["part"]: o for o in bpy.context.scene.objects}
    drum(parts["drum"])
    rock(parts["rock"])
    T.PART = "floor"
    placed(Matrix.Translation(D), S.disc, "furnace", FLOOR, INNER + 0.05, 0.05)
    floor = Y.LAST.data
    for key, kind, field, value in (("metres", "FLOAT_VECTOR", "vector", lambda v: tuple(v.co)), ("height", "FLOAT", "value", lambda v: 9.0), ("below", "FLOAT", "value", lambda v: 99.0)):
        a = floor.attributes.get(key) or floor.attributes.new(key, kind, "POINT")
        for d, v in zip(a.data, floor.vertices):
            setattr(d, field, value(v))
    return waits


# ---------------------------------------------------------------- timber
def boards(p, q, z, wide, count=2, mat="cap"):
    """Planks side by side from p to q."""
    p, q = Vector((p.x, p.y, z)), Vector((q.x, q.y, z))
    side = (q - p).cross(UP).normalized()
    d = (q - p).normalized()
    for k in range(count):
        e = random.uniform(-.14, .14)
        bar(mat, p + side * (k - (count - 1) / 2) * (wide + .03) + d * e, q + side * (k - (count - 1) / 2) * (wide + .03) + d * e, wide, 0.08, side)


def works_1():
    """Two shutters with the next layer of clay, and the planks across the drum of the first WBC2 stage."""
    for deg in (300, 60 - 24):
        placed(Matrix.Translation(D), S.shutter, deg, lambda z: 3.14)
    a, b = D + polar(228, 3.80, 0), D + polar(140, 2.50, 0)
    d = (b - a).normalized()
    side = d.cross(UP)
    z = WALL + 2 * S.LIFT + 0.42
    for at in (a + d * .25, b - d * .55):  # two light frames carry them
        foot = 0.0 if at is a or (at - D).length > 3.3 else FLOOR
        for s in (-0.52, 0.52):
            pole("post", Vector((at.x, at.y, foot)) + side * s, Vector((at.x, at.y, z + 0.62)) + side * s, 0.06, r2=0.05)
            S.lashing(Vector((at.x, at.y, z - 0.10)) + side * s, UP, 0.10)
        pole("post", Vector((at.x, at.y, z - 0.10)) - side * 0.72, Vector((at.x, at.y, z - 0.10)) + side * 0.72, 0.055)
    boards(a, b, z, 0.40)
    # blocks of the arch being dressed on the floor of the drum, as in WBC2
    for x, y in ((0.3, -0.7), (0.95, -0.35), (0.45, 0.15), (-0.35, -0.35), (1.15, 0.45)):
        Y.brick("gate stone", (0.50, 0.46, 0.34), Matrix.Translation(D + Vector((x, y, FLOOR + 0.17))) @ Matrix.Rotation(random.uniform(-.25, .25), 4, "Z"), 0.02)


def trestle(deg):
    """A bay of scaffold beside the drum, its deck level with the upper rim."""
    out, t = polar(deg, 1, 0), polar(deg + 90, 1, 0)
    p = lambda u, d, z: D + t * u + out * d + UP * z  # noqa: E731
    deck = RIM + 0.06
    for u in (-1.12, 1.12):
        for d in (3.78, 4.88):
            pole("post", p(u, d, 0), p(u, d, deck + (1.12 if d > 4 else -.05) + random.uniform(0, .12)), 0.080, r2=0.062)
            S.lashing(p(u, d, 2.15), UP, 0.12)
            S.lashing(p(u, d, deck - 0.16), UP, 0.12)
        for z in (2.15, deck - 0.10):
            pole("post", p(u, 3.55, z), p(u, 5.10, z), 0.055)
        pole("post", p(u, 3.80, 0.5), p(u, 4.88, 2.0), 0.042)
    for z, d in ((2.05, 4.97), (deck - 0.19, 4.97), (deck + 0.92, 4.97), (deck - 0.19, 3.70)):
        pole("post", p(-1.42, d, z), p(1.42, d, z), 0.052)
    pole("post", p(-1.12, 4.99, 0.4), p(1.12, 4.99, 2.0), 0.042)
    pole("post", p(1.12, 4.99, 2.3), p(-1.12, 4.99, deck - .3), 0.042)
    for k in range(6):
        e = random.uniform(-.06, .06)
        bar("cap", p(-1.34 + e, 3.66 + 0.255 * k, deck), p(1.34 + e, 3.66 + 0.255 * k, deck), 0.235, 0.055, out)
    s = 1 if deg > 270 else -1
    A.ladder(p(s * 2.75, 4.35, 0), p(s * 1.22, 4.35, deck + 0.95), out)


def works_2():
    """Trestles at the two free corners, two gangways across the drum, the centring of the arch, a ladder to the table."""
    for deg in TRESTLES:
        trestle(deg)
    for i, deg in enumerate(TRESTLES):
        z = RIM + 0.14 + 0.09 * i
        far = 3.45
        a, b = D + polar(deg, 4.3, 0), D - polar(deg, far, 0)
        boards(a, b, z, 0.44)
        side = polar(deg + 90, 1, 0)
        for at in (-1.35, 1.35):  # props on the floor of the drum
            q = D + polar(deg, at, 0)
            for s in (-0.42, 0.42):
                pole("post", q + side * s + UP * FLOOR, q + side * s + UP * (z - 0.13), 0.07)
            pole("post", q - side * 0.62 + UP * (z - 0.10), q + side * 0.62 + UP * (z - 0.10), 0.055)
            pole("post", q - side * 0.42 + UP * 0.6, q + side * 0.42 + UP * 2.8, 0.042)
    for s in (-1, 1):  # the arch rests on this until its last block is in
        bar("post", G + V * s * 0.86 + U * .12, G + V * s * 0.86 + U * .12 + UP * 1.40, 0.17, 0.32, V)
        bar("post", G + V * s * 0.80 + U * .12 + UP * 1.50, G + V * s * 0.30 + U * .12 + UP * 2.24, 0.14, 0.32, UP)
    bar("post", G - V * 0.96 + U * .12 + UP * 1.45, G + V * 0.96 + U * .12 + UP * 1.45, 0.14, 0.34, UP)
    bar("post", G - V * 0.44 + U * .12 + UP * 2.27, G + V * 0.44 + U * .12 + UP * 2.27, 0.12, 0.32, UP)
    bar("post", G + U * .12 + UP * 1.5, G + U * .12 + UP * 2.2, 0.13, 0.28, V)
    end = F - 3.24 * V - 0.78 * U
    A.ladder(end - 0.95 * V, end - 0.06 * V + UP * 3.25, U)


# ---------------------------------------------------------------- stock and people
def boulders(spots):
    """Pieces of the crag that wait to be set."""
    for x, y, r in spots:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1)
        ball, seed = bpy.context.object, Vector((x, y, r)) * 3.1
        verts, tone, crease = [], [], []
        for v in ball.data.vertices:
            q = v.co * 1.1 + seed
            d, at = noise.voronoi(q)
            face = noise.cell_vector(at[0] * 7.3) * 2 - Vector((1, 1, 1))
            line = math.exp(-((d[1] - d[0]) / 0.05) ** 2)
            p = v.co * r * (0.86 + 0.24 * face.dot(q - at[0]) + 0.06 * noise.noise(q * 4) - 0.07 * line)
            p.z = max(p.z * 0.85 + r * 0.55, 0)
            verts.append(p + Vector((x, y, 0)))
            tone.append(0.5 + 0.28 * face.y)
            crease.append(line)
        faces = [tuple(f.vertices) for f in ball.data.polygons]
        bpy.data.objects.remove(ball)
        Y.mesh("boulder", verts, faces, "crag", crease=crease, tone=tone)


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
    S.heap((x, y, .22), .46, .16, "furnace")


def stock(waits):
    """What waits for its turn, in straight rows; they are the parts of the building itself."""
    T.PART = "stock"
    if STAGE == 1:
        S.heap((-10.2, -5.0, 0), 1.75, 1.35, "furnace")
        trough(-7.3, -7.3)
        A.pile(-4.3, -8.2, 4, 2, 2, (.62, .52, .42), "gate stone")
        timbers(3.6, -8.4, 3, 2, 4.2, .50, .36, "wood")
        timbers(9.4, -6.6, 6, 3, 3.2, .42, .10, "plank")
        boulders([(9.2 + 1.55 * i, -1.9 + 1.5 * j, .62 + .10 * ((i + j) % 3)) for i in range(3) for j in range(2)])
        return
    lay = {}
    lay["dome"] = lay["ring"] = lay["ring-rivets"] = Matrix.Translation(Vector((-11.4, -5.6, 0.36 - 3.95)) - Vector((D.x, D.y, 0)))
    for d in range(0, 180, 45):
        bar("post", Vector((-11.4, -5.6, .18)) + polar(d, 3.25, 0), Vector((-11.4, -5.6, .18)) - polar(d, 3.25, 0), .24, .30)
    flat = Matrix((U, -UP, V)).to_4x4()  # the blade on its side, its face up
    lay["saw-blade"] = Matrix.Translation((11.2, -0.6, .36)) @ flat @ Matrix.Translation(-B)
    for k in (-1.2, 0, 1.2):
        bar("post", (11.2 - 2.1, -0.6 + k, .14), (11.2 + 2.1, -0.6 + k, .14), .28, .20)
    along = Matrix((U, V, UP)).to_4x4()  # hub and axle on cradles, along x
    lay["hub"] = lay["axle"] = Matrix.Translation((7.4, -7.2, 1.06)) @ along @ Matrix.Translation(-C.C)
    for x in (4.9, 6.7):
        bar("post", (x, -8.15, .15), (x, -6.25, .15), .30, .26)
        for s in (-1, 1):
            bar("post", (x, -7.2 + s * .92, .28), (x, -7.2 + s * .62, .72), .24, .24)
    lay["hoop"] = Matrix.Translation((11.1, -6.6, .26)) @ Matrix((V, UP, U)).to_4x4() @ Matrix.Translation(-C.C - U * 0.60)
    for k in (-0.8, 0.8):
        bar("post", (9.5, -6.6 + k, .08), (12.7, -6.6 + k, .08), .16, .16)
    lay["grate"] = Matrix.Translation((1.9, -7.75, .16)) @ Matrix((-UP, V, U)).to_4x4() @ Matrix.Translation(-G - UP * 1.2)
    for k in (-0.7, 0.7):
        bar("post", (0.5, -7.75 + k, .06), (3.2, -7.75 + k, .06), .12, .16)
    for part, group in waits.items():
        if part in lay:
            keep = [o for o in group if not o.name.startswith("nut")]
            for o in keep:
                o["part"] = "stock"
            S.move(keep, lay[part])
        else:
            keep = []
        for o in group:
            if o not in keep:
                bpy.data.objects.remove(o)
    timbers(11.6, -4.6, 3, 8, 2.27, .46, .12, "plank")  # the 24 boards of the wheel
    S.heap((-6.6, -7.7, 0), 1.0, 0.75, "roll")          # pale clay of the rims


# (x, y, z, faces: degrees, 0 is the front, clip, frame): everyone has a job.
WALK = (*(CRANE @ Vector((7.5, .7, 0))).xy, .17, 270, "Walk", 8)
at = lambda deg, r: (D + polar(deg, r, 0)).xy  # noqa: E731
S.JOBS = {1: [WALK, (-8.5, -5.7, 0, 247, "Attack", 14), (*at(318, 4.25), 0, 140, "Attack", 9), (*at(20, 4.3), 0, 200, "Attack", 16),
              (4.75, 0.15, 0, 233, "Attack", 12), (3.4, -7.0, 0, 0, "Attack", 10), (-3.9, -7.2, 0, 0, "Attack", 11), (8.3, -0.6, 0, 100, "Attack", 9)],
          2: [WALK, (*at(330, 4.45), RIM + .09, 150, "Attack", 10), (*(F - 2.45 * V - 0.75 * U).xy, 2.57, 60, "Attack", 12),
              (4.95, 0.05, 0, 233, "Attack", 9), (9.9, -4.2, 0, 90, "Attack", 16), (*at(210, 4.4), RIM + .09, 30, "Attack", 14),
              (-7.9, -6.6, 0, 285, "Attack", 11), (8.80, -7.15, 0, 270, "Attack", 9)]}


# ---------------------------------------------------------------- put together
def main():
    C.ROLL = 71 if STAGE == 2 else 45
    C.build()
    random.seed(421)
    if STAGE < 3:
        waits = unfinished()
        T.PART = "works"
        (works_1 if STAGE == 1 else works_2)()
        if any(v in ("game", "high", "rear") for v in VIEWS):
            placed(CRANE, S.crane)
        if VIEWS == ["game"] and STAGE == 2:
            stock(waits)
        else:
            [bpy.data.objects.remove(o) for group in waits.values() for o in group]
            if VIEWS == ["game"]:
                stock({})
        if VIEWS == ["game"]:
            S.people()
    assert VIEWS == ["game"] or "game" not in VIEWS
    s, bg, sun, so, cam, co = T.studio(max(16, int(36 * K)))
    for name, skip in (("SIZE", ("crane", "stock", None)), ("BODY", ("crane", "stock", "works", None))):
        low, high = Vector((99, 99, 99)), Vector((-99, -99, -99))
        deps = bpy.context.evaluated_depsgraph_get()
        for o in bpy.context.scene.objects:
            if o.type == "MESH" and o.get("part") not in skip:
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
        field.battlefield((11.5, 16.0), (4.4, -0.2), (15.0, -9.5))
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
                o.hide_render = o["part"] == "crane" and view not in ("high", "rear") or o["part"] == "works" and view.startswith("flat")
        turn = turns.get(view.split("-")[-1], 180 if view == "rear" else 0)
        so.rotation_euler = (math.radians(48), 0, math.radians(-28 + turn))
        if view in ("high", "rear"):
            cam.ortho_scale = 25.5
            shot(view, 38, turn, (-4.4, 0, 4.0), 60, (2048, 1536))
        else:
            flat = STAGE == 3 or view.startswith("flat")
            cam.ortho_scale = 16.0  # one scale for all stages
            shot(view, 0 if flat else 30, turn, (0, 0, 4.2 if flat else 2.6), 60, (2048, 2048))


if __name__ == "__main__":
    main()
