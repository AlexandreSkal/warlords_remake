"""The two stages before the finished Ore Mine (T353): 1 the ruin, 2 half restored.

character.py builds the finished mine and calls take_apart(). A stage hides pieces, lays them
down by hand (lay) or, in the ruin, lets them fall (settle). How they fell is kept in ruin.json,
so every picture and the later animation show the same ruin; delete the file to let them fall again.

A mine comes back by itself and neutral: no builders, scaffolding or crane, and the parts for the
colour of the owner are grey. Coordinates are those of character.py (before K, front -Y).
"""
import itertools
import json
import math
import random
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector, noise

FELL = Path(__file__).with_name("ruin.json")
COURSE = 5.4 / 11
C = None  # the names of character.py
rnd = random.Random(347)


# ---------------------------------------------------------------- pieces
def pieces(*names):
    """Objects by group; a name that ends in * is a beginning."""
    found = [o for o in C.root.children if any(o["group"] == n or n[-1] == "*" and o["group"].startswith(n[:-1]) for n in names)]
    assert found, names
    return found


def remove(objects):
    for o in objects:
        bpy.data.objects.remove(o, do_unlink=True)


def drop(*names):
    remove(pieces(*names))


def span(objects):
    points = [o.matrix_basis @ v.co for o in objects for v in o.data.vertices]
    return [(min(p[i] for p in points), max(p[i] for p in points)) for i in range(3)]


def middle(objects):
    return Vector([(a + b) / 2 for a, b in span(objects)])


def lay(objects, turn, to, rest=0.0):
    """Turn pieces together (degrees, x then y then z) round their middle, put it at (x, y); the lowest point rests at `rest`."""
    m = Matrix.Identity(4)
    for axis, degrees in zip("XYZ", turn):
        m = Matrix.Rotation(math.radians(degrees), 4, axis) @ m
    m = Matrix.Translation((to[0], to[1], 0)) @ m @ Matrix.Translation(-middle(objects))
    for o in objects:
        o.matrix_basis = m @ o.matrix_basis
    shift(objects, (0, 0, rest - span(objects)[2][0]))


def shift(objects, by):
    for o in objects:
        o.matrix_basis = Matrix.Translation(by) @ o.matrix_basis


# ---------------------------------------------------------------- what is new in a stage
def filling(top, low):
    """The rough core of fired earth inside the walls, seen while the pyramid is open. top(x, y): its height."""
    C.group("filling")
    n, verts = 90, []
    for j in range(-1, n + 2):
        for i in range(-1, n + 2):
            u, v = (2 * min(max(k, 0), n) / n - 1 for k in (i, j))
            z = 2.0
            for _ in range(4):
                h = C.half(z)
                x, y = u * (h[0] - .34), v * (h[1] - .34)
                z = max(low, top(x, y))
            z += .10 * noise.noise(Vector((x * 2.2, y * 2.2, 4))) + .05 * noise.noise(Vector((x * 6, y * 6, 9)))
            verts.append((x, y, low if i < 0 or j < 0 or i > n or j > n else z))
    k = n + 3
    faces = [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(k - 1) for i in range(k - 1)]
    C.link("filling", verts, faces, "rubble")


def crumbs(mat, count, place, sizes):
    """Broken bits; place() gives (x, y, ground) or None."""
    C.group("crumbs")
    for _ in range(count):
        p = place()
        if p:
            r = rnd.uniform(*sizes)
            C.lump(mat, (p[0], p[1], p[2] + r * .35), r, .75, 11)


def ragged(o, height, top):
    """Break the wall of the vat: nothing stands above height(angle), measured round its middle."""
    for v in o.data.vertices:
        h = height(math.atan2(v.co.y - 4.0, v.co.x))
        if v.co.z > h:
            v.co.z = h - .03 * (top - v.co.z)


# ---------------------------------------------------------------- the fall
def settle(falling, frames=95, fell=FELL, limits=(4.75, -5.45, 5.65)):
    """Let pieces fall on what stands. falling: [(object, place, turn)]; `fell` keeps where they end.
    limits: half the width, front and back of the place, in metres."""
    for o, place, turn in falling:
        c = middle([o])
        o.data.transform(Matrix.Scale(C.K, 4) @ Matrix.Translation(-c) @ o.matrix_basis)  # the origin is the centre of mass
        o.parent, o.rotation_mode = None, "QUATERNION"
        o.matrix_basis = Matrix.Translation(Vector(place) * C.K) @ turn.to_matrix().to_4x4()
    if fell.exists():
        for (o, *_), (x, y, z, *q) in zip(falling, json.loads(fell.read_text()), strict=True):
            o.location, o.rotation_quaternion = (x, y, z), q
        return
    s = bpy.context.scene
    bpy.context.view_layer.update()
    bpy.ops.rigidbody.world_add()
    world = s.rigidbody_world
    world.collection = bpy.data.collections.new("bodies")
    world.substeps_per_frame, world.solver_iterations = 8, 16
    world.point_cache.frame_end = s.frame_end = frames

    def body(o, kind, shape, mass=1.0):
        world.collection.objects.link(o)
        b = o.rigid_body
        b.type, b.collision_shape = kind, shape
        b.friction, b.restitution, b.mass = .9, .02, mass
        b.use_margin, b.collision_margin = True, .004
        b.linear_damping, b.angular_damping = .25, .55

    helpers = []
    for o in [o for o in C.root.children if not o.hide_render]:  # what stands, in metres
        if o["group"] == "crumbs":
            continue
        place = C.root.matrix_world @ o.matrix_basis
        solid = o["group"] not in ("vat", "vat-fill", "filling", "metal") and o.name.split(".")[0] in ("clay", "light", "cap", "jamb", "rock", "keg", "wood", "tube", "iron")
        if solid:
            m = hull([place @ v.co for v in o.data.vertices])
        else:
            m = o.data.copy()
            m.transform(place)
        h = bpy.data.objects.new("stands", m)
        s.collection.objects.link(h)
        helpers.append(h)
        body(h, "PASSIVE", "CONVEX_HULL" if solid else "MESH")
    x, y0, y1 = limits  # nothing leaves the place of the finished mine
    for a, b in (((-20, -20, -2), (20, 20, 0)), ((-20, -20, 0), (-x, 20, 20)), ((x, -20, 0), (20, 20, 20)), ((-20, -20, 0), (20, y0, 20)), ((-20, y1, 0), (20, 20, 20))):
        bpy.ops.mesh.primitive_cube_add(size=2, location=(Vector(a) + Vector(b)) / 2)
        h = bpy.context.object
        h.data.transform(Matrix.Diagonal((*((Vector(b) - Vector(a)) / 2), 1)))
        helpers.append(h)
        body(h, "PASSIVE", "BOX")
    actors = []
    for o, *_ in falling:
        h = bpy.data.objects.new("falls", hull([v.co for v in o.data.vertices]))
        s.collection.objects.link(h)
        h.rotation_mode, h.location, h.rotation_quaternion = "QUATERNION", o.location, o.rotation_quaternion
        actors.append(h)
        d = o.dimensions
        body(h, "ACTIVE", "CONVEX_HULL", max(.5, d.x * d.y * d.z * 20))
    for f in range(1, frames + 1):
        s.frame_set(f)
    deps = bpy.context.evaluated_depsgraph_get()
    rest = [h.evaluated_get(deps).matrix_world.copy() for h in actors]
    bpy.ops.rigidbody.world_remove()
    for h in helpers + actors:
        bpy.data.objects.remove(h, do_unlink=True)
    for (o, *_), m in zip(falling, rest):
        o.location, o.rotation_quaternion = m.to_translation(), m.to_quaternion()
    fell.write_text("[\n" + ",\n".join(json.dumps([round(v, 4) for v in (*o.location, *o.rotation_quaternion)]) for o, *_ in falling) + "\n]\n")


def hull(points):
    """The outermost points in 74 directions: a light stand-in for a block, a tube or a lump."""
    ways = {tuple(Vector(w).normalized()) for w in itertools.product((-1, -.5, 0, .5, 1), repeat=3) if max(map(abs, w)) == 1}
    m = bpy.data.meshes.new("hull")
    m.from_pydata(list({tuple(max(points, key=Vector(w).dot)) for w in sorted(ways)}), [], [])
    bm = bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.convex_hull(bm, input=bm.verts)
    bm.to_mesh(m)
    bm.free()
    return m


def anyhow():
    return Quaternion([rnd.gauss(0, 1) for _ in range(4)]).normalized()


# ---------------------------------------------------------------- stage 1
def broken_walls():
    """Low courses round a core of rubble. Returns the blocks still to fall and top(x, y) of the core."""
    # Courses that still stand: high at the back left, low at the front right.
    stands = lambda x, y: 4.1 + 1.7 * (-x * .62 + y * .42) / 3 + .9 * noise.noise(Vector((x * .8, y * .8, 2)))
    fallen = []
    for i in range(1, 11):
        for o in pieces(f"course-{i}"):
            c = middle([o])
            if i + .5 > stands(c.x, c.y):
                fallen.append(o)
    # What fell last still lies about in one piece, the rest is rubble.
    whole = fallen[::3][:24]
    remove([o for o in fallen if o not in whole])
    drop("core", "cutter", "dark", "line", "vat-dark")

    def top(x, y):
        h = COURSE * (stands(x, y) - .75) - .55 * max(0, 1 - math.hypot(x / 2.2, y / 1.9))
        if abs(x) < 1.55:  # it chokes the tunnel
            h = min(h, .10 + 1.25 * max(0, (y + 3.0) / 2.2) + 2.5 * max(0, abs(x) - 1.15))
        return h
    filling(top, 0)
    return whole, top


def wave(a, k, z):
    """Slow noise round a circle."""
    return noise.noise(Vector((math.cos(a) * k, math.sin(a) * k, z)))


def broken_hoist():
    """The vat broken at the rim and full of rubble, the front pair of legs over the pyramid."""
    ragged(pieces("vat")[0], lambda a: 2.25 + .45 * math.sin(a + 2.2) + .30 * wave(a, 2.2, 1) + .06 * wave(a, 7, 5), 2.8)
    C.group("vat-fill")
    C.lathe("rubble", [(1.279, 1.15), (.8, 1.28), (.35, 1.42), (0, 1.46)], (0, 4.0, 0), wobble=.16)
    knee = Vector((0, 4.0 - 1.31, 2.9))
    over = Matrix.Translation(knee + Vector((.15, -.35, -.25))) @ Matrix.Rotation(math.radians(5), 4, "Z") @ Matrix.Rotation(math.radians(113), 4, "X") @ Matrix.Translation(-knee)
    for o in pieces("upper-f*", "bars-f"):
        o.matrix_basis = over @ o.matrix_basis


def throw_blocks(whole, let):
    for k, o in enumerate(whole):
        c = middle([o])
        far = rnd.uniform(1.0, 1.75)
        x, y = c.x * far + rnd.uniform(0, .9), c.y * far - rnd.uniform(0, .5)
        if y > 1.5 and abs(x) < 2.3:  # not into the vat
            y = 1.5
        let(o, (x, y, 2.6 + .30 * k % 5.2), anyhow().slerp(Quaternion((0, 0, 1), math.atan2(c.y, c.x)), .6))


def rubble_about(top):
    def about():
        a, d = rnd.uniform(0, math.tau), abs(rnd.gauss(0, .55))
        x, y = 3.9 * math.cos(a) * (1 + .25 * d), 3.4 * math.sin(a) * (1 + .25 * d)
        return (x, y, 0) if y < 2.4 and abs(x) < 5.4 and not (abs(x) < 1.0 and y < -3) else None

    def inside():
        x, y = rnd.uniform(-2.1, 2.1), rnd.uniform(-1.7, 1.7)
        return x, y, max(0, top(x, y))
    crumbs("clay", 230, about, (.05, .17))
    crumbs("clay", 260, inside, (.07, .24))
    crumbs("cap", 26, inside, (.08, .2))


def throw_gate(let):
    """The three stones, the right jamb, the tops of the buttresses and the upper tubes."""
    for n, place in (("stone-l", (-1.6, -4.6, 1.8)), ("stone-m", (1.6, -5.2, 1.6)), ("stone-r", (.5, -2.9, 3.0))):
        let(n, place, Quaternion((1, 0, 0), math.radians(80)) @ Quaternion((0, 1, 0), rnd.uniform(-.8, .8)))
    for i in range(3, 9):
        let(f"jamb-r{i}", (1.7 + .25 * (i % 3), -3.6 - .3 * (i % 2), .8 + .45 * i))
    for i in range(7, 9):
        let(f"jamb-l{i}", (-1.9, -3.9, .5 * i - 2.5))
    for n, x, y in (("rf2", 4.6, -2.2), ("rf3", 4.9, -2.9), ("rb3", 4.7, 1.6), ("lf3", -4.8, -2.3), ("lb2", -4.6, 1.9), ("lb3", -4.9, 2.6)):
        let("buttress-" + n, (x, y, 1.6))
    for k, o in enumerate(pieces("tube-r2*", "tube-r3*", "tube-l2*", "tube-l3*")):
        s = 1 if o["group"][5] == "r" else -1
        let(o, (s * rnd.uniform(4.2, 4.7), rnd.uniform(-2.6, 1.0), .9 + .16 * k % 2.4), Quaternion((0, 0, 1), rnd.uniform(-.9, .9)) @ Quaternion((0, 1, 0), rnd.uniform(-.3, .3)))


def ruin():
    """The pyramid has fallen in, the hoist lies over it, the tub is broken and its metal ran out."""
    whole, top = broken_walls()
    drop("ore-fill")
    fall = []

    def let(name, place, turn=None):
        fall.append((pieces(name)[0] if isinstance(name, str) else name, place, turn or anyhow()))

    throw_blocks(whole, let)
    for n, place in (("cap-00", (-.4, .4, 9.0)), ("cap-01", (3.3, -3.3, 6.2)), ("cap-10", (-3.4, -3.3, 6.2)), ("cap-11", (.8, -.6, 10.2))):
        let(n, place, anyhow().slerp(Quaternion(), .7))
    throw_gate(let)
    for k, n in enumerate((14, 20, 21, 23, 24, 30, 32, 33, 35, 36)):
        a = rnd.uniform(-2.2, 1.2)
        let(f"tub-{n}", (2.75 + 1.75 * math.cos(a), 5.2 + 1.9 * math.sin(a), 1.2 + .15 * k))
    drop("tub-22", "tub-25", "tub-31", "tub-34", "tub-37")

    # The cart lies on its side beside the track and has lost its ore.
    lay(pieces("cart"), (0, 78, 24), (-2.6, -5.0))
    for o in pieces("ore"):  # a flat heap before its mouth
        d, a = 1.05 * math.sqrt(rnd.random()), rnd.uniform(0, math.tau)
        lay([o], [rnd.uniform(0, 360) for _ in range(3)], (-1.75 + .75 * d * math.cos(a), -4.95 + d * math.sin(a)), max(0, .34 * (1 - d) + rnd.uniform(-.06, .04)))
    lay(pieces("keg-l"), (90, 0, 40), (-3.9, -4.2))
    lay(pieces("keg-r"), (0, 0, 20), (2.35, -4.0))
    lay(pieces("rail-r"), (0, 1.2, 5), (1.0, -3.75), .10)
    for i, turn in ((1, 24), (3, -14), (6, 9)):
        lay(pieces(f"sleeper-{i}"), (0, 0, turn), (rnd.uniform(-.1, .5), -6.35 + .56 * i))

    # The hoist: the front pair fell over the pyramid, the back pair beside the vat, its roller in front.
    broken_hoist()
    lay(pieces("upper-b*", "bars-b"), (62, 0, 97), (-3.5, 4.6))
    lay(pieces("lower-br"), (84, 0, -20), (3.4, 2.4))
    lay(pieces("roller"), (0, 6, 34), (3.6, -4.4))

    # The metal ran out to the right and set hard.
    drop("metal")
    C.group("metal")
    C.lathe("molten", [(.62, .42), (.3, .47), (0, .48)], (2.55, 5.55, 0), wobble=.08)
    C.lathe("molten", [(1.42, -.02), (1.40, .06), (1.28, .12), (.8, .16), (0, .19)], (3.95, 4.55, 0), seg=96, shape=lambda a: 1 + .34 * wave(a, 1.6, 3) + .18 * wave(a, 4, 7))

    rubble_about(top)
    crumbs("ore", 40, lambda: (-1.5 + rnd.gauss(0, .8), -5.0 + rnd.gauss(0, .7), 0), (.05, .11))
    settle(fall)


# ---------------------------------------------------------------- stage 2
def half_walls():
    """Six courses stand again and two are on the way. Returns the next blocks, still in their place, and top(x, y)."""
    stands = lambda x, y: 6.9 + (-x + y) / 2
    waiting = []
    for i in range(6, 11):
        for o in pieces(f"course-{i}"):
            c = middle([o])
            if i + .5 > stands(c.x, c.y):
                waiting.append(o)
    drop("core", "line")
    C.group("core")
    low = 6 * COURSE - .55  # under the filling, over the tunnel
    core = C.frustum("gap", [v - .09 for v in C.half(0)], [v - .09 for v in C.half(low)], (0, low), "core")
    b = core.modifiers.new("tunnel", "BOOLEAN")
    b.object, b.solver, b.operation = pieces("cutter")[0], "EXACT", "DIFFERENCE"
    top = lambda x, y: min(8, max(6, round(stands(x, y) - .2))) * COURSE - .24
    filling(top, low - .1)

    # The next blocks are ready beside the mine; the last ones are not back yet.
    row = [o for o in waiting if span([o])[0][1] - span([o])[0][0] > 1.0][:9]
    remove([o for o in waiting if o not in row])
    return row, top


def little_rubble(top):
    def about():
        a = rnd.uniform(0, math.tau)
        x, y = 4.0 * math.cos(a) + rnd.gauss(0, .3), 3.6 * math.sin(a) + rnd.gauss(0, .3)
        return (x, y, 0) if y < 2.3 and not (abs(x) < 1.1 and y < -2.9) else None

    def inside():
        x, y = rnd.uniform(-1.8, 1.8), rnd.uniform(-1.5, 1.5)
        return x, y, top(x, y)
    crumbs("clay", 60, about, (.04, .10))
    crumbs("clay", 70, inside, (.05, .14))


def half_restored():
    """The walls half up; vat whole, half the hoist up, the tub heats."""
    row, top = half_walls()
    # The next blocks lie in low rows, the cap in two stacks.
    for k, o in enumerate(row):
        facing = 0 if middle([o]).y < 0 else 180
        lay([o], (0, 0, facing + rnd.uniform(-4, 4)), (3.3 + rnd.uniform(-.08, .08), -5.1 + .72 * (k % 3) + .1 * (k // 3)), .49 * (k // 3))
    for n, turn, to, rest in (("cap-00", 4, (-3.2, -4.55), 0), ("cap-01", 184, (-3.15, -4.5), .52), ("cap-10", -8, (-4.55, -3.1), 0), ("cap-11", 172, (-4.5, -3.05), .52)):
        lay(pieces(n), (0, 0, turn), to, rest)

    drop("tube-r3*", "tube-l3*", "tube-r2*", "buttress-rf3", "buttress-lb3")
    lay(pieces("stone-m"), (113, 0, -30), (1.95, -6.1))
    lay(pieces("upper-f*", "bars-f"), (-68, 0, 80), (-3.6, 3.9))
    lay(pieces("roller"), (0, 0, 78), (4.35, 3.0))
    drop("tub-3*", "ore-fill")
    shift(pieces("metal"), (0, 0, -.22))
    ore = pieces("ore")
    for o in ore[:46]:  # one layer, on the floor of the cart
        o.matrix_basis = Matrix.Translation((0, -4.35, -.47)) @ Matrix.Diagonal((.92, .97, 1, 1)) @ Matrix.Translation((0, 4.35, 0)) @ o.matrix_basis
    remove(ore[46:])

    little_rubble(top)


def take_apart(stage, names):
    global C
    C = names
    C.M["rubble"] = C.clay("rubble", (.085, .032, .016), (.215, .078, .034), (.30, .12, .06), True)
    (ruin if stage == 1 else half_restored)()
