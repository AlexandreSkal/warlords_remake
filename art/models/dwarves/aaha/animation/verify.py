"""Check one clip of the Harpy and its FBX (T563; from the Firebat, T541). build.sh runs one Blender per clip at the same time.

blender -b --factory-startup --python-exit-code 1 -P verify.py -- <out dir of make_clips.py> <clip>
"""
import json, os, sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '../rig'), os.path.join(HERE, '../../../../pipeline/tools')]
import pace
out, c = sys.argv[sys.argv.index('--') + 1:][:2]; info = json.load(open(os.path.join(out, 'clips.json'))); me_ = info[c]; last = me_['frames'][1]; bad = []
def check(ok, text):
    print(('ok   ' if ok else 'FAIL ') + text)
    if not ok: bad.append(text)


bpy.ops.wm.open_mainfile(filepath=os.path.join(out, 'harpy-clips.blend')); rig, o, sc = bpy.data.objects['Armature'], bpy.data.objects['Harpy'], bpy.context.scene; me = o.data
co0 = np.array([v.co for v in me.vertices]); part = np.array([d.value for d in me.attributes['part'].data]); skin = part == 0; names = {g.index: g.name for g in o.vertex_groups}
heavy = lambda *k: np.array([sum(g.weight for g in v.groups if names[g.group].startswith(k)) for v in me.vertices])
E = np.array([e.vertices[:] for e in me.edges]); length = lambda p: np.linalg.norm(p[E[:, 0]] - p[E[:, 1]], axis=1); rest = length(co0); tri = [tuple(f.vertices) for f in me.polygons if skin[f.vertices[0]]]
limbs, head = heavy('hand', 'lower') > .3, heavy('head') > .5; trunk = [f for f in tri if not any(limbs[i] for i in f)]; bare = [f for f in tri if not any(head[i] for i in f)]      # the hair may brush the wings
WAYS = [Vector(d).normalized() for d in ((1, .13, .21), (-1, .17, .11), (.19, -1, .15), (.07, 1, .23), (.11, .09, 1))]
def depth(q, p, faces):
    """How deep each point lies inside a surface in cm, 0 outside."""
    tree = BVHTree.FromPolygons([Vector(x) for x in p], faces)
    def odd(x, d):
        n = 0
        while (h := tree.ray_cast(x, d))[0]: n += 1; x = h[0] + d * 1e-5
        return n % 2
    return np.array([tree.find_nearest(x)[3] * 100 if sum(odd(x, d) for d in WAYS) >= 3 else 0 for x in map(Vector, q)])
def stand(rig): return {b.name: np.array(b.matrix) for b in rig.pose.bones}
def frame(clip, f): rig.animation_data.action = bpy.data.actions[clip]; sc.frame_set(f); bpy.context.view_layer.update()


roots = ~skin & (abs(co0[:, 0]) < .13); roots[roots] = depth(co0[roots], co0, tri) > 0; free, claws = ~skin & (abs(co0[:, 0]) > .22), limbs & (abs(co0[:, 0]) > .48)
frame('Idle', 1); idle = stand(rig); B, C = [], []; held, wing, hand = (1, 0), (0, 0, 0), (0, 0, 0)
for f in range(1, last + 1):
    frame(c, f); B.append(stand(rig)); p = np.array([v.co for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices]); C.append(p)
    held = min(held, (float(np.mean(depth(p[roots], p, tri) > 0)), f)); d = depth(p[free], p, bare); wing = max(wing, (float(np.mean(d > 1)), f, d.max())); d = depth(p[claws], p, trunk); hand = max(hand, (float(np.mean(d > 1)), f, d.max()))
C = np.array(C); at = lambda n: np.array([b[n][:3, 3] for b in B]); gap = lambda a, b: max(np.abs(a[n] - b[n]).max() for n in a)
check(all(np.allclose(b['root'], B[0]['root']) for b in B), f'{c}: in place, root does not move')
grow = np.array([length(p) - rest for p in C]); w = np.unravel_index(grow.argmax(), grow.shape)
check(grow.max() < .10 and np.percentile(grow, 99, axis=1).max() < .04, f'{c}: edges grow at most {grow.max() * 100:.1f} cm (frame {w[0] + 1}, at {co0[E[w[1]][0]].round(2)}), 99% under {np.percentile(grow, 99, axis=1).max() * 100:.1f}')      # the limits of rig/verify.py
check(held[0] > .5, f'{c}: {held[0]:.0%} of the wing root still in the back at the worst (frame {held[1]})')
check(wing[0] < .01, f'{c}: {wing[0]:.1%} of the wings inside body or arms at the worst (frame {wing[1]}, {wing[2]:.1f} cm)'); check(hand[0] < .02, f'{c}: {hand[0]:.1%} of forearms and hands inside the body at the worst (frame {hand[1]}, {hand[2]:.1f} cm)')
for who, top in (('wing', .50), ('', .30)):
    j = {n: np.linalg.norm(np.diff(at(n), axis=0), axis=1) for n in B[0] if n.startswith(who) and (who or not n.startswith('wing'))}; n = max(j, key=lambda n: j[n].max()); check(j[n].max() < top, f'{c}: no {who or "body"} joint jumps between frames ({j[n].max() * 100:.0f} cm, {n} at frame {j[n].argmax() + 1})')
local = lambda b, n: (np.linalg.inv(b[up[n]][:3, :3]) @ b[n][:3, :3]) if up[n] else b[n][:3, :3]; up = {b.name: b.parent.name if b.parent else None for b in rig.data.bones}
spin = max((np.degrees(np.arccos(np.clip((np.trace(local(a, n).T @ local(b, n)) - 1) / 2, -1, 1))), n, i + 1) for i, (a, b) in enumerate(zip(B, B[1:])) for n in a); check(spin[0] < 35, f'{c}: no bone spins between frames ({spin[0]:.0f} degrees, {spin[1]} at frame {spin[2]})')
low = C[:, :, 2].min(1)
if c == 'Death': check(low.min() > -.015, f'{c}: nothing in the ground ({low.min() * 100:.1f} cm at frame {low.argmin() + 1})')
else: check(low.min() > .3, f'{c}: flies, lowest point {low.min():.2f} m up (frame {low.argmin() + 1})')
if me_['loop']:
    k = last - 1; check(gap(B[0], B[-1]) < 1e-3, f'{c}: last frame equals the first'); bend = lambda i, b: np.linalg.norm(B[(i + 1) % k][b][:3, 3] - 2 * B[i % k][b][:3, 3] + B[(i - 1) % k][b][:3, 3])
    inner, seam = (max(bend(i, b) for i in r for b in B[0]) for r in (range(1, k - 1), (0, k - 1))); check(seam <= max(1.1 * inner, .002), f'{c}: no jerk where the loop closes ({seam * 100:.1f} cm, inside {inner * 100:.1f})')
    tip = C[:, (part == 1) & (co0[:, 0] > 1.15), 2].mean(1) - at('wing_l_01')[:, 2]; print(f'     {c}: wing tip {tip.min():.2f} to {tip.max():.2f} m over the shoulder')
if c == 'Attack':
    e = me_['events']['hit'] - 1; check(gap(idle, B[0]) < 1e-3 and gap(idle, B[-1]) < 1e-3, 'Attack: starts and ends on Idle frame 1'); toes = (at('ball_l') + at('ball_r')) / 2; front = -toes[:, 1]
    check(abs(front.argmax() - e) <= 1, f'Attack: the feet reach furthest at frame {front.argmax() + 1}, hit {e + 1}: {front.max():.2f} m ahead, {toes[e, 2]:.2f} m up'); check(.5 < toes[e, 2] < 1.4, 'Attack: the feet strike at the height of an enemy on the ground')
    R0 = np.array(rig.data.bones['spine_03'].matrix_local)[:3, :3]; back = np.array([(b['spine_03'][:3, :3] @ R0.T)[:, 1] for b in B]); tips = np.einsum('ij,ij->i', C[:, ~skin & (abs(co0[:, 0]) > 1.15)].mean(1) - at('spine_03'), back)      # up for a flyer is her back
    check(tips.argmax() < e < tips.argmin(), f'Attack: wings thrown back before the kick (frame {tips.argmax() + 1}, {tips.max():.2f} m), beaten forward after it (frame {tips.argmin() + 1}, {tips.min():.2f} m), as in WBC2')
if c == 'Death':
    land = me_['events']['land']; first = int(np.flatnonzero(low < .03)[0]) + 1; check(gap(idle, B[0]) < 1e-3, 'Death: starts on Idle frame 1'); check(abs(first - land) <= 1, f'Death: touches the ground at frame {first}, event {land}')
    check(np.abs(C[-1] - C[-6]).max() < .002 and np.percentile(C[-1][:, 2], 99) < .5, f'Death: lies still, {np.percentile(C[-1][:, 2], 99):.2f} m high')
    for n, q in enumerate(('body', 'left wing', 'right wing')): check(C[-1][part == n, 2].min() < .08, f'Death: {q} rests on the ground ({C[-1][part == n, 2].min() * 100:.1f} cm)')
if c == 'Run': check(*pace.fitting({k: i['flySpeed'] for k, i in info.items() if 'flySpeed' in i}, pace.of_unit('harpy')))
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(out, f'A_Harpy_{c}.fbx')); r = next(x for x in bpy.data.objects if x.type == 'ARMATURE'); n = r.animation_data.action.frame_range; sc = bpy.context.scene; worst = 0
for k in (0, last // 2, last - 1): sc.frame_set(round(n[0]) + k); worst = max(worst, max(np.linalg.norm(np.array(r.matrix_world @ r.pose.bones[b].head) - B[k][b][:3, 3]) for b in B[0]))
check({b.name for b in r.data.bones} == set(B[0]) and round(n[1] - n[0]) == last - 1 and worst < .003, f'{c}.fbx: same bones, frames and poses ({worst * 1000:.1f} mm)')
print('RESULT', 'FAILED' if bad else 'passed'); sys.exit(bool(bad))
