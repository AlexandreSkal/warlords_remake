"""Check the clips of the Catapult (T508, from the Battering Ram, T433).

blender -b --factory-startup --python-exit-code 1 -P verify.py -- <out dir of make_clips.py> [only=Attack,...] [A_Catapult_*.fbx from export.py]
only: the slow checks (what cuts what) of these clips alone, to run the clips side by side; without it, all of them.
"""
import json, os, sys
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../../../..'); sys.path[:0] = [os.path.join(HERE, '../rig'), os.path.join(HERE, '../../../../pipeline/tools')]
import pace
from machine import HUBS, SCALE
RADIUS = .35
out, *fbx = sys.argv[sys.argv.index('--') + 1:]; pick = [a[5:].split(',') for a in fbx if a[:5] == 'only=']; fbx = [a for a in fbx if a[:5] != 'only=']; load = lambda p: json.load(open(p)); info = load(os.path.join(out, 'clips.json')); bad = []


def check(ok, text):
    print('ok  ' if ok else 'FAIL', text)
    if not ok: bad.append(text)


bpy.ops.wm.open_mainfile(filepath=os.path.join(out, 'asca-clips.blend')); rig, mesh, sc = bpy.data.objects['Armature'], bpy.data.objects['Catapult'], bpy.context.scene; me = mesh.data
names = {g.index: g.name for g in mesh.vertex_groups}; bone = np.array([names[v.groups[0].group] for v in me.vertices]); co0 = np.array([v.co for v in me.vertices]); faces = [tuple(p.vertices) for p in me.polygons]; first = bone[[f[0] for f in faces]]
near = [[] for _ in co0]; piece = [-1] * len(co0)
for e in me.edges: a, b = e.vertices; near[a].append(b); near[b].append(a)
for i in range(len(co0)):                                                                        # number of the loose piece of every point
    todo = [i] if piece[i] < 0 else []
    while todo: j = todo.pop(); piece[j] = i; todo += [k for k in near[j] if piece[k] < 0]
mid = np.array([co0[list(f)].mean(0) for f in faces])                                            # hangers round their pin turn on each other: left out, as in ../rig/verify.py
skip = (first == 'arm') & (abs(mid[:, 1] + 1.38 * SCALE) < .2) & (abs(mid[:, 0]) > .15 * SCALE) | (first == 'weight') & (mid[:, 2] > 2.95 * SCALE)
SLING, WEIGHT = ('cord', 'pouch', 'ball'), ('weight',); FIXED = ('body', 'tower_l', 'tower_r', 'winch', 'lever_l', 'lever_r', *HUBS)
GROUPS = [(WEIGHT, FIXED + ('arm',)), (SLING, FIXED + ('arm', 'weight')), (('arm',), FIXED), (('lever_l', 'lever_r'), ('body', 'tower_l', 'tower_r', *HUBS)), (tuple(HUBS), ('body', 'tower_l', 'tower_r', 'winch'))]


def sample(clip):
    rig.animation_data.action = bpy.data.actions[clip]; B, C = [], []
    for f in range(info[clip]['frames'][0], info[clip]['frames'][1] + 1):
        sc.frame_set(f); m = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); C.append(co.reshape(-1, 3)); B.append({b.name: np.array(b.matrix) for b in rig.pose.bones})
    return B, np.array(C)


def touch(p, a, b, all_faces=False):
    """Pairs of loose pieces of the bones a and b whose faces cut each other."""
    ia, ib = (np.flatnonzero(np.isin(first, k) & (all_faces | ~skip)) for k in (a, b)); tree = lambda i: BVHTree.FromPolygons(p.tolist(), [faces[j] for j in i])
    return {(piece[faces[ia[i]][0]], piece[faces[ib[j]][0]], str(first[ia[i]]), str(first[ib[j]])) for i, j in tree(ia).overlap(tree(ib))}


def pure(m): m = m[:3, :3]; s = np.cbrt(abs(np.linalg.det(m))); return m / s if s > 1e-3 else None
def turn(a, b): a, b = pure(a), pure(b); return 0 if a is None or b is None else np.degrees(np.arccos(np.clip((np.trace(a.T @ b) - 1) / 2, -1, 1)))
gap = lambda a, b: max(np.abs(a[n] - b[n]).max() for n in a); data = {c: sample(c) for c in info}; stand = data['Idle'][0][0]
slow = lambda c: not pick or c in pick[0]; rest = [touch(co0, *g) for g in GROUPS]
for c, (B, C) in data.items():
    check(all(np.allclose(b['root'], B[0]['root']) for b in B), f'{c}: in place, root does not move')
    low = C[..., 2].min(); check(low > -.012, f'{c}: nothing under the floor ({low * 100:.1f} cm)')
    ground = np.array([[p[bone == w][:, 2].min() for w in HUBS] for p in C]); check(np.abs(ground).max() < .012, f'{c}: every wheel stays on the floor ({np.abs(ground).max() * 100:.1f} cm)')
    spin, who, when = max((turn(a[n], b[n]), n, i + 1) for i, (a, b) in enumerate(zip(B, B[1:])) for n in a); check(spin < 45, f'{c}: no bone spins between frames ({spin:.0f} degrees, {who} at frame {when})')
    if c != 'Death' and slow(c):
        hits = {i + 1: x for i, p in enumerate(C) if (x := {h[2:] for g, r in zip(GROUPS, rest) for h in touch(p, *g) - r})}; check(not hits, f'{c}: arm, counterweight, sling, levers and wheels cut nothing {hits or ""}')
for c in ('Idle', 'Walk', 'Run'):
    B = data[c][0]; k = len(B) - 1; check(gap(B[0], B[-1]) < 1e-3, f'{c}: last frame equals the first')
    bend = lambda i, b: np.linalg.norm(B[(i + 1) % k][b][:3, 3] - 2 * B[i % k][b][:3, 3] + B[(i - 1) % k][b][:3, 3]); inner, seam = (max(bend(i, b) for i in r for b in B[0]) for r in (range(1, k - 1), (0, k - 1))); check(seam <= max(1.1 * inner, .002), f'{c}: no jerk where the loop closes ({seam * 100:.2f} cm, inside {inner * 100:.2f})')
own = {}
for c in ('Walk', 'Run'):
    B, C = data[c]; w = np.array([[np.degrees(np.arctan2(b[n][2, 1], b[n][1, 1])) for n in HUBS] for b in B]); step = np.diff(np.unwrap(w, period=360, axis=0), axis=0); step = step if step.mean() > 0 else -step
    top = np.argmax(co0[:, 2] * (bone == 'wheel_fl')); check(C[1][top, 1] < C[0][top, 1], f'{c}: the top of the wheels goes forward')
    check(np.ptp(step) < .05, f'{c}: all wheels turn evenly, {step.mean():.1f} degrees a frame'); own[c] = np.radians(step.mean()) * RADIUS * 100 * info[c]['fps']; check(abs(own[c] - info[c]['rollSpeed']) < 1, f'{c}: rolls {own[c]:.0f} cm/s, as in clips.json')
check(*pace.fitting(own, pace.of_unit('catapult')))

B, C = data['Attack']; check(gap(stand, B[0]) < .03 and gap(B[0], B[-1]) < 1e-3, f'Attack: starts and ends loaded, as Idle frame 1 (gap {gap(stand, B[0]):.3f})'); go = info['Attack']['events']['release'] - 1
size = np.ptp(C[:, bone == 'ball'], axis=1).max(1); check(size[:go].min() > .3 and size[go] < .001 and size[-1] > .3, f'Attack: the ball is there until frame {go}, gone at the release, frame {go + 1}, and a new one lies in the sling at the end')
fly = C[go - 1][bone == 'ball'].mean(0) - C[go - 2][bone == 'ball'].mean(0); check(fly[1] < 0, f'Attack: the ball leaves to the front, {np.linalg.norm(fly) * 24:.0f} m/s, {np.degrees(np.arctan2(fly[2], -fly[1])):.0f} degrees up, from {np.round(C[go - 1][bone == "ball"].mean(0), 2)} m')
blow = dict(map(tuple, next(t for t in load(ROOT + '/content/mechanics/attack-rate.json')['tables'] if t['id'] == 'blow-seconds')['rows']))[pace.speed_of('catapult')]; mine = (len(C) - 1) / info['Attack']['fps']; check(.9 < blow / mine < 1.1, f'Attack: lasts {mine:.2f} s, the game wants {blow}')

B, C = data['Death']; check(gap(stand, B[0]) < .03, 'Death: starts as Idle frame 1'); check(np.abs(C[-1] - C[-6]).max() < .005, 'Death: lies still at the end')
under = C[-1][bone == 'body']; f, r = under[under[:, 1] < -.5][:, 2].min(), under[under[:, 1] > .5][:, 2].min(); check(max(f, r) < .06, f'Death: the chassis lies on the ground in front ({f * 100:.1f} cm) and behind ({r * 100:.1f})')
for n in ('weight', 'ball', 'pouch', 'tower_l'): z = C[-1][bone == n][:, 2].min(); check(abs(z) < .02, f'Death: {n} lies on the ground ({z * 100:.1f} cm)')
if slow('Death'):
    LOOSE = (*HUBS, 'weight', 'ball', 'pouch'); end = {h[2:] for n in LOOSE for h in touch(C[-1], (n,), tuple(x for x in set(first) if x != n), True)}; end = {h for h in end if set(h) != {'pouch', 'cord'}}; check(not end, f'Death: in the wreck no wheel, counterweight, ball nor sling cuts another part {end or ""}')
    for a, b in (('weight', ('body', 'tower_l', 'tower_r', 'wheel_fl', 'wheel_fr')), ('tower_l', ('body', 'arm', 'wheel_fl', 'wheel_rl')), ('tower_r', ('arm', 'wheel_fr', 'wheel_rr')), ('arm', ('body', 'winch', 'lever_l', 'lever_r')), *((w, ('body',)) for w in HUBS)):
        base = touch(co0, (a,), b); print('     ', a, 'cuts', {h[3]: [i + 1 for i, p in enumerate(C) if any(x[3] == h[3] for x in touch(p, (a,), b) - base)] for p in C[::3] for h in touch(p, (a,), b) - base})
step = np.abs(np.diff(C, axis=0)).max((1, 2)); check(step.max() < .36, f'Death: nothing jumps, fastest point {step.max() * 100:.0f} cm at frame {step.argmax() + 1}, {bone[np.abs(np.diff(C, axis=0)).max(2)[step.argmax()].argmax()]}')
bones = {b.name for b in rig.data.bones}
for path in fbx:
    c = os.path.basename(path)[:-4].split('_')[-1]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=path); r = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); n = r.animation_data.action.frame_range; sc = bpy.context.scene
    check({b.name for b in r.data.bones} == bones and round(n[1] - n[0]) == info[c]['frames'][1] - 1, f'{c}.fbx: same bones, {info[c]["frames"][1]} frames'); worst = turned = 0
    for k in (0, len(data[c][0]) // 3, len(data[c][0]) * 2 // 3, len(data[c][0]) - 1):
        sc.frame_set(round(n[0]) + k)
        for b in bones: g = np.array(r.matrix_world @ r.pose.bones[b].matrix); w = data[c][0][k][b]; worst = max(worst, np.linalg.norm(g[:3, 3] - w[:3, 3])); turned = max(turned, np.abs(g[:3, :3] - w[:3, :3]).max())
    check(worst < .003 and turned < .01, f'{c}.fbx: same poses, turns and sizes as the source ({worst * 1000:.1f} mm, {turned:.3f})')
print('RESULT', 'failed: ' + '; '.join(bad) if bad else 'passed'); sys.exit(bool(bad))
