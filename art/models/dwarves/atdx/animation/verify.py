"""Check one clip of the Titan and its FBX (T559; from the Firebat, T541). build.sh runs one Blender per clip at the same time.

blender -b --factory-startup --python-exit-code 1 -P verify.py -- <out dir of make_clips.py> <clip>
"""
import json, os, sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../../../..'); sys.path[:0] = [os.path.join(HERE, '../rig'), os.path.join(HERE, '../../../../pipeline/tools')]
import pace
from titan import MEN, PAIR, PARTS
out, c = sys.argv[sys.argv.index('--') + 1:][:2]; info = json.load(open(os.path.join(out, 'clips.json'))); me_ = info[c]; last = me_['frames'][1]; ev = me_.get('events', {}); bad = []
def check(ok, text):
    print(('ok   ' if ok else 'FAIL ') + text)
    if not ok: bad.append(text)


bpy.ops.wm.open_mainfile(filepath=os.path.join(out, 'titan-clips.blend')); rig, o, sc = bpy.data.objects['Armature'], bpy.data.objects['Titan'], bpy.context.scene; me = o.data
co0 = np.array([v.co for v in me.vertices]); part = np.array([d.value for d in me.attributes['part'].data]); of = lambda *k: np.isin(part, [PARTS.index(x) for x in k]); men = of(*(f'bearer_{m}' for m in MEN))
E = np.array([e.vertices[:] for e in me.edges]); length = lambda p: np.linalg.norm(p[E[:, 0]] - p[E[:, 1]], axis=1); rest = length(co0)
G = [g.name for g in o.vertex_groups]; most = np.array([G[max(v.groups, key=lambda g: g.weight).group] for v in me.vertices])
def stand(): return {b.name: np.array(b.matrix) for b in rig.pose.bones}
def frame(clip, f): rig.animation_data.action = bpy.data.actions[clip]; sc.frame_set(f); bpy.context.view_layer.update()
faces = [tuple(f.vertices) for f in me.polygons]
CUT = {'hammer / helmet': (of('hammer'), of('helmet')), 'hammer / throne': (of('hammer'), of('throne')), 'helmet / throne': (of('helmet'), of('throne')), 'pads / throne': (of('pad_l', 'pad_r'), of('throne')), 'hammer / king': (of('hammer'), of('king') & ~np.isin(most, ['hand_r', 'lowerarm_r'])),
       'cloth / throne': (most == 'banner', of('throne')), 'shields / throne': (of(*(f'shield_{m}' for m in MEN)), of('throne', 'pole_l', 'pole_r')), 'heads / poles': (men & (co0[:, 2] > 1.52), of('pole_l', 'pole_r'))}
def only(who):
    i = np.flatnonzero(who); at = {v: n for n, v in enumerate(i)}; return i, [[at[v] for v in f] for f in faces if all(v in at for v in f)]
SETS = {k: (only(a), only(b)) for k, (a, b) in CUT.items()}
def cuts(p): return {k: len(BVHTree.FromPolygons(p[a[0]].tolist(), a[1]).overlap(BVHTree.FromPolygons(p[b[0]].tolist(), b[1]))) for k, (a, b) in SETS.items()}


was = cuts(co0); frame('Idle', 1); idle = stand(); B, C = [], []; show = ev.get('burst', last)                    # after the burst nothing is seen
for f in range(1, show + 1): frame(c, f); B.append(stand()); C.append(np.array([v.co for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices]))
C = np.array(C); gap = lambda a, b: max(np.abs(a[n] - b[n]).max() for n in a)
check(all(np.allclose(b['root'], B[0]['root']) for b in B), f'{c}: in place, root does not move')
grow = np.array([length(p) - rest for p in C]); w = np.unravel_index(grow.argmax(), grow.shape); top = {'Death': .22, 'Walk': .18, 'Run': .18, 'Burst': .18}.get(c, .16)      # .16 is the limit of rig/verify.py; full steps and a man on his knees bend more than any pose there
check(grow.max() < top and np.percentile(grow, 99, axis=1).max() < (.085 if top > .16 else .06), f'{c}: edges grow at most {grow.max() * 100:.1f} cm (frame {w[0] + 1}, {PARTS[part[E[w[1]][0]]]} at {co0[E[w[1]][0]].round(2)}), 99% under {np.percentile(grow, 99, axis=1).max() * 100:.1f}')
more = {}
for f, p in enumerate(C, 1):
    for k, n in cuts(p).items():
        if n > was[k]: more.setdefault(k, []).append((f, n - was[k]))
check(not more or c == 'Death', f'{c}: no piece cuts another more than at rest {more}')
spin = max((np.degrees(np.arccos(np.clip((np.trace(a[n][:3, :3].T @ b[n][:3, :3]) - 1) / 2, -1, 1))), n, i + 1) for i, (a, b) in enumerate(zip(B, B[1:])) for n in a); check(spin[0] < 45, f'{c}: no bone spins between frames ({spin[0]:.0f} degrees, {spin[1]} at frame {spin[2]})')
low = C[:, :, 2].min(1); print('     deep', {i + 1: (round(x * 100, 1), most[C[i][:, 2].argmin()]) for i, x in enumerate(low) if x < -.02}); check(low.min() > -.03, f'{c}: nothing in the ground ({low.min() * 100:.1f} cm at frame {low.argmin() + 1}, {PARTS[part[C[low.argmin()][:, 2].argmin()]]})')
if c in ('Idle', 'Walk', 'Run', 'Attack'): level = max(np.degrees(np.arccos(np.clip(b['body'][2, 2], -1, 1))) for b in B); check(level < .1, f'{c}: the throne stays level ({level:.2f} degrees)'); check(all(abs(b['body'][2, 3] - 1.42 - b[p][2, 3] + .95) < .001 for b in B for p in PAIR.values()), f'{c}: the poles stay on the shoulders')
feet = {(p, s): most == f'{p}_foot_{s}' for p in PAIR.values() for s in 'lr'}; soles = {k: v & (co0[:, 2] < .02) for k, v in feet.items()}; v = me_.get('walkSpeed', 0) / 100 / me_['fps']
if c in ('Idle', 'Walk', 'Run', 'Attack'):
    slide = [0]; on = np.zeros((len(C) - 1, 4), bool)
    for j, i in enumerate(soles.values()):
        for f in range(len(C) - 1):
            a, b = C[f][i], C[f + 1][i]; held = (a[:, 2] < .012) & (b[:, 2] < .012); on[f, j] = held.any()
            if held.any(): slide.append(np.abs((b - a)[held][:, 1] - v).min())
    check(max(slide) < .015, f'{c}: feet on the ground do not slide ({max(slide) * 100:.1f} cm a frame at most)'); print(f'     {c}: at least one foot of each man on the ground in {on[:, :2].any(1).mean() * 100:.0f}% of the frames')
if me_['loop']:
    k = last - 1; check(gap(B[0], B[-1]) < 1e-3, f'{c}: last frame equals the first'); bend = lambda i, b: np.linalg.norm(B[(i + 1) % k][b][:3, 3] - 2 * B[i % k][b][:3, 3] + B[(i - 1) % k][b][:3, 3])
    inner, seam = (max(bend(i, b) for i in r for b in B[0]) for r in (range(1, k - 1), (0, k - 1))); check(seam <= max(1.1 * inner, .002), f'{c}: no jerk where the loop closes ({seam * 100:.1f} cm, inside {inner * 100:.1f})')
if c == 'Attack':
    check(gap(idle, B[0]) < 1e-3 and gap(idle, B[-1]) < 1e-3, 'Attack: starts and ends on Idle frame 1'); r = ev['release'] - 1; head = np.array([p[of('hammer')].mean(0) for p in C]); reach = -head[:, 1]
    check(head[:r, 2].max() - head[0, 2] > .15 and reach[r] >= reach.max() - .03 and head[r, 2] < head[:r, 2].max(), f'Attack: the hammer goes {100 * (head[:r, 2].max() - head[0, 2]):.0f} cm up, then {100 * (reach[r] - reach[:r].min()):.0f} cm to the front, farthest at the release'); print('     Attack: middle of the hammer at the release', head[r].round(2))
    blow = dict(map(tuple, next(t for t in json.load(open(ROOT + '/content/mechanics/attack-rate.json'))['tables'] if t['id'] == 'blow-seconds')['rows']))[pace.speed_of('titan-dwarf')]; mine = (last - 1) / me_['fps']; check(.9 < blow / mine < 1.1, f'Attack: lasts {mine:.2f} s, the game wants {blow}')
if c in ('Death', 'Burst'): check(gap(idle, B[0]) < 1e-3, f'{c}: starts on Idle frame 1')
if c == 'Death':
    first = next(f for f, p in enumerate(C, 1) if p[of('throne', 'pole_l', 'pole_r'), 2].min() < .06); check(abs(first - ev['land']) <= 1, f'Death: the throne touches the ground at frame {first}, event {ev["land"]}'); check(np.abs(C[-1] - C[-8]).max() < .004, 'Death: lies still at the end')
    for n in ('throne', *(f'bearer_{m}' for m in MEN)): h = C[-1][of('throne', 'pole_l', 'pole_r') if n == 'throne' else of(n), 2].min(); check(h < .05, f'Death: {n} rests on the ground ({h * 100:.1f} cm)')
if c == 'Burst': frame(c, show + 1); check(max(v.co.z for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices) < -1, 'Burst: nothing left above the ground after the burst')
if c == 'Run':
    own = {k: i['walkSpeed'] for k, i in info.items() if 'walkSpeed' in i}; check(*pace.fitting(own, pace.of_unit('titan-dwarf'))); ok, text = pace.fitting({k: x * .765 for k, x in own.items()}, pace.of_unit('titan-dwarf')); check(ok, 'at 4.3 m high: ' + text)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(out, f'A_Titan_{c}.fbx')); r = next(x for x in bpy.data.objects if x.type == 'ARMATURE'); n = r.animation_data.action.frame_range; sc = bpy.context.scene; worst = 0
for k in (0, show // 3, show * 2 // 3, show - 1): sc.frame_set(round(n[0]) + k); worst = max(worst, max(np.linalg.norm(np.array(r.matrix_world @ r.pose.bones[b].head) - B[k][b][:3, 3]) for b in B[0]))
check({b.name for b in r.data.bones} == set(B[0]) and round(n[1] - n[0]) == last - 1 and worst < .003, f'{c}.fbx: same bones, frames and poses ({worst * 1000:.1f} mm)')
print('RESULT', 'FAILED' if bad else 'passed'); sys.exit(bool(bad))
