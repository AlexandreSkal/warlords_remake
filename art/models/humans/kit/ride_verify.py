"""Check the clips of a rider and his horse (T607); the rig is checked by check_rig.py.

blender -b --factory-startup --python-exit-code 1 -P ride_verify.py -- <unit> <out dir of ride_clips.py> [A_*.fbx of export.py]
`hair` in RIDE: how deep the long hair of the hooves may brush into the ground when a heel lifts (T651); `guard`: how high a lying sword is that rests on a round guard; `clear`: True tests that the shield cuts no leg or trunk, a loose sword nobody, and that a dead mount rests by trunk, neck, head and tail (T677).
Ground, hooves that do not slide, loops, jumps, spins, stretched skin, the hand on the sword, the hit, the fall, the pace and the exported files.
"""
import json, os, runpy, sys
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../../pipeline/tools')]
import horse, pace
unit, out, *fbx = sys.argv[sys.argv.index('--') + 1:]; X = runpy.run_path(os.path.join(os.environ.get('KIT_UNITS', os.path.join(HERE, '..')), unit, 'rig/unit.py')); U, D = X['U'], X.get('RIDE') or X['MOUNT']; info = json.load(open(os.path.join(out, 'clips.json'))); bad = []


def check(ok, text):
    print(('ok   ' if ok else 'FAIL ') + text)
    if not ok: bad.append(text)


bpy.ops.wm.open_mainfile(filepath=os.path.join(out, unit + '-clips.blend')); rig, o, sc = bpy.data.objects['Armature'], bpy.data.objects[D['name']], bpy.context.scene; me = o.data
co0 = np.array([v.co for v in me.vertices]); names = {g.index: g.name for g in o.vertex_groups}; main = np.array([names[max(v.groups, key=lambda g: g.weight).group] for v in me.vertices]); part = np.array([d.value for d in me.attributes['part'].data])
E = np.array([e.vertices[:] for e in me.edges]); length = lambda p: np.linalg.norm(p[E[:, 0]] - p[E[:, 1]], axis=1); rest = length(co0); sword = main == 'weapon_r'; bones = [b.name for b in rig.data.bones]
LEGS = [(f'{l[-1]}_{s}', [f'{b}_{s}' for b in l]) for l, s in ((horse.FRONT, 'l'), (horse.FRONT, 'r'), (horse.HIND, 'l'), (horse.HIND, 'r'))]; toes = [np.flatnonzero(np.isin(main, bs) & (co0[:, 2] < .045)) for _, bs in LEGS]
piece = np.array([d.value for d in me.attributes['piece'].data]) if 'piece' in me.attributes else part * 0
faces = np.array([t.vertices[:] for t in me.loop_triangles] if me.calc_loop_triangles() is None else []); on = lambda k: faces[k[faces].all(1)]
RIDER = on((part == 0) & (piece == 0) & np.isin(main, ['r_pelvis', 'r_leg_l', 'r_leg_r', 'r_spine', 'r_chest', 'r_head'])); GEAR = on(piece == 2); MOUNT = on(part == 1); SWORD = on(sword)
def cross(p, a, b): return len(BVHTree.FromPolygons(p.tolist(), a.tolist()).overlap(BVHTree.FromPolygons(p.tolist(), b.tolist())))
poses = {}
for name, c in info.items():
    rig.animation_data.action = bpy.data.actions[name]; last = c['frames'][1]; B, C = [], []
    for f in range(1, last + 1):
        sc.frame_set(f); B.append(np.array([rig.pose.bones[b].matrix for b in bones])); m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); a = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', a); C.append(a.reshape(-1, 3))
    B, C = np.array(B), np.array(C); poses[name] = B; ix = bones.index; low = C[:, :, 2].min(1)
    check(np.ptp(B[:, 0], axis=0).max() < 1e-4, f'{name}: in place, root does not move'); check(low.min() > -max(.016, D.get('hair', 0)), f'{name}: nothing in the ground, lowest {low.min() * 100:.1f} cm at frame {low.argmin() + 1}, {main[C[low.argmin(), :, 2].argmin()]}')
    if name in ('Idle', 'Walk', 'Run') or name == 'Attack': check(low.max() < (.012 if name != 'Run' else .16), f'{name}: a hoof on the ground{" or in a leap" if name == "Run" else ""}, highest {low.max() * 100:.1f} cm')
    grow = np.array([length(p) - rest for p in C]); w = np.unravel_index(grow.argmax(), grow.shape); check(grow.max() < (.26 if name == 'Death' else .20) and np.percentile(grow, 99, axis=1).max() < .075, f'{name}: skin grows at most {grow.max() * 100:.1f} cm (frame {w[0] + 1}, {main[E[w[1]][0]]} at {co0[E[w[1]][0]].round(2)}), 99% under {np.percentile(grow, 99, axis=1).max() * 100:.1f}')
    at = B[:, :, :3, 3]; step = np.linalg.norm(np.diff(at, axis=0), axis=2); fast = {'Run': .62, 'Attack': .45, 'Death': .42}.get(name, .30); j = np.unravel_index(step.argmax(), step.shape); check(step.max() < fast, f'{name}: no joint jumps ({step.max() * 100:.0f} cm, {bones[j[1]]} at frame {j[0] + 1})')
    rot = B[:, :, :3, :3]; tr = np.einsum('fbij,fbij->fb', rot[:-1], rot[1:]); spin = np.degrees(np.arccos(np.clip((tr - 1) / 2, -1, 1))); j = np.unravel_index(spin.argmax(), spin.shape); check(spin.max() < (72 if name == 'Run' else 60), f'{name}: no bone spins ({spin.max():.0f} degrees, {bones[j[1]]} at frame {j[0] + 1})')
    if 'weapon_r' in bones: h = B[:, ix('r_hand_r' if 'r_hand_r' in bones else 'weapon_r')]; g = np.array([np.linalg.inv(a) @ b for a, b in zip(h, B[:, ix('weapon_r')])]); free = c.get('events', {}).get('loose', last + 1); check(np.ptp(g[:free - 1, :3, 3], axis=0).max() < .002, f'{name}: the sword stays in his hand{f" until frame {free - 1}" if free <= last else ""}')
    if c['loop']:
        k = last - 1; check(np.abs(B[0] - B[-1]).max() < 2e-3, f'{name}: last frame equals the first'); a = np.concatenate([at[:k], at[:2]]); acc = np.linalg.norm(a[2:] - 2 * a[1:-1] + a[:-2], axis=2).max(1); check(max(acc[-1], acc[-2]) <= max(1.15 * acc[:-2].max(), .004), f'{name}: no jerk where the loop closes')
    if 'hooves' in c:
        n = last - 1; v = c['strideMetres'] / n; slide, high = 0, 0
        for t, q in zip(toes, c['hooves']['order']):
            on = [f for f in range(n) if ((f / n - q) % 1) < c['hooves']['duty'] * .9]; tip = t[np.argsort(co0[t, 1])[:3]]; y, z = C[:, tip, 1].mean(1), C[:, tip, 2].mean(1) - co0[tip, 2].mean()
            for f in on:
                high = max(high, z[f])
                if (f + 1) % n in on: slide = max(slide, abs(y[f + 1] - y[f] - v))
        check(slide < .02, f'{name}: hooves on the ground do not slide ({slide * 100:.1f} cm a frame)'); check(high < .05, f'{name}: hooves reach the ground ({high * 100:.1f} cm)')
    if name == 'Attack' and 'strike' in D:                                       # a beast strikes with its feet: the bones of `strike` come down together on `hit` (T703)
        h = c['events']['hit'] - 1; t = np.flatnonzero(np.isin(main, D['strike']) & (co0[:, 2] < .12)); z, y = C[:, t, 2].mean(1), C[:, t, 1].mean(1)
        check(z[h] < .12 and z[h - 4] > .5 and y[h] < y[0] - .25, f'Attack: the feet come down from {z[h - 4]:.2f} m to {z[h]:.2f} m at the hit, frame {h + 1}, {y[0] - y[h]:.2f} m ahead of where they stood')
    elif name == 'Attack' and 'point' in D:                                       # a beast strikes with a piece of its own: its number in `piece` (T703)
        h = c['events']['hit'] - 1; t = np.flatnonzero(piece == D['point']); tip = t[np.argsort(-np.linalg.norm(co0[t] - np.array(rig.data.bones['head'].head_local), axis=1))[:4]]; q = C[:, tip].mean(1); s = np.linalg.norm(np.diff(q, axis=0), axis=1)
        check(q[h, 1] < -1.5 and .5 < q[h, 2] < 1.8, f'Attack: at the hit, frame {h + 1}, the point is {-q[h, 1]:.2f} m ahead and {q[h, 2]:.2f} m up'); check(abs(int(s.argmax()) + 1 - h) <= 4, f'Attack: fastest at frame {s.argmax() + 2}, hit {h + 1}')
    elif name == 'Attack':
        h = c['events']['hit'] - 1; tip = np.flatnonzero(sword)[np.argsort(-np.linalg.norm(co0[sword] - np.array(rig.data.bones['weapon_r'].head_local), axis=1))[:4]]; q = C[:, tip].mean(1); s = np.linalg.norm(np.diff(q, axis=0), axis=1)
        check(q[h, 1] < -.75 and .3 < q[h, 2] < 1.6, f'Attack: at the hit, frame {h + 1}, the point is {-q[h, 1]:.2f} m ahead and {q[h, 2]:.2f} m up'); check(abs(int(s.argmax()) + 1 - h) <= 4, f'Attack: fastest at frame {s.argmax() + 2}, hit {h + 1}')
    if not c['loop']: check(np.abs(B[0] - poses['Idle'][0]).max() < 2e-3 and (name in ('Death', 'Burst') or np.abs(B[-1] - poses['Idle'][0]).max() < 2e-3), f'{name}: joins Idle')
    if D.get('clear'):
        n = [(cross(p, GEAR, RIDER), f + 1) for f, p in enumerate(C) if name != 'Death' or f + 1 < c['events']['land']]; m = [(cross(p, GEAR, MOUNT), f + 1) for f, p in enumerate(C)]; check(max(n)[0] == 0, f'{name}: the shield cuts no leg and no trunk (most {max(n)[0]} pairs of faces, frame {max(n)[1]})'); check(max(m)[0] == 0, f'{name}: nor his mount ({max(m)[0]}, frame {max(m)[1]})')
        if name == 'Death': n = [(cross(p, SWORD, RIDER) + cross(p, SWORD, MOUNT), f + 1) for f, p in enumerate(C) if f + 1 > c['events']['loose']]; check(max(n)[0] == 0, f'Death: the loose sword goes through nobody ({max(n)[0]} pairs, frame {max(n)[1]})')
        if name == 'Death': h = {k: C[-1][np.isin(main, b) & (part == 1), 2].min() * 100 for k, b in dict(croup=['pelvis', 'thigh_l', 'thigh_r'], flank=['spine_01', 'spine_02'], neck=['neck_01'], head=['head'], tail=['tail_01', 'tail_02']).items()}; check(max(h.values()) < 2.5, 'Death: the mount rests on the ground: ' + ', '.join(f'{k} {v:.1f} cm' for k, v in h.items()))
    if name == 'Death': check(np.abs(C[-1] - C[-6]).max() < .003, 'Death: lies still'); check(C[-1][:, 2].max() < 1.3 and (C[-1][sword, 2].max() if sword.any() else 0) < D.get('guard', .12), f'Death: lies low, {C[-1][:, 2].max():.2f} m, the sword flat on the ground ({C[-1][sword, 2].max() * 100 if sword.any() else 0:.0f} cm)'); check((C[-1][main == 'pelvis', 2].min() < .12), f'Death: the croup rests on the ground ({C[-1][main == "pelvis", 2].min() * 100:.1f} cm)')
speed = {k: c['strideMetres'] / ((c['frames'][1] - 1) / c['fps']) * 100 for k, c in info.items() if 'strideMetres' in c}; check(len(speed) >= 2, f'{len(speed)} ways to move'); check(*pace.fitting(speed, pace.of_unit(unit)))
for path in fbx:
    name = os.path.basename(path)[:-4].split('_')[-1]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=path); r = next(x for x in bpy.data.objects if x.type == 'ARMATURE'); n = r.animation_data.action.frame_range; worst = 0; B = poses[name]
    for k in (0, len(B) // 2, len(B) - 1): bpy.context.scene.frame_set(round(n[0]) + k); worst = max(worst, max(np.linalg.norm(np.array(r.matrix_world @ r.pose.bones[b].head) - B[k][i][:3, 3]) for i, b in enumerate(bones)))
    check({b.name for b in r.data.bones} == set(bones) and round(n[1] - n[0]) == len(B) - 1 and worst < .003, f'{name}.fbx: same bones, frames and poses ({worst * 1000:.1f} mm)')
print('RESULT', 'FAILED' if bad else 'passed'); sys.exit(bool(bad))
