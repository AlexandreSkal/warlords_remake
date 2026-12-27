"""Check the rigged Griffon against the unit standard, its own skeleton and the accepted light set (T507).

blender -b --factory-startup --python-exit-code 1 -P verify.py -- <dir with griffon.blend and SK_Griffon.fbx> <light-set.glb>
"""
import json, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '../../../../..')); sys.path[:0] = [HERE]
import poses
from griffon import BONES, PARTS, SPAN, TURN
src, light = sys.argv[sys.argv.index('--') + 1:][:2]; limit = json.load(open(ROOT + '/content/art/unit-standard.json'))['limits']; bad = []
def check(ok, text):
    print(('ok   ' if ok else 'FAIL ') + text)
    if not ok: bad.append(text)


def common(where):
    rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE']; meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    check(len(rigs) == 1 and rigs[0].name == 'Armature', f'{where}: one armature named Armature')
    bones = {b.name: b.parent.name if b.parent else None for b in rigs[0].data.bones}
    check(bones == {n: p for n, p, *_ in BONES} and len(bones) <= limit['bones'], f'{where}: the bones of griffon.py, root on top: {len(bones)}, limit {limit["bones"]}')
    check(len(meshes) <= limit['meshes'] and len(meshes[0].data.materials) <= limit['materials'], f'{where}: one mesh, one material')
    tris = sum(len(p.vertices) - 2 for p in meshes[0].data.polygons); check(tris <= limit['triangles'], f'{where}: {tris} triangles, limit {limit["triangles"]}')
    return meshes[0], rigs[0]


bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'griffon.blend')); o, rig = common('blend'); me = o.data
co = np.array([v.co for v in me.vertices]); part = np.array([d.value for d in me.attributes['part'].data]); lip = np.array([d.value for d in me.attributes['jaw'].data]); of = lambda *k: np.isin(part, [PARTS.index(x) for x in k])
for name, _, at, axes in BONES:
    m = rig.data.bones[name].matrix_local
    if max(abs(x) for r in (m.to_3x3() - axes) for x in r) > .001 or (m.translation - at).length > .001: check(False, f'{name}: place and axes as in griffon.py')
check(abs(co[:, 2].min()) < .003 and abs(np.ptp(co[:, 0]) - SPAN) < .01, f'paws on the floor, span {np.ptp(co[:, 0]):.2f} m, {np.ptp(co[:, 1]):.2f} m long')
ws = [{g.group: g.weight for g in v.groups if g.weight > 0} for v in me.vertices]; names = {g.index: g.name for g in o.vertex_groups}
check(all(0 < len(w) <= 4 and abs(sum(w.values()) - 1) < 1e-3 for w in ws), 'every vertex weighted, at most 4 bones, sum 1')
trunk = {n for n, *_ in BONES if not n.startswith('wing')}
may = {'body': trunk, 'wing_l': {'spine_02'} | {f'wing_l_0{i}' for i in range(1, 5)}, 'wing_r': {'spine_02'} | {f'wing_r_0{i}' for i in range(1, 5)}}
check(all({names[g] for g in w} <= may[PARTS[part[i]]] for i, w in enumerate(ws)), 'body and wings only follow their own bones')
size = {i.name: i.size[0] for i in bpy.data.images if i.users and i.size[0]}; print('     pictures', size)
check(size == {'griffon_color': limit['colorTexture'], 'griffon_normal': limit['otherTexture'], 'griffon_orm': limit['otherTexture']}, 'one texture set at the sizes of the standard: colour, normal, ORM')
uv = np.array([l.uv for l in me.uv_layers[0].data]); check(len(me.uv_layers) == 1 and uv.min() >= -1e-4 and uv.max() <= 1.0001, 'one UV set inside the picture')

E = np.array([e.vertices[:] for e in me.edges]); length = lambda p, e: np.linalg.norm(p[e[:, 0]] - p[e[:, 1]], axis=1); rest = length(co, E); faces = [tuple(f.vertices) for f in me.polygons if part[f.vertices[0]] == 0]
roots = {'left wing': of('wing_l') & (co[:, 0] < co[of('wing_l'), 0].min() + .03), 'right wing': of('wing_r') & (co[:, 0] > co[of('wing_r'), 0].max() - .03)}
WAYS = [Vector(d).normalized() for d in ((1, .13, .21), (-1, .17, .11), (.19, -1, .15), (.07, 1, .23), (.11, .09, 1))]
def outside(p):
    """How far each root point stands out of the body in cm, 0 inside: most rays that leave an inner point cross the skin an odd number of times."""
    tree = BVHTree.FromPolygons([Vector(x) for x in p], faces)
    def odd(x, d):
        c = 0
        while (h := tree.ray_cast(x, d))[0]: c += 1; x = h[0] + d * 1e-5
        return c % 2
    return {k: np.array([0 if sum(odd(x, d) for d in WAYS) >= 3 else tree.find_nearest(x)[3] * 100 for x in map(Vector, p[who])]) for k, who in roots.items()}
was = outside(co); print('     root points inside the body at rest', {k: f'{(v == 0).sum()} of {len(v)}' for k, v in was.items()})     # the rear feather of the wing starts under the body
for name, pose in poses.POSES.items():
    poses.make(rig, name); bpy.context.view_layer.update(); p = np.array([v.co for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices])
    grow = length(p, E) - rest; e = E[grow.argmax()]
    check(np.percentile(grow, 99) < .04 and grow.max() < .12, f'{name}: edges grow at most {grow.max() * 100:.1f} cm, 99% under {np.percentile(grow, 99) * 100:.1f} cm; most in {PARTS[part[e[0]]]} at {co[e[0]].round(2)}')
    now = outside(p); out = {k: round(float(now[k][was[k] == 0].max()), 1) for k in now}; check(max(out.values()) < 1, f'{name}: wings stay rooted in the body, farthest out {out} cm')
    low = {k: p[of(k), 2].min() * 100 for k in PARTS}; under = co[p[:, 2].argmin()].round(2)
    if name == 'fallen': check(-1.5 < min(low.values()) and low['body'] < 2, f'{name}: lies on the floor {({k: round(float(v), 1) for k, v in low.items()})} cm, lowest {under}')
    elif name == 'stand': check(abs(low['body']) < .3, f'{name}: paws on the floor')
    else: check(min(low.values()) > 80, f'{name}: in the air, lowest point {min(low.values()):.0f} cm')
    if name == 'strike':
        gap = [np.linalg.norm(p[a] - p[b]) * 100 for a in np.flatnonzero(lip == 1) for b in [min((k for k in np.flatnonzero(lip == 0) if np.linalg.norm(co[k] - co[a]) < 1e-5), key=lambda k: k, default=a)]]
        check(max(gap) > 5, f'{name}: the beak opens {max(gap):.1f} cm at the tip')


bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(src, 'SK_Griffon.fbx')); o, _ = common('fbx')
got = np.array([o.matrix_world @ v.co for v in o.data.vertices]); check(max(np.abs(got.min(0) - co.min(0)).max(), np.abs(got.max(0) - co.max(0)).max()) < .005, 'fbx: same size and place as the blend')
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=light); bpy.context.view_layer.update(); worst, drop = 0, None
for k in PARTS:
    x = bpy.data.objects[k]; q = np.array([TURN @ x.matrix_world @ v.co for v in x.data.vertices]); drop = -q[:, 2].min() if drop is None else drop; q[:, 2] += drop; mine = co[of(k)]
    if k != 'body': hidden = .06; q = q[np.abs(q[:, 0]) > .101 + hidden]; mine = mine[np.abs(mine[:, 0]) > .101 + hidden]      # its root lost the faces inside the body
    worst = max(worst, np.abs(q.min(0) - mine.min(0)).max(), np.abs(q.max(0) - mine.max(0)).max())
check(worst < .001, f'every part where model/light has it ({worst * 1000:.2f} mm)')
print('RESULT', 'FAILED' if bad else 'passed'); sys.exit(bool(bad))
