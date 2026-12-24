"""Check the clips of the RuneLord: blender -b --python-exit-code 1 -P verify.py -- <out dir of make_clips.py> [A_RuneLord_*.fbx from export.py]"""
import json, os, sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../..')
out, *fbx = sys.argv[sys.argv.index('--') + 1:]; load = lambda p: json.load(open(p))
info = load(os.path.join(out, 'clips.json')); GAITS = [c for c in info if 'strideMetres' in info[c]]; bad = []


def check(ok, text):
    print('ok  ' if ok else 'FAIL', text)
    if not ok: bad.append(text)


bpy.ops.wm.open_mainfile(filepath=os.path.join(out, 'runelord-clips.blend'))
rig, mesh, sc = bpy.data.objects['Armature'], bpy.data.objects['RuneLord'], bpy.context.scene
names = {g.index: g.name for g in mesh.vertex_groups}; part = np.array([d.value for d in mesh.data.attributes['part'].data])       # 0 body, 1 staff
main = np.array([names[max(v.groups, key=lambda g: g.weight).group] for v in mesh.data.vertices]); arm = np.array([n.startswith(('hand', 'lowerarm', 'upperarm')) for n in main])
wood, skin = part == 1, part == 0; hand_l = np.isin(main, ['hand_l']) & skin; fore_l = np.isin(main, ['hand_l', 'lowerarm_l']) & skin
faces = [tuple(p.vertices) for p in mesh.data.polygons]; group = lambda keep: [f for f in faces if all(keep[i] for i in f)]
trunk, staff = group(skin & ~arm), group(wood)
edges = np.array([e.vertices[:] for e in mesh.data.edges]); edges = edges[skin[edges].all(1)]; length = lambda p: np.linalg.norm(p[edges[:, 0]] - p[edges[:, 1]], axis=1)
co0 = np.array([v.co for v in mesh.data.vertices]); rest = length(co0)
hold0 = np.array(rig.data.bones['weapon_r'].head_local - rig.data.bones['hand_r'].head_local); bind = {b.name: np.array(b.matrix_local)[:3, :3] for b in rig.data.bones}


def inside(tree, pts):
    """Share of the points 1 to 12 cm inside a surface; deeper ones are far in front of the open armholes, not inside."""
    n = 0
    for p in pts: h, nr, _, d = tree.find_nearest(p); n += .01 < d < .12 and (p - h).dot(nr) < 0
    return n / len(pts)


def wrist(b, s):
    """Bend between forearm and hand, in degrees; both are straight in the T-pose."""
    x = np.array(rig.data.bones['hand_' + s].head_local - rig.data.bones['lowerarm_' + s].head_local); d = [b[n][:3, :3] @ bind[n].T @ x for n in ('lowerarm_' + s, 'hand_' + s)]
    return np.degrees(np.arccos(np.clip(d[0] @ d[1] / np.linalg.norm(d[0]) / np.linalg.norm(d[1]), -1, 1)))


def sample(clip):
    rig.animation_data.action = bpy.data.actions[clip]; B, V, cuts = [], [], []
    for f in range(info[clip]['frames'][0], info[clip]['frames'][1] + 1):
        sc.frame_set(f); m = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); co = co.reshape(-1, 3); V.append(co)
        pts = [Vector(c) for c in co]; t, w = BVHTree.FromPolygons(pts, trunk), BVHTree.FromPolygons(pts, staff); b = {b.name: np.array(b.matrix) for b in rig.pose.bones}; B.append(b)
        cuts.append((len(w.overlap(t)), inside(t, [pts[i] for i in np.flatnonzero(fore_l)]), (length(co) - rest).max(), max(wrist(b, 'l'), wrist(b, 'r')), min(w.find_nearest(pts[i])[3] for i in np.flatnonzero(hand_l))))
    return B, np.array(V), np.array(cuts)


gap = lambda a, b: max(np.abs(a[n] - b[n]).max() for n in a); at = lambda B, n: np.array([b[n][:3, 3] for b in B])
data = {c: sample(c) for c in info}; stand = data['Idle'][0][0]
top = lambda v: v.argmax() + 1
for c, (B, V, cuts) in data.items():
    check(all(np.allclose(b['root'], B[0]['root']) for b in B), f'{c}: in place, root does not move')
    for who, name, deep in ((skin, 'body', .03), (wood, 'staff', .01)):
        low = V[:, who, 2].min(1); check(low.min() > -deep, f'{c}: {name} not in the ground (lowest {low.min() * 100:.1f} cm at frame {low.argmin() + 1})')
    n = cuts[:, 0]; check(n.max() == 0, f'{c}: staff crosses trunk, head or legs in {n.max():.0f} faces (frame {top(n)})')
    n = cuts[:, 1]; check(n.max() <= .12, f'{c}: {n.max():.0%} of the left forearm and hand inside the body at most (frame {top(n)})')
    n = cuts[:, 2]; check(n.max() < .11, f'{c}: skin stretches {n.max() * 100:.1f} cm at most (frame {top(n)})')
    n = cuts[:, 3]; check(n.max() < 80, f'{c}: wrists bend {n.max():.0f} degrees at most (frame {top(n)})')
    for p, most in ((True, .30), (False, .20)):
        ns = [n for n in B[0] if n != 'weapon_r' and n.startswith(('hand', 'lowerarm', 'upperarm')) == p]; jump = max(np.linalg.norm(np.diff(at(B, n), axis=0), axis=1).max() for n in ns); check(jump < most, f'{c}: no {"arm" if p else "trunk or leg"} jumps between frames ({jump * 100:.0f} cm)')
    worst = max((np.degrees(np.arccos(np.clip((np.trace(a[n][:3, :3].T @ b[n][:3, :3]) - 1) / 2, -1, 1))), n, i + 1) for i, (a, b) in enumerate(zip(B, B[1:])) for n in a if n != 'weapon_r')
    check(worst[0] < 50, f'{c}: no bone spins between frames ({worst[0]:.0f} degrees, {worst[1]} at frame {worst[2]})')
for c in (*GAITS, 'Idle'):
    L, k = data[c][0], len(data[c][0]) - 1; check(gap(L[0], L[-1]) < 1e-3, f'{c}: last frame equals the first')
    bend = lambda i, b: np.linalg.norm(L[(i + 1) % k][b][:3, 3] - 2 * L[i % k][b][:3, 3] + L[(i - 1) % k][b][:3, 3]); inner = max(bend(i, b) for i in range(1, k - 1) for b in L[0]); seam = max(bend(i, b) for i in (0, k - 1) for b in L[0])
    check(seam <= max(1.1 * inner, .002), f'{c}: no jerk where the loop closes ({seam * 100:.1f} cm, inside {inner * 100:.1f} cm)')
for c in ('Attack', 'IdleRune'): check(gap(stand, data[c][0][0]) < 1e-3 and gap(stand, data[c][0][-1]) < 1e-3, f'{c}: starts and ends on Idle frame 1')
check(gap(stand, data['Death'][0][0]) < 1e-3, 'Death: starts on Idle frame 1')


def contact(V, who, speed, n):
    """Steps in which the lowest point of these vertices stays on the ground, and how much it slides against it."""
    v = V[:, who]; low = v[:, :, 2].argmin(1); z = v[:, :, 2].min(1); on = [i for i in range(n) if z[i] < .004 and z[i + 1] < .004]
    return len(on), max((np.abs(v[i + 1, low[i], :2] - v[i, low[i], :2] - (0, speed)).max() for i in on), default=9)


for c in GAITS:
    B, V, _ = data[c]; n = info[c]['frames'][1] - 1; speed = info[c]['strideMetres'] / n
    for s in 'lr':
        on, slip = contact(V, np.isin(main, [f'foot_{s}', f'ball_{s}']), speed, n); check(on >= (.25 if c == 'Jog' else .4) * n and slip < .02, f'{c}: foot_{s} moves with the ground, {on} of {n} steps, worst {slip * 100:.1f} cm per frame')
    up = np.mean([b['head'][:3, :3] @ bind['head'].T @ [0, 0, 1] for b in B], 0); a = np.degrees(np.arctan2(-up[1], up[2])); check(abs(a) < 10, f'{c}: the head looks ahead (leans {a:.0f} degrees)')
for c in info:                                                                   # the staff leaves the hand only when he dies
    B = data[c][0]; far = np.array([np.linalg.norm(b['hand_r'][:3, :3] @ bind['hand_r'].T @ hold0 + b['hand_r'][:3, 3] - b['weapon_r'][:3, 3]) for b in B])
    check(far.max() < .002 if c != 'Death' else far[:11].max() < .002 and far[-1] > .15, f'{c}: the staff is {far.max() * 100:.0f} cm from the hand at most')
move = load(ROOT + '/content/art/unit-standard.json')['movement']; need = load(ROOT + '/content/balance/units/runelord.json')['stats']['speed'] * move['cmPerSpeed']
own = {c: info[c]['strideMetres'] * 100 / (info[c]['frames'][1] - 1) * info[c]['fps'] for c in GAITS}
check(len(own) >= move['gaits'] and any(move['slowest'] <= need / v <= move['fastest'] for v in own.values()), f'two ways to move and one fits {need} cm/s: ' + ', '.join(f'{c} {v:.0f} cm/s' for c, v in own.items()))

grip = np.array(rig.data.bones['hand_r'].head_local); far = np.linalg.norm(co0 - grip, axis=1); W = np.flatnonzero(wood); y = co0[W, 1]; head, butt = W[y < y.min() + .30], W[y > y.max() - .05]
axis = lambda v: (lambda d: d / np.linalg.norm(d))(v[head].mean(0) - v[butt].mean(0))
B, V, cuts = data['Attack']; hit = info['Attack']['events']['release'] - 1; d = axis(V[hit]); check(-d[1] > .88, f'Attack: the staff points ahead when the spell leaves, frame {hit + 1} ({np.degrees(np.arccos(-d[1])):.0f} degrees off)')
reach = -V[:, head, 1].mean(1); check(reach[hit] > reach.max() - .02, f'Attack: the head of the staff is farthest at that frame ({reach[hit]:.2f} of {reach.max():.2f} m)')
check(cuts[12:31, 4].max() < .015, f'Attack: the left hand stays on the staff, frames 13-31 ({cuts[12:31, 4].max() * 100:.1f} cm)')
for s in 'lr': p = V[12:31][:, np.isin(main, [f'ball_{s}'])]; slide = np.ptp(p[:, :, :2], axis=0).max(); check(slide < .03, f'Attack: foot_{s} stays while he casts ({slide * 100:.1f} cm)')
B, V, _ = data['IdleRune']; z = V[17:55][:, head, 2].min(1); check(np.abs(z).max() < .01, f'IdleRune: the head of the staff sweeps the ground, frames 18-55 ({z.min() * 100:.1f} to {z.max() * 100:.1f} cm)')
B, V, _ = data['Death']; high = np.percentile(V[-1][skin][:, 2], 99); check(at(B, 'head')[-1, 2] < .35 and high < .50, f'Death: ends flat on the ground (head {at(B, "head")[-1, 2]:.2f}, highest {high:.2f} m)')
top_ = V[:, wood][:, :, 2].max(1); check(top_[-1] < .20, f'Death: the staff lies flat ({top_[-1] * 100:.0f} cm high)'); ends = V[-1][head][:, 2].min(), V[-1][butt][:, 2].min(); check(max(ends) < .03 and np.abs(V[-1] - V[-8]).max() < .005, f'Death: both ends of the staff lie on the ground ({ends[0] * 100:.1f} and {ends[1] * 100:.1f} cm) and nothing moves at the end')
bones = {b.name for b in rig.data.bones}
for path in fbx:
    c = os.path.basename(path)[:-4].split('_')[-1]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=path)
    r = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); n = r.animation_data.action.frame_range; sc = bpy.context.scene
    check({b.name for b in r.data.bones} == bones and round(n[1] - n[0]) == info[c]['frames'][1] - 1, f'{c}.fbx: same bones, {info[c]["frames"][1]} frames'); worst = 0
    for k in (0, len(data[c][0]) // 2, len(data[c][0]) - 1):
        sc.frame_set(round(n[0]) + k); worst = max(worst, max(np.linalg.norm(np.array(r.matrix_world @ r.pose.bones[b].head) - data[c][0][k][b][:3, 3]) for b in bones))
    check(worst < .003, f'{c}.fbx: same poses as the source ({worst * 1000:.1f} mm)')
print('RESULT', 'failed: ' + '; '.join(bad) if bad else 'passed'); sys.exit(bool(bad))
