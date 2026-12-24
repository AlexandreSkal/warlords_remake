"""Show the light body with satchel and rope on the belt, sizes read from concept/character v002 (T166).

blender -b -P make_set.py -- <dir with *-light.glb> <out.glb>
Only a preview: the pieces are not joined or rigged; the final fit belongs to step 7.
"""
import math, os, sys
import bpy
from mathutils import Matrix, Vector

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
def load(name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, name + '-light.glb'))
    return [x for x in bpy.data.objects if x not in old and x.type == 'MESH'][0]
body = load('body'); bpy.context.view_layer.update()
pts = [body.matrix_world @ v.co for v in body.data.vertices]; lo = min(p.z for p in pts); H = max(p.z for p in pts) - lo
belt = [p for p in pts if lo + .50 * H < p.z < lo + .57 * H and abs(p.y) < .25]
cx = (min(p.x for p in belt) + max(p.x for p in belt)) / 2
def hang(name, height, angle, top, lean):
    """Back of the piece on the belt line, seen from above at this angle (0 = front, + = its left)."""
    o = load(name); a = math.radians(angle); d = Vector((math.cos(a), math.sin(a), 0)); s = height * H
    reach = max((p - Vector((cx, 0, 0))).dot(d) for p in belt if abs((p - Vector((cx, 0, 0))).cross(d).z) < .05)
    back = min(v.co.x for v in o.data.vertices); up = max(v.co.z for v in o.data.vertices)
    m = Matrix.Translation(Vector((cx, 0, lo + top * H)) + d * (reach - .012)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.radians(lean), 4, 'Y')
    o.rotation_mode = 'QUATERNION'; o.matrix_world = m @ Matrix.Scale(s, 4) @ Matrix.Translation((-back, 0, -up))
hang('satchel', .20, -50, .572, -6); hang('rope', .235, 52, .572, -6)
bpy.context.view_layer.update()
tris = sum(len(q.vertices) - 2 for o in bpy.data.objects if o.type == 'MESH' for q in o.data.polygons)
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_tangents=True); print('SET triangles', tris)
