"""Check the clips of the Axe Woman (T609, from T588): blender -b --python-exit-code 1 -P verify.py -- <out dir of make_clips.py> [A_AxeWoman_*.fbx from export.py]"""
import json, os, sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools'))
import pace
out, *fbx = sys.argv[sys.argv.index('--') + 1:]; load = lambda p: json.load(open(p))
info = load(os.path.join(out, 'clips.json')); GAITS = [c for c in info if 'strideMetres' in info[c]]; bad = []


LOOSE = ('weapon', 'banner', 'tail', 'cape')


def check(ok, text):
    print('ok  ' if ok else 'FAIL', text)
    if not ok: bad.append(text)


bpy.ops.wm.open_mainfile(filepath=os.path.join(out, 'axe-woman-clips.blend'))
rig, mesh, axe, sc = bpy.data.objects['Armature'], bpy.data.objects['AxeWoman'], bpy.data.objects['WarAxe'], bpy.context.scene; first = len(mesh.data.vertices)
names = {g.index: g.name for g in mesh.vertex_groups}; part = np.array([d.value for d in mesh.data.attributes['part'].data] + [2] * len(axe.data.vertices))       # 0 body, 1 standard, 2 axe: its points come after those of the body
main = np.array([names[max(v.groups, key=lambda g: g.weight).group] for v in mesh.data.vertices] + ['weapon_r'] * len(axe.data.vertices)); arm = np.array([n.startswith(('hand', 'lowerarm', 'upperarm')) for n in main])
wood, pole, skin = part == 2, part == 1, part == 0; cape = skin & np.char.startswith(main, 'cape'); hands = {s: (main == 'hand_' + s) & skin for s in 'lr'}; fore = np.isin(main, ['hand_l', 'lowerarm_l', 'hand_r', 'lowerarm_r']) & skin
faces = [tuple(p.vertices) for p in mesh.data.polygons] + [tuple(i + first for i in p.vertices) for p in axe.data.polygons]; group = lambda keep: [f for f in faces if all(keep[i] for i in f)]
cloth = pole & np.array([n.startswith(('banner', 'tail')) for n in main]); trunk, staff, mast = group(skin & ~arm & ~cape), group(wood), group(pole)
edges = np.array([e.vertices[:] for e in mesh.data.edges]); edges = edges[skin[edges].all(1)]; length = lambda p: np.linalg.norm(p[edges[:, 0]] - p[edges[:, 1]], axis=1)
co0 = np.array([v.co for v in mesh.data.vertices]); held_axe = np.array([v.co for v in axe.data.vertices]); on_bone = np.array(rig.data.bones['weapon_r'].matrix_local); grip_axes = np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0], [0, 0, 0, 1]], float)      # haft +Z is +Y of the bone, blade +X is +Z
def axe_at(m): m = m @ grip_axes; return held_axe @ m[:3, :3].T + m[:3, 3]
co0 = np.concatenate([co0, axe_at(on_bone)]); rest = length(co0)
bind = {b.name: np.array(b.matrix_local)[:3, :3] for b in rig.data.bones}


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
    rig.animation_data.action = bpy.data.actions[clip]; B, V, cuts, touch = [], [], [], []
    for f in range(info[clip]['frames'][0], info[clip]['frames'][1] + 1):
        sc.frame_set(f); m = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); co = np.concatenate([co.reshape(-1, 3), axe_at(np.array(rig.pose.bones['weapon_r'].matrix))]); real = np.array(axe.matrix_world); assert np.abs(held_axe @ real[:3, :3].T + real[:3, 3] - co[first:]).max() < 1e-3; V.append(co)
        pts = [Vector(c) for c in co]; t, w, w2 = (BVHTree.FromPolygons(pts, q) for q in (trunk, staff, mast)); b = {b.name: np.array(b.matrix) for b in rig.pose.bones}; B.append(b)
        touch.append((len(w.overlap(t)), sorted({main[staff[a][0]] + '/' + main[trunk[b][0]] for a, b in w.overlap(t)} | {main[mast[a][0]] + '/' + main[trunk[b][0]] for a, b in w2.overlap(t)}), len(w.overlap(w2)))); cuts.append((len(w.overlap(t)) + len(w2.overlap(t)) + len(w.overlap(w2)), inside(t, [pts[i] for i in np.flatnonzero(fore)]), (length(co) - rest).max(), max(wrist(b, 'l'), wrist(b, 'r')), *(np.median([q.find_nearest(pts[i])[3] for i in np.flatnonzero(hands[s])]) for s, q in (('l', w2), ('r', w)))))
    print('     touching in', clip, [(i + 1, k[1], k[2]) for i, k in enumerate(touch) if k[1] or k[2]][:6]); return B, np.array(V), np.array(cuts)


far = lambda a, b: (lambda n: (n, round(float(np.abs(a[n] - b[n]).max()), 4)))(max(a, key=lambda n: np.abs(a[n] - b[n]).max()))
gap = lambda a, b: max(np.abs(a[n] - b[n]).max() for n in a); at = lambda B, n: np.array([b[n][:3, 3] for b in B])
data = {c: sample(c) for c in info}; stand = data['Idle'][0][0]
top = lambda v: v.argmax() + 1
for c, (B, V, cuts) in data.items():
    check(all(np.allclose(b['root'], B[0]['root']) for b in B), f'{c}: in place, root does not move')
    for who, name, deep in ((skin, 'body', .03), (wood, 'axe', .01), (pole, 'standard', .015)):
        low = V[:, who, 2].min(1); check(low.min() > -deep, f'{c}: {name} not in the ground (lowest {low.min() * 100:.1f} cm at frame {low.argmin() + 1}, {main[who][V[low.argmin()][who, 2].argmin()]})')
    n = cuts[:, 0]; check(n.max() == 0, f'{c}: axe and standard cross trunk, head, legs or each other in {n.max():.0f} faces (frame {top(n)})')
    n = cuts[:, 1]; check(n.max() <= .12, f'{c}: {n.max():.0%} of the forearms and hands inside the body at most (frame {top(n)})')
    n = cuts[:, 2]; check(n.max() < .11, f'{c}: skin stretches {n.max() * 100:.1f} cm at most (frame {top(n)})')
    i = top(cuts[:, 2]) - 1; g = length(V[i]) - rest; print('     most stretched', [(str(main[edges[j][0]]), str(main[edges[j][1]]), round(float(g[j]) * 100, 1), co0[edges[j][0]].round(2).tolist()) for j in g.argsort()[-4:]])
    n = cuts[:, 3]; check(n.max() < 80, f'{c}: wrists bend {n.max():.0f} degrees at most (frame {top(n)})')
    for p, most in ((True, .30), (False, .30 if c == 'Run' else .20)):
        ns = [n for n in B[0] if n in bind and not n.startswith(LOOSE) and n.startswith(('hand', 'lowerarm', 'upperarm')) == p]; jump = max(np.linalg.norm(np.diff(at(B, n), axis=0), axis=1).max() for n in ns); check(jump < most, f'{c}: no {"arm" if p else "trunk or leg"} jumps between frames ({jump * 100:.0f} cm)')
    worst = max((np.degrees(np.arccos(np.clip((np.trace(a[n][:3, :3].T @ b[n][:3, :3]) - 1) / 2, -1, 1))), n, i + 1) for i, (a, b) in enumerate(zip(B, B[1:])) for n in a if not n.startswith(LOOSE))
    check(worst[0] < 55, f'{c}: no bone spins between frames ({worst[0]:.0f} degrees, {worst[1]} at frame {worst[2]})')
for c in (*GAITS, 'Idle', 'Convert'):
    L, k = data[c][0], len(data[c][0]) - 1; check(gap(L[0], L[-1]) < 1e-3, f'{c}: last frame equals the first')
    bend = lambda i, b: np.linalg.norm(L[(i + 1) % k][b][:3, 3] - 2 * L[i % k][b][:3, 3] + L[(i - 1) % k][b][:3, 3]); inner = max(bend(i, b) for i in range(1, k - 1) for b in L[0]); seam = max(bend(i, b) for i in (0, k - 1) for b in L[0])
    check(seam <= max(1.1 * inner, .002), f'{c}: no jerk where the loop closes ({seam * 100:.1f} cm, inside {inner * 100:.1f} cm)')
body = lambda pose: {n: m for n, m in pose.items() if not n.startswith(LOOSE[1:])}
check(gap(body(stand), body(data['Convert'][0][0])) < 1e-3, 'Convert: starts on Idle frame 1, but for the cloth')
for c in ('Attack',): check(gap(stand, data[c][0][0]) < 1e-3 and gap(stand, data[c][0][-1]) < 1e-3, f'{c}: starts and ends on Idle frame 1 (first {far(stand, data[c][0][0])}, last {far(stand, data[c][0][-1])})')
check(gap(stand, data['Death'][0][0]) < 1e-3, 'Death: starts on Idle frame 1')


def contact(V, who, speed, n):
    """Steps in which the lowest point of these vertices stays on the ground, and how much it slides against it."""
    v = V[:, who]; low = v[:, :, 2].argmin(1); z = v[:, :, 2].min(1); on = [i for i in range(n) if z[i] < .004 and z[i + 1] < .004]
    return len(on), max((np.abs(v[i + 1, low[i], :2] - v[i, low[i], :2] - (0, speed)).max() for i in on), default=9)


for c in GAITS:
    B, V, _ = data[c]; n = info[c]['frames'][1] - 1; speed = info[c]['strideMetres'] / n
    for s in 'lr':
        on, slip = contact(V, np.isin(main, [f'foot_{s}', f'ball_{s}']), speed, n); check(on >= {'Run': .14}.get(c, .4) * n and slip < .02, f'{c}: foot_{s} moves with the ground, {on} of {n} steps, worst {slip * 100:.1f} cm per frame')
    up = np.mean([b['head'][:3, :3] @ bind['head'].T @ [0, 0, 1] for b in B], 0); a = np.degrees(np.arctan2(-up[1], up[2])); check(abs(a) < 10, f'{c}: the head looks ahead (leans {a:.0f} degrees)')
own = {c: info[c]['strideMetres'] * 100 / (info[c]['frames'][1] - 1) * info[c]['fps'] for c in GAITS}
check(*pace.fitting(own, pace.of_unit('dwarf-hero')))

g = np.array(rig.data.bones['weapon_r'].head_local); ahead = bind['weapon_r'][:, 1]; along = (co0 - g) @ ahead; head, butt = np.flatnonzero(wood & (along > .45)), np.flatnonzero(wood & (along < -.12))
g = np.array(rig.data.bones['weapon_l'].head_local); high = (co0 - g) @ bind['weapon_l'][:, 1]; tip, top_ = np.flatnonzero(pole & (high < -.80)), np.flatnonzero(pole & (high > 1.25) & ~cloth)
axis = lambda v: (lambda d: d / np.linalg.norm(d))(v[head].mean(0) - v[butt].mean(0))
near = data['Idle'][2][0, 4:]
held = {'Walk': [(1, 25)] * 2, 'Run': [(1, 19)] * 2, 'Idle': [(1, 73)] * 2, 'Convert': [(1, 73)] * 2, 'Attack': [(1, 43)] * 2, 'Death': [(1, 4)] * 2}
for c, spans in held.items():
    for s, (a, b), n, stood in zip(('left', 'right'), spans, data[c][2][:, 4:].T, near): check(n[a - 1:b].max() < stood + .02, f'{c}: {s} hand on its haft, frames {a}-{b} (palm at most {n[a - 1:b].max() * 100:.1f} cm from it, standing {stood * 100:.1f})')
for c, (B, V, _) in data.items():                                    # the cape: clear of the coat, no jumps
    deep = [inside(BVHTree.FromPolygons([Vector(x) for x in co], trunk), [Vector(x) for x in co[cape]]) for co in V[::3]]; still = inside(BVHTree.FromPolygons([Vector(x) for x in co0], trunk), [Vector(x) for x in co0[cape]])
    check(max(deep) < still + (.13 if c == 'Death' else .12), f'{c}: {max(deep):.0%} of the cape inside her at most (frame {int(np.argmax(deep)) * 3 + 1}; {still:.0%} in the T-pose)')
    M = np.array([b['spine_03'][:3, :3] for b in B]); p = np.array([b['spine_03'][:3, 3] for b in B]); jump = np.linalg.norm(np.diff(np.einsum('fji,fvj->fvi', M, V[:, cape] - p[:, None]), axis=0), axis=2).max(); check(jump < (.03 if c == 'Idle' else .12), f'{c}: seen from her chest, no point of the cape jumps ({jump * 100:.0f} cm a frame at most)')
for c in ('Idle', 'Attack'): q = data[c][1][:, tip]; q = q[:, q[0, :, 2].argmin()]; check(np.abs(q[:, 2]).max() < .01 and np.ptp(q[:, :2], axis=0).max() < .01, f'{c}: the standard stands still on its spike ({np.ptp(q[:, :2], axis=0).max() * 100:.1f} cm)')
for c, (B, V, _) in data.items():                                    # the cloth, seen from the pole
    M = np.array([b['weapon_l'][:3, :3] for b in B]); p = np.array([b['weapon_l'][:3, 3] for b in B]); q = np.einsum('fji,fvj->fvi', M, V[:, cloth] - p[:, None]); swing = np.ptp(q, axis=0).max(); jump = np.linalg.norm(np.diff(q, axis=0), axis=2).max()
    check(swing > .08, f'{c}: the cloth waves, up to {swing * 100:.0f} cm'); check(jump < (.24 if c == 'Death' else .16), f'{c}: no point of the cloth jumps ({jump * 100:.0f} cm a frame at most)')
along = [(np.array(b['hand_r'])[:3, 3] - b['weapon_r'][:3, 3]) @ b['weapon_r'][:3, 1] for b in data['Attack'][0]]; check(np.ptp(along) < .03, f'Attack: the right hand does not slide on the haft ({np.ptp(along) * 100:.1f} cm)')
B, V, _ = data['Convert']; low, lean = V[:, tip, 2].min(1), np.array([np.degrees(np.arctan2(b['weapon_l'][0, 1], b['weapon_l'][2, 1])) for b in B]); up = V[:, top_, 2].max(1)      # lean: + to her left
check(low[0] < .01 and low[14:49].min() > .25, f'Convert: the standard leaves the ground ({low[14:49].min():.2f} m at least while she waves it, its top {up.max():.2f} m high)')
check(lean[:35].min() < -30 and lean[35:].max() > 30, f'Convert: she waves it to her right ({-lean.min():.0f} degrees, frame {lean.argmin() + 1}) and to her left ({lean.max():.0f}, frame {lean.argmax() + 1})')
for s in 'lr': q = V[:, main == f'ball_{s}']; slide = np.ptp(q[:, :, :2], axis=0).max(); check(slide < .03, f'Convert: foot_{s} stays ({slide * 100:.1f} cm)')
B, V, cuts = data['Attack']; hit = info['Attack']['events']['hit'] - 1; d = axis(V[hit]); tip_ = V[:, head].mean(1); check(-d[1] > .93, f'Attack: the axe points ahead at the hit, frame {hit + 1} ({np.degrees(np.arccos(-d[1])):.0f} degrees off)')
check(tip_[8:15, 1].min() > .3 and tip_[hit, 2] < .80, f'Attack: from behind him ({tip_[8:15, 1].max():.2f} m back) to {tip_[hit, 2]:.2f} m above the ground')
speed = np.linalg.norm(np.diff(tip_, axis=0), axis=1); check(abs(speed.argmax() + 2 - (hit + 1)) <= 2, f'Attack: the axe is fastest just before the hit (frame {speed.argmax() + 2}, {speed.max() * 24:.0f} m/s)')
p = V[16:26]
for s in 'lr': q = p[:, main == f'ball_{s}']; slide = np.ptp(q[:, :, :2], axis=0).max(); check(slide < .03, f'Attack: foot_{s} stays during the blow ({slide * 100:.1f} cm)')
B, V, _ = data['Death']; up = np.percentile(V[-1][skin & ~cape][:, 2], 99); check(at(B, 'head')[-1, 2] < .38 and up < .56, f'Death: ends flat on the ground (head {at(B, "head")[-1, 2]:.2f}, highest {up:.2f} m)')
ends = [V[-1][k][:, 2].min() for k in (head, butt, tip, top_)]; check(max(ends) < .05 and np.abs(V[-1] - V[-5]).max() < .005, f'Death: axe and standard lie on the ground (ends {", ".join(f"{e * 100:.1f}" for e in ends)} cm) and nothing moves at the end')
print('     Attack cuts', [(i + 1, int(c)) for i, c in enumerate(data['Attack'][2][:, 0]) if c]); print('     Death, last frame, lowest point of each part:', {n: round(float(V[-1][(main == n) & skin, 2].min()) * 100, 1) for n in sorted(set(main[skin]))})
bones = {b.name for b in rig.data.bones}
for path in fbx:
    c = os.path.basename(path)[:-4].split('_')[-1]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=path)
    r = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); n = r.animation_data.action.frame_range; sc = bpy.context.scene
    check({b.name for b in r.data.bones} == bones and round(n[1] - n[0]) == info[c]['frames'][1] - 1, f'{c}.fbx: same bones, {info[c]["frames"][1]} frames'); worst = 0
    for k in (0, len(data[c][0]) // 2, len(data[c][0]) - 1):
        sc.frame_set(round(n[0]) + k); worst = max(worst, max(np.linalg.norm(np.array(r.matrix_world @ r.pose.bones[b].head) - data[c][0][k][b][:3, 3]) for b in bones))
    check(worst < .003, f'{c}.fbx: same poses as the source ({worst * 1000:.1f} mm)')
print('RESULT', 'failed: ' + '; '.join(bad) if bad else 'passed'); sys.exit(bool(bad))
