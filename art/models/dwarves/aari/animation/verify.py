"""Check one clip of the Griffon and its FBX (T509). build.sh runs one Blender per clip at the same time.

blender -b --factory-startup --python-exit-code 1 -P verify.py -- <out dir of make_clips.py> <clip> [<slug> <Name>]     another unit with the same parts, as the Pegasus of the Humans (T607)
"""
import json, os, sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '../rig'), os.path.join(HERE, '../../../../pipeline/tools')]
import pace
from griffon import PARTS
out, c, *who_ = sys.argv[sys.argv.index('--') + 1:]; SLUG, NAME = who_ or ('griffon', 'Griffon'); info = json.load(open(os.path.join(out, 'clips.json'))); me_ = info[c]; last = me_['frames'][1]; bad = []
def check(ok, text):
    print(('ok   ' if ok else 'FAIL ') + text)
    if not ok: bad.append(text)


bpy.ops.wm.open_mainfile(filepath=os.path.join(out, SLUG + '-clips.blend')); rig, o, sc = bpy.data.objects['Armature'], bpy.data.objects[NAME], bpy.context.scene; me = o.data
co0 = np.array([v.co for v in me.vertices]); part = np.array([d.value for d in me.attributes['part'].data]); of = lambda *k: np.isin(part, [PARTS.index(x) for x in k])
E = np.array([e.vertices[:] for e in me.edges]); length = lambda p: np.linalg.norm(p[E[:, 0]] - p[E[:, 1]], axis=1); rest = length(co0); faces = [tuple(f.vertices) for f in me.polygons if part[f.vertices[0]] == 0]
WAYS = [Vector(d).normalized() for d in ((1, .13, .21), (-1, .17, .11), (.19, -1, .15), (.07, 1, .23), (.11, .09, 1))]
root = {'wing_l': of('wing_l') & (co0[:, 0] < co0[of('wing_l'), 0].min() + .03), 'wing_r': of('wing_r') & (co0[:, 0] > co0[of('wing_r'), 0].max() - .03)}
outer = of('wing_l', 'wing_r') & (abs(co0[:, 0]) > .45)
def inside(p, tree):
    def odd(x, d):
        n = 0
        while (h := tree.ray_cast(x, d))[0]: n += 1; x = h[0] + d * 1e-5
        return n % 2
    return sum(odd(p, d) for d in WAYS) >= 3
def stand(rig): return {b.name: np.array(b.matrix) for b in rig.pose.bones}
def frame(clip, f): rig.animation_data.action = bpy.data.actions[clip]; sc.frame_set(f); bpy.context.view_layer.update()


tree0 = BVHTree.FromPolygons([Vector(x) for x in co0], faces); held = {k: [i for i in np.flatnonzero(w) if inside(Vector(co0[i]), tree0)] for k, w in root.items()}
frame('Idle', 1); idle = stand(rig); B, C = [], []; loose, cut = (0, '', 0), (0, 0)
for f in range(1, last + 1):
    frame(c, f); B.append(stand(rig)); p = np.array([v.co for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices]); C.append(p); tree = BVHTree.FromPolygons([Vector(x) for x in p], faces)
    for k, who in held.items():
        for i in who:
            d = tree.find_nearest(Vector(p[i]))[3]
            if d > .01 and d > loose[0] and not inside(Vector(p[i]), tree): loose = (d, k, f)
    cut = max(cut, (sum(inside(Vector(x), tree) for x in p[outer]) / outer.sum(), f))
C = np.array(C); at = lambda n: np.array([b[n][:3, 3] for b in B]); gap = lambda a, b: max(np.abs(a[n] - b[n]).max() for n in a)
check(all(np.allclose(b['root'], B[0]['root']) for b in B), f'{c}: in place, root does not move')
grow = np.array([length(p) - rest for p in C]); w = np.unravel_index(grow.argmax(), grow.shape)
check(grow.max() < .12 and np.percentile(grow, 99, axis=1).max() < .04, f'{c}: edges grow at most {grow.max() * 100:.1f} cm (frame {w[0] + 1}, {PARTS[part[E[w[1]][0]]]} at {co0[E[w[1]][0]].round(2)}), 99% under {np.percentile(grow, 99, axis=1).max() * 100:.1f}')
check(loose[0] < .01, f'{c}: wings stay rooted in the body ({loose})'); check(cut[0] <= .01, f'{c}: {cut[0]:.1%} of the outer wings inside the body at most (frame {cut[1]})')
across = min(C[:, of('wing_l') & (co0[:, 0] > .5)].mean(1)[:, 0] - C[:, of('wing_r') & (co0[:, 0] < -.5)].mean(1)[:, 0]) if c != 'Death' else 1
check(across > .3, f'{c}: the wings stay {across:.2f} m apart')
for who, top in ((('wing', .60), ('', .55)) if c == 'Attack' else (('wing', .45), ('', .40))):      # a paw strikes at 12 m/s
    j = {n: np.linalg.norm(np.diff(at(n), axis=0), axis=1) for n in B[0] if n.startswith(who) and (who or not n.startswith('wing'))}; n = max(j, key=lambda n: j[n].max()); check(j[n].max() < top, f'{c}: no {who or "body"} joint jumps between frames ({j[n].max() * 100:.0f} cm, {n} at frame {j[n].argmax() + 1})')
spin = max((np.degrees(np.arccos(np.clip((np.trace(a[n][:3, :3].T @ b[n][:3, :3]) - 1) / 2, -1, 1))), n, i + 1) for i, (a, b) in enumerate(zip(B, B[1:])) for n in a); check(spin[0] < 45, f'{c}: no bone spins between frames ({spin[0]:.0f} degrees, {spin[1]} at frame {spin[2]})')
low = C[:, :, 2].min(1); paw = {x: [v.index for v in me.vertices if any(o.vertex_groups[g.group].name == f'hand_{x}' and g.weight > .5 for g in v.groups)] for x in 'lr'}
if c == 'Death': check(low.min() > -.015, f'{c}: nothing in the ground ({low.min() * 100:.1f} cm at frame {low.argmin() + 1})')
else: check(low.min() > (.35 if c == 'Attack' else .8), f'{c}: flies, lowest point {low.min():.2f} m up (frame {low.argmin() + 1})')
if me_['loop']:
    k = last - 1; check(gap(B[0], B[-1]) < 1e-3, f'{c}: last frame equals the first'); bend = lambda i, b: np.linalg.norm(B[(i + 1) % k][b][:3, 3] - 2 * B[i % k][b][:3, 3] + B[(i - 1) % k][b][:3, 3])
    inner, seam = (max(bend(i, b) for i in r for b in B[0]) for r in (range(1, k - 1), (0, k - 1))); check(seam <= max(1.1 * inner, .002), f'{c}: no jerk where the loop closes ({seam * 100:.1f} cm, inside {inner * 100:.1f})')
    tip = C[:, of('wing_l') & (co0[:, 0] > 1.2), 2].mean(1) - at('wing_l_01')[:, 2]; print(f'     {c}: wing tip {tip.min():.2f} to {tip.max():.2f} m over the shoulder')
if c == 'Attack':
    check(gap(idle, B[0]) < 1e-3 and gap(idle, B[-1]) < 1e-3, 'Attack: starts and ends on Idle frame 1'); body = at('pelvis')
    for x, e in (('l', 'swipe'), ('r', 'hit')):
        q = C[:, paw[x]].mean(1); h = me_['events'][e] - 1; far = q[:, 1].argmin(); high = q[:h, 2].argmax()
        check(.4 < q[h, 2] < 1.6 and q[h, 1] < body[h, 1] - 1, f'Attack: at the {e}, frame {h + 1}, paw {x} is {-q[h, 1]:.2f} m ahead and {q[h, 2]:.2f} m up'); check(q[high, 2] - q[h, 2] > .35 and high < h, f'Attack: paw {x} comes down {q[high, 2] - q[h, 2]:.2f} m from frame {high + 1}; it reaches farthest at frame {far + 1}')
if c == 'Death':
    land = me_['events']['land']; first = int(np.flatnonzero(low < .03)[0]) + 1; check(gap(idle, B[0]) < 1e-3, 'Death: starts on Idle frame 1'); check(abs(first - land) <= 1, f'Death: touches the ground at frame {first}, event {land}')
    check(np.abs(C[-1] - C[-6]).max() < .002 and np.percentile(C[-1][:, 2], 99) < .95, f'Death: lies still, {np.percentile(C[-1][:, 2], 99):.2f} m high')
    for x in 'lr': check(C[-1][paw[x], 2].min() < .04, f'Death: paw {x} rests on the ground ({C[-1][paw[x], 2].min() * 100:.1f} cm)')
    for n in ('body', 'wing_l', 'wing_r'): check(C[-1][of(n), 2].min() < .03, f'Death: {n} rests on the ground ({C[-1][of(n), 2].min() * 100:.1f} cm)')
if c == 'Run': check(*pace.fitting({k: i['flySpeed'] for k, i in info.items() if 'flySpeed' in i}, pace.of_unit(SLUG)))
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(out, f'A_{NAME}_{c}.fbx')); r = next(x for x in bpy.data.objects if x.type == 'ARMATURE'); n = r.animation_data.action.frame_range; sc = bpy.context.scene; worst = 0
for k in (0, last // 2, last - 1): sc.frame_set(round(n[0]) + k); worst = max(worst, max(np.linalg.norm(np.array(r.matrix_world @ r.pose.bones[b].head) - B[k][b][:3, 3]) for b in B[0]))
check({b.name for b in r.data.bones} == set(B[0]) and round(n[1] - n[0]) == last - 1 and worst < .003, f'{c}.fbx: same bones, frames and poses ({worst * 1000:.1f} mm)')
print('RESULT', 'FAILED' if bad else 'passed'); sys.exit(bool(bad))
