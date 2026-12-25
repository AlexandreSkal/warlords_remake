"""Show the light body with his flail, at the sizes of ../flail_views.py (T304).

blender -b -P make_set.py -- <dir with *-light.glb> <out.glb>
Only a preview: the flail hangs beside his right hand; grip, join and rig belong to step 7.
"""
import os, sys
import bpy
from mathutils import Matrix, Vector

FLAIL = 1.34 / 2.10                                                        # of the height to the horn tips
src, out = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
def load(name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, name + '-light.glb')); bpy.context.view_layer.update()
    return [x for x in bpy.data.objects if x not in old and x.type == 'MESH'][0]
body, flail = load('body'), load('flail')
z = [(body.matrix_world @ v.co).z for v in body.data.vertices]; lo, H = min(z), max(z) - min(z)
flail.matrix_world = Matrix.Translation(Vector((.06, -.44, lo + .41 * H))) @ Matrix.Scale(FLAIL * H, 4) @ flail.matrix_world      # the flail is 1 long, centred
bpy.context.view_layer.update()
tris = sum(len(q.vertices) - 2 for o in (body, flail) for q in o.data.polygons)
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_tangents=True); print('SET triangles', tris)
