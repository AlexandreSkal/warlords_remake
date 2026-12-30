"""Check the clips of a beast that flies (T703; from the Dragon, T510); the rig is checked by check_rig.py.

blender -b --factory-startup --python-exit-code 1 -P fly_verify.py -- <unit> <out dir of fly_clips.py> [A_*.fbx of export.py]
In place, skin, jumps, spins, height over the ground, wings that cut no body, loops, the hit, the fall, the pace and the exported files.
`strike` in FLY: bones whose lowest points lead at the hit; without it the unit strikes from afar.
"""
import json, os, runpy, sys
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../../pipeline/tools')]
import pace
unit, out, *fbx = sys.argv[sys.argv.index('--') + 1:]; X = runpy.run_path(os.path.join(os.environ.get('KIT_UNITS', os.path.join(HERE, '..')), unit, 'rig/unit.py')); D = X['FLY']; info = json.load(open(os.path.join(out, 'clips.json'))); bad = []; long = D['wing']['spread']


def check(ok, text):
    print(('ok   ' if ok else 'FAIL ') + text)
    if not ok: bad.append(text)


bpy.ops.wm.open_mainfile(filepath=os.path.join(out, unit + '-clips.blend')); rig, o, sc = bpy.data.objects['Armature'], bpy.data.objects[D['name']], bpy.context.scene; me = o.data; bones = [b.name for b in rig.data.bones]; ix = bones.index
co0 = np.array([v.co for v in me.vertices]); part = np.array([d.value for d in me.attributes['part'].data]); names = {g.index: g.name for g in o.vertex_groups}; main = np.array([names[max(v.groups, key=lambda g: g.weight).group] for v in me.vertices])
E = np.array([e.vertices[:] for e in me.edges]); length = lambda p: np.linalg.norm(p[E[:, 0]] - p[E[:, 1]], axis=1); rest = length(co0); F = [tuple(f.vertices) for f in me.polygons]; body = [f for f in F if part[f[0]] == 0]; free = D['wing']['root'][0] + .16 * long; wing = [f for f in F if part[f[0]] and min(abs(co0[v][0]) for v in f) > free]
cut = lambda p: len(BVHTree.FromPolygons(p.tolist(), body).overlap(BVHTree.FromPolygons(p.tolist(), wing))); base = cut(co0); poses = {}
for name, c in info.items():
    rig.animation_data.action = bpy.data.actions[name]; last = c['frames'][1]; B, C = [], []
    for f in range(1, last + 1): sc.frame_set(f); B.append(np.array([rig.pose.bones[b].matrix for b in bones])); m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); a = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', a); C.append(a.reshape(-1, 3))
    B, C = np.array(B), np.array(C); poses[name] = B; at = B[:, :, :3, 3]; low = C[:, :, 2].min(1); check(np.ptp(B[:, 0], axis=0).max() < 1e-4, f'{name}: in place, root does not move')
    grow = np.array([length(p) - rest for p in C]); w = np.unravel_index(grow.argmax(), grow.shape); check(grow.max() < .075 * long and np.percentile(grow, 99, axis=1).max() < .025 * long, f'{name}: skin grows at most {grow.max() * 100:.1f} cm (frame {w[0] + 1}, {main[E[w[1]][0]]} at {co0[E[w[1]][0]].round(2)}), 99% under {np.percentile(grow, 99, axis=1).max() * 100:.1f}')
    n = [(cut(p) - base, f + 1) for f, p in enumerate(C)]; check(max(n)[0] <= 0, f'{name}: no wing through body or legs ({max(n)[0]} pairs, frame {max(n)[1]})')
    step = np.linalg.norm(np.diff(at, axis=0), axis=2); j = np.unravel_index(step.argmax(), step.shape); check(step.max() < .26 * long, f'{name}: no joint jumps ({step.max() * 100:.0f} cm, {bones[j[1]]} at frame {j[0] + 1})')
    rot = B[:, :, :3, :3]; spin = np.degrees(np.arccos(np.clip((np.einsum('fbij,fbij->fb', rot[:-1], rot[1:]) - 1) / 2, -1, 1))); j = np.unravel_index(spin.argmax(), spin.shape); check(spin.max() < 38, f'{name}: no bone spins ({spin.max():.0f} degrees, {bones[j[1]]} at frame {j[0] + 1})')
    if c['loop']:
        k = last - 1; check(np.abs(B[0] - B[-1]).max() < 2e-3, f'{name}: last frame equals the first'); a = np.concatenate([at[:k], at[:2]]); acc = np.linalg.norm(a[2:] - 2 * a[1:-1] + a[:-2], axis=2).max(1); check(max(acc[-1], acc[-2]) <= max(1.15 * acc[:-2].max(), .004), f'{name}: no jerk where the loop closes')
    else: check(np.abs(B[0] - poses['Idle'][0]).max() < 2e-3 and (name == 'Death' or np.abs(B[-1] - poses['Idle'][0]).max() < 2e-3), f'{name}: joins Idle')
    if name == 'Death':
        land = c['events']['land']; first = int(np.flatnonzero(low < .03)[0]) + 1; check(abs(first - land) <= 1, f'Death: touches the ground at frame {first}, event {land}'); check(low.min() > -.016, f'Death: nothing in the ground ({low.min() * 100:.1f} cm at frame {low.argmin() + 1})'); end = C[-1]
        check(np.abs(end - C[-6]).max() < .003, 'Death: lies still'); lie = {k: end[q, 2].min() * 100 for k, q in dict(trunk=np.isin(main, ['pelvis', 'spine_01', 'spine_02']), head=main == 'head', tail=np.char.startswith(main, 'tail'), wing_l=np.char.startswith(main, 'wing_l'), wing_r=np.char.startswith(main, 'wing_r')).items()}; check(max(lie.values()) < 4, 'Death: all of it rests on the ground: ' + ', '.join(f'{k} {v:.1f} cm' for k, v in lie.items()))
    elif name == 'Attack' and 'strike' in D: check(low.min() > .15, f'Attack: over the ground, lowest {low.min():.2f} m')
    else: check(low.min() > .5, f'{name}: flies, lowest point {low.min():.2f} m up (frame {low.argmin() + 1}, {main[C[low.argmin(), :, 2].argmin()]})')
    if name == 'Attack' and 'strike' in D:
        h = c['events']['hit'] - 1; t = np.flatnonzero(np.isin(main, D['strike'])); t = t[co0[t, 2] < .1]; q = C[:, t].mean(1); check(q[h, 1] < -.5 and q[h, 2] < 1.6, f'Attack: at the hit, frame {h + 1}, the claws are {-q[h, 1]:.2f} m ahead and {q[h, 2]:.2f} m up'); check(abs(int(q[:, 1].argmin()) - h) <= 3, f'Attack: the claws are farthest ahead at frame {q[:, 1].argmin() + 1}')
speed = {k: c['flySpeed'] for k, c in info.items() if 'flySpeed' in c}; check(*pace.fitting(speed, pace.of_unit(unit)))
for path in fbx:
    name = os.path.basename(path)[:-4].split('_')[-1]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=path); r = next(x for x in bpy.data.objects if x.type == 'ARMATURE'); n = r.animation_data.action.frame_range; worst = 0; B = poses[name]
    for k in (0, len(B) // 2, len(B) - 1): bpy.context.scene.frame_set(round(n[0]) + k); worst = max(worst, max(np.linalg.norm(np.array(r.matrix_world @ r.pose.bones[b].head) - B[k][i][:3, 3]) for i, b in enumerate(bones)))
    check({b.name for b in r.data.bones} == set(bones) and round(n[1] - n[0]) == len(B) - 1 and worst < .003, f'{name}.fbx: same bones, frames and poses ({worst * 1000:.1f} mm)')
print('RESULT', 'FAILED' if bad else 'passed'); sys.exit(bool(bad))
