"""Show the light body with his pick hammer, its length read from concept/option-a v001 (T297).

blender -b -P make_set.py -- <dir with *-light.glb> <out.glb>
Only a preview: the hammer stands beside his right hand, as high as he will hold it; the grip,
the join and the rig belong to step 7.
"""
import os, sys
import bpy
from mathutils import Matrix, Vector

HAMMER = .26                                                               # of the body height: about 44 cm for a man of 1.70 m
src, out = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
def load(name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, name + '-light.glb')); bpy.context.view_layer.update()
    return [x for x in bpy.data.objects if x not in old and x.type == 'MESH'][0]
body, hammer = load('body'), load('hammer')
z = [(body.matrix_world @ v.co).z for v in body.data.vertices]; lo, H = min(z), max(z) - min(z)
hammer.matrix_world = Matrix.Translation(Vector((.02, -.40, lo + .54 * H))) @ Matrix.Scale(HAMMER * H, 4) @ hammer.matrix_world      # the hammer is 1 long, centred
bpy.context.view_layer.update()
tris = sum(len(q.vertices) - 2 for o in (body, hammer) for q in o.data.polygons)
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_tangents=True); print('SET triangles', tris)
