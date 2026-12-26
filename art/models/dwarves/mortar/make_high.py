"""High detail Dwarf Mortar: the solid of its approved sides with its materials baked (T479).

    blender -b --factory-startup --python-exit-code 1 -P make_high.py -- <out dir> <barrel|frame> [pixels]
    blender -b --factory-startup --python-exit-code 1 -P make_high.py -- <out dir> join

The two parts, each with its own picture set, are separate runs; `join` writes mortar-high.glb: metres, front -Y,
ground 0. Only the source of the detail and the model to compare with. Large shapes lose half of their triangles, to
keep the file small; their pictures are baked from all of them. After ../workshop/make_high.py.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "tower-dwarf")]
import baking
import pieces

args = sys.argv[sys.argv.index("--") + 1:]
OUT, PART, SIZE = Path(args[0]), args[1], int(args[2]) if len(args) > 2 else 4096
OUT.mkdir(parents=True, exist_ok=True)
PARTS = ("barrel", "frame")
BARREL = ("barrel", "bowl", "band", "mantle", "hoop", "rivets", "mouth", "spikes")
if PART == "join":
    for part in PARTS:
        with bpy.data.libraries.load(str(OUT / f"{part}.blend")) as (_, to):
            to.objects = ["high-" + part]
        o = to.objects[0]
        bpy.context.scene.collection.objects.link(o)
        o.data.materials.clear()
        m = baking.material("mortar-" + part, OUT / part)
        o.data.materials.append(pieces.glowing(m, OUT / f"{part}_glow.png") if part == "frame" else m)
        o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
    bpy.ops.object.select_all(action="DESELECT")
    for o in bpy.context.scene.objects:
        o.select_set(o.name.startswith("high-"))
    print("TRIANGLES", sum(len(p.vertices) - 2 for o in bpy.context.selected_objects for p in o.data.polygons))
    bpy.ops.export_scene.gltf(filepath=str(OUT / "mortar-high.glb"), use_selection=True, export_format="GLB", export_image_format="JPEG", export_image_quality=90)
    print("DONE join")
    raise SystemExit

pieces.load(site=False)
baking.face_out = lambda me, name: None  # pieces.py has done it
high = list(pieces.WHOLE)
objects = [o for o in high if (o["part"] in BARREL) == (PART == "barrel")]
full = {}
for o in objects:
    full[o] = o.copy()
    bpy.context.scene.collection.objects.link(full[o])
    if len(o.data.vertices) > 12000:
        o.modifiers.new("fewer", "DECIMATE").ratio = .5
print(PART, len(objects), "pieces", flush=True)
for o in bpy.context.scene.objects:  # neighbours stay: the dirt in corners comes from them
    o.hide_render = o not in high or o in objects
source, mats = baking.one_mesh([(full[x], Matrix()) for x in objects], "source")
o, _ = baking.one_mesh([(x, Matrix()) for x in objects], "high-" + PART)
target = bpy.data.materials.new("target")
target.use_nodes = True
node = target.node_tree.nodes.new("ShaderNodeTexImage")
target.node_tree.nodes.active = node
o.data.materials.clear()
o.data.materials.append(target)
o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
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
source.hide_render = False
source.select_set(True)
b.margin, b.use_selected_to_active, b.cage_extrusion, b.max_ray_distance = 6, True, .01, .05
for kind in baking.KINDS:
    im = node.image = baking.picture(f"{PART}_{kind}", kind, SIZE)
    baking.show(mats, kind)
    baking.bake(kind)
    baking.save(im, OUT / f"{PART}_{kind}.png", kind)
if PART == "frame":
    pieces.bake_glow(baking, mats, OUT / "frame_glow.png", SIZE // 4, [node])
o.data.materials.clear()
for a in [a.name for a in o.data.attributes if a.name in ("place", "metres", "height", "below", "grain", "tone", "up", "rust", "edge", "crease", "rim")]:
    o.data.attributes.remove(o.data.attributes[a])
bpy.data.libraries.write(str(OUT / f"{PART}.blend"), {o}, fake_user=True)
print("DONE", PART)
