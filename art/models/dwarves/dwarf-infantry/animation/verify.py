"""Check the Infantry's clips: blender -b -P verify.py -- <out dir of make_clips.py> [A_DwarfInfantry_*.fbx from export.py]"""
import json, os, sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools'))
import pace

out, *fbx = sys.argv[sys.argv.index('--') + 1:]
info = json.load(open(os.path.join(out, 'clips.json'))); bad = []
GAITS = [c for c in info if 'strideMetres' in info[c]]                            # the clips that move him


def check(ok, text):
    print('ok  ' if ok else 'FAIL', text)
    if not ok: bad.append(text)


bpy.ops.wm.open_mainfile(filepath=os.path.join(out, 'dwarf-infantry-clips.blend'))
rig, mesh, sc = bpy.data.objects['Armature'], next(o for o in bpy.data.objects if o.type == 'MESH'), bpy.context.scene
names = {g.index: g.name for g in mesh.vertex_groups}; part = np.array([d.value for d in mesh.data.attributes['part'].data])     # 0 body, 1 hat, 2 axe, 3 shield
main = np.array([names[max(v.groups, key=lambda g: g.weight).group] for v in mesh.data.vertices])
faces = [tuple(p.vertices) for p in mesh.data.polygons]; first = np.array([f[0] for f in faces])
holds = {2: ('hand_r', 'lowerarm_r'), 3: ('hand_l', 'lowerarm_l', 'upperarm_l')}                   # what may touch the axe and the shield


def group(keep): return [f for f in faces if keep(f)]


root = list(range(len(part)))
def find(a):
    while root[a] != a: a = root[a]
    return a
for f in faces:
    for v in f[1:]: root[find(v)] = find(f[0])
loose = np.array([find(i) for i in range(len(part))]); board = np.bincount(loose[part == 3]).argmax()    # the strap may brush the rags of the cloak behind the shield, the board may not
axe, shield = group(lambda f: part[f[0]] == 2), group(lambda f: loose[f[0]] == board)
body = {k: group(lambda f: part[f[0]] < 2 and not any(main[i] in holds[k] for i in f)) for k in holds}


def sample(clip):
    """Per frame: bone matrices, mesh vertices, and how many faces cut each other."""
    rig.animation_data.action = bpy.data.actions[clip]; B, V, hits = [], [], []
    for f in range(info[clip]['frames'][0], info[clip]['frames'][1] + 1):
        sc.frame_set(f); m = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); co = co.reshape(-1, 3); V.append(co); pts = [Vector(c) for c in co]
        B.append({b.name: np.array(b.matrix) for b in rig.pose.bones}); t = {k: BVHTree.FromPolygons(pts, g) for k, g in (('axe', axe), ('shield', shield), ('b2', body[2]), ('b3', body[3]))}
        hits.append([len(t['axe'].overlap(t['shield'])), len(t['axe'].overlap(t['b2'])), len(t['shield'].overlap(t['b3']))])
    return B, np.array(V), np.array(hits)


gap = lambda a, b: max(np.abs(a[n] - b[n]).max() for n in a)
at = lambda B, n: np.array([b[n][:3, 3] for b in B])
data = {c: sample(c) for c in info}; stand = data['Idle'][0][0]
for c, (B, V, hits) in data.items():
    check(all(np.allclose(b['root'], B[0]['root']) for b in B), f'{c}: in place, root does not move')
    for k, name, deep in ((0, 'body', .03), (2, 'axe', .02), (3, 'shield', .03)):
        low = V[:, (part == k) if k else (part < 2), 2].min(1); check(low.min() > -deep, f'{c}: {name} not in the ground (lowest {low.min() * 100:.1f} cm at frame {low.argmin() + 1})')
    for i, name in enumerate(('axe and shield', 'axe and body', 'shield and body')):
        n = hits[:, i]; check(n.max() == 0, f'{c}: {name} do not cut each other ({(n > 0).sum()} frames, worst {n.max()} faces at frame {n.argmax() + 1})')
    for p, top in (('arm', .42), ('trunk or leg', .25)):
        ns = [n for n in B[0] if n.startswith(('hand', 'lowerarm', 'upperarm')) == (p == 'arm')]
        jump = max(np.linalg.norm(np.diff(at(B, n), axis=0), axis=1).max() for n in ns); check(jump < top, f'{c}: no {p} jumps between frames ({jump * 100:.0f} cm)')
    worst = max((np.degrees(np.arccos(np.clip((np.trace(a[n][:3, :3].T @ b[n][:3, :3]) - 1) / 2, -1, 1))), n, i + 1) for i, (a, b) in enumerate(zip(B, B[1:])) for n in a)
    check(worst[0] < 80, f'{c}: no bone spins between frames ({worst[0]:.0f} degrees, {worst[1]} at frame {worst[2]})')
for c in (*GAITS, 'Idle'): check(gap(data[c][0][0], data[c][0][-1]) < 1e-3, f'{c}: last frame equals the first')
for c in ('Attack', 'IdleShield'): check(gap(stand, data[c][0][0]) < 1e-3 and gap(stand, data[c][0][-1]) < 1e-3, f'{c}: starts and ends on Idle frame 1')
check(gap(stand, data['Death'][0][0]) < 1e-3, 'Death: starts on Idle frame 1')
check(gap(data['Death'][0][-1], data['GetUp'][0][0]) < 5e-3 and gap(stand, data['GetUp'][0][-1]) < 1e-3, 'GetUp: from the end of Death to Idle frame 1')

for c in GAITS:
    B, V, _ = data[c]; n = info[c]['frames'][1] - 1; speed = info[c]['strideMetres'] / n
    for s in 'lr':
        foot = V[:, np.isin(main, [f'foot_{s}', f'ball_{s}'])]; sole = foot[:, :, 2].min(1); low = foot[:, :, 2].argmin(1)
        d = [foot[i + 1, low[i], 1] - foot[i, low[i], 1] for i in range(n)]; on = [i for i in range(n) if sole[i] < .004 and sole[i + 1] < .004]     # the point that touches: heel, then sole, then toes; a jog has time in the air
        check(len(on) >= {'Jog': .25, 'Sprint': .14}.get(c, .4) * n and max(abs(d[i] - speed) for i in on) < .02, f'{c}: foot_{s} moves with the ground, {len(on)} of {n} steps, worst {max(abs(d[i] - speed) for i in on) * 100:.1f} cm per frame')
for name in (*GAITS, 'Idle'):
    L, k = data[name][0], len(data[name][0]) - 1; bend = lambda i, b: np.linalg.norm(L[(i + 1) % k][b][:3, 3] - 2 * L[i % k][b][:3, 3] + L[(i - 1) % k][b][:3, 3]); inside = max(bend(i, b) for i in range(1, k - 1) for b in L[0]); seam = max(bend(i, b) for i in (0, k - 1) for b in L[0])
    check(seam <= max(1.1 * inside, .002), f'{name}: no jerk where the loop closes ({seam * 100:.1f} cm, inside {inside * 100:.1f} cm)')
L, V, _ = data['Walk']; twist = lambda b, n: np.degrees(np.arctan2(*(np.array(b[n][:3, :3]) @ mesh_rest[n])[[0, 1]] * [1, -1]))
mesh_rest = {b.name: np.array(b.matrix_local)[:3, :3].T @ [0, -1, 0] for b in rig.data.bones}; chest = [twist(b, 'spine_03') for b in L]
check(np.ptp(chest) > 30, f'Walk: the shoulders swing {np.ptp(chest):.0f} degrees')
B, V, _ = data['Attack']; hit = info['Attack']['events']['hit']; still = {s: at(B, f'ball_{s}')[12:29] for s in 'lr'}; slide = max(np.ptp(p[:, :2], axis=0).max() for p in still.values()); check(slide < .04, f'Attack: both feet stay while he strikes ({slide * 100:.1f} cm)')
head = V[:, part == 2]; tip = head[:, np.argmax(np.linalg.norm(head[0] - B[0]['hand_r'][:3, 3], axis=1))]
check(tip[:, 2].argmax() + 1 < hit and tip[:, 2].max() > 1.5 and tip[hit - 1:, 2].min() < .45, f'Attack: the axe comes from above ({tip[:, 2].max():.2f} m) to below the knee line ({tip[hit - 1:, 2].min():.2f} m)')
check(-tip[hit - 1, 1] > .8, f'Attack: the axe reaches {-tip[hit - 1, 1]:.2f} m in front at the hit frame {hit}')
B, V, _ = data['IdleShield']; best = 9
for f in range(len(B)): t = BVHTree.FromPolygons([Vector(c) for c in V[f]], shield); best = min(best, *((t.find_nearest(Vector(c))[3], f + 1) for c in V[f][part == 2]), key=lambda x: x if isinstance(x, float) else x[0]) if best != 9 else min((t.find_nearest(Vector(c))[3], f + 1) for c in V[f][part == 2])
check(best[0] < .02, f'IdleShield: the axe touches the shield ({best[0] * 100:.1f} cm at frame {best[1]})')
B, V, _ = data['Death']; check(at(B, 'head')[-1, 2] < .35 and np.percentile(V[-1][part < 2][:, 2], 99) < .5, f'Death: ends flat on the ground (head {at(B, "head")[-1, 2]:.2f}, highest {np.percentile(V[-1][part < 2][:, 2], 99):.2f} m)')
for k, name in ((2, 'axe'), (3, 'shield')): check(V[-1][part == k][:, 2].min() < .03, f'Death: the {name} lies on the ground ({V[-1][part == k][:, 2].min() * 100:.1f} cm)')
own = {c: info[c]['strideMetres'] * 100 / (info[c]['frames'][1] - 1) * info[c]['fps'] for c in GAITS}
check(*pace.fitting(own, pace.of_unit('dwarf-infantry')))
bones = {b.name for b in rig.data.bones}; tris = sum(len(p.vertices) - 2 for p in mesh.data.polygons)
for path in fbx:
    c = os.path.basename(path)[:-4].split('_')[-1]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=path)
    r = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); n = r.animation_data.action.frame_range; sc = bpy.context.scene
    check({b.name for b in r.data.bones} == bones and round(n[1] - n[0]) == info[c]['frames'][1] - 1, f'{c}.fbx: same bones, {info[c]["frames"][1]} frames'); worst = 0
    for k in (0, len(data[c][0]) // 2, len(data[c][0]) - 1):
        sc.frame_set(round(n[0]) + k); worst = max(worst, max(np.linalg.norm(np.array(r.matrix_world @ r.pose.bones[b].head) - data[c][0][k][b][:3, 3]) for b in bones))
    check(worst < .003, f'{c}.fbx: same poses as the source ({worst * 1000:.1f} mm)')
print('RESULT', 'failed: ' + '; '.join(bad) if bad else 'passed', f'({tris} triangles)')
