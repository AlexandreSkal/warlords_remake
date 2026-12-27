"""Check the rigged Catapult against the unit standard and its own skeleton (T502, from the Battering Ram, T426).

blender -b --factory-startup --python-exit-code 1 -P verify.py -- <dir with asca.blend and SK_Catapult.fbx> <dir with the *-light.glb>
"""
import json, os, sys
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '../../../../..')); sys.path[:0] = [HERE]
import poses
from machine import BONES, FILES, HUBS, PARTS, SCALE
src, light = sys.argv[sys.argv.index('--') + 1:][:2]; limit = json.load(open(ROOT + '/content/art/unit-standard.json'))['limits']; bad = []
def check(ok, text):
    print(('ok   ' if ok else 'FAIL ') + text)
    if not ok: bad.append(text)


def common(where):
    rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE']; meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    check(len(rigs) == 1 and rigs[0].name == 'Armature', f'{where}: one armature named Armature')
    bones = {b.name: b.parent.name if b.parent else None for b in rigs[0].data.bones}
    check(bones == {n: p for n, p, _ in BONES} and len(bones) <= limit['bones'], f'{where}: the bones of machine.py, root on top: {len(bones)}, limit {limit["bones"]}')
    check(len(meshes) <= limit['meshes'] and len(meshes[0].data.materials) <= limit['materials'], f'{where}: one mesh, one material')
    tris = sum(len(p.vertices) - 2 for p in meshes[0].data.polygons); check(tris <= limit['triangles'], f'{where}: {tris} triangles, limit {limit["triangles"]}')
    return rigs[0], meshes[0]


bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'asca.blend')); rig, o = common('blend'); me = o.data
co = np.array([v.co for v in me.vertices]); part = np.array([d.value for d in me.attributes['part'].data]); of = lambda *k: np.isin(part, [PARTS.index(x) for x in k])
for name, _, at in BONES:
    m = rig.data.bones[name].matrix_local
    if max(abs(m[r][c] - (r == c)) for r in range(3) for c in range(3)) > .001 or (m.translation - at).length > .001: check(False, f'{name}: place and axes as in machine.py')
check(abs(co[:, 2].min()) < .003, f'wheels on the floor, {co[:, 2].max():.2f} m high, {np.ptp(co[:, 1]):.2f} m long, {np.ptp(co[:, 0]):.2f} m wide')
names = {g.index: g.name for g in o.vertex_groups}; ws = [[(names[g.group], g.weight) for g in v.groups if g.weight > 0] for v in me.vertices]
check(all(len(w) == 1 and abs(w[0][1] - 1) < 1e-4 for w in ws), 'every vertex stiff on one bone'); bone = np.array([w[0][0] for w in ws])
used = {b: int((bone == b).sum()) for b, *_ in BONES if b != 'root'}; print('     points', used); check(all(used.values()), 'every bone but root moves something')
box = lambda q: (q.min(0).round(2).tolist(), q.max(0).round(2).tolist())
for a, b in (('tower_l', 'tower_r'), ('lever_l', 'lever_r')): check(np.allclose(np.ptp(co[bone == a], axis=0), np.ptp(co[bone == b], axis=0), atol=.004), f'{a} and {b}: alike, {box(co[bone == a])}')
size = {i.name: i.size[0] for i in bpy.data.images if i.users and i.size[0]}; print('     pictures', size)
check(size == {'asca_color': limit['colorTexture'], 'asca_normal': limit['otherTexture'], 'asca_orm': limit['otherTexture']}, 'one texture set at the sizes of the standard: colour, normal, ORM')
uv = np.array([l.uv for l in me.uv_layers[0].data]); check(len(me.uv_layers) == 1 and uv.min() >= -1e-4 and uv.max() <= 1.0001, 'one UV set inside the picture')
check(all(np.abs((co[of(w)].min(0) + co[of(w)].max(0))[1:] / 2 - np.array(HUBS[w])[1:]).max() < .004 for w in HUBS), 'every wheel turns round its own middle')

faces = [tuple(p.vertices) for p in me.polygons]; first = bone[[f[0] for f in faces]]; near = [[] for _ in co]; piece = [-1] * len(co)
for e in me.edges: a, b = e.vertices; near[a].append(b); near[b].append(a)
for i in range(len(co)):                                                                         # number of the loose piece of every point
    todo = [i] if piece[i] < 0 else []
    while todo: j = todo.pop(); piece[j] = i; todo += [k for k in near[j] if piece[k] < 0]
def shape(): bpy.context.view_layer.update(); return np.array([v.co for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices])
PIVOT = lambda f: first[f] == 'arm' and abs(mid[f][1] + 1.38 * SCALE) < .2 and abs(mid[f][0]) > .15 * SCALE or first[f] == 'weight' and mid[f][2] > 2.95 * SCALE
mid = np.array([co[list(f)].mean(0) for f in faces]); skip = {i for i in range(len(faces)) if PIVOT(i)}     # hangers round their pin: they turn on each other
def touch(p, moving, still):
    """Pairs of bones whose loose pieces cut each other and do not at rest."""
    a = [i for i, f in enumerate(first) if f in moving and i not in skip]; b = [i for i, f in enumerate(first) if f in still and i not in skip]; tree = lambda ids: BVHTree.FromPolygons(p.tolist(), [faces[i] for i in ids])
    return {(piece[faces[a[i]][0]], piece[faces[b[j]][0]], str(first[a[i]]), str(first[b[j]])) for i, j in tree(a).overlap(tree(b))}
SLING, WEIGHT = ('cord', 'pouch', 'ball'), ('weight',); FIXED = ('body', 'tower_l', 'tower_r', 'winch', 'lever_l', 'lever_r', *HUBS)
GROUPS = [(WEIGHT, FIXED + ('arm',)), (SLING, FIXED + ('arm', 'weight')), (('arm',), FIXED), (('lever_l', 'lever_r'), ('body', 'tower_l', 'tower_r', *HUBS))]; resting = [touch(co, *g) for g in GROUPS]
def new(p): return sorted({h[2:] for g, r in zip(GROUPS, resting) for h in touch(p, *g) - r})


for name in poses.POSES:
    poses.make(rig, name); p = shape(); wreck = name == 'wreck'
    low = {b: p[bone == b][:, 2].min() * 100 for b in used}; k = min(low, key=low.get); check(low[k] > (-3 if wreck else -.6), f'{name}: nothing under the floor, lowest {k} {low[k]:.1f} cm')
    if not wreck: check(max(abs(low[w]) for w in HUBS) < .7, f'{name}: four wheels on the floor')
    if name == 'rest': check(np.abs(p - co).max() < 1e-4, 'rest: the pose without keys is the model')
def sweep(text, degrees, turns, need):
    free = []
    for deg in degrees:
        poses.put(rig, turns(deg)); p = shape(); hits = new(p); low = p[bone != 'x'][:, 2].min()
        if hits or low < -.006: print('     ', text, deg, 'cuts', hits, f'lowest {low * 100:.0f} cm')
        else: free.append(deg)
    print(f'      {text} free:', free); check(all(d in free for d in degrees if need[0] <= d <= need[1]), f'{text} cuts nothing from {need[0]} to {need[1]} degrees')
sweep('shot, arm', range(-6, poses.END + 1, 3), lambda d: poses.throw(*poses.shot(d)), (0, poses.END))
sweep('sling at rest', range(-60, 61, 4), lambda d: poses.throw(0, 0, d), (-16, 40))
sweep('weight at rest', range(-60, 61, 4), lambda d: poses.throw(0, d, 0), (-12, 8))
sweep('levers', range(-90, 91, 5), lambda d: {'lever_l': ((d, 0, 0),), 'lever_r': ((d, 0, 0),)}, (-35, 20))
for name in poses.POSES:
    if name != 'wreck': poses.make(rig, name); h = new(shape()); check(not h, f'{name}: cuts nothing {h or ""}')

bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(src, 'SK_Catapult.fbx')); rig, o = common('fbx')
got = np.array([o.matrix_world @ v.co for v in o.data.vertices]); check(np.abs(got.min(0) - co.min(0)).max() < .005 and np.abs(got.max(0) - co.max(0)).max() < .005, 'fbx: same size and place as the blend')
bpy.ops.wm.read_factory_settings(use_empty=True); worst = 0                                       # the joined parts sit where the accepted light model has them
bpy.ops.import_scene.gltf(filepath=os.path.join(light, 'light-set.glb')); bpy.context.view_layer.update()
for x in [x for x in bpy.data.objects if x.type == 'MESH']:
    q = np.array([x.matrix_world @ v.co for v in x.data.vertices]); q = np.stack([q[:, 1], -q[:, 0], q[:, 2]], 1); mine = co[of(x.name)]                     # light-set faces +X
    check(len(mine) > 0, f'{x.name} is in the joined mesh'); worst = max(worst, np.abs(q.min(0) - mine.min(0)).max(), np.abs(q.max(0) - mine.max(0)).max())
check(worst < .001, f'every part where model/light has it ({worst * 1000:.2f} mm)')
print('RESULT', 'FAILED' if bad else 'passed'); sys.exit(bool(bad))
