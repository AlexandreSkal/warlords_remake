"""Part the high detail Pegasus in body and wing (T607).

blender -b --factory-startup --python-exit-code 1 -P cut_high.py -- <body-high.glb of model/body> <out dir>
Tripo made his right side and right wing well and broke the left wing. The body is his right half and its mirror image, closed where
the wing left it; the one wing is mirrored later, in rig/join.py. Tripo held the wing upright like a sail: here it lies flat, upper face up,
leading edge ahead, its root at the origin. Axes as the high model: front +X, left +Y. Writes horse-high.glb and wing-high.glb (his left wing).
"""
import math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector

src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
o = next(x for x in bpy.data.objects if x.type == 'MESH'); m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world = Matrix()
for x in list(bpy.data.objects):
    if x != o: bpy.data.objects.remove(x)
ROOT = -.090                                                     # y where the wing leaves the body
wing_at = lambda c: c.y < ROOT and c.z > -.045 and .02 < c.x < .30


def save(bm, name):
    me = o.data.copy(); bm.to_mesh(me); p = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(p); bpy.ops.object.select_all(action='DESELECT'); p.select_set(True); bpy.context.view_layer.objects.active = p
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, name + '.glb'), export_format='GLB', use_selection=True); c = np.array([v.co for v in me.vertices]); print('PART', name, len(me.polygons), c.min(0).round(3), c.max(0).round(3)); bpy.data.objects.remove(p)


base = bmesh.new(); base.from_mesh(o.data); bmesh.ops.remove_doubles(base, verts=base.verts, dist=1e-6)
bm = base.copy(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not (v.co.y < ROOT + .012 and v.co.z > -.045 and .02 < v.co.x < .30)], context='VERTS')      # the wing, with a little of the shoulder to sink into the body
todo, best = set(bm.verts), []
while todo:
    st = [todo.pop()]; own = list(st)
    while st:
        for e in st.pop().link_edges:
            for v in e.verts:
                if v in todo: todo.remove(v); st.append(v); own.append(v)
    if len(own) > len(best): best = own
keep = set(best); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in keep], context='VERTS')
c = np.array([v.co for v in bm.verts]); near = c[c[:, 1] > ROOT - .02]; at = Vector((near[:, 0].mean(), ROOT, near[:, 2].max() - .035)); print('root', at)
turn = Matrix.Rotation(math.radians(90), 4, 'Y')                 # its lower edge, the long feathers, goes back
for v in bm.verts: q = turn @ (v.co - at); v.co = (q.x, -q.y, q.z)
bmesh.ops.reverse_faces(bm, faces=bm.faces); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); save(bm, 'wing-high'); bm.free()

bm = base; c = np.array([v.co for v in bm.verts]); FROM, TO, HIGH, STEP = .080, .195, .152, .010                                                # the fin the wing leaves on the shoulder: what stands out over the skin before and behind it
zs = np.arange(-.06, HIGH + .02, STEP); wide = lambda x: np.array([max(-c[(abs(c[:, 0] - x) < .006) & (abs(c[:, 2] - z) < STEP) & (c[:, 1] < 0) & (c[:, 1] > -.12), 1], default=0) for z in zs]); a, b = wide(FROM), wide(TO)
def fin(q):
    if q.y > ROOT and not (FROM < q.x < TO and -.05 < q.z < HIGH): return False
    if not FROM < q.x < TO: return wing_at(q)
    t = (q.x - FROM) / (TO - FROM); return -q.y > np.interp(q.z, zs, a) * (1 - t) + np.interp(q.z, zs, b) * t + .0045
bmesh.ops.delete(bm, geom=[v for v in bm.verts if fin(v.co) or v.co.y > .03], context='VERTS')
bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=(0, 0, 0), plane_no=(0, 1, 0), clear_outer=True); uv = bm.loops.layers.uv.active
side = [e for e in bm.edges if e.is_boundary and all(abs(v.co.y) > .02 for v in e.verts)]; white = next(l[uv].uv.copy() for l in min((f for f in bm.faces), key=lambda f: (f.calc_center_median() - Vector((-.02, -.085, .08))).length).loops)
new = bmesh.ops.holes_fill(bm, edges=side, sides=0)['faces']; print('closed', len(side), 'edges with', len(new)); new = set(bmesh.ops.triangulate(bm, faces=new)['faces'])
for f in new:                                                    # each takes the colour of the skin at its first corner
    v = f.verts[0]; at = next((l[uv].uv.copy() for g in v.link_faces if g not in new for l in g.loops if l.vert == v), white)
    for l in f.loops: l[uv].uv = at
two = bmesh.ops.duplicate(bm, geom=[*bm.verts, *bm.edges, *bm.faces])['geom']
for v in two:
    if isinstance(v, bmesh.types.BMVert): v.co.y *= -1
bmesh.ops.reverse_faces(bm, faces=[f for f in two if isinstance(f, bmesh.types.BMFace)]); bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if abs(v.co.y) < 1e-4], dist=2e-4); save(bm, 'horse-high')
