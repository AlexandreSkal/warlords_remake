"""Check the clips of the Ballista (T316).

blender -b --factory-startup --python-exit-code 1 -P verify.py -- <out dir of make_clips.py> [A_Ballista_*.fbx from export.py]
"""
import json, os, sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../../../..'); sys.path[:0] = [os.path.join(HERE, '../rig')]
from machine import HUBS, PARTS
out, *fbx = sys.argv[sys.argv.index('--') + 1:]; load = lambda p: json.load(open(p)); info = load(os.path.join(out, 'clips.json')); bad = []


def check(ok, text):
    print('ok  ' if ok else 'FAIL', text)
    if not ok: bad.append(text)


bpy.ops.wm.open_mainfile(filepath=os.path.join(out, 'ballista-clips.blend')); rig, mesh, sc = bpy.data.objects['Armature'], bpy.data.objects['Ballista'], bpy.context.scene; me = mesh.data
num = lambda k: np.array([d.value for d in me.attributes[k].data]); part, cord = num('part'), num('cord') == 1; co0 = np.array([v.co for v in me.vertices]); of = lambda *k: np.isin(part, [PARTS.index(x) for x in k]) & ~cord
edges = np.array([e.vertices[:] for e in me.edges]); wood = edges[of('bow')[edges[:, 0]]]; polys = [tuple(p.vertices) for p in me.polygons]; length = lambda p, e: np.linalg.norm(p[e[:, 0]] - p[e[:, 1]], axis=1)
WAYS = [Vector(d).normalized() for d in ((1, .13, .21), (-1, .17, .11), (.19, -1, .15), (.07, 1, .23), (.11, .09, 1))]
left, right, middle = cord & (co0[:, 0] > .5), cord & (co0[:, 0] < -.5), cord & (abs(co0[:, 0]) < .1)


def sample(clip):
    rig.animation_data.action = bpy.data.actions[clip]; B, C = [], []
    for f in range(info[clip]['frames'][0], info[clip]['frames'][1] + 1):
        sc.frame_set(f); m = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); C.append(co.reshape(-1, 3)); B.append({b.name: np.array(b.matrix) for b in rig.pose.bones})
    return B, np.array(C)


def depth(p, a, *b):
    """How deep the edges of part a go into the parts b, in metres; a point counts as inside when most ways out cross an odd number of faces."""
    use = set(np.flatnonzero(of(*b))); tree = BVHTree.FromPolygons([Vector(c) for c in p], [f for f in polys if f[0] in use]); e = edges[of(a)[edges[:, 0]]]; t = np.linspace(0, 1, 9)[:, None, None]
    q = np.unique((p[e[:, 0]] * (1 - t) + p[e[:, 1]] * t).reshape(-1, 3).round(3), axis=0); box = p[of(*b)]; q = q[(q > box.min(0)).all(1) & (q < box.max(0)).all(1)]
    def odd(x, d):
        c = 0
        while (h := tree.ray_cast(x, d))[0]: c += 1; x = h[0] + d * 1e-5
        return c % 2
    far = [(tree.find_nearest(x)[3], x) for x in map(Vector, q)]; return max([d for d, x in far if d > .015 and sum(odd(x, w) for w in WAYS) >= 4], default=0)


gap = lambda a, b: max(np.abs(a[n] - b[n]).max() for n in a); data = {c: sample(c) for c in info}; stand = data['Idle'][0][0]
for c, (B, C) in data.items():
    check(all(np.allclose(b['root'], B[0]['root']) for b in B), f'{c}: in place, root does not move')
    low = C[..., 2].min(); check(low > -.012, f'{c}: nothing under the floor ({low * 100:.1f} cm)')
    ground = np.array([[p[of(w), 2].min() for w in HUBS] for p in C]); check(np.abs(ground).max() < .012, f'{c}: every wheel stays on the floor ({np.abs(ground).max() * 100:.1f} cm)')
    grow = np.array([length(p, wood) / length(co0, wood) for p in C]); check(.55 < grow.min() and grow.max() < 1.55, f'{c}: edges of the bow {grow.min():.2f} to {grow.max():.2f} of their length')
    half = np.linalg.norm(C[:, left].mean(1) - C[:, middle].mean(1), axis=1); print(f'     {c}: half of the string {half.min():.2f} to {half.max():.2f} m')
    spin = max((np.degrees(np.arccos(np.clip((np.trace(a[n][:3, :3].T @ b[n][:3, :3]) / (np.cbrt(np.linalg.det(a[n][:3, :3])) * np.cbrt(np.linalg.det(b[n][:3, :3]))) - 1) / 2, -1, 1))), n, i + 1) for i, (a, b) in enumerate(zip(B, B[1:])) for n in a if np.linalg.det(a[n][:3, :3]) > 1e-6 and np.linalg.det(b[n][:3, :3]) > 1e-6)
    check(spin[0] < (90 if c == 'Attack' else 45), f'{c}: no bone spins between frames ({spin[0]:.0f} degrees, {spin[1]} at frame {spin[2]})')
for c in ('Idle', 'Walk', 'Run'):
    B = data[c][0]; k = len(B) - 1; check(gap(B[0], B[-1]) < 1e-3, f'{c}: last frame equals the first')
    bend = lambda i, b: np.linalg.norm(B[(i + 1) % k][b][:3, 3] - 2 * B[i % k][b][:3, 3] + B[(i - 1) % k][b][:3, 3]); inner, seam = (max(bend(i, b) for i in r for b in B[0]) for r in (range(1, k - 1), (0, k - 1))); check(seam <= max(1.1 * inner, .002), f'{c}: no jerk where the loop closes ({seam * 100:.2f} cm, inside {inner * 100:.2f})')
own = {}
for c in ('Walk', 'Run'):
    B, C = data[c]; w = np.array([[np.degrees(np.arctan2(b[n][2, 1], b[n][1, 1])) for n in HUBS] for b in B]); step = -np.diff(np.unwrap(w, period=360, axis=0), axis=0); step = step if step.mean() > 0 else -step
    top = np.argmax(co0[:, 2] * of('wheel_fl')); check(C[1][top, 1] < C[0][top, 1], f'{c}: the top of the wheels goes forward')
    check(np.ptp(step) < .05, f'{c}: all wheels turn evenly, {step.mean():.1f} degrees a frame'); own[c] = np.radians(step.mean()) * .375 * 100 * info[c]['fps']; check(abs(own[c] - info[c]['rollSpeed']) < 1, f'{c}: rolls {own[c]:.0f} cm/s, as in clips.json')
    cut = max(depth(p, w, 'body') for p in C[::3] for w in ('wheel_fl', 'wheel_rr')); rest = max(depth(co0, w, 'body') for w in ('wheel_fl', 'wheel_rr')); check(cut < rest + .03, f'{c}: the rattling carriage does not rub on the wheels ({cut * 100:.1f} cm, {rest * 100:.1f} at rest)')
move = load(ROOT + '/content/art/unit-standard.json')['movement']; need = load(ROOT + '/content/balance/units/ballista.json')['stats']['speed'] * move['cmPerSpeed']
check(len(own) >= move['gaits'] and any(move['slowest'] <= need / v <= move['fastest'] for v in own.values()), f'two ways to move and one fits {need} cm/s')

B, C = data['Attack']; check(gap(stand, B[0]) < 1e-3 and gap(stand, B[-1]) < 1e-3, 'Attack: starts and ends on Idle frame 1'); go = info['Attack']['events']['release'] - 1
size = np.ptp(C[:, of('bolt')], axis=1).max(1); check(size[:go].min() > 2 and size[go] < .001, f'Attack: the bolt is there until frame {go} and gone at the release, frame {go + 1}'); check(size[-1] > 2, 'Attack: a new bolt lies there at the end')
span = np.linalg.norm(C[:, left].mean(1) - C[:, right].mean(1), axis=1); check(span[go - 1] < span[0] - .12 and span[go] > span[0] + .1, f'Attack: the bow closes from {span[0]:.2f} to {span[go - 1]:.2f} m and springs open to {span[go]:.2f}')
off = np.abs(((C[:, left].mean(1) + C[:, right].mean(1)) / 2 - C[:, middle].mean(1))[go + 5]); check(off.max() < .08, f'Attack: the string is straight after the shot ({off.max() * 100:.1f} cm)')
blow = dict(map(tuple, next(t for t in load(ROOT + '/content/mechanics/attack-rate.json')['tables'] if t['id'] == 'blow-seconds')['rows']))[need / move['cmPerSpeed']]; mine = (len(C) - 1) / info['Attack']['fps']; check(.9 < blow / mine < 1.1, f'Attack: lasts {mine:.2f} s, the game wants {blow}')
B, C = data['Death']; check(gap(stand, B[0]) < 1e-3, 'Death: starts on Idle frame 1'); check(np.abs(C[-1] - C[-6]).max() < .005, 'Death: lies still at the end')
under = C[-1][of('body')]; f, r = under[under[:, 1] < -.5][:, 2].min(), under[under[:, 1] > .5][:, 2].min(); check(max(f, r) < .06, f'Death: the carriage lies on the ground in front ({f * 100:.1f} cm) and behind ({r * 100:.1f})')
for w in HUBS: d = [depth(p, w, 'body') for p in C]; j = int(np.argmax(d)); check(d[-1] < .02 and max(d) < .16, f'Death: {w} clear of the carriage at the end ({d[-1] * 100:.1f} cm; most {d[j] * 100:.1f} at frame {j + 1})')
rest = depth(co0, 'bolt', 'stock', 'bow'); d = [depth(p, 'bolt', 'stock', 'bow') for p in C]; j = int(np.argmax(d)); check(max(d) < rest + .03, f'Death: the bolt does not cut the stock ({d[j] * 100:.1f} cm at frame {j + 1}, {rest * 100:.1f} at rest; end {d[-1] * 100:.1f})'); print('     by frame', ' '.join(f'{x * 100:.0f}' for x in d[:20]))
step = np.abs(np.diff(C, axis=0)).max((1, 2)); print('     Death: fastest point', f'{step.max() * 100:.0f} cm at frame {step.argmax() + 1}')
bones = {b.name for b in rig.data.bones}
for path in fbx:
    c = os.path.basename(path)[:-4].split('_')[-1]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=path); r = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); n = r.animation_data.action.frame_range; sc = bpy.context.scene
    check({b.name for b in r.data.bones} == bones and round(n[1] - n[0]) == info[c]['frames'][1] - 1, f'{c}.fbx: same bones, {info[c]["frames"][1]} frames'); worst = turned = 0
    for k in (0, len(data[c][0]) // 3, len(data[c][0]) * 2 // 3, len(data[c][0]) - 1):
        sc.frame_set(round(n[0]) + k)
        for b in bones: g = np.array(r.matrix_world @ r.pose.bones[b].matrix); w = data[c][0][k][b]; worst = max(worst, np.linalg.norm(g[:3, 3] - w[:3, 3])); turned = max(turned, np.abs(g[:3, :3] - w[:3, :3]).max())
    check(worst < .003 and turned < .01, f'{c}.fbx: same poses, turns and sizes as the source ({worst * 1000:.1f} mm, {turned:.3f})')
print('RESULT', 'failed: ' + '; '.join(bad) if bad else 'passed'); sys.exit(bool(bad))
