"""The shard of Hand of Ice (T662), into content/effects/ice.fbx. make_effects.py imports it.
  blender -b --factory-startup --python-exit-code 1 -P scripts/blender/make_ice.py
A splinter with five uneven sides, long towards +x and drawn out to a point there. It fits a cube of 1 m; the place of each
corner in that cube (0-1) is in the texture coordinates, x and y in the first pair, z in the second, for the shader that throws it."""
import math
import os
import random

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.realpath(os.path.join(HERE, "../../../content/effects/ice.fbx"))
bpy.ops.wm.read_factory_settings(use_empty=True)
random.seed(3)
SIDES = 5
turns = [(i + random.uniform(-0.22, 0.22)) / SIDES * math.tau for i in range(SIDES)]
wide = [random.uniform(0.75, 1.0) for _ in range(SIDES)]
verts, faces = [(-0.49, 0.01, -0.01)], []
for x, r in ((-0.33, 0.085), (0.02, 0.125), (0.27, 0.07)):
    verts += [(x + random.uniform(-0.05, 0.05), math.cos(t) * r * w, math.sin(t) * r * w) for t, w in zip(turns, wide)]
verts.append((0.49, 0.0, 0.0))
last = len(verts) - 1
for i in range(SIDES):
    j = (i + 1) % SIDES
    faces.append((0, 1 + j, 1 + i))
    for ring in range(2):
        a, b = 1 + ring * SIDES, 1 + (ring + 1) * SIDES
        faces += [(a + i, a + j, b + j), (a + i, b + j, b + i)]
    faces.append((1 + 2 * SIDES + i, 1 + 2 * SIDES + j, last))
me = bpy.data.meshes.new("SM_FxIce")
me.from_pydata(verts, [], faces)
xy, zw = me.uv_layers.new(name="XY"), me.uv_layers.new(name="ZW")
for loop in me.loops:
    x, y, z = me.vertices[loop.vertex_index].co
    xy.data[loop.index].uv = (x + 0.5, y + 0.5)
    zw.data[loop.index].uv = (z + 0.5, 0.5)
ob = bpy.data.objects.new("SM_FxIce", me)
bpy.context.scene.collection.objects.link(ob)
ob.select_set(True)
bpy.ops.export_scene.fbx(filepath=OUT, use_selection=True, object_types={"MESH"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_NONE",
                         mesh_smooth_type="FACE", path_mode="STRIP", bake_anim=False)
print("INFO ice", len(me.polygons), "faces")
