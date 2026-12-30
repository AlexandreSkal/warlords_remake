"""The skull of Tripo set straight: face +X, chin at height 0, the pole at the origin, 1 = its height without horns (T676).    -- <skull-dec.glb> <out.glb> [yaw]"""
import math, sys
import bpy
import numpy as np
from mathutils import Matrix
src, out, *yaw = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src); o = next(x for x in bpy.data.objects if x.type == 'MESH'); m = o.matrix_world.copy(); o.parent = None; o.matrix_world = Matrix()
o.data.transform(Matrix.Rotation(math.radians(float(yaw[0]) if yaw else 0), 4, 'Z') @ m); c = np.array([v.co for v in o.data.vertices]); jaw = c[c[:, 2] < -.30]; print('SKULL jaw y', jaw[:, 1].min().round(3), jaw[:, 1].max().round(3), 'x', jaw[:, 0].min().round(3), jaw[:, 0].max().round(3))
o.data.transform(Matrix.Scale(1 / .6, 4) @ Matrix.Translation((.16, .15, .5)))              # the pole goes up behind the jaw; the teeth are .15 beside the middle of the box
[bpy.data.objects.remove(x) for x in list(bpy.data.objects) if x != o]; bpy.ops.export_scene.gltf(filepath=out, export_format='GLB')
