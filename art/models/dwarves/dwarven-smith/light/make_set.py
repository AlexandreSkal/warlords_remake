"""Show the light body with cap, two hammers and tongs at the sizes of concept/option-a v002 (T206).

blender -b -P make_set.py -- <dir with *-light.glb> <out.glb>
Only a preview: the pieces are not joined or rigged; the final fit belongs to step 7.
The hammers stand under the hands, the tongs hang from the back of the belt, and the
hair is pressed inside the cap (in this set only, body-light.glb keeps its head).
"""
import math, os, sys
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
def load(name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, name + '-light.glb'))
    return [x for x in bpy.data.objects if x not in old and x.type == 'MESH'][0]
def put(o, m): o.parent = None; o.rotation_mode = 'QUATERNION'; o.matrix_world = m
body = load('body'); bpy.context.view_layer.update()
pts = [body.matrix_world @ v.co for v in body.data.vertices]; lo = min(p.z for p in pts); H = max(p.z for p in pts) - lo
head = [p for p in pts if lo + .925 * H < p.z < lo + .965 * H and abs(p.y) < .2]
cx, cy = ((min(p[i] for p in head) + max(p[i] for p in head)) / 2 for i in (0, 1)); wide = max(p.y for p in head) - min(p.y for p in head); deep = max(p.x for p in head) - min(p.x for p in head)
print('head', 'wide', round(wide, 3), 'deep', round(deep, 3), 'centre', round(cx, 3), round(cy, 3))
S = .176                                                                   # cap: its leather is 0.945 wide and 0.96 deep before scaling
cap = load('cap'); m = Matrix.Translation((cx - .004, cy, lo + .981 * H)) @ Matrix.Rotation(math.radians(-7), 4, 'Y') @ Matrix.Diagonal((S, S, S * .88, 1)); put(cap, m)
tree = BVHTree.FromPolygons([v.co for v in cap.data.vertices], [tuple(p.vertices) for p in cap.data.polygons]); inv = m.inverted() @ body.matrix_world; back = inv.inverted(); moved = 0
for v in body.data.vertices:
    p = inv @ v.co
    if p.z < -.27: continue
    d = p - Vector((0, 0, -.30)); far = Vector((0, 0, -.30)) + d.normalized() * 3
    h = tree.ray_cast(far, -d.normalized())[0]
    if h and d.length > (r := (h - Vector((0, 0, -.30))).length) * .93: v.co = back @ (Vector((0, 0, -.30)) + d.normalized() * r * .93); moved += 1
print('hair vertices pressed inside', moved)
size = .27 * H
for s in (-1, 1): put(load('hammer'), Matrix.Translation((0, s * .43, lo + .5 * size)) @ Matrix.Scale(size, 4))
skin = BVHTree.FromPolygons(pts, [tuple(p.vertices) for p in body.data.polygons]); t = .27 * H
belt = min(skin.ray_cast(Vector((-2, y, lo + z * H)), Vector((1, 0, 0)))[0].x for z in (.57, .58, .59) for y in (-.03, 0, .03))
put(load('tongs'), Matrix.Translation((belt - .032 * t, 0, lo + .58 * H - .35 * t)) @ Matrix.Rotation(math.radians(180), 4, 'Z') @ Matrix.Scale(t, 4))
bpy.context.view_layer.update()
tris = sum(len(q.vertices) - 2 for o in bpy.data.objects if o.type == 'MESH' for q in o.data.polygons)
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_tangents=True); print('SET triangles', tris)
