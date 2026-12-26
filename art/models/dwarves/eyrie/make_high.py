"""High detail Dwarf Eyrie at one level: the solid of its approved sides (T451).

    blender -b --factory-startup --python-exit-code 1 -P make_high.py -- <out dir> <level 1..3> [pixels]

Writes eyrie-high.glb or eyrie-level-N-high.glb: metres, front -Y, ground 0. Only the source of the detail and the model to
compare with. Rock, stones and eggs lose points; their pictures are baked from all of them. Every straw and root of the
solid is there, with three sides and fewer points, and carries its colour on its points (no picture). See ../foundry/make_high.py.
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
import pieces

args = sys.argv[sys.argv.index("--") + 1:]
OUT, LEVEL, SIZE = Path(args[0]), int(args[1]), int(args[2]) if len(args) > 2 else 4096
OUT.mkdir(parents=True, exist_ok=True)
NAME = "eyrie-high" if LEVEL == 1 else f"eyrie-level-{LEVEL}-high"
KEEP = {"crag": .36, "teeth": .30, "point": .30, "hood": .30, "ledge": .30, "stone": .07, "block": .30, "egg": .20, "ring": .10, "bottom": .15}  # share of the points
STRANDS = {"straw": (26, 4, (0, 4, 9, 14, 20, 25)), "roots": (22, 6, (0, 2, 4, 6, 9, 12, 15, 18, 21))}  # points, sides, points that stay

pieces.TINTS.clear()
ST = pieces.concept(3, level=LEVEL)
whole = pieces.solids(ST, "rock", "stones", "nests")
scene = bpy.context.scene


def strands(o, points, sides, pick):
    """The same strands with three sides; where the straw is gone there is none."""
    co, me = pieces.points(o).reshape(-1, points, sides, 3), o.data
    col = np.empty(len(me.vertices) * 4, np.float32)
    me.color_attributes["col"].data.foreach_get("color", col)
    col = col.reshape(-1, points, sides, 4)[:, pick, :1].repeat(3, 2)
    corner = np.empty(len(me.polygons), np.int32)
    first = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", first)
    corner = first.reshape(-1, 4)[:, 0] // sides
    there = np.zeros(co.shape[0] * points, bool)
    there[corner] = True
    there = there.reshape(-1, points)
    mid = co.mean(2)[:, pick]
    a, b = co[:, pick, 0] - mid, co[:, pick, sides // 4 if sides == 4 else 1] - mid
    if sides == 6:  # a quarter turn from a, out of a sixth
        b = (b - a * .5) / math.sin(math.pi / 3)
    turn = np.arange(3) * math.tau / 3
    v = mid[:, :, None] + 1.1 * (a[:, :, None] * np.cos(turn)[:, None] + b[:, :, None] * np.sin(turn)[:, None])
    m, n = len(co), len(pick)
    ok = np.stack([there[:, i:j].all(1) for i, j in zip(pick, pick[1:])], 1)
    i, j = np.nonzero(ok)
    base = ((i * n + j) * 3)[:, None]
    s, t = np.arange(3)[None], (np.arange(3)[None] + 1) % 3
    f = np.stack([base + s, base + t, base + 3 + t, base + 3 + s], -1).reshape(-1, 4)
    used, f = np.unique(f, return_inverse=True)
    new = bpy.data.meshes.new("strands")
    new.from_pydata(v.reshape(-1, 3)[used].tolist(), [], f.reshape(-1, 4).tolist())
    new.polygons.foreach_set("use_smooth", [True] * len(new.polygons))
    c = new.color_attributes.new("Color", "BYTE_COLOR", "POINT")
    c.data.foreach_set("color", col.reshape(-1, 4)[used].ravel())
    new.color_attributes.active_color = c
    q = bpy.data.objects.new("high-" + o.name, new)
    scene.collection.objects.link(q)
    return q


def fewer(o, share):
    q = o.copy()
    scene.collection.objects.link(q)
    k = q.modifiers.new("fewer", "DECIMATE")
    k.ratio = share
    me = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    q.modifiers.clear()
    q.data = me
    return q


plain = bpy.data.materials.new("eyrie-strands")
plain.use_nodes = True
b = next(n for n in plain.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
c = plain.node_tree.nodes.new("ShaderNodeVertexColor")
c.layer_name = "Color"
plain.node_tree.links.new(c.outputs[0], b.inputs["Base Color"])
b.inputs["Roughness"].default_value = .72
threads = []
for o in whole:
    kind = o.name.split("-")[-1].split(".")[0]
    if kind in STRANDS:
        q = strands(o, *STRANDS[kind])
        q.data.materials.append(plain)
        threads.append(q)
print("strands", sum(len(q.data.polygons) * 2 for q in threads), flush=True)
rocks = [o for o in whole if o.name.split("-")[-1].split(".")[0] not in STRANDS]
share = lambda o: next(v for k, v in KEEP.items() if k in o.name)  # noqa: E731
light = [fewer(o, share(o)) for o in rocks]
bpy.ops.object.select_all(action="DESELECT")
for q in light:
    q.select_set(True)
bpy.context.view_layer.objects.active = light[0]
bpy.ops.object.join()
o = bpy.context.object
o.name = "high-rock"
source, mats = baking.one_mesh([(x, Matrix()) for x in rocks], "source")
for x in whole:
    bpy.data.objects.remove(x)
for me in [m for m in bpy.data.meshes if not m.users]:
    bpy.data.meshes.remove(me)
target = bpy.data.materials.new("target")
target.use_nodes = True
node = target.node_tree.nodes.new("ShaderNodeTexImage")
target.node_tree.nodes.active = node
o.data.materials.clear()
o.data.materials.append(target)
o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
for a in [a.name for a in o.data.color_attributes]:
    o.data.color_attributes.remove(o.data.color_attributes[a])
o.data.uv_layers.active = o.data.uv_layers.new(name="UVMap")
bpy.ops.object.select_all(action="DESELECT")
o.select_set(True)
bpy.context.view_layer.objects.active = o
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.0004)
bpy.ops.object.mode_set(mode="OBJECT")
source.select_set(True)
b = baking.ready()
b.margin, b.use_selected_to_active, b.cage_extrusion, b.max_ray_distance = 6, True, .03, .10
for kind in baking.KINDS:
    node.image = baking.picture(kind, kind, SIZE)
    baking.show(mats, kind)
    baking.bake(kind)
    baking.save(node.image, OUT / f"{NAME}_{kind}.png", kind)
bpy.data.objects.remove(source)
o.data.materials.clear()
o.data.materials.append(baking.material("eyrie-rock", OUT / NAME))
bpy.ops.object.select_all(action="DESELECT")
for q in [o, *threads]:
    q.select_set(True)
print("TRIANGLES", NAME, sum(len(p.vertices) - 2 for q in bpy.context.selected_objects for p in q.data.polygons))
bpy.ops.export_scene.gltf(filepath=str(OUT / f"{NAME}.glb"), use_selection=True, export_format="GLB", export_image_format="JPEG", export_image_quality=90)
print("DONE", (OUT / f"{NAME}.glb").stat().st_size >> 20, "MB")
