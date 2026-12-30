"""Check the rig and clips of a machine or a spirit (T703).

blender -b --factory-startup --python-exit-code 1 -P stiff_verify.py -- <unit> <out dir of stiff_clips.py> [A_*.fbx of export.py]
"""
import json, os, runpy, sys
import bpy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); unit, out, *fbx = sys.argv[sys.argv.index('--') + 1:]; U = os.path.join(HERE, '..', unit); sys.path[:0] = [U + '/rig', HERE, os.path.join(HERE, '../../../pipeline/tools')]
import pace
M = runpy.run_path(U + '/animation/clips.py'); info = json.load(open(os.path.join(out, 'clips.json'))); bad = []; over = M.get('HOVER', 0)


def check(ok, text):
    print(('ok   ' if ok else 'FAIL ') + text)
    if not ok: bad.append(text)


bpy.ops.wm.open_mainfile(filepath=os.path.join(out, unit + '-clips.blend')); rig, sc = bpy.data.objects['Armature'], bpy.context.scene; o = next(x for x in bpy.data.objects if x.type == 'MESH'); bones = [b.name for b in rig.data.bones]; poses = {}
ws = [[g.weight for g in v.groups if g.weight > 0] for v in o.data.vertices]; check(all(0 < len(w) <= 4 and abs(sum(w) - 1) < 1e-3 for w in ws), 'every vertex weighted, at most 4 bones, sum 1'); check(sum(len(p.vertices) - 2 for p in o.data.polygons) <= 6000 and len(bones) <= 35, f'{len(o.data.polygons)} triangles, {len(bones)} bones')
for name, c in info.items():
    rig.animation_data.action = bpy.data.actions[name]; B, low = [], []
    for f in range(1, c['frames'][1] + 1): sc.frame_set(f); B.append([rig.pose.bones[b].matrix.copy() for b in bones]); m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); a = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', a); low.append(a[2::3].min())
    B = np.array(B); poses[name] = B; low = np.array(low); check(np.ptp(B[:, 0], axis=0).max() < 1e-4, f'{name}: in place, root does not move')
    if c['loop']: check(np.abs(B[0] - B[-1]).max() < 2e-3, f'{name}: last frame equals the first'); d = np.linalg.norm(np.diff(np.concatenate([B[:-1], B[:2]]), n=2, axis=0)[..., :3, 3], axis=2).max(1); check(max(d[-1], d[-2]) <= max(1.2 * d[:-2].max(), .003), f'{name}: no jerk where the loop closes')
    else: check(np.abs(B[0] - poses['Idle'][0]).max() < 2e-3 and (name == 'Death' or np.abs(B[-1] - poses['Idle'][0]).max() < 2e-3), f'{name}: joins Idle')
    check(low.min() > -.012, f'{name}: nothing in the ground ({low.min() * 100:.1f} cm at frame {low.argmin() + 1})')
    if name == 'Death': check(np.abs(B[-1] - B[-5]).max() < 2e-3 and low[-1] < .012, f'Death: lies still on the ground ({low[-1] * 100:.1f} cm)')
    elif over: check(low.min() > over * .5, f'{name}: floats, {low.min():.2f} m up at least')
    elif not c['loop'] or name == 'Idle': check(low.max() < .012, f'{name}: stands on the ground')
    if name == 'Attack': check(any(k in c['events'] for k in ('hit', 'release')), 'Attack: event of the shot')
speed = {k: c[M['SPEED']] for k, c in info.items() if M['SPEED'] in c}; check(*pace.fitting(speed, pace.of_unit(unit)))
for path in fbx:
    name = os.path.basename(path)[:-4].split('_')[-1]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=path); r = next(x for x in bpy.data.objects if x.type == 'ARMATURE'); n = r.animation_data.action.frame_range; worst = 0; B = poses[name]
    for k in range(0, len(B), 4): bpy.context.scene.frame_set(round(n[0]) + k); worst = max(worst, max(np.linalg.norm(np.array(r.matrix_world @ r.pose.bones[b].head) - B[k][i][:3, 3]) for i, b in enumerate(bones)))
    check({b.name for b in r.data.bones} == set(bones) and round(n[1] - n[0]) == len(B) - 1 and worst < .003, f'{name}.fbx: same bones, frames and poses ({worst * 1000:.1f} mm)')
print('RESULT', 'FAILED' if bad else 'passed'); sys.exit(bool(bad))
