"""Check the clips of the Dwarf Berserker: blender -b --python-exit-code 1 -P verify.py -- <out dir of make_clips.py> [A_DwarfBerserker_*.fbx from export.py]"""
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


bpy.ops.wm.open_mainfile(filepath=os.path.join(out, 'dwarf-berserker-clips.blend'))
rig, mesh, sc = bpy.data.objects['Armature'], bpy.data.objects['DwarfBerserker'], bpy.context.scene
names = {g.index: g.name for g in mesh.vertex_groups}; part = np.array([d.value for d in mesh.data.attributes['part'].data])       # 0 body, 1 helmet, 2 left blade, 3 right blade
cloth = np.array([d.value for d in mesh.data.attributes['cloth'].data])                                                             # 1 shoulder plates, 3 front and back cloth
main = np.array([names[max(v.groups, key=lambda g: g.weight).group] for v in mesh.data.vertices]); arm = np.array([n.startswith(('hand', 'lowerarm', 'upperarm')) for n in main])
arm_ = lambda s: np.isin(main, [f'hand_{s}', f'lowerarm_{s}']) & (part == 0)
faces = [tuple(p.vertices) for p in mesh.data.polygons]; group = lambda keep: [f for f in faces if all(keep[i] for i in f)]
trunk, cap, right, left = group((part == 0) & ~arm & (cloth != 1) & (cloth != 3)), group(part == 1), group(part == 3), group(part == 2)
edges = np.array([e.vertices[:] for e in mesh.data.edges]); edges = edges[(part[edges] == 0).all(1)]; length = lambda p: np.linalg.norm(p[edges[:, 0]] - p[edges[:, 1]], axis=1)
rest = length(np.array([v.co for v in mesh.data.vertices]))


def inside(tree, pts):
    """Share of the points 1 to 12 cm inside a surface; deeper ones are far in front of the open armholes, not inside."""
    n = 0
    for p in pts: h, nr, _, d = tree.find_nearest(p); n += .01 < d < .12 and (p - h).dot(nr) < 0
    return n / len(pts)


def sample(clip):
    rig.animation_data.action = bpy.data.actions[clip]; B, V, cuts = [], [], []
    for f in range(info[clip]['frames'][0], info[clip]['frames'][1] + 1):
        sc.frame_set(f); m = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); co = co.reshape(-1, 3); V.append(co)
        pts = [Vector(c) for c in co]; t = {k: BVHTree.FromPolygons(pts, g) for k, g in (('trunk', trunk), ('cap', cap), ('right', right), ('left', left))}
        B.append({b.name: np.array(b.matrix) for b in rig.pose.bones})
        cuts.append((*(inside(t['trunk'], [pts[i] for i in np.flatnonzero(k)]) for k in (part == 3, part == 2, arm_('r'), arm_('l'))), len(t['right'].overlap(t['left'])), len(t['right'].overlap(t['cap'])) + len(t['left'].overlap(t['cap'])), (length(co) - rest).max()))
    return B, np.array(V), np.array(cuts)


gap = lambda a, b: max(np.abs(a[n] - b[n]).max() for n in a); at = lambda B, n: np.array([b[n][:3, 3] for b in B])
data = {c: sample(c) for c in info}; stand = data['Idle'][0][0]
for c, (B, V, cuts) in data.items():
    check(all(np.allclose(b['root'], B[0]['root']) for b in B), f'{c}: in place, root does not move')
    for who, name, deep in (((part == 0) & (cloth != 3), 'body', .03), (part == 1, 'helmet', .03), (part == 3, 'right blade', .01), (part == 2, 'left blade', .01)):
        low = V[:, who, 2].min(1); check(low.min() > -deep, f'{c}: {name} not in the ground (lowest {low.min() * 100:.1f} cm at frame {low.argmin() + 1})')
    for i, (text, top) in enumerate((('of the right blade inside the body', .03), ('of the left blade inside the body', .03), ('of the right forearm and hand inside the body', .12), ('of the left forearm and hand inside the body', .12))): n = cuts[:, i]; check(n.max() <= top, f'{c}: {n.max():.0%} {text} at most (frame {n.argmax() + 1})')
    for i, text in ((4, 'the blades'), (5, 'blades and helmet')): n = cuts[:, i]; check(n.max() == 0, f'{c}: {text} never touch ({n.max():.0f} faces, frame {n.argmax() + 1})')
    check(cuts[:, 6].max() < .12, f'{c}: skin stretches {cuts[:, 6].max() * 100:.1f} cm at most (frame {cuts[:, 6].argmax() + 1})')
    for p, top in ((True, .38 if c == 'Attack' else .30), (False, .20)):
        ns = [n for n in B[0] if n.startswith(('hand', 'lowerarm', 'upperarm')) == p]; jump, when = max((d.max(), f'{n}, frame {d.argmax() + 1}') for n in ns for d in [np.linalg.norm(np.diff(at(B, n), axis=0), axis=1)]); check(jump < top, f'{c}: no {"arm" if p else "trunk or leg"} jumps between frames ({jump * 100:.0f} cm, {when})')
    worst = max((np.degrees(np.arccos(np.clip((np.trace(a[n][:3, :3].T @ b[n][:3, :3]) - 1) / 2, -1, 1))), n, i + 1) for i, (a, b) in enumerate(zip(B, B[1:])) for n in a)
    check(worst[0] < (60 if c == 'Attack' else 50), f'{c}: no bone spins between frames ({worst[0]:.0f} degrees, {worst[1]} at frame {worst[2]})')
for c in (*GAITS, 'Idle'):
    L, k = data[c][0], len(data[c][0]) - 1; check(gap(L[0], L[-1]) < 1e-3, f'{c}: last frame equals the first')
    bend = lambda i, b: np.linalg.norm(L[(i + 1) % k][b][:3, 3] - 2 * L[i % k][b][:3, 3] + L[(i - 1) % k][b][:3, 3]); inner = max(bend(i, b) for i in range(1, k - 1) for b in L[0]); seam = max(bend(i, b) for i in (0, k - 1) for b in L[0])
    check(seam <= max(1.1 * inner, .002), f'{c}: no jerk where the loop closes ({seam * 100:.1f} cm, inside {inner * 100:.1f} cm)')
for c in ('Attack', 'IdleClash'): check(gap(stand, data[c][0][0]) < 1e-3 and gap(stand, data[c][0][-1]) < 1e-3, f'{c}: starts and ends on Idle frame 1')
check(gap(stand, data['Death'][0][0]) < 1e-3, 'Death: starts on Idle frame 1')

lean = {b.name: np.array(b.matrix_local)[:3, :3].T @ [0, 0, 1] for b in rig.data.bones}
for c in GAITS:
    B, V, _ = data[c]; n = info[c]['frames'][1] - 1; speed = info[c]['strideMetres'] / n
    for s in 'lr':
        foot = V[:, np.isin(main, [f'foot_{s}', f'ball_{s}'])]; sole = foot[:, :, 2].min(1); low = foot[:, :, 2].argmin(1)
        d = [foot[i + 1, low[i], 1] - foot[i, low[i], 1] for i in range(n)]; on = [i for i in range(n) if sole[i] < .004 and sole[i + 1] < .004]
        check(len(on) >= (.2 if c == 'Jog' else .4) * n and max(abs(d[i] - speed) for i in on) < .02, f'{c}: foot_{s} moves with the ground, {len(on)} of {n} steps, worst {max(abs(d[i] - speed) for i in on) * 100:.1f} cm per frame')
    up = np.mean([b['head'][:3, :3] @ lean['head'] for b in B], 0); a = np.degrees(np.arctan2(-up[1], up[2])); check(abs(a) < 10, f'{c}: the head looks ahead (leans {a:.0f} degrees)')
move = load(ROOT + '/content/art/unit-standard.json')['movement']; need = load(ROOT + '/content/balance/units/dwarf-berserker.json')['stats']['speed'] * move['cmPerSpeed']
own = {c: info[c]['strideMetres'] * 100 / (info[c]['frames'][1] - 1) * info[c]['fps'] for c in GAITS}
check(len(own) >= move['gaits'] and any(move['slowest'] <= need / v <= move['fastest'] for v in own.values()), f'two ways to move and one fits {need} cm/s: ' + ', '.join(f'{c} {v:.0f} cm/s' for c, v in own.items()))

turned = lambda b, n, x: b[n][:3, :3] @ np.array(rig.data.bones[n].matrix_local)[:3, :3].T @ x
for c, (B, _, _) in data.items(): a = max(np.degrees(np.arccos(np.clip(turned(b, 'hand_' + s, np.array((o, 0, 0))) @ turned(b, 'lowerarm_' + s, np.array((o, 0, 0))), -1, 1))) for b in B for s, o in (('l', 1), ('r', -1))); check(a < 1, f'{c}: hands straight with the forearms ({a:.1f} degrees)')
B, V, _ = data['Attack']; hit = info['Attack']['events']['hit'] - 1; co = np.array([v.co for v in mesh.data.vertices]); end = lambda k: V[:, np.flatnonzero(part == k)[np.argsort(-abs(co[part == k][:, 0]))[:6]]].mean(1)      # tip of the blade
right_, left_ = end(3), end(2); fast = lambda p, a, b: a + np.linalg.norm(np.diff(p, axis=0), axis=1)[a - 1:b - 1].argmax()
check(-right_[hit, 1] > .75 and .55 < right_[hit, 2] < 1.15 and abs(right_[hit, 0]) < .35, f'Attack: the right blade is ahead of him at the hit, frame {hit + 1} ({-right_[hit, 1]:.2f} m ahead, {right_[hit, 2]:.2f} m up, {right_[hit, 0]:.2f} aside)')
f = fast(right_, 16, 28); check(abs(f - hit) <= 3, f'Attack: the right backhand is fastest at the hit (frame {f})')
x = left_[:, 0]; check(x[14] - x[8] > .8, f'Attack: the left blade sweeps {x[14] - x[8]:.2f} m outward, frames 9-15'); x = right_[:, 0]; check(x[17] - x[28] > .8 and x[35] - x[28] > .8, f'Attack: the right blade sweeps {x[17] - x[28]:.2f} m outward and {x[35] - x[28]:.2f} m back')
for s in 'lr': p = at(B, f'ball_{s}'); slide = np.ptp(p[:, :2], axis=0).max(); check(slide < .03, f'Attack: foot_{s} stays ({slide * 100:.1f} cm)')
B, V, _ = data['IdleClash']; near = [BVHTree.FromPolygons([Vector(p) for p in V[29]], right).find_nearest(Vector(p))[3] for p in V[29][part == 2]]; check(min(near) < .03, f'IdleClash: the blades meet at frame 30 ({min(near) * 100:.1f} cm apart)')
B, V, _ = data['Death']; body = (part == 0) & (cloth != 3); top = np.percentile(V[-1][body][:, 2], 99); check(at(B, 'head')[-1, 2] < .35 and top < .45, f'Death: ends flat on the ground (head {at(B, "head")[-1, 2]:.2f}, highest {top:.2f} m)')
check(all(V[-1][part == k][:, 2].min() < .03 for k in (2, 3)) and np.abs(V[-1] - V[-5]).max() < .005, f'Death: both blades lie on the ground ({V[-1][part == 2][:, 2].min() * 100:.1f} and {V[-1][part == 3][:, 2].min() * 100:.1f} cm) and nothing moves at the end')
bones = {b.name for b in rig.data.bones}
for path in fbx:
    c = os.path.basename(path)[:-4].split('_')[-1]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=path)
    r = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); n = r.animation_data.action.frame_range; sc = bpy.context.scene
    check({b.name for b in r.data.bones} == bones and round(n[1] - n[0]) == info[c]['frames'][1] - 1, f'{c}.fbx: same bones, {info[c]["frames"][1]} frames'); worst = 0
    for k in (0, len(data[c][0]) // 2, len(data[c][0]) - 1):
        sc.frame_set(round(n[0]) + k); worst = max(worst, max(np.linalg.norm(np.array(r.matrix_world @ r.pose.bones[b].head) - data[c][0][k][b][:3, 3]) for b in bones))
    check(worst < .003, f'{c}.fbx: same poses as the source ({worst * 1000:.1f} mm)')
print('RESULT', 'failed: ' + '; '.join(bad) if bad else 'passed'); sys.exit(bool(bad))
