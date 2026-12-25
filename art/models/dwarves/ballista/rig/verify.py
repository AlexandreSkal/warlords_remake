"""Check the rigged Ballista against the unit standard and its own skeleton (T314).

blender -b --factory-startup --python-exit-code 1 -P verify.py -- <dir with ballista.blend and SK_Ballista.fbx> <dir with the *-light.glb>
"""
import json, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '../../../../..')); sys.path[:0] = [HERE]
import poses
from machine import BONES, HUBS, PARTS, SCALE, SLOPE
src, light = sys.argv[sys.argv.index('--') + 1:][:2]; limit = json.load(open(ROOT + '/content/art/unit-standard.json'))['limits']; bad = []
def check(ok, text):
    print(('ok   ' if ok else 'FAIL ') + text)
    if not ok: bad.append(text)


def common(where):
    rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE']; meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    check(len(rigs) == 1 and rigs[0].name == 'Armature', f'{where}: one armature named Armature')
    bones = {b.name: b.parent.name if b.parent else None for b in rigs[0].data.bones}
    check(bones == {n: p for n, p, *_ in BONES} and len(bones) <= limit['bones'], f'{where}: the bones of machine.py, root on top: {len(bones)}, limit {limit["bones"]}')
    check(len(meshes) <= limit['meshes'] and len(meshes[0].data.materials) <= limit['materials'], f'{where}: one mesh, one material')
    tris = sum(len(p.vertices) - 2 for p in meshes[0].data.polygons); check(tris <= limit['triangles'], f'{where}: {tris} triangles, limit {limit["triangles"]}')
    return rigs[0], meshes[0]


bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'ballista.blend')); rig, o = common('blend'); me = o.data
co = np.array([v.co for v in me.vertices]); num = lambda k: np.array([d.value for d in me.attributes[k].data]); part, string = num('part'), num('cord') == 1; of = lambda *k: np.isin(part, [PARTS.index(x) for x in k])
for name, _, at, axes in BONES:
    m = rig.data.bones[name].matrix_local
    if max(abs(x) for r in (m.to_3x3() - axes) for x in r) > .001 or (m.translation - at).length > .001: check(False, f'{name}: place and axes as in machine.py')
check(abs(co[:, 2].min()) < .003, f'wheels on the floor, {co[~of("bolt"), 2].max():.2f} m to the bow, {np.ptp(co[~of("bolt"), 1]):.2f} m long without the bolt')
ws = [{g.group: g.weight for g in v.groups if g.weight > 0} for v in me.vertices]; names = {g.index: g.name for g in o.vertex_groups}
check(all(0 < len(w) <= 4 and abs(sum(w.values()) - 1) < 1e-3 for w in ws), 'every vertex weighted, at most 4 bones, sum 1')
check(all({names[g] for g in w} == {PARTS[part[i]]} for i, w in enumerate(ws) if PARTS[part[i]] != 'bow'), 'every part but the bow is stiff on its own bone')
size = {i.name: i.size[0] for i in bpy.data.images if i.users and i.size[0]}; print('     pictures', size)
check(size == {'ballista_color': limit['colorTexture'], 'ballista_normal': limit['otherTexture'], 'ballista_orm': limit['otherTexture']}, 'one texture set at the sizes of the standard: colour, normal, ORM')
uv = np.array([l.uv for l in me.uv_layers[0].data]); check(len(me.uv_layers) == 1 and uv.min() >= -1e-4 and uv.max() <= 1.0001, 'one UV set inside the picture')
hub = {w: (co[of(w)].min(0) + co[of(w)].max(0)) / 2 for w in HUBS}
check(all(np.abs(hub[w][1:] - np.array(HUBS[w])[1:]).max() < .004 for w in HUBS), 'every wheel turns round its own middle')


def shape():
    p = np.array([v.co for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices]); return p


edges = np.array([e.vertices[:] for e in me.edges]); wood = edges[of('bow')[edges[:, 0]] & ~string[edges[:, 0]]]; length = lambda p, e: np.linalg.norm(p[e[:, 0]] - p[e[:, 1]], axis=1)
rest = length(co, wood); left = lambda p: p[string & (co[:, 0] > .5)].mean(0); right = lambda p: p[string & (co[:, 0] < -.5)].mean(0)
for name in poses.POSES:
    poses.make(rig, name); bpy.context.view_layer.update(); p = shape(); wreck = name == 'wreck'
    low = {k: p[of(k), 2].min() * 100 for k in PARTS}; k = min(low, key=low.get); check(low[k] > (-3 if wreck else -.6), f'{name}: nothing under the floor, lowest {k} {low[k]:.1f} cm')
    if not wreck: check(max(abs(low[w]) for w in HUBS) < .7, f'{name}: four wheels on the floor')
    grow = length(p, wood) / rest; check(.6 < grow.min() and grow.max() < 1.5, f'{name}: edges of the bow {grow.min():.2f} to {grow.max():.2f} of their length')
    a, b = left(p), right(p); mid = p[string & (abs(co[:, 0]) < .1)].mean(0); span = np.linalg.norm(a - b)
    print(f'     {name}: bow {span:.2f} m from tip to tip, half string {np.linalg.norm(a - mid):.2f} m')
    if not wreck: check(abs(np.linalg.norm(a - mid) - np.linalg.norm(b - mid)) < .01, f'{name}: both halves of the bow alike')
    if name == 'empty':
        off = (mid - (a + b) / 2) @ np.array(SLOPE); check(abs(off) < .05, f'empty: string straight between the tips ({off * 100:.1f} cm)'); check(np.ptp(p[of('bolt')], axis=0).max() < .001, 'empty: the bolt is gone')
        rail = p[of('stock') & (abs(co[:, 0]) < .1)]; near = abs(rail[:, 1] - mid[1]) < .9
        up = np.array(Vector((0, SLOPE.z, -SLOPE.y))); check(p[string & (abs(co[:, 0]) < .1)].dot(up).min() > np.percentile(rail.dot(up), 50) - .01, 'empty: the string lies over the stock')
    if name == 'drawn': drawn = span
    if name == 'loaded': loaded = span; check(np.abs(p - co).max() < 1e-4, 'loaded: the pose without keys is the model')
check(drawn < loaded - .1, f'the bow closes {100 * (loaded - drawn):.0f} cm when it is drawn')

bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(src, 'SK_Ballista.fbx')); rig, o = common('fbx')
got = np.array([o.matrix_world @ v.co for v in o.data.vertices]); check(np.abs(got.min(0) - co.min(0)).max() < .005 and np.abs(got.max(0) - co.max(0)).max() < .005, 'fbx: same size and place as the blend')
if light:                                                                                        # the joined parts sit where the accepted light model has them
    bpy.ops.wm.read_factory_settings(use_empty=True); worst = 0
    for k in ('body', 'stock', 'bow', 'winch', 'bolt', 'wheel'):
        for x in list(bpy.data.objects): bpy.data.objects.remove(x)
        bpy.ops.import_scene.gltf(filepath=os.path.join(light, k + '-light.glb')); bpy.context.view_layer.update(); x = next(x for x in bpy.data.objects if x.type == 'MESH')
        q = np.array([x.matrix_world @ v.co for v in x.data.vertices]) * SCALE; mine = co[of('wheel_fl' if k == 'wheel' else k)]; worst = max(worst, np.abs(q.min(0) - mine.min(0)).max(), np.abs(q.max(0) - mine.max(0)).max())
    check(worst < .001, f'every part where model/light has it ({worst * 1000:.2f} mm)')
print('RESULT', 'FAILED' if bad else 'passed'); sys.exit(bool(bad))
