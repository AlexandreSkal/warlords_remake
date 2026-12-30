"""Check the rigged Gobshooter against the unit standard and its own skeleton (T675).

blender -b --factory-startup --python-exit-code 1 -P verify.py -- <dir with gobshooter.blend and SK_Gobshooter.fbx> <dir with the *-light.glb>
"""
import json, os, sys
import bpy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '../../../../..')); sys.path[:0] = [HERE]
from machine import BONES, CORD, GOBLIN, HUBS, PARTS
from poses import POSES
from state import Machine, crossing, flaps, string, torn
src, light = sys.argv[sys.argv.index('--') + 1:][:2]; limit = json.load(open(ROOT + '/content/art/unit-standard.json'))['limits']; bad = []; want = {n: p for n, p, *_ in BONES}
def check(ok, text):
    print(('ok   ' if ok else 'FAIL ') + text)
    if not ok: bad.append(text)


def common(where):
    rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE']; meshes = [o for o in bpy.data.objects if o.type == 'MESH']; check(len(rigs) == 1 and rigs[0].name == 'Armature', f'{where}: one armature named Armature')
    bones = {b.name: b.parent.name if b.parent else None for b in rigs[0].data.bones}
    check(set(bones) == set(want) | set(GOBLIN) and all(bones[n] == p for n, p in want.items()) and bones['goblin'] == 'seat' and len(bones) <= limit['bones'], f'{where}: the bones of machine.py, root on top: {len(bones)}, limit {limit["bones"]}')
    check(len(meshes) <= limit['meshes'] and len(meshes[0].data.materials) <= limit['materials'], f'{where}: one mesh, one material')
    tris = sum(len(p.vertices) - 2 for p in meshes[0].data.polygons); check(tris <= limit['triangles'], f'{where}: {tris} triangles, limit {limit["triangles"]}'); return rigs[0], meshes[0]


bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'gobshooter.blend')); rig, o = common('blend'); me = o.data
co = np.array([v.co for v in me.vertices]); num = lambda k: np.array([d.value for d in me.attributes[k].data]); part, cord = num('part'), num('cord'); of = lambda *k: np.isin(part, [PARTS.index(x) for x in k])
for name, _, at in BONES: check((rig.data.bones[name].head_local - at).length < .001, f'{name}: place as in machine.py') if (rig.data.bones[name].head_local - at).length >= .001 else None
check(abs(co[:, 2].min()) < .003, f'stands on the ground; {np.ptp(co[:, 1]):.2f} m long, bow {np.ptp(co[:, 0]):.2f} m, {co[:, 2].max():.2f} m high')
ws = [{g.group: g.weight for g in v.groups if g.weight > 0} for v in me.vertices]; names = {g.index: g.name for g in o.vertex_groups}
check(all(0 < len(w) <= 4 and abs(sum(w.values()) - 1) < 1e-3 for w in ws), 'every vertex weighted, at most 4 bones, sum 1')
check(all({names[g] for g in w} == {PARTS[part[i]]} for i, w in enumerate(ws) if PARTS[part[i]] not in ('bow', 'goblin') and not cord[i]), 'body, wheels, winch and seat are stiff, each on its own bone')
check(all({names[g] for g in w} <= set(GOBLIN) for i, w in enumerate(ws) if PARTS[part[i]] == 'goblin'), 'the goblin hangs on his own bones only')
size = {i.name: i.size[0] for i in bpy.data.images if i.users and i.size[0]}; check(size == {'gobshooter_color': limit['colorTexture'], 'gobshooter_normal': limit['otherTexture'], 'gobshooter_orm': limit['otherTexture']}, f'one texture set at the sizes of the standard: {size}')
uv = np.array([l.uv for l in me.uv_layers[0].data]); check(len(me.uv_layers) == 1 and uv.min() >= -1e-4 and uv.max() <= 1.0001, 'one UV set inside the picture')
for w in HUBS: m = (co[of(w)].min(0) + co[of(w)].max(0)) / 2; check(np.abs(m[1:] - np.array(HUBS[w])[1:]).max() < .004, f'{w} turns round its own middle')
edges = np.array([e.vertices[:] for e in me.edges]); it = Machine(rig, o); length = lambda p, e: np.linalg.norm(p[e[:, 0]] - p[e[:, 1]], axis=1); wood = edges[of('bow')[edges[:, 0]] & (cord[edges[:, 0]] == 0)]; skin = edges[of('goblin')[edges[:, 0]]]; skin = skin[length(co, skin) > .012]
cloth = flaps(me, part); print('flaps', len(cloth[0]), 'faces'); ropes = [np.array([i for i in np.flatnonzero(cord == 1) if (co[i, 0] > 0) == side and lo < np.linalg.norm(co[i] - np.array(CORD['l' if side else 'r'][0])) < hi]) for side in (True, False) for lo, hi in ((-1, .055), (.055, .5), (.5, 1.83), (1.83, 9))]; print('rings', [len(r) for r in ropes])
THICK = dict(seated=.95, rolling=.95, wave=.9, start=.75, shot=.6, flying=.6, wreck=.4)      # it gets thinner as it gets shorter
for name, state in POSES.items():
    it.set(state); bpy.context.view_layer.update(); p = np.array([v.co for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices])
    low = {k: p[of(k), 2].min() * 100 for k in PARTS}; k = min(low, key=low.get); check(low[k] > -.6, f'{name}: nothing under the ground, lowest {k} {low[k]:.1f} cm'); check(max(abs(low[w]) for w in HUBS) < .7, f'{name}: both wheels on the ground')
    g = length(p, wood) / length(co, wood); check(.6 < g.min() and g.max() < 1.6, f'{name}: edges of the bow {g.min():.2f} to {g.max():.2f} of their length')
    thick = [np.linalg.norm(p[r] - p[r].mean(0), axis=1).mean() / np.linalg.norm(co[r] - co[r].mean(0), axis=1).mean() for r in ropes]; flat = [np.linalg.svd(p[r] - p[r].mean(0))[1] for r in ropes]; check(min(thick) > THICK[name] and min(s[1] / s[0] for s in flat) > .75, f'{name}: the string stays a round rope, {min(thick) * 100:.0f} % of its thickness, {THICK[name] * 100:.0f} wanted')
    size = [np.linalg.norm(np.array(rig.pose.bones['cord_' + s].matrix)[:3, :3], axis=0) for s in 'lr']; check(max(np.ptp(x) for x in size) < 1e-3, f'{name}: the string grows evenly, as the game wants'); x = string(me, p, part, cord); check(not x, f'{name}: the string passes through nothing {x or ""}')
    if state.get('gob', 1): w = max(it.gob.wrist(it.m, s) for s in 'lr'); check(w < 75, f'{name}: his hands turn {w:.0f} degrees against the forearms')
    if state.get('gob', 1): n = torn(p, cloth); check(n == 0, f'{name}: his arms pass through no shoulder flap ({n})')
    if state.get('lies'): z = p[of('goblin'), 2]; print(f'     {name}: {(z < .05).sum()} points of him within 5 cm of the ground')
    if state.get('loose'): x = crossing(me, p, part); check(not x, f'{name}: the loose wheels lie clear of the rest {x or ""}')
    if name == 'seated': check(np.abs(p - co).max() < 2e-3, f'seated: the pose of gob.py is the model itself ({np.abs(p - co).max() * 1000:.1f} mm)')
    if state.get('gob', 1): g = length(p, skin) / length(co, skin); q = np.percentile(g, [1, 99]); check(q[0] > .35 and q[1] < 2.2, f'{name}: skin of the goblin {q[0]:.2f} to {q[1]:.2f} (1 to 99 %), worst {g.min():.2f} and {g.max():.2f}')
    else: check(np.ptp(p[of('goblin')], axis=0).max() < .001, f'{name}: the goblin is gone')
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(src, 'SK_Gobshooter.fbx')); rig, o = common('fbx')
got = np.array([o.matrix_world @ v.co for v in o.data.vertices]); check(np.abs(got.min(0) - co.min(0)).max() < .005 and np.abs(got.max(0) - co.max(0)).max() < .005, 'fbx: same size and place as the blend')
bpy.ops.wm.read_factory_settings(use_empty=True); worst = 0                                          # the joined parts sit where the accepted light model has them
for k in ('body', 'bow', 'winch', 'seat', 'wheel', 'goblin'):
    for x in list(bpy.data.objects): bpy.data.objects.remove(x)
    bpy.ops.import_scene.gltf(filepath=os.path.join(light, k + '-light.glb')); bpy.context.view_layer.update(); x = next(x for x in bpy.data.objects if x.type == 'MESH')
    q = np.array([x.matrix_world @ v.co for v in x.data.vertices]); mine = co[of('wheel_fl' if k == 'wheel' else k)]; worst = max(worst, np.abs(q.min(0) - mine.min(0)).max(), np.abs(q.max(0) - mine.max(0)).max())
check(worst < .001, f'every part where model/light has it ({worst * 1000:.2f} mm)')
print('RESULT', 'FAILED' if bad else 'passed'); sys.exit(bool(bad))
