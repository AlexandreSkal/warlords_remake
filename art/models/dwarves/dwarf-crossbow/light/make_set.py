"""Show the light body with hat, quiver and crossbow, sizes read from concept/character v003 and option-b (T203).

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
def place(name, size, at, turn=0, tilt=0, lean=0):
    """Centre of the piece at a point; size times the piece's own length of 1. Tilt is across the back, lean front to back."""
    o = load(name); o.rotation_mode = 'QUATERNION'; r = lambda a, k: Matrix.Rotation(math.radians(a), 4, k)
    o.matrix_world = Matrix.Translation(at) @ r(tilt, 'X') @ r(lean, 'Y') @ r(turn, 'Z') @ Matrix.Scale(size, 4); return o
skull = [p for p in pts if p.z > lo + .93 * H]; hx = (min(p.x for p in skull) + max(p.x for p in skull)) / 2; hy = sum(p.y for p in skull) / len(skull)
place('helmet', .36 * H, (hx, hy, lo + .962 * H), lean=-6)
back = min(p.x for p in pts if abs(p.y - .10 * H) < .06 * H and lo + .60 * H < p.z < lo + .82 * H)
place('quiver', .44 * H, (back - .155 * .44 * H, .115 * H, lo + .77 * H), 180, -25)
place('crossbow', .46 * H, (0, -.40, lo + .23 * H))
bpy.context.view_layer.update()
tris = sum(len(q.vertices) - 2 for o in bpy.data.objects if o.type == 'MESH' for q in o.data.polygons)
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_tangents=True); print('SET triangles', tris)
