"""Check the clips of the Battering Ram (T433, from the Ballista, T316).

blender -b --factory-startup --python-exit-code 1 -P verify.py -- <out dir of make_clips.py> [A_BatteringRam_*.fbx from export.py]
"""
import json, os, sys
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../../../..'); sys.path[:0] = [os.path.join(HERE, '../rig'), os.path.join(HERE, '../../../../pipeline/tools')]
import pace
from machine import HUBS
out, *fbx = sys.argv[sys.argv.index('--') + 1:]; load = lambda p: json.load(open(p)); info = load(os.path.join(out, 'clips.json')); bad = []


def check(ok, text):
    print('ok  ' if ok else 'FAIL', text)
    if not ok: bad.append(text)


bpy.ops.wm.open_mainfile(filepath=os.path.join(out, 'asba-clips.blend')); rig, mesh, sc = bpy.data.objects['Armature'], bpy.data.objects['BatteringRam'], bpy.context.scene; me = mesh.data
names = {g.index: g.name for g in mesh.vertex_groups}; bone = np.array([names[v.groups[0].group] for v in me.vertices]); co0 = np.array([v.co for v in me.vertices]); faces = [tuple(p.vertices) for p in me.polygons]; first = bone[[f[0] for f in faces]]
LOG, STILL = ('log', 'head', 'ends_f', 'ends_r'), ('body', 'frame_f', 'frame_m', 'frame_r', 'pole', *HUBS)


def sample(clip):
    rig.animation_data.action = bpy.data.actions[clip]; B, C = [], []
    for f in range(info[clip]['frames'][0], info[clip]['frames'][1] + 1):
        sc.frame_set(f); m = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); C.append(co.reshape(-1, 3)); B.append({b.name: np.array(b.matrix) for b in rig.pose.bones})
    return B, np.array(C)


def cuts(p, a, b):
    """Pairs of bones of a and b whose faces cut each other."""
    ia, ib = (np.flatnonzero(np.isin(first, k)) for k in (a, b)); tree = lambda i: BVHTree.FromPolygons(p.tolist(), [faces[j] for j in i])
    return {(str(first[ia[i]]), str(first[ib[j]])) for i, j in tree(ia).overlap(tree(ib))}


def turn(a, b): return np.degrees(np.arccos(np.clip((np.trace(a[:3, :3].T @ b[:3, :3]) - 1) / 2, -1, 1)))
gap = lambda a, b: max(np.abs(a[n] - b[n]).max() for n in a); data = {c: sample(c) for c in info}; stand = data['Idle'][0][0]
rest = cuts(co0, HUBS, STILL[:5])
for c, (B, C) in data.items():
    check(all(np.allclose(b['root'], B[0]['root']) for b in B), f'{c}: in place, root does not move')
    low = C[..., 2].min(); check(low > -.012, f'{c}: nothing under the floor ({low * 100:.1f} cm)')
    ground = np.array([[p[bone == w][:, 2].min() for w in HUBS] for p in C]); check(np.abs(ground).max() < .012, f'{c}: every wheel stays on the floor ({np.abs(ground).max() * 100:.1f} cm)')
    spin, who, when = max((turn(a[n], b[n]), n, i + 1) for i, (a, b) in enumerate(zip(B, B[1:])) for n in a if n[:4] != 'ends'); check(spin < 45, f'{c}: no bone spins between frames ({spin:.0f} degrees, {who} at frame {when}; loose rope ends left out)')
    if c != 'Death':
        hits = {i + 1: x for i, p in enumerate(C) if (x := cuts(p, LOG, STILL))}; check(not hits, f'{c}: log, head and rope ends touch neither frames, spikes nor wheels {hits or ""}')
        hits = set().union(*(cuts(p, HUBS, STILL[:5]) for p in C)) - rest; check(not hits, f'{c}: the rocking carriage does not rub on the wheels {hits or ""}')
        tilt = max(abs(np.degrees(np.arcsin(b['log'][2, 1]))) for b in B); check(tilt < 2, f'{c}: the log stays level ({tilt:.1f} degrees)')
for c in ('Idle', 'Walk', 'Run'):
    B = data[c][0]; k = len(B) - 1; check(gap(B[0], B[-1]) < 1e-3, f'{c}: last frame equals the first')
    bend = lambda i, b: np.linalg.norm(B[(i + 1) % k][b][:3, 3] - 2 * B[i % k][b][:3, 3] + B[(i - 1) % k][b][:3, 3]); inner, seam = (max(bend(i, b) for i in r for b in B[0]) for r in (range(1, k - 1), (0, k - 1))); check(seam <= max(1.1 * inner, .002), f'{c}: no jerk where the loop closes ({seam * 100:.2f} cm, inside {inner * 100:.2f})')
own = {}
for c in ('Walk', 'Run'):
    B, C = data[c]; w = np.array([[np.degrees(np.arctan2(b[n][2, 1], b[n][1, 1])) for n in HUBS] for b in B]); step = np.diff(np.unwrap(w, period=360, axis=0), axis=0); step = step if step.mean() > 0 else -step
    top = np.argmax(co0[:, 2] * (bone == 'wheel_fl')); check(C[1][top, 1] < C[0][top, 1], f'{c}: the top of the wheels goes forward')
    check(np.ptp(step) < .05, f'{c}: all wheels turn evenly, {step.mean():.1f} degrees a frame'); own[c] = np.radians(step.mean()) * .34 * 100 * info[c]['fps']; check(abs(own[c] - info[c]['rollSpeed']) < 1, f'{c}: rolls {own[c]:.0f} cm/s, as in clips.json')
check(*pace.fitting(own, pace.of_unit('battering-ram')))

B, C = data['Attack']; check(gap(stand, B[0]) < 1e-3 and gap(stand, B[-1]) < 1e-3, 'Attack: starts and ends on Idle frame 1'); nose = C[:, bone == 'head'][..., 1].min(1); hit = info['Attack']['events']['hit'] - 1
check(nose.argmin() == hit, f'Attack: the head is farthest forward on frame {hit + 1}, the hit'); print(f'     the head goes {100 * (nose.max() - nose[0]):.0f} cm back and {100 * (nose[0] - nose[hit]):.0f} cm past its rest; fastest {np.abs(np.diff(nose)).max() * 24:.1f} m/s')
speed = -np.diff(nose); check(speed[hit - 1] >= speed[:hit].max() - 1e-6, 'Attack: the log is fastest when it lands')
blow = dict(map(tuple, next(t for t in load(ROOT + '/content/mechanics/attack-rate.json')['tables'] if t['id'] == 'blow-seconds')['rows']))[pace.speed_of('battering-ram')]; mine = (len(C) - 1) / info['Attack']['fps']; check(.9 < blow / mine < 1.1, f'Attack: lasts {mine:.2f} s, the game wants {blow}')

B, C = data['Death']; check(gap(stand, B[0]) < 1e-3, 'Death: starts on Idle frame 1'); check(np.abs(C[-1] - C[-6]).max() < .005, 'Death: lies still at the end')
under = C[-1][bone == 'body']; f, r = under[under[:, 1] < -.5][:, 2].min(), under[under[:, 1] > .5][:, 2].min(); check(max(f, r) < .06, f'Death: the carriage lies on the ground in front ({f * 100:.1f} cm) and behind ({r * 100:.1f})')
check(abs(C[-1][bone == 'head'][:, 2].min()) < .01, 'Death: the head lies on the ground')
end = cuts(C[-1], (*HUBS, 'head'), ('body', 'log', 'pole', 'frame_f', 'frame_m', 'frame_r', 'sling_f', 'sling_r')); check(not end, f'Death: in the wreck no wheel nor the head cuts the rest {end or ""}')
for w in HUBS: print('     ', w, 'cuts the carriage at frames', [i + 1 for i, p in enumerate(C) if cuts(p, (w,), ('body',))])
print('     log cuts at the end', cuts(C[-1], ('log',), ('body', 'pole', 'frame_f', 'frame_m', 'frame_r')))
step = np.abs(np.diff(C, axis=0)).max((1, 2)); check(step.max() < .3, f'Death: nothing jumps, fastest point {step.max() * 100:.0f} cm at frame {step.argmax() + 1}, {bone[np.abs(np.diff(C, axis=0)).max(2)[step.argmax()].argmax()]}')
bones = {b.name for b in rig.data.bones}
for path in fbx:
    c = os.path.basename(path)[:-4].split('_')[-1]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=path); r = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); n = r.animation_data.action.frame_range; sc = bpy.context.scene
    check({b.name for b in r.data.bones} == bones and round(n[1] - n[0]) == info[c]['frames'][1] - 1, f'{c}.fbx: same bones, {info[c]["frames"][1]} frames'); worst = turned = 0
    for k in (0, len(data[c][0]) // 3, len(data[c][0]) * 2 // 3, len(data[c][0]) - 1):
        sc.frame_set(round(n[0]) + k)
        for b in bones: g = np.array(r.matrix_world @ r.pose.bones[b].matrix); w = data[c][0][k][b]; worst = max(worst, np.linalg.norm(g[:3, 3] - w[:3, 3])); turned = max(turned, np.abs(g[:3, :3] - w[:3, :3]).max())
    check(worst < .003 and turned < .01, f'{c}.fbx: same poses and turns as the source ({worst * 1000:.1f} mm, {turned:.3f})')
print('RESULT', 'failed: ' + '; '.join(bad) if bad else 'passed'); sys.exit(bool(bad))
