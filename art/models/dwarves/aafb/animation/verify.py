"""Check one clip of the Firebat and its FBX (T541; from the Dragon, T510). build.sh runs one Blender per clip at the same time.

blender -b --factory-startup --python-exit-code 1 -P verify.py -- <out dir of make_clips.py> <clip> [<unit: firebat> <FBX name: Firebat>]
"""
import json, os, sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '../rig'), os.path.join(HERE, '../../../../pipeline/tools')]
import pace
from firebat import PARTS
args = sys.argv[sys.argv.index('--') + 1:]; out, c = args[:2]; unit, fbx = args[2:4] or ('firebat', 'Firebat'); info = json.load(open(os.path.join(out, 'clips.json'))); me_ = info[c]; last = me_['frames'][1]; bad = []
def check(ok, text):
    print(('ok   ' if ok else 'FAIL ') + text)
    if not ok: bad.append(text)


bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f'{unit}-clips.blend')); rig, o, sc = bpy.data.objects['Armature'], next(x for x in bpy.data.objects if x.type == 'MESH'), bpy.context.scene; me = o.data
co0 = np.array([v.co for v in me.vertices]); part = np.array([d.value for d in me.attributes['part'].data]); of = lambda *k: np.isin(part, [PARTS.index(x) for x in k])
E = np.array([e.vertices[:] for e in me.edges]); length = lambda p: np.linalg.norm(p[E[:, 0]] - p[E[:, 1]], axis=1); rest = length(co0); faces = [tuple(f.vertices) for f in me.polygons if part[f.vertices[0]] == 0]
outer = [tuple(f.vertices) for f in me.polygons if part[f.vertices[0]] and min(abs(co0[v][0]) for v in f.vertices) > .24]
WAYS = [Vector(d).normalized() for d in ((1, .13, .21), (-1, .17, .11), (.19, -1, .15), (.07, 1, .23), (.11, .09, 1))]
roots = {w: of(w) & (abs(co0[:, 0]) < .165) for w in ('wing_l', 'wing_r')}
def inside(p, tree):
    def odd(x, d):
        n = 0
        while (h := tree.ray_cast(x, d))[0]: n += 1; x = h[0] + d * 1e-5
        return n % 2
    return sum(odd(p, d) for d in WAYS) >= 3
def stand(rig): return {b.name: np.array(b.matrix) for b in rig.pose.bones}
def frame(clip, f): rig.animation_data.action = bpy.data.actions[clip]; sc.frame_set(f); bpy.context.view_layer.update()


tree0 = BVHTree.FromPolygons([Vector(x) for x in co0], faces); held = {k: [i for i in np.flatnonzero(w) if inside(Vector(co0[i]), tree0)] for k, w in roots.items()}
frame('Idle', 1); idle = stand(rig); B, C = [], []; loose, cut = (0, '', 0), (0, 0)
show = me_.get('events', {}).get('burst', last)                                                       # after the burst nothing is seen
for f in range(1, show + 1):
    frame(c, f); B.append(stand(rig)); p = np.array([v.co for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices]); C.append(p); at_ = [Vector(x) for x in p]; tree = BVHTree.FromPolygons(at_, faces)
    for k, who in held.items():
        for i in who:
            d = tree.find_nearest(at_[i])[3]
            if d > loose[0] and not inside(at_[i], tree): loose = (round(d, 3), k, f)
    cut = max(cut, (len(tree.overlap(BVHTree.FromPolygons(at_, outer))), f))
C = np.array(C); at = lambda n: np.array([b[n][:3, 3] for b in B]); gap = lambda a, b: max(np.abs(a[n] - b[n]).max() for n in a)
check(all(np.allclose(b['root'], B[0]['root']) for b in B), f'{c}: in place, root does not move')
grow = np.array([length(p) - rest for p in C]); w = np.unravel_index(grow.argmax(), grow.shape)
check(grow.max() < .08 and np.percentile(grow, 99, axis=1).max() < .03, f'{c}: edges grow at most {grow.max() * 100:.1f} cm (frame {w[0] + 1}, {PARTS[part[E[w[1]][0]]]} at {co0[E[w[1]][0]].round(2)}), 99% under {np.percentile(grow, 99, axis=1).max() * 100:.1f}')      # the limits of rig/verify.py
check(loose[0] < .015, f'{c}: wings stay rooted in the body ({loose})'); check(cut[0] == 0, f'{c}: no wing through the body ({cut[0]} at frame {cut[1]})')
for who, top in (('wing', .60), ('', .30)):
    j = {n: np.linalg.norm(np.diff(at(n), axis=0), axis=1) for n in B[0] if n.startswith(who) and (who or not n.startswith('wing'))}; n = max(j, key=lambda n: j[n].max()); check(j[n].max() < top, f'{c}: no {who or "body"} joint jumps between frames ({j[n].max() * 100:.0f} cm, {n} at frame {j[n].argmax() + 1})')
spin = max((np.degrees(np.arccos(np.clip((np.trace(a[n][:3, :3].T @ b[n][:3, :3]) - 1) / 2, -1, 1))), n, i + 1) for i, (a, b) in enumerate(zip(B, B[1:])) for n in a); check(spin[0] < (45 if c == 'Burst' else 35), f'{c}: no bone spins between frames ({spin[0]:.0f} degrees, {spin[1]} at frame {spin[2]})')
low = C[:, :, 2].min(1)
if c == 'Death': check(low.min() > -.015, f'{c}: nothing in the ground ({low.min() * 100:.1f} cm at frame {low.argmin() + 1})')
else: check(low.min() > .5, f'{c}: flies, lowest point {low.min():.2f} m up (frame {low.argmin() + 1})')
if me_['loop']:
    k = last - 1; check(gap(B[0], B[-1]) < 1e-3, f'{c}: last frame equals the first'); bend = lambda i, b: np.linalg.norm(B[(i + 1) % k][b][:3, 3] - 2 * B[i % k][b][:3, 3] + B[(i - 1) % k][b][:3, 3])
    inner, seam = (max(bend(i, b) for i in r for b in B[0]) for r in (range(1, k - 1), (0, k - 1))); check(seam <= max(1.1 * inner, .002), f'{c}: no jerk where the loop closes ({seam * 100:.1f} cm, inside {inner * 100:.1f})')
    tip = C[:, of('wing_l') & (co0[:, 0] > 1.2), 2].mean(1) - at('wing_l_01')[:, 2]; print(f'     {c}: wing tip {tip.min():.2f} to {tip.max():.2f} m over the shoulder')
if c == 'Attack':
    e = me_['events']; check(gap(idle, B[0]) < 1e-3 and gap(idle, B[-1]) < 1e-3, 'Attack: starts and ends on Idle frame 1'); aim = np.array([-b['head'][:3, 1] for b in B]); down = np.degrees(np.arcsin(-aim[:, 2])); way = np.degrees(np.arctan2(aim[:, 0], -aim[:, 1]))
    open_ = np.array([np.degrees(np.arccos(np.clip((np.trace(b['head'][:3, :3].T @ b['jaw'][:3, :3]) - 1) / 2, -1, 1))) for b in B])
    tips = C[:, of('wing_l', 'wing_r') & (abs(co0[:, 0]) > 1.2), 2].mean(1) - at('spine_01')[:, 2]
    if 'fire' in e:                                                                                   # the Firebat spits
        r = slice(e['fire'] - 1, e['fireEnd'])
        check(open_[r].min() > 22 and open_[0] < 1 and open_[-1] < 1, f'Attack: the mouth is open {open_[r].min():.0f} to {open_[r].max():.0f} degrees from frame {e["fire"]} to {e["fireEnd"]}, shut at both ends')
        check(20 < down[r].min() and down[r].max() < 55 and abs(way[r]).max() < 5, f'Attack: the breath goes {down[r].min():.0f} to {down[r].max():.0f} degrees down and at most {abs(way[r]).max():.0f} to the side')
        print(f'     Attack: wing tips highest at frame {tips.argmax() + 1}, lowest at frame {tips.argmin() + 1}; mouth at {at("jaw")[e["fire"] - 1].round(2)}')
        check(tips[e['fire'] - 1] > .5 and tips.argmin() + 1 > e['fireEnd'], 'Attack: spits with the wings high, the deep beat comes after it, as in WBC2')
    else:                                                                                             # the Giant Bat bites
        h = e['hit'] - 1; m = np.array([b['head'][:3, 3] + aim[i] * .17 for i, b in enumerate(B)]); print(f'     Attack: muzzle at {m[h].round(2)}, jaw {open_.round(0).astype(int).tolist()}')
        check(open_[h - 4:h].max() > 25 and open_[h] < 12 and open_[0] < 1 and open_[-1] < 1, f'Attack: the mouth opens {open_[h - 4:h].max():.0f} degrees and is shut on what it bites at frame {e["hit"]} ({open_[h]:.0f})')
        check(m[:, 1].argmin() in range(h - 1, h + 3) and m[h, 2] < 1.6, f'Attack: the muzzle is farthest ahead on the bite (frame {m[:, 1].argmin() + 1}), {m[h, 2]:.2f} m up'); check(0 < down[h] < 55 and abs(way[h]) < 8, f'Attack: bites {down[h]:.0f} degrees down')
        check(tips[h] > .3 and tips.argmin() > h, 'Attack: bites with the wings high, the deep beat comes after it, as in WBC2')
if c == 'Death':
    land = me_['events']['land']; first = int(np.flatnonzero(low < .03)[0]) + 1; check(gap(idle, B[0]) < 1e-3, 'Death: starts on Idle frame 1'); check(abs(first - land) <= 1, f'Death: touches the ground at frame {first}, event {land}')
    check(np.abs(C[-1] - C[-6]).max() < .002 and np.percentile(C[-1][:, 2], 99) < .45, f'Death: lies still, {np.percentile(C[-1][:, 2], 99):.2f} m high')
    for n in PARTS: check(C[-1][of(n), 2].min() < .05, f'Death: {n} rests on the ground ({C[-1][of(n), 2].min() * 100:.1f} cm)')
if c == 'Burst':
    check(gap(idle, B[0]) < 1e-3, 'Burst: starts on Idle frame 1'); wide = np.ptp(C[:, :, 0], axis=1); check(wide[9:14].max() < .75 * wide[0] and wide[-1] > .85 * wide[0], f'Burst: shut in its wings {wide[9:14].min():.2f} m wide, thrown open {wide[-1]:.2f}')
    frame(c, show + 1); check(rig.pose.bones['pelvis'].head.z < -3, 'Burst: nothing left above the ground after the burst')
if c == 'Run': check(*pace.fitting({k: i['flySpeed'] for k, i in info.items() if 'flySpeed' in i}, pace.of_unit(unit)))
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(out, f'A_{fbx}_{c}.fbx')); r = next(x for x in bpy.data.objects if x.type == 'ARMATURE'); n = r.animation_data.action.frame_range; sc = bpy.context.scene; worst = 0
for k in (0, show // 2, show - 1): sc.frame_set(round(n[0]) + k); worst = max(worst, max(np.linalg.norm(np.array(r.matrix_world @ r.pose.bones[b].head) - B[k][b][:3, 3]) for b in B[0]))
check({b.name for b in r.data.bones} == set(B[0]) and round(n[1] - n[0]) == last - 1 and worst < .003, f'{c}.fbx: same bones, frames and poses ({worst * 1000:.1f} mm)')
print('RESULT', 'FAILED' if bad else 'passed'); sys.exit(bool(bad))
