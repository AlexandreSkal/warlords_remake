"""Check the clips of the Titan of the Orcs, as those of the Basilisk (T676). agents/with-ram.py 1 -- blender -b --factory-startup --python-exit-code 1 -P verify.py -- <out dir of make_clips.py> <seated.npz> [<clip> ...]"""
import json, os, sys
import bpy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '../rig'), os.path.join(HERE, '../high'), os.path.join(HERE, '../../../../pipeline/tools')]
import pace
out, npz, *only = sys.argv[sys.argv.index('--') + 1:]; info = json.load(open(os.path.join(out, 'clips.json'))); bad = []
def check(ok, text):
    print(('ok   ' if ok else 'FAIL ') + text)
    if not ok: bad.append(text)


bpy.ops.wm.open_mainfile(filepath=os.path.join(out, 'titan-orc-clips.blend')); rig, o, sc = bpy.data.objects['Armature'], bpy.data.objects['TitanOrc'], bpy.context.scene; me = o.data; part = np.array([round(a.value) for a in me.attributes['part'].data]); beast = part == 0; n = len(me.vertices); co = np.array([v.co for v in me.vertices]); E = np.array([e.vertices[:] for e in me.edges])
L = lambda p: np.linalg.norm(p[E[:, 0]] - p[E[:, 1]], axis=1); rest = L(co); claw = {leg: (co[:, 2] < .03) & beast & (co[:, 0] * k > .05) & ((co[:, 1] < -.5) == (leg[0] == 'f')) for leg, k in (('fl', 1), ('fr', -1), ('hl', 1), ('hr', -1))}; claw = {q: m & (co[:, 1] < np.percentile(co[m, 1], 45)) for q, m in claw.items()}      # the toes, which stay when the heel lifts
def look(clip, f): rig.animation_data.action = bpy.data.actions[clip]; sc.frame_set(f); m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); p = np.empty(n * 3); m.vertices.foreach_get('co', p); return p.reshape(-1, 3), {b.name: np.array(b.matrix) for b in rig.pose.bones}
SIZE = json.load(open(os.path.join(HERE, '../../../../../unreal/units/titan-orc.json')))['size']; first, idle = look('Idle', 1); H = {s: idle['grip'][:3, :3].T @ (idle[f'r_hand_{s}'][:3, 3] - idle['grip'][:3, 3]) for s in 'lr'}; gap = lambda a, b: max(np.abs(a[k] - b[k]).max() for k in a); held = {}
for c in only or info:
    i = info[c]; last = i['frames'][1]; P, B = zip(*(look(c, f) for f in range(1, last + 1))); C = np.array(P); held[c] = B
    check(all(np.allclose(b['root'], B[0]['root']) for b in B), f'{c}: in place, root does not move'); grow = np.array([L(p) - rest for p in P]); w = np.unravel_index(grow.argmax(), grow.shape)
    check(grow.max() < .10 and np.percentile(grow, 99, axis=1).max() < .022, f'{c}: edges grow at most {grow.max() * 100:.1f} cm (frame {w[0] + 1} at {co[E[w[1]][0]].round(2)}), 99% under {np.percentile(grow, 99, axis=1).max() * 100:.1f}')
    low = C[:, :, 2].min(1); check(low.min() > -.022, f'{c}: nothing in the ground ({low.min() * 100:.1f} cm at frame {low.argmin() + 1})')
    spin = max((np.degrees(np.arccos(np.clip((np.trace(a[k][:3, :3].T @ b[k][:3, :3]) - 1) / 2, -1, 1))), k, f + 1) for f, (a, b) in enumerate(zip(B, B[1:])) for k in a); check(spin[0] < 48, f'{c}: no bone spins between frames ({spin[0]:.0f} degrees, {spin[1]} at frame {spin[2]})')
    if i['loop']:
        check(gap(B[0], B[-1]) < 1e-3, f'{c}: last frame equals the first'); k = last - 1; bend = lambda f, b: np.linalg.norm(B[(f + 1) % k][b][:3, 3] - 2 * B[f % k][b][:3, 3] + B[(f - 1) % k][b][:3, 3]); inner, seam = (max(bend(f, b) for f in r for b in B[0]) for r in (range(1, k - 1), (0, k - 1))); check(seam <= max(1.15 * inner, .002), f'{c}: no jerk where the loop closes ({seam * 100:.1f} cm, inside {inner * 100:.1f})')
    else: check(gap(idle, B[0]) < 1e-3 and (c == 'Death' or gap(idle, B[-1]) < 1e-3), f'{c}: starts{"" if c == "Death" else " and ends"} on Idle frame 1')
    if 'walkSpeed' in i:
        want = i['walkSpeed'] / 24; slides = []
        for leg, m in claw.items():
            y, z = C[:, m, 1].mean(1), C[:, m, 2].mean(1); base = co[m, 2].mean(); d = np.diff(y) * 100; stand = (z[:-1] < base + .008) & (z[1:] < base + .008); slides += list(d[stand] - want)
        check(len(slides) > 6 and np.abs(slides).max() < max(.12 * want, .5), f'{c}: standing paws go back with the ground, {want:.1f} cm a frame, at most {np.abs(slides).max():.2f} off ({len(slides)} steps looked at)')
    elif c != 'Death':
        z = C[:, np.any(list(claw.values()), 0)]; still = max((np.abs(C[f + 1][m] - C[f][m]).max() for m in claw.values() for f in range(last - 1) if C[f:f + 2, m, 2].min() < .004 and C[f:f + 2, m, 2].mean() < co[m, 2].mean() + .002), default=0); check(still < .006, f'{c}: paws stand still ({still * 1000:.1f} mm)')
    if c != 'Death': check(max(np.linalg.norm(b[f'r_hand_{s}'][:3, 3] - b['grip'] [:3, :3] @ H[s] - b['grip'][:3, 3]) for b in B for s in 'lr') < .012, f'{c}: both fists stay on the grip')
    if c == 'Death':
        for t, m in (('throat and snout', beast & (co[:, 1] < -1.2)), ('tail', beast & (co[:, 1] > .9)), ('belly', beast & (abs(co[:, 1] + .2) < .2) & (abs(co[:, 0]) < .1)), ('standard', part > 3)): check(C[-1][m & (part != 6), 2].min() < .06, f'Death: {t} on the ground ({C[-1][m & (part != 6), 2].min() * 100:.1f} cm)')
        check(np.abs(C[-1] - C[-6]).max() < .002, 'Death: lies still'); check(np.percentile(C[-1][:, 2], 99) < 1.45, f'Death: lies {np.percentile(C[-1][:, 2], 99):.2f} m high')
    if c == 'Attack': h = i['events']['hit'] - 1; y = C[:, beast & (co[:, 1] < -1.38), 1].mean(1); check(abs(int(y.argmin()) - h) <= 3, f'Attack: the snout is farthest ahead at frame {y.argmin() + 1}, hit {h + 1}'); eye = beast & (abs(co[:, 1] + 1.07) < .03) & (co[:, 2] > .5); print('     eyes at hit', np.round((-C[h][eye, 1].mean(), C[h][eye, 2].mean()), 2))
    q = os.path.join(out, f'A_TitanOrc_{c}.fbx')
    if os.path.exists(q): print('     fbx', os.path.getsize(q))
if not only: check(*pace.fitting({k: i['walkSpeed'] for k, i in info.items() if 'walkSpeed' in i}, pace.of_unit('titan-orc') / SIZE))
print('RESULT', 'FAILED' if bad else 'passed'); sys.exit(bool(bad))
