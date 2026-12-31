"""The walls with all their detail as models for the Hub (T592, T605): the line with its gate, in its real materials.

    blender -b --factory-startup -P make_high.py -- <textures> <out> <stone|wood|bone|elf> [pixels]

The shapes keep their modifiers (worn corners, uneven faces), with one subdivision in place of the two of look.py. The
materials of solid.py are baked onto the shapes themselves, each part at the place where make_light.py bakes it, so that
every stone has the same shade in both models. Faces that nobody can see are left out. Writes high_<kind>/mine_*.png and
walls-<kind>-high.glb. About 3 min for each wall.
"""
import math
import random
import sys
import time
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
import kit  # noqa: E402
from kit import light_set  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
TEX, KIND = args[0], args[2]
OUT, SIZE = Path(args[1]) / f"high_{KIND}", int(args[3]) if len(args) > 3 else 4096
OUT.mkdir(parents=True, exist_ok=True)
kit.materials(TEX, KIND)
MESHES = kit.meshes(KIND)
LINE = kit.scene(KIND, True)
USED = {m: MESHES[m][0] for m in dict(LINE)}
scene = bpy.context.scene
START = time.time()


def say(*what):
    print(f"[{time.time() - START:.0f} s]", *what, flush=True)


def sphere(n):
    """Directions over a flat ground, more of them near the top."""
    k = np.arange(n) + .5
    up, turn = np.sqrt(1 - k / n), k * math.pi * (1 + 5 ** .5)
    return [Vector(v) for v in np.stack([np.sqrt(1 - up * up) * np.cos(turn), np.sqrt(1 - up * up) * np.sin(turn), up], 1)]


def ground(verts, faces):
    n = len(verts)
    return BVHTree.FromPolygons(verts + [Vector(p) for p in ((-30, -30, -.03), (30, -30, -.03), (30, 30, -.03), (-30, 30, -.03))], faces + [(n, n + 1, n + 2, n + 3)])


# ---------------------------------------------------------------- the detail of each part, where make_light.py bakes it
for o in bpy.data.objects:
    for m in o.modifiers:
        if m.type == "SUBSURF":
            m.levels = 1
deps = bpy.context.evaluated_depsgraph_get()
deps.update()
rnd, side = random.Random(7), math.ceil(math.sqrt(len(kit.PARTS)))
needed = {p.part.name for items in USED.values() for p in items}
DENSE, MOVE = {}, {}
for n, (name, p) in enumerate(kit.PARTS.items()):
    low = p.piece.verts
    mid = (Vector(map(min, zip(*low))) + Vector(map(max, zip(*low)))) / 2
    MOVE[name] = Matrix.Translation(Vector(((n % side - side / 2) * light_set.CELL, (n // side - side / 2) * light_set.CELL, 0)) - mid)
    copies = []
    for o, m in p.piece.high:
        each = rnd.random()  # drawn for every part, needed or not: the shade of a stone depends on the order
        if name not in needed:
            continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(deps), depsgraph=deps)
        me.transform(MOVE[name] @ m)
        me.attributes.new("each", "FLOAT", "POINT").data.foreach_set("value", [each] * len(me.vertices))
        c = bpy.data.objects.new(name, me)
        scene.collection.objects.link(c)
        copies.append(c)
    if copies:
        bpy.ops.object.select_all(action="DESELECT")
        for c in copies:
            c.select_set(True)
        bpy.context.view_layer.objects.active = copies[0]
        if len(copies) > 1:
            bpy.ops.object.join()
        DENSE[name] = bpy.context.view_layer.objects.active
say("PARTS", len(DENSE), sum(sum(len(f.vertices) - 2 for f in o.data.polygons) for o in DENSE.values()), "triangles")

# ---------------------------------------------------------------- what can be seen
RAYS = sphere(20)
SEEN = {name: np.zeros(len(o.data.polygons), bool) for name, o in DENSE.items()}
for mesh, items in USED.items():
    verts, faces, owner = [], [], []
    for p in items:
        me, k = DENSE[p.part.name].data, p.matrix @ MOVE[p.part.name].inverted()
        base = len(verts)
        verts += [k @ v.co for v in me.vertices]
        faces += [tuple(base + i for i in f.vertices) for f in me.polygons]
        owner += [(p.part.name, f.index, (k.to_3x3() @ f.normal).normalized()) for f in me.polygons]
    tree = ground(verts, faces)
    for f, (name, i, no) in zip(faces, owner):
        if SEEN[name][i] or no.length < .5:
            continue
        c = sum((verts[v] for v in f), Vector()) / len(f)
        turn = Vector((0, 0, 1)).rotation_difference(no)
        SEEN[name][i] = any(tree.ray_cast(at + no * .003, turn @ r)[0] is None for at in (c, c.lerp(verts[f[0]], .8), c.lerp(verts[f[len(f) // 2]], .8)) for r in RAYS)
rest = []
for name, o in DENSE.items():  # the neighbours stay too; what goes still throws its shade while the pictures are made
    me, see = o.data, SEEN[name]
    corner, loops = np.empty(len(me.loops), int), np.empty(len(me.polygons), int)
    me.loops.foreach_get("vertex_index", corner)
    me.polygons.foreach_get("loop_total", loops)
    face = np.repeat(np.arange(len(loops)), loops)
    near = np.zeros(len(me.vertices), bool)
    near[corner[see[face]]] = True
    see[face[near[corner]]] = True
    if not see.all():
        r = o.copy()
        r.data = me.copy()
        scene.collection.objects.link(r)
        rest.append((r, see))
    for thing, away in ((o, ~see), *(((rest[-1][0], see),) if not see.all() else ())):
        bm = bmesh.new()
        bm.from_mesh(thing.data)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.flatnonzero(away)], context="FACES")
        bm.to_mesh(thing.data)
        bm.free()
say("SEEN", sum(int(s.sum()) for s in SEEN.values()), "of", sum(len(s) for s in SEEN.values()), "faces")

# ---------------------------------------------------------------- one place on the picture for all parts
names = [n for n in DENSE if len(DENSE[n].data.polygons)]
SPAN, at = {}, 0
for n in names:
    SPAN[n] = at, at + len(DENSE[n].data.polygons)
    at = SPAN[n][1]
bpy.ops.object.select_all(action="DESELECT")
for n in names:
    DENSE[n].select_set(True)
high = DENSE[names[0]]
bpy.context.view_layer.objects.active = high
bpy.ops.object.join()
me = high.data
assert len(me.polygons) == at
old = me.uv_layers[0]
own = old.name
new = me.uv_layers.new(name="atlas")
me.uv_layers.active = new
me.uv_layers[own].active_render = True
bpy.context.tool_settings.mesh_select_mode = (False, False, True)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0)
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.average_islands_scale()
bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=2 / 4096, shape_method="AABB")
bpy.ops.object.mode_set(mode="OBJECT")
uv = np.empty(len(me.loops) * 2, np.float32)
me.uv_layers["atlas"].uv.foreach_get("vector", uv)
uv = uv.reshape(-1, 2)
normals = np.empty(len(me.loops) * 3, np.float32)
me.corner_normals.foreach_get("vector", normals)
normals = normals.reshape(-1, 3)
assert uv.min() > -.001 and uv.max() < 1.001 and np.ptp(uv) > .5, "no places on the picture"
say("PLACES on the picture")

# ---------------------------------------------------------------- the pictures
used = {m for m in me.materials if m} | {m for r, _ in rest for m in r.data.materials if m}
for m in used:
    nodes, links = m.node_tree.nodes, m.node_tree.links
    for n in [n for n in nodes if n.type == "OBJECT_INFO"]:
        a = nodes.new("ShaderNodeAttribute")
        a.attribute_name = "each"
        for link in list(n.outputs["Random"].links):
            links.new(a.outputs["Fac"], link.to_socket)
    for n in nodes:
        if n.type == "UVMAP":
            n.uv_map = own
shown = {high} | {r for r, _ in rest}
for o in scene.objects:
    o.hide_render = o not in shown
scene.render.engine, scene.cycles.device, scene.cycles.samples = "CYCLES", "CPU", 12
scene.render.threads_mode, scene.render.threads = "FIXED", 14
b = scene.render.bake
b.use_selected_to_active, b.margin, b.use_clear = False, 4, True
bpy.ops.object.select_all(action="DESELECT")
high.select_set(True)
bpy.context.view_layer.objects.active = high
for kind in ("color", "orm", "normal"):
    im = bpy.data.images.new(kind, SIZE, SIZE, alpha=True)
    im.generated_color = (0, 0, 0, 0)
    im.colorspace_settings.name = "sRGB" if kind == "color" else "Non-Color"
    for m in used:
        nodes = m.node_tree.nodes
        spot = nodes.get("spot") or nodes.new("ShaderNodeTexImage")
        spot.name, spot.image = "spot", im
        nodes.active = spot
    light_set.plug(used, kind)
    bpy.ops.object.bake(type="NORMAL" if kind == "normal" else "EMIT")
    a = np.empty(SIZE * SIZE * 4, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(SIZE, SIZE, 4)
    hit = (a[..., 3] > .5) & (a[..., :3].max(2) > .004)
    if kind == "normal":
        a[~hit] = (.5, .5, 1, 1)
    else:
        light_set.fill(a, hit)
    a[..., 3] = 1
    im.pixels.foreach_set(a.ravel())
    im.filepath_raw, im.file_format = str(OUT / f"mine_{kind}.png"), "PNG"
    im.save()
    say("BAKED", kind, f"filled {hit.mean():.2f}")
    assert hit.mean() > .2, "an empty picture: is the disk of TMPDIR full?"

# ---------------------------------------------------------------- the pieces, with the sky each point sees
MAT, BALL = light_set.material("mine", OUT), sphere(40)
co = np.empty(len(me.vertices) * 3, np.float32)
me.vertices.foreach_get("co", co)
co = co.reshape(-1, 3)
POLY = [tuple(p.vertices) for p in me.polygons]
FIRST = np.array([p.loop_start for p in me.polygons] + [len(me.loops)])


def tone(spot, no, tree):
    """As in make_light.py: 1 in the open; what is nearer than 30 cm is in the picture already."""
    turn, near = Vector((0, 0, 1)).rotation_difference(no), 0
    for r in BALL:
        d = tree.ray_cast(spot, turn @ r, 1.6)[3]
        near += 0 if d is None or d < .3 else (1 - d / 1.6) ** .8
    return 1 - .62 * min(1, max(0, near / len(BALL) - .06))


PIECES, count = {}, 0
for mesh, items in USED.items():
    V, F, UV, NO = [], [], [], []
    for p in items:
        if p.part.name not in SPAN:
            continue
        lo, hi = SPAN[p.part.name]
        k = np.array(p.matrix @ MOVE[p.part.name].inverted())
        turn = np.linalg.inv(k[:3, :3]).T
        assert np.linalg.det(k[:3, :3]) > 0
        some = sorted({v for f in POLY[lo:hi] for v in f})
        base, where = len(V), {v: i for i, v in enumerate(some)}
        V += [Vector(v) for v in co[some] @ k[:3, :3].T + k[:3, 3]]
        F += [tuple(base + where[v] for v in f) for f in POLY[lo:hi]]
        UV.append(uv[FIRST[lo]:FIRST[hi]])
        NO.append(normals[FIRST[lo]:FIRST[hi]] @ turn.T)
    no = np.concatenate(NO)
    no /= np.maximum(np.linalg.norm(no, axis=1, keepdims=True), 1e-9)
    o = light_set.mesh_of(mesh, V, F)
    d = o.data
    assert len(d.loops) == len(no)
    d.materials.append(MAT)
    d.uv_layers.new(name="UVMap").uv.foreach_set("vector", np.concatenate(UV).astype(np.float32).ravel())
    d.polygons.foreach_set("use_smooth", [True] * len(F))
    d.normals_split_custom_set([tuple(v) for v in no])
    tree, shade = ground(V, F), np.ones((len(V), 4), np.float32)
    for v in d.vertices:
        shade[v.index, :3] = tone(v.co + v.normal * .03, v.normal, tree) if v.normal.length > .5 else 1
    corner = np.empty(len(d.loops), int)
    d.loops.foreach_get("vertex_index", corner)
    c = d.color_attributes.new("Tone", "BYTE_COLOR", "CORNER")
    c.data.foreach_set("color", shade[corner].ravel())
    d.color_attributes.active_color = c
    PIECES[mesh] = d
    bpy.data.objects.remove(o)
    say("PIECE", mesh, sum(len(f) - 2 for f in F), "triangles")
bpy.ops.object.select_all(action="DESELECT")
for mesh, matrix in LINE:
    o = bpy.data.objects.new(mesh, PIECES[mesh])
    o.matrix_world = matrix
    scene.collection.objects.link(o)
    o.select_set(True)
    count += sum(len(f.vertices) - 2 for f in o.data.polygons)
bpy.ops.export_scene.gltf(filepath=f"{args[1]}/walls-{KIND}-high.glb", use_selection=True, export_format="GLB", export_image_format="JPEG", export_image_quality=90)
say("HIGH", KIND, count, "triangles in the line")
