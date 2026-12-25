"""Check the Runner's clips: blender -b -P verify.py -- <out dir of make_clips.py> [A_DwarfRunner_*.fbx from export.py]"""
import json, os, sys
import bpy
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools'))
import pace

out, *fbx = sys.argv[sys.argv.index('--') + 1:]
info = json.load(open(os.path.join(out, 'clips.json'))); bad = []
GAITS = [c for c in info if 'strideMetres' in info[c]]                            # the clips that move him


def check(ok, text):
    print('ok  ' if ok else 'FAIL', text)
    if not ok: bad.append(text)


bpy.ops.wm.open_mainfile(filepath=os.path.join(out, 'dwarf-runner-clips.blend'))
rig, mesh, sc = bpy.data.objects['Armature'], bpy.data.objects['DwarfRunner'], bpy.context.scene
names = {g.index: g.name for g in mesh.vertex_groups}
main = np.array([names[max(v.groups, key=lambda g: g.weight).group] for v in mesh.data.vertices])

near = [[] for _ in main]; piece = np.full(len(main), -1)                         # loose pieces; the biggest is the body
for e in mesh.data.edges: a, b = e.vertices; near[a].append(b); near[b].append(a)
for i in range(len(main)):
    todo = [i] if piece[i] < 0 else []
    while todo:
        k = todo.pop()
        if piece[k] < 0: piece[k] = i; todo += near[k]
body = piece == np.bincount(piece).argmax()


def sample(clip):
    """Per frame: bone matrices and mesh vertices."""
    rig.animation_data.action = bpy.data.actions[clip]; B, V = [], []
    for f in range(info[clip]['frames'][0], info[clip]['frames'][1] + 1):
        sc.frame_set(f); m = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); V.append(co.reshape(-1, 3))
        B.append({b.name: np.array(b.matrix) for b in rig.pose.bones})
    return B, np.array(V)


gap = lambda a, b: max(np.abs(a[n] - b[n]).max() for n in a)
at = lambda B, n: np.array([b[n][:3, 3] for b in B])
data = {c: sample(c) for c in info}
stand = data['Idle'][0][0]
for c, (B, V) in data.items():
    low = V[:, body, 2].min(1)                                                   # satchel and rope may sink when he lies on them
    check(all(np.allclose(b['root'], B[0]['root']) for b in B), f'{c}: in place, root does not move')
    check(low.min() > -.03, f'{c}: nothing deeper than 3 cm in the ground ({low.min() * 100:.1f} cm at frame {low.argmin() + 1})')
    for part, top in (('arm', .36), ('trunk or leg', .30 if c == 'Sprint' else .25)):                      # a swinging fist is fast; more than this is a joint that flips
        ns = [n for n in B[0] if n.startswith(('hand', 'lowerarm', 'upperarm')) == (part == 'arm')]
        jump = max(np.linalg.norm(np.diff(at(B, n), axis=0), axis=1).max() for n in ns); check(jump < top, f'{c}: no {part} jumps between frames ({jump * 100:.0f} cm)')
for c, (B, V) in data.items():
    worst = max((np.degrees(np.arccos(np.clip((np.trace(a[n][:3, :3].T @ b[n][:3, :3]) - 1) / 2, -1, 1))), n, i + 1) for i, (a, b) in enumerate(zip(B, B[1:])) for n in a)
    check(worst[0] < 80, f'{c}: no bone spins between frames ({worst[0]:.0f} degrees, {worst[1]} at frame {worst[2]})')
for c in (*GAITS, 'Idle'): check(gap(data[c][0][0], data[c][0][-1]) < 1e-3, f'{c}: last frame equals the first')
for c in ('Attack', 'IdleStretch'):
    check(gap(stand, data[c][0][0]) < 1e-3 and gap(stand, data[c][0][-1]) < 1e-3, f'{c}: starts and ends on Idle frame 1')
check(gap(stand, data['Death'][0][0]) < 1e-3, 'Death: starts on Idle frame 1')
check(gap(data['GetUp'][0][0], data['Death'][0][-1]) < 2e-3 and gap(stand, data['GetUp'][0][-1]) < 1e-3, 'GetUp: starts where Death ends, ends on Idle frame 1')

for c in GAITS:
    B, V = data[c]; n = info[c]['frames'][1] - 1; speed = info[c]['strideMetres'] / n
    for s in 'lr':
        foot = V[:, np.isin(main, [f'foot_{s}', f'ball_{s}'])]; sole = foot[:, :, 2].min(1); low = foot[:, :, 2].argmin(1)
        d = [foot[i + 1, low[i], 1] - foot[i, low[i], 1] for i in range(n)]; on = [i for i in range(n) if sole[i] < .004 and sole[i + 1] < .004]     # the point that touches: heel, then sole, then toes
        slip = max((abs(d[i] - speed) for i in on), default=9); check(len(on) >= .15 * n and slip < .25 * speed, f'{c}: foot_{s} moves with the ground, {len(on)} of {n} steps, worst {slip * 100:.1f} of {speed * 100:.1f} cm per frame')
    bend = lambda i, b: np.linalg.norm(B[(i + 1) % n][b][:3, 3] - 2 * B[i % n][b][:3, 3] + B[(i - 1) % n][b][:3, 3]); inside = max(bend(i, b) for i in range(1, n - 1) for b in B[0]); seam = max(bend(i, b) for i in (0, n - 1) for b in B[0])
    check(seam <= max(1.1 * inside, .002), f'{c}: no jerk where the loop closes ({seam * 100:.1f} cm, inside {inside * 100:.1f} cm)')
turn = lambda B: B['head'][:3, :3] @ T[:3, :3].T; T = np.array(rig.data.bones['head'].matrix_local)   # from his T-pose
lean = [np.degrees(np.arctan2(-(u := turn(b) @ (0, 0, 1))[1], u[2])) for b in data[next(iter(info))][0]]
check(max(map(abs, lean)) < 10, f'{next(iter(info))}: head up, looks ahead ({min(lean):.0f} to {max(lean):.0f} degrees)')
for c, foot in (('Attack', 'l'), ('IdleStretch', 'l')):                          # the rear foot turns on its toes
    p = at(data[c][0], f'ball_{foot}'); p = p[25:48] if c == 'IdleStretch' else p; check(np.ptp(p[:, 1]) < .02, f'{c}: the planted rear foot stays ({np.ptp(p[:, 1]) * 100:.1f} cm)')
B, V = data['Attack']; hit = info['Attack']['events']['hit']; reach = -at(B, 'hand_r')[:, 1]
check(reach[hit - 1] > reach.max() - .01, f'Attack: right fist is at full reach at the hit frame ({reach[hit - 1]:.2f} of {reach.max():.2f} m)')
fore = at(B, 'hand_r')[hit - 1] - at(B, 'lowerarm_r')[hit - 1]; check(abs(fore[2]) / np.linalg.norm(fore) < .25, 'Attack: forearm is level at the hit frame')
B, V = data['IdleStretch']; low = max(V[:, main == f'hand_{s}', 2].min() for s in 'lr'); check(low < .03, f'IdleStretch: hands reach the ground ({low * 100:.1f} cm)')
B, V = data['Death']; check(at(B, 'head')[-1, 2] < .3 and np.percentile(V[-1][:, 2], 99) < .42, 'Death: ends flat on the ground')
own = {c: info[c]['strideMetres'] * 100 / (info[c]['frames'][1] - 1) * info[c]['fps'] for c in GAITS}
check(*pace.fitting(own, pace.of_unit('dwarf-runner')))
bones = {b.name for b in rig.data.bones}; tris = sum(len(p.vertices) - 2 for p in mesh.data.polygons)
for path in fbx:
    c = os.path.basename(path)[:-4].split('_')[-1]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=path)
    r = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); n = r.animation_data.action.frame_range; sc = bpy.context.scene
    check({b.name for b in r.data.bones} == bones and round(n[1] - n[0]) == info[c]['frames'][1] - 1, f'{c}.fbx: same bones, {info[c]["frames"][1]} frames')
    worst = 0
    for k in (0, len(data[c][0]) // 2, len(data[c][0]) - 1):
        sc.frame_set(round(n[0]) + k); worst = max(worst, max(np.linalg.norm(np.array(r.matrix_world @ r.pose.bones[b].head) - data[c][0][k][b][:3, 3]) for b in bones))
    check(worst < .003, f'{c}.fbx: same poses as the source ({worst * 1000:.1f} mm)')
print('RESULT', 'failed: ' + '; '.join(bad) if bad else 'passed', f'({tris} triangles)')
