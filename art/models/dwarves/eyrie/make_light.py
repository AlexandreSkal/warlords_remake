"""Light Dwarf Eyrie at one level, with the detail baked; level 1 with its two building stages (T451).

    blender -b --factory-startup --python-exit-code 1 -P make_light.py -- <out dir> <level 1..3> [shape|color|orm|normal|keep|places] [pixels]

Writes eyrie-{light,stage-1,stage-2}.glb or eyrie-level-N-light.glb, with one picture set (4096 px) for the level: metres,
front -Y, ground 0. Two materials with the same pictures: `eyrie`, and `team` for the stripe round the four stones (blue as
approved; the game changes it). The vertex colour (Tone) is the shade of the pieces on each other.
Objects: wall (rock, stones, nest, eggs), works (scaffolding, props), crane, stock; a finished level has only wall.
`shape` stops before the bake and prints the triangles; `color`, `orm` and `normal` only bake that picture;
`keep` uses the pictures of the last run; `places` only writes places-N.pickle, every piece with its place on the
picture, for the animation. The Foundry's script (../foundry/make_light.py), made for levels.
"""
import json
import math
import pickle
import sys
import time
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "tower-dwarf")]  # baking.py
import baking
import pieces

args = sys.argv[sys.argv.index("--") + 1:]
OUT, LEVEL = Path(args[0]), int(args[1])
SHAPE, KEEP, SIZE = "shape" in args, "keep" in args, next((int(a) for a in args[2:] if a.isdigit()), 4096)
LIMIT = json.load(open(pieces.ROOT / "content/art/building-standard.json"))["limits"]["triangles"]
NAMES = {3: "light" if LEVEL == 1 else f"level-{LEVEL}-light", 1: "stage-1", 2: "stage-2"}
PICTURE = f"eyrie-{LEVEL}"
GROUPS = ("wall", "works", "crane", "stock")
SITE_SCALE = .62  # building site: fewer pixels a metre than the building
CELL = 18.0
OUT.mkdir(parents=True, exist_ok=True)
stages, _ = pieces.load(LEVEL)
baking.face_out = lambda me, name: None  # pieces.py has done it
scene = bpy.context.scene

charts = {}
for stage in sorted(stages, reverse=True):
    for p in stages[stage]:
        first = charts.setdefault(p.chart, p)
        assert p.flat or [len(f) for f in first.faces] == [len(f) for f in p.faces], p.chart
print("CHARTS", len(charts), flush=True)


def tris(faces):
    return sum(len(f) - 2 for f in faces)


def seen(placed):
    """Leave out faces that lie inside or against others, also those on the ground."""
    verts, faces, owner = [], [], []
    for n, (p, co) in enumerate(placed):
        base = len(verts)
        verts += co
        faces += [tuple(base + i for i in f) for f in pieces.corners(p)]
        owner += [(n, i) for i in range(len(p.faces))]
    base = len(verts)
    ground = [Vector(p) for p in ((-30, -30, -.01), (30, -30, -.01), (30, 30, -.01), (-30, 30, -.01))]
    tree = BVHTree.FromPolygons(verts + ground, faces + [tuple(base + i for i in range(4))])
    rays = [Vector((math.cos(a) * math.sqrt(1 - h * h), math.sin(a) * math.sqrt(1 - h * h), h)) for j in range(6) for h in [.1 + .17 * j] for a in [2 * math.pi * k / 12 + j for k in range(12)]]
    keep = set()
    for f, who in zip(faces, owner):
        if who[1] in getattr(placed[who[0]][0], "open", ()):  # deep in a nest: the rays are too few to find the way out
            keep.add(who)
            continue
        p = [verts[i] for i in f]
        c = sum(p, Vector()) / len(p)
        n = Vector((0, 0, 0))
        for i in range(len(p)):
            n += (p[i] - c).cross(p[(i + 1) % len(p)] - c)
        if n.length < 1e-9:
            continue
        n.normalize()
        turn = Vector((0, 0, 1)).rotation_difference(n)
        spots = [c] + [c.lerp(q, k) for q in p + [(a + b) / 2 for a, b in zip(p, p[1:] + p[:1])] for k in (.5, .93)] + [c.lerp(a.lerp(b, k), .97) for a, b in zip(p, p[1:] + p[:1]) for k in (.03, .25, .75)]
        # Only what a camera above the ground can see: the way out must not go down.
        if any(r.z > -.05 and tree.ray_cast(s + n * .004, r)[0] is None for s in spots for r in (turn @ q for q in rays)):
            keep.add(who)
    return keep, tree


final = {}
for stage in sorted(stages, key=lambda k: k % 3):
    placed = [(p, p.placed()) for p in stages[stage]]
    keep, tree = seen(placed)
    final[stage] = placed, keep, tree
    by = {}
    for n, (p, _) in enumerate(placed):
        g = f"{p.group}:{p.chart[0] if isinstance(p.chart, tuple) else p.chart}"
        by[g] = by.get(g, 0) + sum(len(f) - 2 for i, f in enumerate(p.faces) if (n, i) in keep)
    print("TRIANGLES", NAMES[stage], sum(by.values()), "of", LIMIT, "| all", sum(tris(p.faces) for p, _ in placed), dict(sorted(by.items(), key=lambda q: -q[1])), flush=True)


# Rock that no stage shows, inside other rock or under the nest, needs no place on the picture.
shown, kept = {}, {k: set() for k in final}
for placed, keep, _ in final.values():
    for n, i in keep:
        shown.setdefault(placed[n][0].chart, set()).add(i)
for chart, p in charts.items():  # before any piece changes: the old number of a face -> the new one
    if not hasattr(p, "lift"):
        shown[chart] = range(len(p.faces))
number = {chart: {i: j for j, i in enumerate(sorted(faces))} for chart, faces in shown.items()}
for stage, (placed, keep, tree) in final.items():
    kept[stage] = {(n, number[placed[n][0].chart][i]) for n, i in keep}
for p in {id(p): p for pieces_ in stages.values() for p in pieces_}.values():
    p.faces = [p.faces[i] for i in number.get(p.chart, ())]
charts = {k: p for k, p in charts.items() if p.faces}
final = {k: (placed, kept[k], tree) for k, (placed, _, tree) in final.items()}


# ---------------------------------------------------------------- one picture for all
def mesh_of(name, verts, faces):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    return o


def smooth(me, flat_faces=None):
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(40))


order = [k for k, p in charts.items()]
verts, faces, flat, span, pairs, big, size, moves = [], [], [], {}, [], [], [], {}
for key in order:
    p = charts[key]
    same = tuple(o.name for o in p.high)
    new = same not in moves  # pieces of one object stand round one copy of it, as in the building
    if new:
        n = len(moves)
        moves[same] = Vector(((n % 20) * CELL + 100, (n // 20) * CELL + 100, 0)) - sum(p.verts, Vector()) / len(p.verts)
    move = moves[same]
    base, first = len(verts), len(faces)
    verts += [v + move + up for v, up in zip(p.verts, getattr(p, "lift", [Vector()] * len(p.verts)))]
    faces += [tuple(base + i for i in f) for f in p.faces]
    flat += [None if p.flat is None else [p.flat[i] for i in f] for f in p.faces]
    span[key] = first, len(faces)
    big += [p.group == "wall" or p.part not in ("works", "crane", "stock")] * len(p.faces)
    size += [SITE_SCALE if not big[-1] else getattr(p, "scale", 1)] * len(p.faces)
    pairs += [(o, Matrix.Translation(move)) for o in p.high] if new else []
low = mesh_of("atlas", verts, faces)
print(f"DETAIL {sum(len(o.data.vertices) for o, _ in pairs):,} points", flush=True)
me = low.data
me.uv_layers.new(name="UVMap")
bpy.ops.object.select_all(action="DESELECT")
low.select_set(True)
bpy.context.view_layer.objects.active = low
for p in me.polygons:
    p.select = flat[p.index] is None
bpy.context.tool_settings.mesh_select_mode = (False, False, True)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0)
bpy.ops.object.mode_set(mode="OBJECT")
uv = me.uv_layers[0].uv
for p in me.polygons:
    if flat[p.index]:
        for i, q in zip(p.loop_indices, flat[p.index]):
            uv[i].vector = q
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.average_islands_scale()
bpy.ops.object.mode_set(mode="OBJECT")
uv = me.uv_layers[0].uv
for p in me.polygons:
    if size[p.index] != 1:
        for i in p.loop_indices:
            uv[i].vector = uv[i].vector * size[p.index]
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=3 / 4096, shape_method="CONCAVE")
bpy.ops.object.mode_set(mode="OBJECT")
uv = np.empty(len(me.loops) * 2, np.float32)
me.uv_layers[0].uv.foreach_get("vector", uv)
uv = uv.reshape(-1, 2)


def shoelace(q):
    x, y = q[:, 0], q[:, 1]
    return abs((x * np.roll(y, -1) - np.roll(x, -1) * y).sum()) / 2


area = np.array([shoelace(uv[list(p.loop_indices)]) for p in me.polygons])
metres = np.array([p.area for p in me.polygons])
print(f"PICTURE used {area.sum():.2f}, building {SIZE * math.sqrt(area[big].sum() / metres[big].sum()):.0f} px a metre, site {SIZE * math.sqrt(area[~np.array(big)].sum() / metres[~np.array(big)].sum()):.0f}", flush=True)
use = {}
for key, (i, j) in span.items():
    name = str(key[0] if isinstance(key, tuple) else key)
    use[name] = use.get(name, 0) + area[i:j].sum()
print("PICTURE share", {k: round(float(v), 3) for k, v in sorted(use.items(), key=lambda q: -q[1])[:14]}, flush=True)
places, sheets = {}, {}
for key, (a, b) in span.items():
    rows = [uv[list(me.polygons[n].loop_indices)] for n in range(a, b)]
    places[key] = rows
    if charts[key].flat:  # from the drawing in metres to the picture: any piece cut from this one finds its place
        q = np.array([[*c, 1] for n in range(a, b) for c in flat[n]])
        fit, *_ = np.linalg.lstsq(q, np.concatenate(rows), rcond=None)
        if np.abs(q @ fit - np.concatenate(rows)).max() < 2e-4:
            sheets[key] = fit
        else:  # cut in two by the main wall: only this piece itself may use the place
            assert all(p.faces == charts[key].faces for k in stages for p in stages[k] if p.chart == key), key


def where(p):
    """The places of the faces of a piece on the picture."""
    if not p.faces:
        return []
    if p.chart in sheets:
        return [np.array([[*p.flat[i], 1] for i in f]) @ sheets[p.chart] for f in pieces.corners(p)]
    return [q[::-1] for q in places[p.chart]] if p.matrix_world.determinant() < 0 else places[p.chart]


smooth(me)
if SHAPE:
    print("DONE shape")
    raise SystemExit
if "places" in args:
    def flat_pack(rows):
        return np.concatenate([np.asarray(r, float) for r in rows])

    out = {}
    for stage, (placed, *_) in final.items():
        out[stage] = []
        for n, (p, co) in enumerate(placed):
            if not p.faces:
                continue
            o = mesh_of("piece", co, pieces.corners(p))
            smooth(o.data)
            out[stage].append({"chart": p.chart, "seen": np.array([(n, i) in final[stage][1] for i in range(len(p.faces))]), "mat": p.mat, "group": p.group, "part": p.part, "co": np.array([tuple(v) for v in co]), "faces": pieces.corners(p), "uv": flat_pack(where(p)),
                               "no": np.array([n.vector[:] for n in o.data.corner_normals]), "spot": None if p.chart not in sheets else np.c_[np.array(p.flat), np.ones(len(p.flat))] @ sheets[p.chart]})
            bpy.data.meshes.remove(o.data)
    (OUT / f"places-{LEVEL}.pickle").write_bytes(pickle.dumps({"stages": out, "sheets": sheets}))
    print("DONE places", {k: len(v) for k, v in out.items()})
    raise SystemExit
if not KEEP:
    b = baking.ready()
    b.use_selected_to_active, b.cage_extrusion, b.max_ray_distance, b.margin, b.use_clear = True, .05, .50, 6, True  # far enough for the folds of the rock
    target = bpy.data.materials.new("target")
    target.use_nodes = True
    me.materials.append(target)
    node = target.node_tree.nodes.new("ShaderNodeTexImage")
    target.node_tree.nodes.active = node
    high, mats = baking.one_mesh(pairs, "high")
    for o in list(bpy.data.objects):  # the detail is in one mesh now: a third of the memory
        if o not in (high, low):
            bpy.data.objects.remove(o)
    for m in [m for m in bpy.data.meshes if not m.users]:
        bpy.data.meshes.remove(m)
    bpy.ops.object.select_all(action="DESELECT")
    high.select_set(True)
    low.select_set(True)
    bpy.context.view_layer.objects.active = low
    for kind in [k for k in baking.KINDS if k in args] or baking.KINDS:
        node.image = baking.picture(kind, kind, SIZE)
        baking.show(mats, kind)
        baking.bake(kind)
        if kind == "normal":  # a ray that starts inside a straw or a root finds its back: flat there, not black
            a = baking.pixels(node.image)
            back = (a[..., 3] > .5) & (a[..., 2] < .56)
            a[back, :3] = .5, .5, 1
            node.image.pixels.foreach_set(a.ravel())
            print(f"BACKS {back.mean():.3f}", flush=True)
        baking.save(node.image, OUT / f"{PICTURE}_{kind}.png", kind)

if any(k in args for k in baking.KINDS):
    print("DONE bake")
    raise SystemExit


def mend_roots():
    """Rays miss a thin strand here and there, and the bake fills that spot from its neighbour on the picture (rock, an
    egg): there it takes the colour of the strand, or of all of them."""
    ims = {k: bpy.data.images.load(str(OUT / f"{PICTURE}_{k}.png"), check_existing=True) for k in baking.KINDS}
    px = {k: baking.pixels(im) for k, im in ims.items()}
    n, spots, wrong, total = px["color"].shape[0], {}, 0, 0
    for key in places:
        if charts[key].mat != "root":
            continue
        spot = np.zeros((n, n), bool)
        for q in places[key]:
            q = np.asarray(q) * n - .5
            for t in (q[[0, i, i + 1]] for i in range(1, len(q) - 1)):
                (x0, y0), (x1, y1) = np.floor(t.min(0)).astype(int) - 1, np.ceil(t.max(0)).astype(int) + 2
                X, Y = np.meshgrid(np.arange(max(x0, 0), min(x1, n)), np.arange(max(y0, 0), min(y1, n)))
                inside, turn = np.ones(X.shape, bool), np.sign(np.cross(np.r_[t[1] - t[0], 0], np.r_[t[2] - t[0], 0])[2])
                for a, b in ((0, 1), (1, 2), (2, 0)):
                    e = t[b] - t[a]
                    inside &= turn * (e[0] * (Y - t[a][1]) - e[1] * (X - t[a][0])) >= -1.0 * np.hypot(*e)  # and a pixel around
                spot[Y[inside], X[inside]] = True
        spots[key] = np.nonzero(spot)
    ok = {k: px["color"][s][:, 0] > 1.45 * px["color"][s][:, 2] for k, s in spots.items()}
    every = {kind: np.median(np.concatenate([px[kind][s][ok[k]] for k, s in spots.items()]), 0) for kind in ("color", "orm")}
    for k, (y, x) in spots.items():
        off = ~ok[k]
        wrong, total = wrong + off.sum(), total + len(off)
        for kind in ("color", "orm"):
            good = px[kind][y[~off], x[~off]]
            px[kind][y[off], x[off]] = np.median(good, 0) if len(good) > 20 else every[kind]
        px["normal"][y[off], x[off]] = .5, .5, 1, 1
    print(f"ROOTS {wrong} of {total} pixels mended", flush=True)
    for kind, im in ims.items():
        im.pixels.foreach_set(px[kind].ravel())
        im.filepath_raw, im.file_format = str(OUT / f"{PICTURE}_{kind}.png"), "PNG"
        im.save()
        bpy.data.images.remove(im)


mend_roots()
# ---------------------------------------------------------------- the three models
k = np.arange(40) + .5
z, turn = np.sqrt(1 - k / 40), k * math.pi * (1 + 5 ** .5)
for o in bpy.data.objects:  # their names are for the objects of the models
    o.name = "source"
RAYS = np.stack([np.sqrt(1 - z * z) * np.cos(turn), np.sqrt(1 - z * z) * np.sin(turn), z], 1)
both = [baking.material("eyrie", OUT / PICTURE, True), baking.material("team", OUT / PICTURE, True)]
report = {}
for stage in sorted(stages, key=lambda k: k % 3):
    placed, keep, tree = final[stage]
    objects = []
    for group in GROUPS:
        V, F, UV, MAT = [], [], [], []
        for n, (p, co) in enumerate(placed):
            if p.group != group:
                continue
            rows, base = where(p), len(V)
            V += co
            for i, f in enumerate(pieces.corners(p)):
                if (n, i) in keep:
                    F.append(tuple(base + j for j in f))
                    UV += rows[i].tolist()
                    MAT.append(int(p.mat in pieces.TEAM))
        if not F:
            continue
        used = sorted({i for f in F for i in f})
        to = {v: i for i, v in enumerate(used)}
        V, F = [V[i] for i in used], [tuple(to[i] for i in f) for f in F]
        o = mesh_of(group, V, F)
        me = o.data
        for m in both:
            me.materials.append(m)
        me.uv_layers.new(name="UVMap").uv.foreach_set("vector", np.array(UV, np.float32).ravel())
        me.polygons.foreach_set("material_index", MAT)
        smooth(me)
        b = bmesh.new()
        b.from_mesh(me)
        bmesh.ops.triangulate(b, faces=b.faces)
        b.to_mesh(me)
        b.free()
        tone = np.ones((len(me.loops), 4), np.float32)
        for p in me.polygons:
            d = np.array(p.normal)
            x = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))
            x /= np.linalg.norm(x)
            rays = [Vector(r) for r in RAYS @ np.stack([x, np.cross(d, x), d])]
            for i in p.loop_indices:
                start = me.vertices[me.loops[i].vertex_index].co.lerp(p.center, .12) + p.normal * .03
                near = 0
                for r in rays:
                    hit = tree.ray_cast(start, r, 1.2)
                    near += 0 if hit[0] is None else (1 - hit[3] / 1.2) ** .8
                tone[i, :3] = 1 - .62 * min(1, max(0, near / len(rays) - .06))
        c = me.color_attributes.new("Tone", "BYTE_COLOR", "CORNER")
        c.data.foreach_set("color", tone.ravel())
        me.color_attributes.active_color = c
        objects.append(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    path = OUT / f"eyrie-{NAMES[stage]}.glb"
    bpy.ops.export_scene.gltf(filepath=str(path), use_selection=True, export_format="GLB", export_tangents=True, export_image_format="JPEG", export_image_quality=90)
    report[NAMES[stage]] = {o.name.split(".")[0]: tris([p.vertices for p in o.data.polygons]) for o in objects}
    report[NAMES[stage]]["total"] = sum(report[NAMES[stage]].values())
    print("STATS", NAMES[stage], report[NAMES[stage]], path.stat().st_size >> 20, "MB", flush=True)
    for o in objects:
        bpy.data.meshes.remove(o.data)
(OUT / f"stats-{LEVEL}.json").write_text(json.dumps(report, indent=1))
print(f"DONE {time.process_time():.0f} s of work")
