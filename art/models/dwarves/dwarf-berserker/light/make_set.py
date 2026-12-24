"""Show the light body with helmet and both forearm blades, sizes read from concept/character v002 (T227).

blender -b -P make_set.py -- <dir with *-light.glb> <out.glb>
Only a preview: the pieces are not joined or rigged; the final fit belongs to step 7.
The blade hangs along the forearm (spikes up in the T-pose, edge down); the right one is mirrored.
The bracer is pressed into the hollow of the blade in this set only; body-light.glb keeps its shape.
"""
import math, os, sys
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
H, LOW = .956, -.478                                                        # body height with the head, and its soles, on model/body v001
HELM, RIM, HELM_X = .258, .838, -.009                                       # helmet: length and height of its rim over the body height, middle front to back
BLADE, START, LIFT, WIDE = .40, .272, .045, 1.45                            # blade: length over the body height, where it starts on the arm, lift over its middle, wider so that the bracer fits
bpy.ops.wm.read_factory_settings(use_empty=True)
def load(name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, name + '-light.glb'))
    o = [x for x in bpy.data.objects if x not in old and x.type == 'MESH'][0]; o.data.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix(); return o
body, helm, blade = (load(n) for n in ('body', 'helmet', 'blade'))
s = HELM * H; helm.data.transform(Matrix.Translation((HELM_X, 0, LOW + RIM * H + s / 2)) @ Matrix.Scale(s, 4))
arm = [v.co for v in body.data.vertices if .34 < v.co.y < .44]; ax, az = ((min(p[i] for p in arm) + max(p[i] for p in arm)) / 2 for i in (0, 2)); print('forearm', round(ax, 3), round(az, 3), 'half', round((max(p.x for p in arm) - min(p.x for p in arm)) / 2, 3))
s = BLADE * H; blade.data.transform(Matrix.Translation((ax, START * H + s / 2, az + LIFT)) @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Diagonal((s * WIDE, s, s, 1)))
shell = BVHTree.FromPolygons([v.co for v in blade.data.vertices], [tuple(q.vertices) for q in blade.data.polygons]); moved = 0
def wall(y, z, way): h = shell.ray_cast(Vector((ax, y, z)), Vector(way))[3]; return h
for v in body.data.vertices:                                               # bracer inside the guard (in this set only)
    y = abs(v.co.y)
    if not START * H < y < START * H + .40 * s: continue
    old = v.co.copy(); top = wall(y, az, (0, 0, 1))
    if top and v.co.z > az + top - .002: v.co.z = az + top - .002
    side = wall(y, v.co.z, (1 if v.co.x > ax else -1, 0, 0))
    if side and abs(v.co.x - ax) > side - .002: v.co.x = ax + (side - .002) * (1 if v.co.x > ax else -1)
    moved += v.co != old
print('forearm vertices pressed inside', moved)
right = blade.copy(); right.data = blade.data.copy(); right.name = 'blade_right'; bpy.context.scene.collection.objects.link(right)
right.data.transform(Matrix.Diagonal((1, -1, 1, 1))); right.data.flip_normals()
tris = sum(len(q.vertices) - 2 for o in (body, helm, blade, right) for q in o.data.polygons)
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_tangents=True); print('SET triangles', tris)
