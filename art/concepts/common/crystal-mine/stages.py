"""The ruin and the half restored Crystal Mine, from the pieces of the finished one (T346).

    blender -b <mine.blend of character.py> -P stages.py -- <1|2|3> <stage.blend>

Nothing is modelled again: foot, earth and rubble stay as they are, so the footprint cannot move.
The standing stone breaks along two rough faces into three pieces that fit each other; they, the
crystals, the cart and the kegs are laid down (1: ruin) or partly stand again (2: half restored).
A razed mine belongs to nobody, so in both stages the colour of the owner is grey. As in WBC2
(BRC0d) the stone falls forward over the cart. 3 only prints the sizes. character.py renders them.
"""
import math
import random
import sys

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector, noise

STAGE, OUT = int(sys.argv[-2]), sys.argv[-1]
ROWS, COLS = 720, 640  # as in standing_stone() of character.py
BLUE, GREY = np.array([.021, .083, .30]), np.array([.150, .146, .138])
CUTS = [(4.75, -.18, .20, 3), (6.88, -.22, .14, 8)]  # height, slope to x and y, seed
rnd = random.Random(346)
D = bpy.data.objects
mine = D["mine"]
bpy.context.view_layer.update()
rocks = [o for o in D if o.name.startswith("rock")]
still = [D["foot"], D["earth"], *rocks]


def moved(o, m):
    """Move an object by a world matrix."""
    o.matrix_world = m @ o.matrix_world


def points(objects):
    deps = bpy.context.evaluated_depsgraph_get()
    out = []
    for o in objects:
        if o.type == "MESH":
            e = o.evaluated_get(deps)
            m = e.to_mesh()
            v = np.empty(len(m.vertices) * 3)
            m.vertices.foreach_get("co", v)
            w = np.array(o.matrix_world)
            out.append(v.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3])
            e.to_mesh_clear()
    return np.concatenate(out)


# ---------- the broken stone ----------
def face_height(cut, x, y):
    """The rough face of a break; the same one closes the piece below and the piece above."""
    z, sx, sy, seed = cut
    out = np.empty(x.shape)
    for i in np.ndindex(x.shape):
        p = Vector((x[i] * 1.5 + seed, y[i] * 1.5, seed * 2.7))
        steps = noise.cell_vector(Vector((x[i] * 2.3 + seed * 5, y[i] * 2.3 + .3 * noise.noise(p * 2), 0)))[0] - .5
        out[i] = z + sx * x[i] + sy * y[i] + .34 * noise.noise(p) + .16 * steps + .07 * noise.fractal(p * 4, .7, 2, 4)
    return out


def broken_stone():
    o = D["standing stone"]
    v = np.empty(ROWS * COLS * 3)
    o.data.vertices.foreach_get("co", v)
    v = v.reshape(ROWS, COLS, 3)
    c = np.empty(ROWS * COLS * 4)
    o.data.color_attributes["col"].data.foreach_get("color", c)
    c = c.reshape(ROWS, COLS, 4)[..., :3]
    # paint: where blue is stronger than the rock can be
    k = np.clip((c[..., 2] - .62 * c[..., 0]) / (BLUE[2] - .62 * BLUE[0]), 0, 1)
    k = np.where(k > .12, k, 0)
    c = c + k[..., None] * (GREY - BLUE)
    row = np.arange(ROWS, dtype=float)
    edges = [np.zeros(COLS)]
    for cut in CUTS:  # on each upright line of the mesh, the row where it meets the break
        z0, near = cut[0], np.full(COLS, 0.0)
        for j in range(COLS):
            band = np.flatnonzero(np.abs(v[:, j, 2] - z0) < 1.0)[::3]
            gap = v[band, j, 2] - face_height(cut, v[band, j, 0], v[band, j, 1])
            first = np.flatnonzero(gap > 0)[0]
            near[j] = np.interp(0, gap[first - 1:first + 1], band[first - 1:first + 1])
        edges.append(near)
    edges.append(np.full(COLS, ROWS - 1.0))
    pieces = []
    for n, name in enumerate(("stone low", "stone middle", "stone tip")):
        lo, hi = edges[n], edges[n + 1]
        t = np.linspace(0, 1, 300)[:, None]
        at = lo + (hi - lo) * t
        i = np.clip(at.astype(int), 0, ROWS - 2)
        f = (at - i)[..., None]
        j = np.arange(COLS)[None]
        vv, cc = (a[i, j] * (1 - f) + a[i + 1, j] * f for a in (v, c))
        verts, cols, rows = list(vv), list(cc), len(vv)
        for end, cut in ((0, CUTS[n - 1] if n else None), (-1, CUTS[n] if n < 2 else None)):
            if not cut:
                continue
            rim, mid = vv[end], vv[end].mean(0)
            r = np.linspace(1, 0, 46)[1:, None]
            x, y = mid[0] + r * (rim[None, :, 0] - mid[0]), mid[1] + r * (rim[None, :, 1] - mid[1])
            # the coarse face needs no more than every fourth line; the rest is between them
            z = face_height(cut, x[:, ::4], y[:, ::4])
            u = np.arange(COLS)
            z = np.stack([np.interp(u, np.arange(0, COLS + 1, 4), np.r_[line, line[0]]) for line in z])
            tone = np.array([[.62 + .75 * noise.fractal(Vector((a * 3, b * 3, cut[3])), .7, 2, 5) + .3 for a, b in zip(p, q)] for p, q in zip(x[:, ::4], y[:, ::4])])
            tone = np.repeat(np.clip(tone, .45, 1.5), 4, 1)
            cap = np.stack([x, y, z], -1)
            paint = np.array([.270, .172, .112]) * tone[..., None]  # fresh rock, lighter than the skin
            if end == 0:
                verts, cols = [*cap[::-1], *verts], [*paint[::-1], *cols]
            else:
                verts, cols = [*verts, *cap], [*cols, *paint]
        verts, cols = np.array(verts), np.array(cols)
        r = len(verts)
        a, b = np.arange(r - 1)[:, None] * COLS, np.arange(COLS)[None]
        q = (b + 1) % COLS
        faces = np.stack([a + b, a + q, a + COLS + q, a + COLS + b], -1).reshape(-1, 4)
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(verts.reshape(-1, 3).tolist(), [], faces.tolist())
        mesh.materials.append(o.data.materials[0])
        mesh.color_attributes.new("col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[cols.reshape(-1, 3), np.ones(r * COLS)].astype(np.float32).ravel())
        mesh.polygons.foreach_set("use_smooth", np.ones(len(mesh.polygons), bool))
        p = D.new(name, mesh)
        bpy.context.collection.objects.link(p)
        p.parent = mine
        pieces.append(p)
    D.remove(o)
    return pieces


def foot_top():
    """The foot is open where the stone stood: close it with broken rock."""
    f = D["foot"].data
    rim = np.array([f.vertices[i].co for i in range(len(f.vertices) - 420, len(f.vertices))])
    mid, verts, cols = rim.mean(0), [], []
    for k in np.linspace(1, 0, 50):
        for p in mid + k * (rim - mid):
            q = Vector((p[0] * 2.2, p[1] * 2.2, 40))
            up = min(1, (1 - k) * 7)
            verts.append((p[0], p[1], p[2] + up * (.05 + .30 * noise.noise(q) + .12 * noise.fractal(q * 4, .7, 2, 4))))
            cols.append((*(np.array([.300, .160, .092]) * min(1.5, max(.45, .9 + .8 * noise.fractal(q * 1.6, .7, 2, 5)))), 1))
    n = np.arange(420)
    faces = [(int(k * 420 + a), int(k * 420 + (a + 1) % 420), int((k + 1) * 420 + (a + 1) % 420), int((k + 1) * 420 + a)) for k in range(49) for a in n]
    mesh = bpy.data.meshes.new("foot top")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(f.materials[0])
    mesh.color_attributes.new("col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.array(cols, np.float32).ravel())
    mesh.polygons.foreach_set("use_smooth", np.ones(len(mesh.polygons), bool))
    o = D.new("foot top", mesh)
    bpy.context.collection.objects.link(o)
    o.parent = mine


def lay(o, along, roll, to, lowest=None):
    """Point the upper end of a piece along a direction, after a turn on its own axis (degrees);
    its middle goes to `to`, or its lowest point to the height `lowest`."""
    mid = Vector(points([o]).mean(0))
    turn = Vector((0, 0, 1)).rotation_difference(Vector(along).normalized()).to_matrix().to_4x4()
    moved(o, Matrix.Translation(to) @ turn @ Matrix.Rotation(math.radians(roll), 4, "Z") @ Matrix.Translation(-mid))
    if lowest is not None:
        bpy.context.view_layer.update()
        moved(o, Matrix.Translation((0, 0, lowest - points([o])[:, 2].min())))


# ---------- small pieces ----------
def chips(count, spots, tone, sizes):
    """Broken bits: the small rocks of the heap again, in the colour of the stone."""
    from_ = [o for o in rocks if max(o.dimensions) < .5]
    for _ in range(count):
        x, y, d = rnd.choice(spots)
        x, y, s = rnd.gauss(x, d), rnd.gauss(y, d), rnd.choice(sizes) * rnd.uniform(.8, 1.2)
        if not (-3.2 < x < 4.3 and -6.6 < y < 2.6):
            continue
        a = rnd.choice(from_)
        o = a.copy()
        o.data = a.data.copy()
        o.name = "chip"
        bpy.context.collection.objects.link(o)
        n = len(o.data.vertices)
        v, c = np.empty(n * 3), np.empty(n * 4)
        o.data.vertices.foreach_get("co", v)
        o.data.color_attributes["col"].data.foreach_get("color", c)
        v, c = v.reshape(-1, 3), c.reshape(-1, 4)
        v = (v - v.mean(0)) * s / np.ptp(v, 0).max()
        v[:, 2] -= v[:, 2].min() + s * .1
        o.data.vertices.foreach_set("co", v.ravel())
        light = c[:, :3].mean(1, keepdims=True)
        c[:, :3] = np.array(tone) * np.clip(light / light.mean(), .5, 1.6)
        o.data.color_attributes["col"].data.foreach_set("color", c.ravel().astype(np.float32))
        o.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(rnd.uniform(0, 6.28), 4, "Z")


def snap(o, share, tilt):
    """Break a crystal across: the object keeps its root, the new one is the point that came off."""
    top = o.copy()
    top.data = o.data.copy()
    top.name = "crystal point"
    bpy.context.collection.objects.link(top)
    v = np.array([p.co for p in o.data.vertices])
    root, tip = Vector(v[:6].mean(0)), Vector(v[18])
    axis = (tip - root).normalized()
    normal = (axis + Vector(tilt)).normalized()
    for part, out in ((o, True), (top, False)):
        b = bmesh.new()
        b.from_mesh(part.data)
        cut = bmesh.ops.bisect_plane(b, geom=[*b.verts, *b.edges, *b.faces], plane_co=root.lerp(tip, share), plane_no=normal, clear_outer=out, clear_inner=not out)
        rim = [e for e in cut["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        bmesh.ops.holes_fill(b, edges=rim, sides=0)
        b.to_mesh(part.data)
        b.free()
    return top


def drop(o, x, y, turn, low=-.03):
    """Lay a long thing flat on the ground, pointing to `turn` degrees."""
    v = points([o])
    mid = v.mean(0)
    axis = Vector(np.linalg.svd(v - mid, full_matrices=False)[2][0])
    a = math.radians(turn)
    q = axis.rotation_difference(Vector((math.cos(a), math.sin(a), rnd.uniform(-.06, .06)))).to_matrix().to_4x4()
    moved(o, Matrix.Translation((x, y, 0)) @ q @ Matrix.Translation(-Vector(mid)))
    bpy.context.view_layer.update()
    moved(o, Matrix.Translation((0, 0, low - points([o])[:, 2].min())))


# ---------- the two stages ----------
big = [o for o in D if o.name.startswith("crystal") and o.parent == mine]  # middle, left, right, two buds, two behind
cart = D["cart"]
load = [o for o in cart.children if o.name.startswith("crystal")]
boards = [o for o in cart.children if o.type == "MESH" and o not in load]
bed = next(o for o in boards if abs(o.location.z - .90) < .001 and o.dimensions.y > .9)
wheels = [o for o in cart.children if o.name.startswith("wheel")]
kegs = sorted((o for o in D if o.name.startswith("barrel")), key=lambda o: o.location.x)  # small, large
if STAGE < 3:
    ramp = next(n for n in bpy.data.materials["paint"].node_tree.nodes if n.type == "VALTORGB")
    ramp.color_ramp.elements[1].color = (*GREY, 1)
    low, middle, tip = broken_stone()
    FRESH, SKIN = (.27, .172, .112), (.19, .13, .095)

if STAGE == 1:
    # Broken at the neck, the stone lies forward over the crystals and the cart. A turn on its
    # own axis while it fell brings the sign up, to the side of the camera.
    foot_top()
    lay(low, (.03, -1, -.62), 100, (.02, -1.98, 2.05))
    lay(middle, (.16, -1, -.34), 112, (.18, -3.95, 1.08))
    lay(tip, (-.45, -1, -.10), 100, (-.38, -5.60, .6), -.10)
    # crystals: stumps in the ground, points beside the stone
    for o, share, tilt, x, y, turn in zip(big, (.30, .42, .45, .6, .6, .5, .5), ((.3, .1, 0), (.3, -.3, 0), (-.3, .3, 0), (.2, .2, 0), (-.2, .1, 0), (.3, 0, 0), (0, .3, 0)),
                                         (1.75, -1.75, 1.95, -1.55, 1.45, 2.3, -2.2), (-3.75, -3.35, -4.75, -4.1, -4.2, -3.35, -2.9), (-60, 215, -20, 120, 10, 60, 170)):
        drop(snap(o, share, tilt), x, y, turn)
    # the cart: floor pressed flat, its sides thrown out, wheels on the ground
    boards.remove(bed)
    D.remove(bed)
    for o in boards:
        p, size = o.location.copy(), o.dimensions
        side = Vector((0, math.copysign(1, p.y), 0)) if abs(p.y) > .5 else Vector((math.copysign(1, p.x), 0, 0)) if 1.0 < abs(p.x) < 1.2 and p.z > .5 else None
        if side is None:
            if p.x > 1.2:  # tongue
                o.location, o.rotation_euler.y = (p.x, p.y, .07), 0
            else:
                o.location.z = .07 + max(0, p.z - .40) * .5
                o.rotation_euler.z += rnd.uniform(-.06, .06)
            continue
        out = .42 + (p.z - .5) * 1.25 + rnd.uniform(-.05, .05)
        q = Vector(p) + side * out
        q.z = .06 + rnd.uniform(0, .05) + (.05 if p.z > 1 else 0)
        flat = Matrix.Rotation(math.radians(82) + rnd.uniform(-.1, .1), 4, Vector((0, 0, 1)).cross(side))
        yaw = Matrix.Rotation(rnd.uniform(-.24, .24), 4, "Z")
        o.matrix_basis = Matrix.Translation(q) @ yaw @ flat @ o.matrix_basis.to_3x3().to_4x4()
    for o, (x, y, z, tilt, turn) in zip(wheels, ((1.55, -5.75, .09, 90, 20), (-1.75, -4.85, .09, 90, 70), (1.95, -5.25, .09, 86, 0), (-1.95, -5.65, .30, 58, -50))):
        o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(tilt), 4, "X")
    for o in load:
        way = rnd.choice((-1, 1))
        drop(o, .2 + way * abs(rnd.gauss(1.15, .42)), rnd.gauss(-4.6, .75), rnd.uniform(0, 360))
    drop(kegs[0], 3.05, -1.95, 25)
    chips(150, ((1.6, -2.9, .7), (-1.5, -2.9, .6), (1.2, -4.8, .7), (-1.2, -4.8, .7), (0, -6.0, .5)), SKIN, (.06, .08, .1, .16, .28))
    chips(60, ((.9, -3.3, .5), (-.8, -5.0, .5), (.9, -1.4, .5)), FRESH, (.06, .1, .2))

if STAGE == 2:
    # The lower piece stands on the foot again, the piece with the sign leans at the right, ready
    # to go up, the tip lies on the left; crystals half grown, cart on three wheels and half full.
    lay(middle, (-.20, .22, 1), -4, (2.95, -2.75, 1.0), -.10)
    lay(tip, (-.25, -1, .02), 60, (-2.35, -3.0, .6), -.10)
    root = Vector((-.05, -2.35, 0))
    for o in big:
        moved(o, Matrix.Translation(root) @ Matrix.Diagonal((.62, .62, .55, 1)) @ Matrix.Translation(-root))
    for o in load[80:]:
        D.remove(o)
    for o in load[:80]:
        o.location.z -= .27
    bed.location.z -= .27
    off = next(w for w in wheels if w.location.x > 0 and w.location.y > 0)
    cart.rotation_euler = (math.radians(-7), math.radians(4), cart.rotation_euler.z)
    bpy.context.view_layer.update()
    off.matrix_world = Matrix.Translation((1.35, -5.85, .08)) @ Matrix.Rotation(math.radians(90), 4, "X")
    bpy.context.view_layer.update()
    under = points([o for o in [*boards, *(c for w in wheels if w is not off for c in w.children)]])
    cart.location.z -= under[:, 2].min()
    kegs[0].location = (3.95, -.95, 0)
    kegs[1].location = (4.12, -.30, 0)
    chips(70, ((1.7, -2.9, .7), (-1.6, -2.9, .7), (1.5, -4.8, .7), (-1.2, -4.8, .7)), SKIN, (.06, .08, .1, .16))

bpy.context.view_layer.update()
for o in [o for o in D if o.type == "MESH" and o not in still] if STAGE < 3 else []:  # nothing shows under the ground
    v = np.empty(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get("co", v)
    w = np.array(o.matrix_world)
    at = v.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]
    if at[:, 2].min() < 0:
        at[:, 2] = np.maximum(at[:, 2], 0)
        if o.data.users > 1:
            o.data = o.data.copy()
        o.data.vertices.foreach_set("co", ((at - w[:3, 3]) @ np.linalg.inv(w[:3, :3]).T).ravel())
        o.data.update()
for label, some in (("still", still), ("all", [o for o in D if o.type == "MESH"])):
    p = points(some)
    print(f"SIZE {label} " + " ".join(f"{q:.2f}" for pair in zip(p.min(0), p.max(0)) for q in pair))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
