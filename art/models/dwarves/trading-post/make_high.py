"""High detail Dwarf Trading Post: the solid of its approved sides with its materials baked (T480).

    blender -b --factory-startup --python-exit-code 1 -P make_high.py -- <out dir> <walls|roof|small> [pixels]
    blender -b --factory-startup --python-exit-code 1 -P make_high.py -- <out dir> join

The three parts, each with its own picture set, are separate runs; `join` writes trading-post-high.glb: metres, front -Y,
ground 0. Only the source of the detail and the model to compare with. Walls, pillars and
round things leave out points here (THIN), to keep the file small; their pictures are baked from all the points. The
wares of the yard are part of the approved sides and in it. After ../workshop/make_high.py.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "tower-dwarf")]
import baking

args = sys.argv[sys.argv.index("--") + 1:]
OUT, PART, SIZE = Path(args[0]), args[1], int(args[2]) if len(args) > 2 else 4096
OUT.mkdir(parents=True, exist_ok=True)
PARTS = ("walls", "roof", "small")
WALLS = ("wall", "arch", "pillar", "foot")
ROOF = ("roof", "outer-roof", "dome", "ball", "cap", "edge", "boards")
THIN = {"wall": .12, "arch": .06, "pillar": .10, "foot": .10, "roof": .30, "outer-roof": .22, "dome": .5, "cushion": .15, "cask": .06, "jar": .25, "post": .25, "flag": .25, "cloth": .3, "tube": .4}  # share of the triangles that stay
if PART == "join":
    for part in PARTS:
        with bpy.data.libraries.load(str(OUT / f"{part}.blend")) as (_, to):
            to.objects = ["high-" + part]
        o = to.objects[0]
        bpy.context.scene.collection.objects.link(o)
        o.data.materials.clear()
        o.data.materials.append(baking.material("trading-post-" + part, OUT / f"{part}"))
        o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
    bpy.ops.object.select_all(action="DESELECT")
    for o in bpy.context.scene.objects:
        o.select_set(o.name.startswith("high-"))
    print("TRIANGLES", sum(len(p.vertices) - 2 for o in bpy.context.selected_objects for p in o.data.polygons))
    bpy.ops.export_scene.gltf(filepath=str(OUT / "trading-post-high.glb"), use_selection=True, export_format="GLB", export_image_format="JPEG", export_image_quality=90)
    print("DONE join")
    raise SystemExit

import pieces  # noqa: E402

kind_of = lambda o: o.name.split(".")[0]  # noqa: E731
part_of = lambda o: "walls" if kind_of(o) in WALLS else "roof" if kind_of(o) in ROOF else "small"  # noqa: E731
pieces.load(site=False)
baking.face_out = lambda me, name: None  # pieces.py has done it
high = pieces.WHOLE
objects = [o for o in high if part_of(o) == PART]
print(PART, len(objects), "pieces", flush=True)
for o in bpy.context.scene.objects:  # neighbours stay: the dirt in corners comes from them
    o.hide_render = o not in high or o in objects
source, mats = baking.one_mesh([(x, Matrix()) for x in objects], "source")
for x in objects:
    if kind_of(x) in THIN:
        x.modifiers.new("one skin", "WELD").merge_threshold = .0005  # else a turned top opens at its middle
        x.modifiers.new("fewer", "DECIMATE").ratio = THIN[kind_of(x)]
o, _ = baking.one_mesh([(x, Matrix()) for x in objects], "high-" + PART)
target = bpy.data.materials.new("target")
target.use_nodes = True
target.node_tree.nodes.new("ShaderNodeTexImage").name = "target"
o.data.materials.clear()
o.data.materials.append(target)
o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
for x in objects:  # joined: only its neighbours are needed from here on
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
source.hide_render = False
source.select_set(True)
b.use_selected_to_active, b.cage_extrusion, b.max_ray_distance = True, .02, .10
for kind in baking.KINDS:
    im = baking.picture(f"{PART}_{kind}", kind, SIZE)
    baking.show(mats, kind)
    node = target.node_tree.nodes["target"]
    node.image, target.node_tree.nodes.active = im, node
    baking.bake(kind)
    baking.save(im, OUT / f"{PART}_{kind}.png", kind)
o.data.materials.clear()
for a in [a.name for a in o.data.attributes if a.name in ("place", "metres", "height", "below", "grain", "tone", "up", "rust", "edge", "crease", "rim")]:
    o.data.attributes.remove(o.data.attributes[a])
bpy.data.libraries.write(str(OUT / f"{PART}.blend"), {o}, fake_user=True)
print("DONE", PART)
