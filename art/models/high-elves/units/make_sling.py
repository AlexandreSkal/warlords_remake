"""Lay the strap of the Mystic's satchel round his body (T703).

blender -b --factory-startup --python-exit-code 1 -P make_sling.py -- <body-light.glb> <satchel-light.glb> <height of the body> <out dir>

The satchel comes with its strap as a stiff loop above it. This cuts the loop off (satchel-light.glb is the bag alone) and writes
strap-light.glb: a band pulled tight from his left hip over the right shoulder, in metres on the body as it stands in kit/join.py.
"""
import math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../pipeline/tools'))
import join_unit as ju

body, bag, height, out = sys.argv[sys.argv.index('--') + 1:]
HIP, SHOULDER, AHEAD = Vector((.235, .005, 1.075)), Vector((-.135, .040, 1.560)), 0       # the two ends of the loop
TOP, WIDE, THICK, N = .385, .044, .009, 18                                                   # height in the bag piece where the strap begins; the band; its segments
bpy.ops.wm.read_factory_settings(use_empty=True)


def load(path):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path); new = [x for x in bpy.data.objects if x not in old]; o = next(x for x in new if x.type == 'MESH')
    m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world = Matrix(); ju.weld(o); return o


def save(o, name):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.export_scene.gltf(filepath=os.path.join(out, name + '-light.glb'), use_selection=True, export_format='GLB', export_tangents=True)


b = load(body); p = ju.points(b); b.data.transform(Matrix.Scale(float(height) / np.ptp(p[:, 2]), 4) @ ju.rot(-90, 'Z') @ Matrix.Translation((0, 0, -p[:, 2].min())))
tree = BVHTree.FromPolygons([v.co for v in b.data.vertices], [tuple(f.vertices) for f in b.data.polygons]); s = load(bag)
bm = bmesh.new(); bm.from_mesh(s.data); uv = bm.loops.layers.uv.active; loop = [f for f in bm.faces if min(v.co.z for v in f.verts) > TOP]
look = max(loop, key=lambda f: f.calc_area()); mark = sum((l[uv].uv for l in look.loops), Vector((0, 0))) / len(look.loops)
bmesh.ops.delete(bm, geom=loop, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(s.data); bm.free(); print('BAG', ju.count(s), 'triangles', ju.points(s).min(0).round(3), ju.points(s).max(0).round(3)); save(s, 'satchel')

mid, u, y = (HIP + SHOULDER) / 2, (SHOULDER - HIP).normalized(), Vector((0, 1, 0)); side = u.cross(y).normalized(); hits = []
for i in range(120):                                                             # the outline of the body in the plane of the loop
    d = u * math.cos(2 * math.pi * i / 120) + y * math.sin(2 * math.pi * i / 120)
    for w in (-WIDE / 2, 0, WIDE / 2):
        h = tree.ray_cast(mid + side * w + d * .6, -d)[0]
        if h: q = h - mid; hits.append((q.dot(u), q.dot(y)))
hits = sorted(set(hits)); hull = []                                              # a strap under tension: the convex line round it
for pts in (hits, hits[::-1]):
    part = []
    for q in pts:
        while len(part) > 1 and (part[-1][0] - part[-2][0]) * (q[1] - part[-2][1]) - (part[-1][1] - part[-2][1]) * (q[0] - part[-2][0]) <= 0: part.pop()
        part.append(q)
    hull += part[:-1]
hull = np.array(hull + hull[:1]); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(hull, axis=0), axis=1))]; at = np.stack([np.interp(np.linspace(0, t[-1], N + 1)[:-1], t, hull[:, k]) for k in (0, 1)], 1)
bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); rows = []
for i in range(N):
    d = at[(i + 1) % N] - at[i - 1]; n = Vector((d[1], -d[0])).normalized(); c = mid + u * float(at[i][0]) + y * float(at[i][1]); n = u * n.x + y * n.y
    rows.append([bm.verts.new(c + n * h + side * w) for h, w in ((-.004, -WIDE / 2), (THICK, -WIDE / 2 + .004), (THICK, WIDE / 2 - .004), (-.004, WIDE / 2))])
for i in range(N):
    for k in range(3): bm.faces.new((rows[i][k], rows[i][k + 1], rows[(i + 1) % N][k + 1], rows[(i + 1) % N][k]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
if sum((f.calc_center_median() - mid).dot(f.normal) for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
for f in bm.faces:
    f.smooth = True
    for j, l in enumerate(f.loops): l[uv].uv = mark + Vector((.004 * math.cos(j * 1.57), .004 * math.sin(j * 1.57)))
me = bpy.data.meshes.new('strap'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('strap', me); bpy.context.scene.collection.objects.link(o); me.materials.append(s.data.materials[0]); save(o, 'strap')
print('STRAP', ju.count(o), 'triangles', round(float(t[-1]), 2), 'm round')
