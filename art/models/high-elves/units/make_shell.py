"""Light version of a hollow piece that is worn: helmet, cloth of a horse, mail (T694).

blender -b --factory-startup --python-exit-code 1 -P make_shell.py -- <high.glb> <out dir> <piece> <triangles> [voxel=.005] [inner=.55] [size=1024]
make_light.py keeps the inside of such a piece, half of the triangles, and tears when few are left. Here the inside goes away
first: a face is inside when more than `inner` of what it looks at is the piece itself. What is under it (head, horse) fills it.
`voxel` closes what is smaller, as the rings of mail. Writes <piece>-light.glb and .blend, prints STATS.
"""
import os, sys
import bmesh, bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarves/dwarf-infantry/light'))
from bake import bake_from_high, export, load_high, unwrap
a = sys.argv[sys.argv.index('--') + 1:]; opt = dict(x.split('=') for x in a if '=' in x); src, out, piece, target = [x for x in a if '=' not in x]; target = int(target); os.makedirs(out, exist_ok=True)
high = load_high(src); low = high.copy(); low.data = high.data.copy(); low.name = low.data.name = piece + '_light'; bpy.context.scene.collection.objects.link(low); low.data.materials.clear()
while low.data.uv_layers: low.data.uv_layers.remove(low.data.uv_layers[0])
bpy.ops.object.select_all(action='DESELECT'); low.select_set(True); bpy.context.view_layer.objects.active = low; low.data.remesh_voxel_size = float(opt.get('voxel', .005)); bpy.ops.object.voxel_remesh()
def reduce(n):
    m = low.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, n / sum(len(q.vertices) - 2 for q in low.data.polygons)); m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d')
def parts(bm, least):
    """Drop loose parts smaller than this share of all faces."""
    left, n = set(bm.faces), len(bm.faces); drop = []
    while left:
        todo = [left.pop()]; p = list(todo)
        while todo:
            for e in todo.pop().edges:
                for f in e.link_faces:
                    if f in left: left.remove(f); todo.append(f); p.append(f)
        if len(p) < least * n: drop += p
    bmesh.ops.delete(bm, geom=drop, context='FACES')
reduce(14000); bm = bmesh.new(); bm.from_mesh(low.data); parts(bm, .02); bm.normal_update(); bm.faces.ensure_lookup_table(); bm.faces.index_update(); tree = BVHTree.FromBMesh(bm)
r = np.random.default_rng(1); D = r.normal(size=(48, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; C = []
for f in bm.faces:
    n = np.array(f.normal); d = D * np.sign(D @ n)[:, None] + n * .35; at = f.calc_center_median() + f.normal * .002; C.append(np.mean([tree.ray_cast(at, Vector(v))[0] is not None for v in d]))
C = np.array(C); near = [[g.index for e in f.edges for g in e.link_faces if g is not f] for f in bm.faces]
for _ in range(4): C = np.array([(C[i] * 2 + sum(C[k] for k in g)) / (2 + len(g)) for i, g in enumerate(near)])
inside = C > float(opt.get('inner', .55)); left = set(np.flatnonzero(inside))
while left:                                                              # a small hollow, as between the hairs of a plume, is no inside
    todo = [left.pop()]; p = list(todo)
    while todo:
        for k in near[todo.pop()]:
            if k in left: left.remove(k); todo.append(k); p.append(k)
    if len(p) < .05 * len(inside): inside[p] = False
print('inside', int(inside.sum()), 'of', len(inside)); bmesh.ops.delete(bm, geom=[f for f, k in zip(list(bm.faces), inside) if k], context='FACES'); parts(bm, .03)
for _ in range(3): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bm.to_mesh(low.data); bm.free(); reduce(target); bm = bmesh.new(); bm.from_mesh(low.data); bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges); parts(bm, .01); bm.to_mesh(low.data); bm.free(); low.data.validate()
unwrap(low, 60, .006); bake_from_high(high, low, out, int(opt.get('size', 1024)), .02, .045, angle=60); export(low, high, out, piece + '-light')
