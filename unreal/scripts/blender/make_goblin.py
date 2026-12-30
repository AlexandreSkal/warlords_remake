"""The goblin the Gobshooter shoots (T675), into content/effects: goblin.fbx and goblin-color.png.
make_effects.py imports them.
  blender -b --factory-startup --python-exit-code 1 -P scripts/blender/make_goblin.py -- <gobshooter.blend of orcs/gobshooter rig/body> [look.png]
The goblin of the machine himself, in the pose FLY of art/models/orcs/gobshooter/rig/gob.py: flat on his belly, arms and
legs spread, face to -Y. The middle of his body is the origin, 1 m is 1 m. First texture coordinates: his picture, cut out
of that of the machine. Second and third: the place of each corner in a cube of 2 m (0-1), x and y, then z, for the
shader that throws and turns him (fx_thrown_place.ush)."""
import os
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.realpath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/effects")
sys.path[:0] = [os.path.join(ROOT, "art/models/orcs/gobshooter/rig")]
from gob import FLY  # noqa: E402
from machine import PARTS  # noqa: E402
from mathutils import Matrix  # noqa: E402
from state import Machine  # noqa: E402

WANT, CUBE, PICTURE = 1500, 2.0, 1024
source, *look = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=source)
rig, body = bpy.data.objects["Armature"], bpy.data.objects["Gobshooter"]
Machine(rig, body).set(dict(gob=FLY, hop=Matrix()))
bpy.context.view_layer.update()
part = np.array([d.value for d in body.data.attributes["part"].data])
posed = bpy.data.meshes.new_from_object(body.evaluated_get(bpy.context.evaluated_depsgraph_get()))
paint = next(n.image for n in body.data.materials[0].node_tree.nodes if n.type == "TEX_IMAGE" and "color" in n.image.name)
ob = bpy.data.objects.new("SM_FxGoblin", posed)
bpy.context.scene.collection.objects.link(ob)
import bmesh  # noqa: E402
bm = bmesh.new()
bm.from_mesh(posed)
bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[v for v in bm.verts if part[v.index] != PARTS.index("goblin")], context="VERTS")
bm.to_mesh(posed)
bm.free()
for a in ("custom_normal",):
    if a in posed.attributes:
        posed.attributes.remove(posed.attributes[a])
for p in posed.polygons:
    p.use_smooth = True
bpy.context.view_layer.objects.active = ob
for o in bpy.context.selected_objects:
    o.select_set(False)
ob.select_set(True)
m = ob.modifiers.new("d", "DECIMATE")
m.ratio = WANT / sum(len(p.vertices) - 2 for p in posed.polygons)
bpy.ops.object.modifier_apply(modifier="d")
me = ob.data
co = np.array([v.co for v in me.vertices])
middle = (co.min(0) + co.max(0)) / 2
middle[2] = np.median(co[:, 2])
co -= middle
assert np.abs(co).max() < CUBE / 2, "he does not fit the cube"
me.vertices.foreach_set("co", co.ravel())

# his part of the picture
uv = np.array([d.uv for d in me.uv_layers[0].data])
low, high = uv.min(0), uv.max(0)
wide = (high - low).max()
W, H = paint.size
px = np.array(paint.pixels[:], dtype=np.float32).reshape(H, W, 4)
x0, y0, n = int(low[0] * W), int(low[1] * H), int(np.ceil(wide * W))
print("INFO picture", low.round(3), high.round(3), n, "px of", W)
cut = np.zeros((n, n, 4), np.float32)
piece = px[y0:y0 + n, x0:x0 + n]
cut[:piece.shape[0], :piece.shape[1]] = piece
cut[..., 3] = 1
im = bpy.data.images.new("goblin", n, n)
im.pixels.foreach_set(cut.ravel())
im.scale(PICTURE, PICTURE)
im.filepath_raw = os.path.join(OUT, "goblin-color.png")
im.file_format = "PNG"
im.save()
uv = (uv - np.array([x0 / W, y0 / H])) * np.array([W / n, H / n])
while me.uv_layers:
    me.uv_layers.remove(me.uv_layers[0])
own, xy, zw = (me.uv_layers.new(name=k) for k in ("UVMap", "XY", "ZW"))
own.data.foreach_set("uv", uv.ravel().astype(np.float32))
for loop in me.loops:
    x, y, z = co[loop.vertex_index] / CUBE + 0.5
    xy.data[loop.index].uv = (x, y)
    zw.data[loop.index].uv = (z, 0.5)
me.materials.clear()
for a in list(me.attributes):
    if a.name in ("part", "cord", "cloth"):
        me.attributes.remove(a)
ob.vertex_groups.clear()
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "goblin.fbx"), use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                         apply_scale_options="FBX_SCALE_NONE", mesh_smooth_type="FACE", path_mode="STRIP", bake_anim=False)
print("INFO goblin", len(me.polygons), "faces, from", co.min(0).round(3), "to", co.max(0).round(3), "m")
