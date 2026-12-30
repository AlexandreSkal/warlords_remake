"""The rock the RuneLord tears out of the ground (T640), into content/effects/rock.fbx.
make_effects.py imports it.
  blender -b --factory-startup --python-exit-code 1 -P scripts/blender/make_rocks.py
A ball cut by planes, so that it has broad broken faces. It fits a cube of 1 m; the place
of each corner in that cube (0-1) is in the texture coordinates, x and y in the first
pair, z in the second, for the shader that throws and turns it."""
import os
import random

import bmesh
import bpy
from mathutils import Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.realpath(os.path.join(HERE, "../../../content/effects/rock.fbx"))
bpy.ops.wm.read_factory_settings(use_empty=True)
random.seed(5)
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.5)
cuts = [Vector((0, s, 0.12)).normalized() for s in (1, -1)] + [Vector([random.gauss(0, 1) for _ in range(3)]).normalized() for _ in range(10)]
for i, n in enumerate(cuts):
    deep = 0.31 if i < 2 else random.uniform(0.27, 0.42)
    for v in bm.verts:
        over = v.co.dot(n) - deep
        if over > 0:
            v.co -= n * over
bmesh.ops.dissolve_limit(bm, angle_limit=0.16, verts=bm.verts, edges=bm.edges)
bmesh.ops.triangulate(bm, faces=bm.faces)
for v in bm.verts:
    v.co += v.co.normalized() * (noise.noise(v.co * 5.0) * 0.022)
me = bpy.data.meshes.new("SM_FxRock")
bm.to_mesh(me)
most = max(max(abs(c) for c in v.co) for v in me.vertices)
for v in me.vertices:
    v.co *= 0.49 / most
xy, zw = me.uv_layers.new(name="XY"), me.uv_layers.new(name="ZW")
for loop in me.loops:
    x, y, z = me.vertices[loop.vertex_index].co
    xy.data[loop.index].uv = (x + 0.5, y + 0.5)
    zw.data[loop.index].uv = (z + 0.5, 0.5)
ob = bpy.data.objects.new("SM_FxRock", me)
bpy.context.scene.collection.objects.link(ob)
ob.select_set(True)
bpy.ops.export_scene.fbx(filepath=OUT, use_selection=True, object_types={"MESH"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_NONE",
                         mesh_smooth_type="FACE", path_mode="STRIP", bake_anim=False)
print("INFO rock", len(me.polygons), "faces")
