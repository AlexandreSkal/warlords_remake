"""Check the rigged Titan of the Orcs against the unit standard, his bones and the light model he comes from (T676).

agents/with-ram.py 1 -- blender -b --factory-startup --python-exit-code 1 -P verify.py -- <dir of rig.py> <titan-light.glb> <seated.npz>
"""
import json, os, sys
import bpy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '../../../../..')); sys.path[:0] = [HERE, ROOT + '/art/pipeline/tools']
import join_unit as ju
import titan
src, light, npz = sys.argv[sys.argv.index('--') + 1:][:3]; titan.joints(np.load(npz)); limit = json.load(open(ROOT + '/content/art/unit-standard.json'))['limits']; bad = []
def check(ok, text):
    print(('ok   ' if ok else 'FAIL ') + text)
    if not ok: bad.append(text)


def common(where):
    rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE']; m = [o for o in bpy.data.objects if o.type == 'MESH']; check(len(rigs) == 1 and rigs[0].name == 'Armature', f'{where}: one armature named Armature')
    check({b.name: b.parent.name if b.parent else None for b in rigs[0].data.bones} == titan.PARENT and len(titan.BONES) <= limit['bones'], f'{where}: the bones of titan.py, root on top: {len(titan.BONES)}, limit {limit["bones"]}')
    n = ju.count(m[0]); check(len(m) == 1 and len(m[0].data.materials) == 1 and n <= limit['triangles'], f'{where}: one mesh, one material, {n} triangles, limit {limit["triangles"]}'); return m[0], rigs[0]


bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'titan-orc.blend')); o, rig = common('blend'); me = o.data; co = ju.points(o)
check(all((rig.data.bones[n].matrix_local.translation - at).length < .001 for n, _, at, _ in titan.BONES), 'every joint as in titan.py')
check(abs(co[:, 2].min()) < .002 and abs(np.ptp(co[:, 1]) - titan.lizard.LONG) < .01, f'claws on the floor, {np.ptp(co[:, 1]):.2f} m long, {np.ptp(co[:, 0]):.2f} wide, {co[:, 2].max():.2f} high')
W = [{g.group: g.weight for g in v.groups if g.weight > 0} for v in me.vertices]; check(all(0 < len(w) <= 4 and abs(sum(w.values()) - 1) < 1e-3 for w in W), 'every point weighted, at most 4 bones, sum 1')
name = {g.index: g.name for g in o.vertex_groups}; wrong = sum(w > .02 and name[g][-2:] in ('_l', '_r') and co[i, 0] * (1 if name[g][-1] == 'l' else -1) < 0 for i, q in enumerate(W) for g, w in q.items()); check(wrong == 0, f'no point follows a limb of the other side ({wrong})')
size = {i.name: i.size[0] for i in bpy.data.images if i.users and i.size[0]}; check(size == {'T_TitanOrc_color': limit['colorTexture'], 'T_TitanOrc_normal': limit['otherTexture'], 'T_TitanOrc_orm': limit['otherTexture']}, f'one texture set at the sizes of the standard {size}')
uv = np.array([l.uv for l in me.uv_layers[0].data]); check(len(me.uv_layers) == 1 and uv.min() >= -1e-4 and uv.max() <= 1.0001 and len(ju.folded(o)) < 10, 'one UV set inside the picture, pieces not on top of each other')
E = np.array([e.vertices[:] for e in me.edges]); L = lambda p: np.linalg.norm(p[E[:, 0]] - p[E[:, 1]], axis=1); rest = L(co)
for n, k in titan.POSES.items():
    short = titan.pose(rig, k); bpy.context.view_layer.update(); p = np.array([v.co for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices]); grow = L(p) - rest; e = E[grow.argmax()]
    check(grow.max() < .10 and np.percentile(grow, 99) < .02, f'{n}: edges grow at most {grow.max() * 100:.1f} cm at {co[e[0]].round(2)}, 99% under {np.percentile(grow, 99) * 100:.1f}'); check(max(map(abs, short.values())) < .02, f'{n}: paws and fists are reached')
    if n != 'fallen': check(abs(p[:, 2].min()) < .02, f'{n}: lowest point {p[:, 2].min() * 100:.1f} cm')
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(src, 'SK_TitanOrc.fbx')); f, _ = common('fbx'); q = np.array([f.matrix_world @ v.co for v in f.data.vertices]); check(max(abs(q.min(0) - co.min(0)).max(), abs(q.max(0) - co.max(0)).max()) < .005, 'fbx: same size and place')
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=light); bpy.context.view_layer.update(); x = next(i for i in bpy.data.objects if i.type == 'MESH'); q = np.array([x.matrix_world @ v.co for v in x.data.vertices])
check(max(abs(q.min(0) - co.min(0)).max(), abs(q.max(0) - co.max(0)).max()) < .002, 'same shape as model/light'); print('RESULT', 'FAILED' if bad else 'passed'); sys.exit(bool(bad))
