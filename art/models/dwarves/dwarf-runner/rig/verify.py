"""Check the rigged Dwarf Runner against the unit standard and the shared skeleton (T169).

blender -b -P verify.py -- <dir with dwarf-runner.blend and SK_DwarfRunner.fbx>
"""
import json, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

src = sys.argv[sys.argv.index('--') + 1]
root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../..'))
limit = json.load(open(root + '/content/art/unit-standard.json'))['limits']
shared = json.load(open(root + '/art/pipeline/skeletons/humanoid.json'))
bad = []
def check(ok, text):
    print(('ok   ' if ok else 'FAIL ') + text)
    if not ok: bad.append(text)


def common(where):
    rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE']; meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    check(len(rigs) == 1 and rigs[0].name == shared['object'], f'{where}: one armature named {shared["object"]}')
    rig = rigs[0]; bones = {b.name: b.parent.name if b.parent else None for b in rig.data.bones}
    check(bones == {b['name']: b['parent'] for b in shared['bones']} and len(bones) <= limit['bones'], f'{where}: the {len(bones)} shared bones and parents')
    check(len(meshes) <= limit['meshes'] and len(meshes[0].data.materials) <= limit['materials'], f'{where}: one mesh, one material')
    tris = sum(len(p.vertices) - 2 for p in meshes[0].data.polygons); check(tris <= limit['triangles'], f'{where}: {tris} triangles')
    return rig, meshes[0]


bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'dwarf-runner.blend'))
rig, o = common('blend'); me = o.data
worst = max(
    max(abs(x) for r in (rig.data.bones[b['name']].matrix_local.to_3x3() - Matrix(b['axes'])) for x in r) for b in shared['bones'])
check(worst < .01, f'bone axes equal the shared ones ({worst:.4f})')
co = np.array([v.co for v in me.vertices])
check(abs(np.ptp(co[:, 2]) - 1.40) < .005 and abs(co[:, 2].min()) < .003, 'height 1.40 m, feet on the floor')
sums = np.array([sum(g.weight for g in v.groups) for v in me.vertices]); most = max(len(v.groups) for v in me.vertices)
check(abs(sums - 1).max() < .01 and most <= 4, f'every vertex weighted to 1, at most {most} bones')
check([i.size[0] for i in bpy.data.images if i.users and i.size[0]].count(2048) == 3, 'three 2048 pictures: colour, normal, ORM')
check(len(me.uv_layers) == 1, 'one UV set')

# Raised knee: satchel and rope must stay outside the trousers
names = {g.index: g.name for g in o.vertex_groups}; adj = {i: [] for i in range(len(co))}
for e in me.edges: a, b = e.vertices; adj[a].append(b); adj[b].append(a)
part = -np.ones(len(co), int); k = 0
for i in range(len(co)):
    if part[i] < 0:
        st = [i]; part[i] = k
        while st:
            for j in adj[st.pop()]:
                if part[j] < 0: part[j] = k; st.append(j)
        k += 1
body = part == np.bincount(part).argmax()
faces = [p.vertices[:] for p in me.polygons if body[p.vertices[0]]]
def sunk(label, turns, most):
    for p in rig.pose.bones: p.matrix_basis.identity()
    for bone, deg in turns:
        bpy.context.view_layer.update(); p = rig.pose.bones[bone]; h = p.matrix.translation.copy()
        p.matrix = Matrix.Translation(h) @ Matrix.Rotation(np.radians(deg), 4, 'X') @ Matrix.Translation(-h) @ p.matrix
    bpy.context.view_layer.update(); m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    q = [v.co.copy() for v in m.vertices]; tree = BVHTree.FromPolygons(q, faces); deep = 0; gear = np.flatnonzero(~body & (co[:, 2] < .70))
    for i in gear:
        hit, nrm, _, dist = tree.find_nearest(q[i])
        if (q[i] - hit).dot(nrm) < 0 and dist > .015: deep += 1
    share = deep / len(gear); check(share <= most, f'{label}: {share:.0%} of the gear is more than 1.5 cm inside the body (at most {most:.0%})')
sunk('rest', [], .05)
for s in 'rl': sunk(f'knee {s} raised 65 degrees', [('thigh_' + s, -65), ('calf_' + s, 80)], .12)
sunk('leg r back 35 degrees', [('thigh_r', 35)], .12); sunk('leg l back 35 degrees', [('thigh_l', 35)], .12)

bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(src, 'SK_DwarfRunner.fbx'))
rig, o = common('fbx'); check(abs(o.dimensions.z - 1.40) < .01, f'fbx: {o.dimensions.z:.2f} m tall')
print('RESULT', 'FAILED' if bad else 'passed'); sys.exit(bool(bad))
