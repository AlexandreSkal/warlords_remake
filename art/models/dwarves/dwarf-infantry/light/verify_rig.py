"""Check the joined Dwarf Infantry: blender -b dwarf-infantry-t1.blend --python-exit-code 1 -P verify_rig.py (T168)"""
import json, os, sys
import bpy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '../../../../..')); sys.path[:0] = [HERE, os.path.join(ROOT, 'art/pipeline/tools')]
import poses
from humanoid_rig import BONES
from mathutils import Matrix
lim = json.load(open(os.path.join(ROOT, 'content/art/unit-standard.json')))['limits']; bad = []
def check(ok, text):
    print(('ok   ' if ok else 'FAIL ') + text)
    if not ok: bad.append(text)
meshes = [o for o in bpy.data.objects if o.type == 'MESH']; rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE']; me = meshes[0].data; rig = rigs[0]
me.calc_loop_triangles(); tris = len(me.loop_triangles)
check(len(meshes) == lim['meshes'] and len(me.materials) == lim['materials'], 'one mesh, one material')
check(tris <= lim['triangles'], f'{tris} triangles, limit {lim["triangles"]}')
check(len(rigs) == 1 and rig.name == 'Armature', 'the skeleton object is named Armature')
check([(b.name, b.parent and b.parent.name) for b in sorted(rig.data.bones, key=lambda b: [x['name'] for x in BONES].index(b.name))] == [(b['name'], b['parent']) for b in BONES], f'{len(BONES)} bones, names and parents of the shared skeleton, limit {lim["bones"]}')
check(max((rig.data.bones[b['name']].matrix_local.to_3x3().col[i] - Matrix(b['axes']).col[i]).length for b in BONES for i in range(3)) < 1e-3, 'rest axes of the shared skeleton')
check(all(abs(s - 1) < 1e-6 for o in (rig, meshes[0]) for s in o.scale) and rig.location.length < 1e-6, 'scale 1, at the origin')
co = np.array([v.co for v in me.vertices]); part = [d.value for d in me.attributes['part'].data]; tall = (1.45, 1.52) if 1 in part else (1.37, 1.41)
check(abs(co[:, 2].min()) < .002 and tall[0] < co[:, 2].max() < tall[1], f'feet on the floor, {co[:, 2].max():.2f} m tall')
ws = [[g.weight for g in v.groups if g.weight > 0] for v in me.vertices]
check(all(0 < len(w) <= 4 and abs(sum(w) - 1) < 1e-3 for w in ws), 'every vertex weighted, at most 4 bones, sum 1')
names = {g.index: g.name for g in meshes[0].vertex_groups}
for k, n in ((1, 'head'), (2, 'hand_r'), (3, 'lowerarm_l')):
    check(all([names[g.group] for g in v.groups if g.weight > 0] == [n] for v in me.vertices if part[v.index] == k), f'gear part {k} fixed to {n}')
images = {i.name: tuple(i.size) for i in bpy.data.images if i.name.startswith('T_')}
check(set(images.values()) == {(2048, 2048)} and any(i.endswith('_BC') for i in images), f'one texture set of 2048 px ({len(images)} pictures)')
uv = np.array([l.uv for l in me.uv_layers[0].data]); check(len(me.uv_layers) == 1 and uv.min() >= 0 and uv.max() <= 1, 'one UV set inside the picture')
ed = np.array([e.vertices for e in me.edges]); body = np.array(part) == 0; ed = ed[body[ed].all(1)]; rest = np.linalg.norm(co[ed[:, 0]] - co[ed[:, 1]], axis=1)
import bmesh
bm = bmesh.new(); bm.from_mesh(me); hat_low = co[np.array(part) == 1][:, 2].min() if 1 in part else 9     # without the hat the whole head counts
left = {e for e in bm.edges if len(e.link_faces) == 1 and part[e.verts[0].index] == 0 and max(v.co.z for v in e.verts) < hat_low}; rims = []
while left:                                                        # one or two open edges are the tip of a rag; three or more go round a hole
    todo = [left.pop()]; n = 1
    while todo:
        for e in [e for v in todo.pop().verts for e in v.link_edges if e in left]: left.remove(e); todo.append(e); n += 1
    rims.append(n)
check(max(rims, default=0) < 3, f'no holes in the body below the hat (longest open rim: {max(rims, default=0)} edges)')
from mathutils.bvhtree import BVHTree
board = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(f.vertices) for f in me.polygons if part[f.vertices[0]] == 3])
top = max(v.co.z for v in me.vertices if part[v.index] == 3)
def through(points):
    """Body points in front of the shield, moved back to its rest place, where it faces up."""
    M = rig.data.bones['lowerarm_l'].matrix_local @ rig.pose.bones['lowerarm_l'].matrix.inverted(); res = 0
    for i in np.flatnonzero(body):
        q = M @ __import__('mathutils').Vector(points[i])
        if q.z > top - .20 and q.z < top + .3 and board.ray_cast(q + __import__('mathutils').Vector((0, 0, .5)), (0, 0, -1))[0] and (board.ray_cast(q + __import__('mathutils').Vector((0, 0, .5)), (0, 0, -1))[0].z < q.z): res += 1
    return res
if rig.animation_data: rig.animation_data.action = None
for name in ('READY', 'STEP', 'RAISED', 'STRIKE'):
    poses.apply(rig, getattr(poses, name), BONES); e = meshes[0].evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); p = np.array([v.co for v in e.vertices])
    n = through(p); check(n == 0, f'{name}: nothing of the body comes through the shield ({n} points)')
    grow = np.linalg.norm(p[ed[:, 0]] - p[ed[:, 1]], axis=1) - rest
    check(np.percentile(grow, 99) < .05 and grow.max() < .10, f'{name}: skin stretches at most {grow.max() * 100:.0f} cm on one edge, 99% under {np.percentile(grow, 99) * 100:.1f} cm')
    check(abs(p[:, 2].min()) < .035, f'{name}: stands on the floor ({p[:, 2].min() * 100:.1f} cm)')
print('RESULT', 'FAILED' if bad else 'passed'); sys.exit(bool(bad))
