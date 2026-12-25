"""High detail clay Dwarf Citadel at one level: the solid of its approved sides with its materials baked (T401).

    blender -b --factory-startup --python-exit-code 1 -P make_high.py -- <out dir> <level 1..5> <walls|domes|small> [pixels]
    blender -b --factory-startup --python-exit-code 1 -P make_high.py -- <out dir> <level 1..5> join

The three parts, each with its own picture set, are separate runs; `join` writes citadel-high.glb or
citadel-level-N-high.glb: metres, front -Y, ground 0. Only the source of the detail and the model to compare with:
The turned walls leave out rows and columns here, to keep the file small; their pictures are baked from all the
points, or the layers of the clay would be lost. After the Armory's (../armory/make_high.py).
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "tower-dwarf")]
import baking

args = sys.argv[sys.argv.index("--") + 1:]
OUT, LEVEL, PART, SIZE = Path(args[0]), int(args[1]), args[2], int(args[3]) if len(args) > 3 else 4096
NAME = "citadel-high" if LEVEL == 1 else f"citadel-level-{LEVEL}-high"
OUT.mkdir(parents=True, exist_ok=True)
PARTS = ("walls", "domes", "small")
WALLS = {"body": (6, 8), "wing": (8, 6), "tower": (8, 8), "wall": None, "inside": None}  # one row and one column of so many, but all of them at windows
if PART == "join":
    for part in PARTS:
        with bpy.data.libraries.load(str(OUT / f"{LEVEL}-{part}.blend")) as (_, to):
            to.objects = ["high-" + part]
        o = to.objects[0]
        bpy.context.scene.collection.objects.link(o)
        o.data.materials.clear()
        o.data.materials.append(baking.material("citadel-" + part, OUT / f"{LEVEL}-{part}"))
        o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
    bpy.ops.object.select_all(action="DESELECT")
    for o in bpy.context.scene.objects:
        o.select_set(o.name.startswith("high-"))
    print("TRIANGLES", sum(len(p.vertices) - 2 for o in bpy.context.selected_objects for p in o.data.polygons))
    bpy.ops.export_scene.gltf(filepath=str(OUT / f"{NAME}.glb"), use_selection=True, export_format="GLB", export_image_format="JPEG", export_image_quality=90)
    print("DONE join")
    raise SystemExit

import pieces  # noqa: E402


def thin(o, dj, di):
    """The same grid with fewer rows and columns; every value of a point goes along."""
    me, n = o.data, o["seg"] + 1
    rows = len(me.vertices) // n
    hole = np.zeros(len(me.vertices), np.float32)
    if "crease" in me.attributes:
        me.attributes["crease"].data.foreach_get("value", hole)
    hole = hole.reshape(rows, n) > .5

    def some(count, step, at):
        at = np.flatnonzero(at)
        return sorted({*range(0, count, step), count - 1, *at, *(at - 1).clip(0), *(at + 1).clip(0, count - 1)})
    cols = some(n, di, hole.sum(0) > rows * .04)
    js = some(rows, dj, hole.sum(1) > n * .012)
    pick = (np.array(js)[:, None] * n + np.array(cols)[None]).ravel()
    w = len(cols)
    print("thin", o.name, rows, "x", n, "->", len(js), "x", w, flush=True)
    new = bpy.data.meshes.new(o.name)
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    new.from_pydata(co.reshape(-1, 3)[pick].tolist(), [], [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(len(js) - 1) for i in range(w - 1)])
    new.polygons.foreach_set("use_smooth", [True] * len(new.polygons))
    new.set_sharp_from_angle(angle=math.radians(50))
    for a in me.attributes:
        if a.domain == "POINT" and a.name != "position" and a.data_type in ("FLOAT", "FLOAT_VECTOR"):
            key, k = ("vector", 3) if a.data_type == "FLOAT_VECTOR" else ("value", 1)
            v = np.empty(len(me.vertices) * k, np.float32)
            a.data.foreach_get(key, v)
            new.attributes.new(a.name, a.data_type, "POINT").data.foreach_set(key, v.reshape(-1, k)[pick].ravel())
    new.materials.append(me.materials[0])
    o.data = new
    pieces.look_out(o)


stages, _ = pieces.load(LEVEL, site=False)
baking.face_out = lambda me, name: None  # pieces.py has done it
high = list(dict.fromkeys(o for p in stages[3] if p.group == "wall" for o in p.high))  # rings, banners and posts are loose props
kind_of = lambda o: o.name.split(".")[0]  # noqa: E731
part_of = lambda o: "walls" if kind_of(o) in WALLS else "domes" if kind_of(o) in ("dome", "rim", "ring", "edge", "floor", "disc") else "small"  # noqa: E731
full = {}  # the walls with all their points
for o in high:
    if WALLS.get(kind_of(o)):
        if PART == "walls":
            full[o] = o.copy()
            bpy.context.scene.collection.objects.link(full[o])
        thin(o, *WALLS[kind_of(o)])
objects = [o for o in high if part_of(o) == PART]
print(PART, len(objects), "pieces", flush=True)
for o in bpy.context.scene.objects:  # neighbours stay: the dirt in corners comes from them
    o.hide_render = o not in high or o in objects
source = None
if PART == "walls":
    source, mats = baking.one_mesh([(full.get(x, x), Matrix()) for x in objects], "source")
o, own = baking.one_mesh([(x, Matrix()) for x in objects], "high-" + PART)
if source:
    target = bpy.data.materials.new("target")
    target.use_nodes = True
    target.node_tree.nodes.new("ShaderNodeTexImage").name = "target"
    o.data.materials.clear()
    o.data.materials.append(target)
    o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
else:
    mats = own
for x in [*objects, *full.values()]:  # joined: only its neighbours are needed from here on
    bpy.data.objects.remove(x)
for m in [m for m in bpy.data.meshes if not m.users]:
    bpy.data.meshes.remove(m)
o.name = o.data.name = "high-" + PART
o.hide_render = False
o.data.uv_layers.active = o.data.uv_layers.new(name="UVMap")
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.0004)
bpy.ops.object.mode_set(mode="OBJECT")
bpy.ops.object.select_all(action="DESELECT")
o.select_set(True)
bpy.context.view_layer.objects.active = o
b = baking.ready()
b.margin = 6
if source:
    source.hide_render = False
    source.select_set(True)
    b.use_selected_to_active, b.cage_extrusion, b.max_ray_distance = True, .05, .30
for kind in baking.KINDS:
    im = baking.picture(f"{PART}_{kind}", kind, SIZE)
    baking.show(mats, kind)
    for m in [target] if source else mats:
        m.node_tree.nodes["target"].image = im
        m.node_tree.nodes.active = m.node_tree.nodes["target"]
    baking.bake(kind)
    baking.save(im, OUT / f"{LEVEL}-{PART}_{kind}.png", kind)
o.data.materials.clear()
for a in [a.name for a in o.data.attributes if a.name in ("place", "metres", "height", "below", "grain", "tone", "up", "rust", "edge", "crease", "rim")]:
    o.data.attributes.remove(o.data.attributes[a])
bpy.data.libraries.write(str(OUT / f"{LEVEL}-{PART}.blend"), {o}, fake_user=True)
print("DONE", PART)
