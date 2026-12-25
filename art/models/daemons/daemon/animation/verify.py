"""Check the clips of the Daemon (T313, T332).

blender -b --python-exit-code 1 -P verify.py -- <out dir of make_clips.py> [A_Daemon_*.fbx from export.py] [only=Walk]
only= checks one clip and its FBX, so that one Blender per clip can run at the same time.
"""
import json, os, sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../..')
out, *fbx = sys.argv[sys.argv.index('--') + 1:]; load = lambda p: json.load(open(p)); only = [a[5:] for a in fbx if a.startswith('only=')]; info = load(os.path.join(out, 'clips.json')); fbx = [a for a in fbx if a.endswith('.fbx') and (not only or only[0] in a)]; bad = []


def check(ok, text):
    print('ok  ' if ok else 'FAIL', text)
    if not ok: bad.append(text)


bpy.ops.wm.open_mainfile(filepath=os.path.join(out, 'daemon-clips.blend')); rig, mesh, sc = bpy.data.objects['Armature'], bpy.data.objects['Daemon'], bpy.context.scene; me = mesh.data
names = {g.index: g.name for g in mesh.vertex_groups}; num = lambda k: np.array([d.value for d in me.attributes[k].data]); part, cloth = num('part'), num('cloth'); skin = part == 0; co0 = np.array([v.co for v in me.vertices])
main = np.array([names[max(v.groups, key=lambda g: g.weight).group] for v in me.vertices]); arms = np.array([sum(g.weight for g in v.groups if names[g.group][:4] in ('hand', 'lowe', 'uppe')) for v in me.vertices]) > .3
faces = [tuple(p.vertices) for p in me.polygons]; body_f = [f for f in faces if skin[f[0]]]; trunk_f = [f for f in body_f if not any(arms[i] for i in f)]
edges = np.array([e.vertices[:] for e in me.edges]); length = lambda p, e: np.linalg.norm(p[e[:, 0]] - p[e[:, 1]], axis=1); limb = arms & skin & (abs(co0[:, 0]) > .85); outer = abs(co0[:, 0]) > .35
WAYS = [Vector(d).normalized() for d in ((1, .13, .21), (-1, .17, .11), (.19, -1, .15), (.07, 1, .23), (.11, .09, 1))]


def inside(q, tree):
    """Share of the points more than 2 cm inside a surface; crossings on the way out are counted, as in rig/verify.py."""
    def odd(x, d):
        c = 0
        while (h := tree.ray_cast(x, d))[0]: c += 1; x = h[0] + d * 1e-5
        return c % 2
    return np.mean([tree.find_nearest(x)[3] > .02 and sum(odd(x, d) for d in WAYS) >= 4 for x in map(Vector, q)])


def along(p, keep):
    e = edges[keep[edges].all(1)]; t = np.linspace(0, 1, 6)[:, None, None]; return (p[e[:, 0]] * (1 - t) + p[e[:, 1]] * t).reshape(-1, 3)


def sample(clip):
    rig.animation_data.action = bpy.data.actions[clip]; B, C, cuts = [], [], []
    for f in range(info[clip]['frames'][0], info[clip]['frames'][1] + 1):
        sc.frame_set(f); m = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); co = co.reshape(-1, 3); C.append(co)
        B.append({b.name: np.array(b.matrix) for b in rig.pose.bones}); pts = [Vector(c) for c in co]; trunk, body = (BVHTree.FromPolygons(pts, k) for k in (trunk_f, body_f))
        grow = [(length(co, e) - length(co0, e)).max() for e in (edges[skin[edges[:, 0]]], edges[np.isin(part[edges[:, 0]], (1, 3))])]
        cuts.append((inside(along(co, part == 2), trunk), inside(along(co, (part == 1) & outer), body), inside(along(co, (part == 3) & outer), body), inside(co[limb], trunk), *grow))
    return B, np.array(C), np.array(cuts)


gap = lambda a, b: max(np.abs(a[n] - b[n]).max() for n in a); at = lambda B, n: np.array([b[n][:3, 3] for b in B]); rig.animation_data.action = bpy.data.actions['Idle']; sc.frame_set(1); stand = {b.name: np.array(b.matrix) for b in rig.pose.bones}; data = {c: sample(c) for c in only or info}
for c, (B, C, cuts) in data.items():
    check(all(np.allclose(b['root'], B[0]['root']) for b in B), f'{c}: in place, root does not move')
    low = C[:, skin & (cloth == 0) | skin & (cloth == 2), 2].min(1); rest = C[:, ~skin, 2].min(1)
    if c == 'Death': print('     lowest', ' '.join(f'{i + 1}:{a * 100:.0f}/{b * 100:.0f}/{t * 100:.0f}' for i, (a, b, t) in enumerate(zip(low, C[:, np.isin(part, (1, 3)), 2].min(1), C[:, part == 2, 2].min(1))) if min(a, b, t) < -.01))
    if c == 'Death': check(low.min() > -.03 and rest.min() > -.02 and C[:, cloth == 1, 2].min() > -.11, f'{c}: nothing in the ground (body {low.min() * 100:.1f} cm, wings and lash {rest.min() * 100:.1f}, belt mask {C[:, cloth == 1, 2].min() * 100:.1f})')
    else: check(low.min() > .5 and rest.min() > .1, f'{c}: flies, body at least {low.min():.2f} m up, wings and lash {rest.min():.2f} m')
    for i, (what, top) in enumerate((('the whip', .015), ('the left wing', .01 if info[c]['loop'] else .03), ('the right wing', .01 if info[c]['loop'] else .03), ('forearms and hands', .03))): check(cuts[:, i].max() <= top, f'{c}: {cuts[:, i].max():.1%} of {what} inside the body at most (frame {cuts[:, i].argmax() + 1})')
    for i, what in ((4, 'skin'), (5, 'wings')): check(cuts[:, i].max() < .22, f'{c}: {what} stretch {cuts[:, i].max() * 100:.1f} cm at most (frame {cuts[:, i].argmax() + 1})')
    for who, top in ((('hand', 'lowerarm', 'upperarm'), .72 if c == 'Attack' else .44), (('pelvis', 'spine', 'head', 'thigh', 'calf', 'foot'), .36 if c == 'Death' else .28), (('wing',), .66 if c == 'Attack' else .46)):
        j = {n: np.linalg.norm(np.diff(at(B, n), axis=0), axis=1) for n in B[0] if n.startswith(who)}; n = max(j, key=lambda n: j[n].max()); check(j[n].max() < top, f'{c}: no {who[0]} jumps between frames ({j[n].max() * 100:.0f} cm, {n} at frame {j[n].argmax() + 1})')
    worst = max((np.degrees(np.arccos(np.clip((np.trace(a[n][:3, :3].T @ b[n][:3, :3]) - 1) / 2, -1, 1))), n, i + 1) for i, (a, b) in enumerate(zip(B, B[1:])) for n in a if not n.startswith('whip')); check(worst[0] < 60, f'{c}: no bone spins between frames ({worst[0]:.0f} degrees, {worst[1]} at frame {worst[2]})')
    tip = C[:, part == 2]; far = np.array([np.linalg.norm(b['whip_01'][:3, 3] - (b['hand_r'] @ np.linalg.inv(np.array(rig.data.bones['hand_r'].matrix_local)) @ [*rig.data.bones['whip_01'].head_local, 1])[:3]) for b in B]); check(far.max() < .002, f'{c}: the lash stays on the handle')
for c in (c for c in ('Idle', 'Walk', 'Run') if c in data):
    B = data[c][0]; k = len(B) - 1; check(gap(B[0], B[-1]) < 1e-3, f'{c}: last frame equals the first')
    bend = lambda i, b: np.linalg.norm(B[(i + 1) % k][b][:3, 3] - 2 * B[i % k][b][:3, 3] + B[(i - 1) % k][b][:3, 3]); inner, seam = (max(bend(i, b) for i in r for b in B[0]) for r in (range(1, k - 1), (0, k - 1))); check(seam <= max(1.1 * inner, .002), f'{c}: no jerk where the loop closes ({seam * 100:.1f} cm, inside {inner * 100:.1f})')
    z = at(B, 'wing_l_03')[:, 2] - at(B, 'wing_l_01')[:, 2]; print(f'     {c}: outer joint of the wing {z.min():.2f} to {z.max():.2f} m over the shoulder')
if 'Attack' in data:
    C = data['Attack'][1]; B = data['Attack'][0]; check(gap(stand, B[0]) < 1e-3 and gap(stand, B[-1]) < 1e-3, 'Attack: starts and ends on Idle frame 1')
    whip = np.flatnonzero(part == 2); tip = whip[np.argsort(co0[whip, 1])[:3]]; T = C[:, tip].mean(1); hit = info['Attack']['events']['hit'] - 1
    check(T[:hit, 1].max() > .8 and T[:hit, 2].max() > 4, f'Attack: the lash flies back and up first ({T[:hit, 1].max():.2f} m behind, {T[:hit, 2].max():.2f} m up)')
    q = C[hit][whip]; near = q[(-q[:, 1] > 1.2) & (q[:, 2] < 2)]; check(len(near) > 5, f'Attack: at the hit, frame {hit + 1}, the lash is in front and as low as an enemy (tip {-T[hit, 1]:.2f} m ahead, {T[hit, 2]:.2f} m up)')
    q = C[hit:hit + 4][:, whip].reshape(-1, 3); near = q[(-q[:, 1] > 1.2) & (-q[:, 1] < 3.2)]; check(near[:, 2].min() < 1.2, f'Attack: then it sweeps down to {near[:, 2].min():.2f} m, 1.2 to 3.2 m ahead')
    fast = np.linalg.norm(np.diff(T, axis=0), axis=1); print('     tip', ' '.join(f'{i + 1}:{-t[1]:.1f},{t[2]:.1f}' for i, t in enumerate(T)), 'fastest', fast.argmax() + 1, f'{fast.max():.2f} m')
if 'Death' in data:
    B, C, _ = data['Death']; check(gap(stand, B[0]) < 1e-3, 'Death: starts on Idle frame 1'); top = np.percentile(C[-1][skin][:, 2], 99); lash = C[-1][main == 'whip_03'][:, 2].max(); check(top < .95 and lash < .18 and np.abs(C[-1] - C[-5]).max() < .005, f'Death: lies still on the ground (body {top:.2f} m high, lash {lash:.2f} m)')
move = load(ROOT + '/content/art/unit-standard.json')['movement']; need = load(ROOT + '/content/balance/units/daemon.json')['stats']['speed'] * move['cmPerSpeed']; own = {c: i['flySpeed'] for c, i in info.items() if 'flySpeed' in i}
check(len(own) >= move['gaits'] and any(move['slowest'] <= need / v <= move['fastest'] for v in own.values()), f'two ways to move and one fits {need} cm/s: {own}')
bones = {b.name for b in rig.data.bones}
for path in fbx:
    c = os.path.basename(path)[:-4].split('_')[-1]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=path); r = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); n = r.animation_data.action.frame_range; sc = bpy.context.scene
    check({b.name for b in r.data.bones} == bones and round(n[1] - n[0]) == info[c]['frames'][1] - 1, f'{c}.fbx: same bones, {info[c]["frames"][1]} frames'); worst = 0
    for k in (0, len(data[c][0]) // 2, len(data[c][0]) - 1): sc.frame_set(round(n[0]) + k); worst = max(worst, max(np.linalg.norm(np.array(r.matrix_world @ r.pose.bones[b].head) - data[c][0][k][b][:3, 3]) for b in bones))
    check(worst < .003, f'{c}.fbx: same poses as the source ({worst * 1000:.1f} mm)')
print('RESULT', 'failed: ' + '; '.join(bad) if bad else 'passed'); sys.exit(bool(bad))
