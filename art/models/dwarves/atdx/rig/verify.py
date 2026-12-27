"""Check the rigged Titan against the unit standard, its own skeleton and the accepted light set (T540; from the Firebat, T527).

blender -b --factory-startup --python-exit-code 1 -P verify.py -- <dir with atdx.blend and SK_Titan.fbx> <light-set.glb>
"""
import json, os, sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '../../../../..')); sys.path[:0] = [HERE]
import poses
from titan import BONES, MEN, PAIR, PARTS, TURN
src, light = sys.argv[sys.argv.index('--') + 1:][:2]; limit = json.load(open(ROOT + '/content/art/unit-standard.json'))['limits']; bad = []
def check(ok, text):
    print(('ok   ' if ok else 'FAIL ') + text)
    if not ok: bad.append(text)


def common(where):
    rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE']; meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    check(len(rigs) == 1 and rigs[0].name == 'Armature', f'{where}: one armature named Armature')
    bones = {b.name: b.parent.name if b.parent else None for b in rigs[0].data.bones}
    check(bones == {n: p for n, p, *_ in BONES} and len(bones) <= limit['bones'], f'{where}: the bones of titan.py, root on top: {len(bones)}, limit {limit["bones"]}')
    check(len(meshes) <= limit['meshes'] and len(meshes[0].data.materials) <= limit['materials'], f'{where}: one mesh, one material')
    tris = sum(len(p.vertices) - 2 for p in meshes[0].data.polygons); check(tris <= limit['triangles'], f'{where}: {tris} triangles, limit {limit["triangles"]}')
    return meshes[0], rigs[0]


bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'atdx.blend')); o, rig = common('blend'); me = o.data
co = np.array([v.co for v in me.vertices]); part = np.array([d.value for d in me.attributes['part'].data]); of = lambda *k: np.isin(part, [PARTS.index(x) for x in k])
for name, _, at, axes in BONES:
    m = rig.data.bones[name].matrix_local
    if max(abs(x) for r in (m.to_3x3() - axes) for x in r) > .001 or (m.translation - at).length > .001: check(False, f'{name}: place and axes as in titan.py')
check(abs(co[:, 2].min()) < .003 and abs(co[:, 2].max() - 5.594) < .003, f'soles on the floor, {co[:, 2].max():.2f} m high')
names = {g.index: g.name for g in o.vertex_groups}; ws = [{names[g.group]: g.weight for g in v.groups if g.weight > 0} for v in me.vertices]
check(all(0 < len(w) <= 4 and abs(sum(w.values()) - 1) < 1e-3 for w in ws), 'every vertex weighted, at most 4 bones, sum 1')
king = {n for n, *_ in BONES if n.startswith(('body', 'spine', 'clavicle', 'upperarm', 'lowerarm', 'hand')) or n == 'head'}
may = {'throne': {'body'}, 'pole_l': {'body'}, 'pole_r': {'body'}, 'standard': {'body', 'banner'}, 'king': king, 'pad_l': {'clavicle_l'}, 'pad_r': {'clavicle_r'}, 'helmet': {'head'}, 'hammer': {'hand_r'}}
for m in MEN: p = PAIR[m[0]]; may[f'shield_{m}'] = {f'{p}_arm'}; may[f'bearer_{m}'] = {n for n, *_ in BONES if n.startswith(p)} | {f'head_{m}'}
check(all(set(w) <= may[PARTS[part[i]]] for i, w in enumerate(ws)), 'every piece only follows its own bones')
used = {n for w in ws for n in w}; check(used == {n for n, *_ in BONES} - {'root'}, 'every bone but root moves something')
size = {i.name: i.size[0] for i in bpy.data.images if i.users and i.size[0]}; print('     pictures', size)
check(size == {'atdx_color': limit['colorTexture'], 'atdx_normal': limit['otherTexture'], 'atdx_orm': limit['otherTexture']}, 'one texture set at the sizes of the standard: colour, normal, ORM')
uv = np.array([l.uv for l in me.uv_layers[0].data]); check(len(me.uv_layers) == 1 and uv.min() >= -1e-4 and uv.max() <= 1.0001, 'one UV set inside the picture')

E = np.array([e.vertices[:] for e in me.edges]); length = lambda p: np.linalg.norm(p[E[:, 0]] - p[E[:, 1]], axis=1); rest = length(co)
def tree(p, who): return BVHTree.FromPolygons([Vector(x) for x in p], [tuple(f.vertices) for f in me.polygons if who[f.vertices[0]]])
PAIRS = {'hammer / helmet': (of('hammer'), of('helmet')), 'hammer / throne': (of('hammer'), of('throne')), 'helmet / throne': (of('helmet'), of('throne')), 'pads / throne': (of('pad_l', 'pad_r'), of('throne')),
         'shields / bearers': (of(*(f'shield_{m}' for m in MEN)), of(*(f'bearer_{m}' for m in MEN))), 'heads / poles': (of(*(f'bearer_{m}' for m in MEN)) & (co[:, 2] > 1.52), of('pole_l', 'pole_r'))}
def cuts(p): return {k: len(tree(p, a).overlap(tree(p, b))) for k, (a, b) in PAIRS.items()}
was = cuts(co); print('     faces that cross at rest', was)
for name in poses.POSES:
    poses.make(rig, name); bpy.context.view_layer.update(); p = np.array([v.co for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices])
    if name == 'stand': check(np.abs(p - co).max() < 1e-4, 'stand: the pose of the light model')
    grow = length(p) - rest; e = E[grow.argmax()]
    check(np.percentile(grow, 99) < .06 and grow.max() < .16, f'{name}: edges grow at most {grow.max() * 100:.1f} cm, 99% under {np.percentile(grow, 99) * 100:.1f} cm; most in {PARTS[part[e[0]]]} at {co[e[0]].round(2)}')
    now = cuts(p); more = {k: f'{was[k]} -> {n}' for k, n in now.items() if n > was[k]}; check(not more or name == 'fallen', f'{name}: no gear cuts more than at rest {more}')
    low = p[of(*(f'bearer_{m}' for m in MEN)), 2].min() * 100
    check(abs(low) < (6 if name == 'fallen' else 3), f'{name}: bearers on the floor ({low:.1f} cm), all at {p[:, 2].min() * 100:.1f} cm')

bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(src, 'SK_Titan.fbx')); o, _ = common('fbx')
got = np.array([o.matrix_world @ v.co for v in o.data.vertices]); check(max(np.abs(got.min(0) - co.min(0)).max(), np.abs(got.max(0) - co.max(0)).max()) < .005, 'fbx: same size and place as the blend')
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=light); bpy.context.view_layer.update(); worst = 0, ''
for x in [x for x in bpy.data.objects if x.type == 'MESH']:
    q = np.array([TURN @ x.matrix_world @ v.co for v in x.data.vertices]); mine = co[of('pad_l', 'pad_r') if x.name == 'pads' else of(x.name)]
    far = max(np.linalg.norm(q - v, axis=1).min() for v in mine); worst = max(worst, (far, x.name))
check(worst[0] < .001, f'every point where model/light has it ({worst[0] * 1000:.2f} mm, {worst[1]})')
print('RESULT', 'FAILED' if bad else 'passed'); sys.exit(bool(bad))
