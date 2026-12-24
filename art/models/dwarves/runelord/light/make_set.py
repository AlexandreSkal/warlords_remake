"""Show the body with his staff, its length read from concept/option-a v001 (T211).

blender -b -P make_set.py -- <body.glb> <staff.glb> <out.glb>
Only a preview: the staff stands beside him; the grip, the join and the rig belong to step 7.
"""
import sys
import bpy
from mathutils import Matrix, Vector

STAFF = 1.23                                                               # of the body height
body_path, staff_path, out = sys.argv[sys.argv.index('--') + 1:][:3]
bpy.ops.wm.read_factory_settings(use_empty=True)
def load(path):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path); bpy.context.view_layer.update()
    return [x for x in bpy.data.objects if x not in old and x.type == 'MESH'][0]
body, staff = load(body_path), load(staff_path)
z = [(body.matrix_world @ v.co).z for v in body.data.vertices]; lo, H = min(z), max(z) - min(z)
staff.matrix_world = Matrix.Translation(Vector((0, -.70, lo + STAFF * H / 2))) @ Matrix.Scale(STAFF * H, 4) @ staff.matrix_world      # the staff is 1 long, centred
bpy.context.view_layer.update()
tris = sum(len(q.vertices) - 2 for o in (body, staff) for q in o.data.polygons)
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_tangents=True); print('SET triangles', tris)
