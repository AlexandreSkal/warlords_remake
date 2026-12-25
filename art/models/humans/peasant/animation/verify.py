"""Check the clips of the Human Peasant: blender -b --python-exit-code 1 -P verify.py -- <out dir of make_clips.py> [A_Peasant_*.fbx from export.py] [only=Walk,Run]
only= checks some clips, so that several runs can share the work; without it all are checked."""
import json, os, sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../..')
out, *rest_ = sys.argv[sys.argv.index('--') + 1:]; load = lambda p: json.load(open(p)); fbx = [a for a in rest_ if a.endswith('.fbx')]; only = [a[5:].split(',') for a in rest_ if a.startswith('only=')]
info = load(os.path.join(out, 'clips.json')); names_ = only[0] if only else list(info); GAITS = [c for c in info if 'strideMetres' in info[c]]; bad = []


def check(ok, text):
    print('ok  ' if ok else 'FAIL', text)
    if not ok: bad.append(text)


bpy.ops.wm.open_mainfile(filepath=os.path.join(out, 'peasant-clips.blend'))
rig, mesh, sc = bpy.data.objects['Armature'], bpy.data.objects['Peasant'], bpy.context.scene
names = {g.index: g.name for g in mesh.vertex_groups}; part = np.array([d.value for d in mesh.data.attributes['part'].data])       # 0 body, 1 hammer
cloth = np.array([d.value for d in mesh.data.attributes['cloth'].data])                                                             # 1 sleeves, 2 trousers and boots, 3 skirt of tunic and jerkin
main = np.array([names[max(v.groups, key=lambda g: g.weight).group] for v in mesh.data.vertices]); arm = np.array([n.startswith(('hand', 'lowerarm', 'upperarm')) for n in main])
arm_ = lambda s: np.isin(main, [f'hand_{s}', f'lowerarm_{s}']) & (part == 0)
faces = [tuple(p.vertices) for p in mesh.data.polygons]; group = lambda keep: [f for f in faces if all(keep[i] for i in f)]
trunk = group((part == 0) & ~arm & (cloth != 1))
edges = np.array([e.vertices[:] for e in mesh.data.edges]); edges = edges[(part[edges] == 0).all(1)]; length = lambda p: np.linalg.norm(p[edges[:, 0]] - p[edges[:, 1]], axis=1)
rest = length(np.array([v.co for v in mesh.data.vertices]))


WAYS = [Vector(d).normalized() for d in ((1, .13, .21), (-1, .17, .11), (.19, -1, .15), (.07, 1, .23), (.11, .09, 1))]


def inside(tree, pts):
    """Share of the points more than 1.5 cm inside a surface; crossings on the way out are counted, as in rig/verify.py."""
    def odd(x, d):
        c = 0
        while (h := tree.ray_cast(x, d))[0]: c += 1; x = h[0] + d * 1e-5
        return c % 2
    def within(p):
        out = 0
        for d in WAYS:
            out += not odd(p, d)
            if out > 1: return False
        return True
    return np.mean([tree.find_nearest(p)[3] > .015 and within(p) for p in pts])


def sample(clip):
    rig.animation_data.action = bpy.data.actions[clip]; B, V, cuts = [], [], []
    for f in range(info[clip]['frames'][0], info[clip]['frames'][1] + 1):
        sc.frame_set(f); m = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); co = co.reshape(-1, 3); V.append(co)
        pts = [Vector(c) for c in co]; t = BVHTree.FromPolygons(pts, trunk)
        B.append({b.name: np.array(b.matrix) for b in rig.pose.bones})
        cuts.append((*(inside(t, [pts[i] for i in np.flatnonzero(k)]) for k in (part == 1, arm_('r'), arm_('l'))), (length(co) - rest).max()))
    return B, np.array(V), np.array(cuts)


gap = lambda a, b: max(np.abs(a[n] - b[n]).max() for n in a); at = lambda B, n: np.array([b[n][:3, 3] for b in B])
rig.animation_data.action = bpy.data.actions['Idle']; sc.frame_set(1); stand = {b.name: np.array(b.matrix) for b in rig.pose.bones}; data = {c: sample(c) for c in names_}
for c, (B, V, cuts) in data.items():
    check(all(np.allclose(b['root'], B[0]['root']) for b in B), f'{c}: in place, root does not move')
    for who, name, deep in (((part == 0) & (cloth != 3), 'body', .03), (part == 1, 'hammer', .01)):
        low = V[:, who, 2].min(1); check(low.min() > -deep, f'{c}: {name} not in the ground (lowest {low.min() * 100:.1f} cm at frame {low.argmin() + 1})')
    for i, (text, top) in enumerate((('of the hammer', .01), ('of the right forearm and hand', .03), ('of the left forearm and hand', .03))): n = cuts[:, i]; check(n.max() <= top, f'{c}: {n.max():.0%} {text} inside the body at most (frame {n.argmax() + 1})')
    check(cuts[:, 3].max() < .12, f'{c}: skin stretches {cuts[:, 3].max() * 100:.1f} cm at most (frame {cuts[:, 3].argmax() + 1})')
    for p, top in ((True, .38 if c == 'Attack' else .30), (False, .32 if c == 'Run' else .20)):
        ns = [n for n in B[0] if n.startswith(('hand', 'lowerarm', 'upperarm')) == p]; jump = max(np.linalg.norm(np.diff(at(B, n), axis=0), axis=1).max() for n in ns); check(jump < top, f'{c}: no {"arm" if p else "trunk or leg"} jumps between frames ({jump * 100:.0f} cm)')
    worst = max((np.degrees(np.arccos(np.clip((np.trace(a[n][:3, :3].T @ b[n][:3, :3]) - 1) / 2, -1, 1))), n, i + 1) for i, (a, b) in enumerate(zip(B, B[1:])) for n in a)
    check(worst[0] < (60 if c == 'Attack' else 50), f'{c}: no bone spins between frames ({worst[0]:.0f} degrees, {worst[1]} at frame {worst[2]})')
for c in (c for c in (*GAITS, 'Idle') if c in data):
    L, k = data[c][0], len(data[c][0]) - 1; check(gap(L[0], L[-1]) < 1e-3, f'{c}: last frame equals the first')
    bend = lambda i, b: np.linalg.norm(L[(i + 1) % k][b][:3, 3] - 2 * L[i % k][b][:3, 3] + L[(i - 1) % k][b][:3, 3]); inner = max(bend(i, b) for i in range(1, k - 1) for b in L[0]); seam = max(bend(i, b) for i in (0, k - 1) for b in L[0])
    check(seam <= max(1.1 * inner, .002), f'{c}: no jerk where the loop closes ({seam * 100:.1f} cm, inside {inner * 100:.1f} cm)')
for c in (c for c in ('Attack', 'IdleWipe') if c in data): check(gap(stand, data[c][0][0]) < 1e-3 and gap(stand, data[c][0][-1]) < 1e-3, f'{c}: starts and ends on Idle frame 1')
if 'Death' in data: check(gap(stand, data['Death'][0][0]) < 1e-3, 'Death: starts on Idle frame 1')

lean = {b.name: np.array(b.matrix_local)[:3, :3].T @ [0, 0, 1] for b in rig.data.bones}
for c in (c for c in GAITS if c in data):
    B, V, _ = data[c]; n = info[c]['frames'][1] - 1; speed = info[c]['strideMetres'] / n
    for s in 'lr':
        foot = V[:, np.isin(main, [f'foot_{s}', f'ball_{s}'])]; sole = foot[:, :, 2].min(1); low = foot[:, :, 2].argmin(1)
        d = [foot[i + 1, low[i], 1] - foot[i, low[i], 1] for i in range(n)]; on = [i for i in range(n) if sole[i] < .004 and sole[i + 1] < .004]
        check(len(on) >= (.2 if c == 'Run' else .4) * n and max(abs(d[i] - speed) for i in on) < .02, f'{c}: foot_{s} moves with the ground, {len(on)} of {n} steps, worst {max(abs(d[i] - speed) for i in on) * 100:.1f} cm per frame')
    up = np.mean([b['head'][:3, :3] @ lean['head'] for b in B], 0); a = np.degrees(np.arctan2(-up[1], up[2])); check(abs(a) < 10, f'{c}: the head looks ahead (leans {a:.0f} degrees)')
move = load(ROOT + '/content/art/unit-standard.json')['movement']; need = load(ROOT + '/content/balance/units/peasant.json')['stats']['speed'] * move['cmPerSpeed']
own = {c: info[c]['strideMetres'] * 100 / (info[c]['frames'][1] - 1) * info[c]['fps'] for c in GAITS}
check(len(own) >= move['gaits'] and any(move['slowest'] <= need / v <= move['fastest'] for v in own.values()), f'two ways to move and one fits {need} cm/s: ' + ', '.join(f'{c} {v:.0f} cm/s' for c, v in own.items()))

if 'Attack' in data:
    B, V, _ = data['Attack']; hit = info['Attack']['events']['hit'] - 1; tip = V[:, part == 1]; head = np.array([t[np.argsort(t[:, 1])[:12]].mean(0) for t in tip])      # what is furthest ahead: head of the hammer
    hand = at(B, 'hand_r'); check(hand[:hit, 1].max() > .15, f'Attack: the hand is hidden behind the hip first ({hand[:hit, 1].max():.2f} m behind)')
    check(-head[hit, 1] > .85 and 1.0 < head[hit, 2] < 1.4, f'Attack: the hammer lands at the chest of the enemy at the hit, frame {hit + 1} ({-head[hit, 1]:.2f} m ahead, {head[hit, 2]:.2f} m up)')
    fast = np.linalg.norm(np.diff(hand, axis=0), axis=1); check(hit - 5 <= fast.argmax() < hit and np.linalg.norm(hand[hit + 2] - hand[hit]) < .06, f'Attack: fastest just before the hit (frame {fast.argmax() + 1}, {fast.max() * 100:.0f} cm) and then it stops')
    for s, a, b in (('r', 13, 24), ('l', 1, 35)): p = at(B, f'ball_{s}')[a - 1:b]; slide = np.ptp(p[:, :2], axis=0).max(); check(slide < .03, f'Attack: foot_{s} stays, frames {a}-{b} ({slide * 100:.1f} cm)')
if 'IdleWipe' in data:
    B, V, _ = data['IdleWipe']; near = min(np.linalg.norm(V[f][arm_('l')][:, None] - V[f][(part == 0) & (main == 'head')][None, ::4], axis=2).min() for f in range(16, 33)); check(near < .03, f'IdleWipe: the arm touches the brow ({near * 100:.1f} cm)')
if 'Death' in data:
    B, V, _ = data['Death']; body = (part == 0) & (cloth != 3); top = np.percentile(V[-1][body][:, 2], 99); check(at(B, 'head')[-1, 2] < .35 and top < .45, f'Death: ends flat on the ground (head {at(B, "head")[-1, 2]:.2f}, highest {top:.2f} m)')
    check(V[-1][part == 1][:, 2].min() < .02 and np.abs(V[-1] - V[-5]).max() < .005, 'Death: the hammer lies on the ground and nothing moves at the end')
bones = {b.name for b in rig.data.bones}
for path in fbx:
    c = os.path.basename(path)[:-4].split('_')[-1]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=path)
    r = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); n = r.animation_data.action.frame_range; sc = bpy.context.scene
    check({b.name for b in r.data.bones} == bones and round(n[1] - n[0]) == info[c]['frames'][1] - 1, f'{c}.fbx: same bones, {info[c]["frames"][1]} frames'); worst = 0
    for k in (0, len(data[c][0]) // 2, len(data[c][0]) - 1):
        sc.frame_set(round(n[0]) + k); worst = max(worst, max(np.linalg.norm(np.array(r.matrix_world @ r.pose.bones[b].head) - data[c][0][k][b][:3, 3]) for b in bones))
    check(worst < .003, f'{c}.fbx: same poses as the source ({worst * 1000:.1f} mm)')
print('RESULT', 'failed: ' + '; '.join(bad) if bad else 'passed'); sys.exit(bool(bad))
