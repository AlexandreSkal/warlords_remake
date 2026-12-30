"""Check the clips of the Gobshooter (T675).

blender -b --factory-startup --python-exit-code 1 -P verify.py -- <out dir of make_clips.py> [A_Gobshooter_*.fbx from export.py]
"""
import json, os, sys
import bpy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../../../..'); sys.path[:0] = [os.path.join(HERE, '../rig'), os.path.join(HERE, '../../../../pipeline/tools')]
import pace
from machine import GOBLIN, HUBS, PARTS, R, RUN
from state import crossing, flaps, string, torn
out, *fbx = sys.argv[sys.argv.index('--') + 1:]; load = lambda p: json.load(open(p)); info = load(os.path.join(out, 'clips.json')); bad = []


def check(ok, text):
    print('ok  ' if ok else 'FAIL', text)
    if not ok: bad.append(text)


bpy.ops.wm.open_mainfile(filepath=os.path.join(out, 'gobshooter-clips.blend')); rig, mesh, sc = bpy.data.objects['Armature'], bpy.data.objects['Gobshooter'], bpy.context.scene; me = mesh.data
num = lambda k: np.array([d.value for d in me.attributes[k].data]); part, cord = num('part'), num('cord'); co0 = np.array([v.co for v in me.vertices]); of = lambda *k: np.isin(part, [PARTS.index(x) for x in k]); edges = np.array([e.vertices[:] for e in me.edges])
wood = edges[(of('bow') & (cord == 0))[edges[:, 0]]]; length = lambda p, e: np.linalg.norm(p[e[:, 0]] - p[e[:, 1]], axis=1); skin = edges[of('goblin')[edges[:, 0]]]; skin = skin[length(co0, skin) > .012]


cloth = flaps(me, part)


def sample(clip):
    rig.animation_data.action = bpy.data.actions[clip]; B, C = [], []
    for f in range(info[clip]['frames'][0], info[clip]['frames'][1] + 1):
        sc.frame_set(f); m = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); C.append(co.reshape(-1, 3)); B.append({b.name: np.array(b.matrix) for b in rig.pose.bones})
    return B, np.array(C)


gap = lambda a, b: max(np.abs(a[n] - b[n]).max() for n in a); data = {c: sample(c) for c in info}; stand = data['Idle'][0][0]
for c, (B, C) in data.items():
    check(all(np.allclose(b['root'], B[0]['root']) for b in B), f'{c}: in place, root does not move')
    away = C[..., 2] < -2                                                                           # who is shot waits as a dot 4 m down until he is needed again: nothing of him may be seen
    check(all(np.ptp(v[w], 0).max() < .01 for v, w in zip(C, away) if w.any()), f'{c}: who is gone is no more than a dot')
    low = np.where(away, 0, C[..., 2]).min(1); check(low.min() > -.013, f'{c}: nothing under the ground ({low.min() * 100:.1f} cm, frame {low.argmin() + 1})')
    ground = np.array([[p[of(w), 2].min() for w in HUBS] for p in C]); check(np.abs(ground).max() < .013, f'{c}: both wheels stay on the ground ({np.abs(ground).max() * 100:.1f} cm)')
    g = np.array([length(p, wood) / length(co0, wood) for p in C]); check(.55 < g.min() and g.max() < 1.6, f'{c}: edges of the bow {g.min():.2f} to {g.max():.2f} of their length')
    there = [i for i, p in enumerate(C) if np.ptp(p[of('goblin')], axis=0).max() > .55]; g = np.percentile([length(C[i], skin) / length(co0, skin) for i in there], [1, 99], axis=1); check(g[0].min() > .3 and g[1].max() < 2.3, f'{c}: skin of the goblin {g[0].min():.2f} to {g[1].max():.2f} (1 to 99 %)')
    rips = {i + 1: n for i in there if (n := torn(C[i], cloth))}; check(not rips, f'{c}: no arm passes through a shoulder flap {rips or ""}')
    unit = lambda m: m[:3, :3] / np.cbrt(np.linalg.det(m[:3, :3])); real = lambda *m: all(np.linalg.det(x[:3, :3]) > 1e-3 for x in m)
    spin = max((np.degrees(np.arccos(np.clip((np.trace(unit(a[n]).T @ unit(b[n])) - 1) / 2, -1, 1))), n, i + 1) for i, (a, b) in enumerate(zip(B, B[1:])) for n in a if real(a[n], b[n])); check(spin[0] < (95 if c == 'Attack' else 50), f'{c}: no bone spins between frames ({spin[0]:.0f} degrees, {spin[1]} at frame {spin[2]})')
    size = np.array([[np.linalg.norm(b['cord_' + s][:3, :3], axis=0) for s in 'lr'] for b in B]); want = {'Attack': .6, 'Death': .45}.get(c, .95); check(np.ptp(size, axis=2).max() < 1e-3 and size.min() > want, f'{c}: the string grows evenly, as the game wants, and keeps {size.min() * 100:.0f} % of its thickness, {want * 100:.0f} wanted')
    cut = {i + 1: x for i, p in enumerate(C) if (x := string(me, p, part, cord))}; check(not cut, f'{c}: the string passes through nothing {cut or ""}')
for c in ('Idle', 'Walk', 'Run'):
    B, C = data[c]; k = len(B) - 1; check(gap(B[0], B[-1]) < 1e-3, f'{c}: last frame equals the first'); bend = np.linalg.norm(np.array([C[(i + 1) % k] - 2 * C[i] + C[(i - 1) % k] for i in range(k)]), axis=2).max(1); check(max(bend[0], bend[-1]) <= max(1.3 * bend[1:-1].max(), .002), f'{c}: no jerk where the loop closes ({max(bend[0], bend[-1]) * 100:.2f} cm, inside {bend[1:-1].max() * 100:.2f})')
own = {}
for c in ('Walk', 'Run'):
    B, C = data[c]; w = np.array([[np.degrees(np.arctan2(b[n][2, 1], b[n][1, 1])) for n in HUBS] for b in B]); step = np.diff(np.unwrap(w, period=360, axis=0), axis=0); top = np.argmax(co0[:, 2] * of('wheel_fl')); check(C[1][top, 1] < C[0][top, 1], f'{c}: the top of the wheels goes forward')
    check(np.ptp(step) < .05, f'{c}: both wheels turn evenly, {abs(step.mean()):.1f} degrees a frame'); own[c] = np.radians(abs(step.mean())) * R * 100 * info[c]['fps']; check(abs(own[c] - info[c]['rollSpeed']) < 1, f'{c}: rolls {own[c]:.0f} cm/s, as in clips.json')
    foot = C[:, of('body') & (co0[:, 1] > 1.4) & (co0[:, 2] < .04)][..., 2].min(1); check(foot.min() > .04, f'{c}: the foot at the tail hangs {foot.min() * 100:.0f} to {foot.max() * 100:.0f} cm over the ground, it does not drag')
check(*pace.fitting(own, pace.of_unit('gobshooter')))
B, C = data['Attack']; check(gap(stand, B[0]) < 1e-3 and gap(stand, B[-1]) < 1e-3, 'Attack: starts and ends on Idle frame 1'); go = info['Attack']['events']['release'] - 1; size = np.ptp(C[:, of('goblin')], axis=1).max(1)
check(size[:go].min() > .5 and size[go] < .001, f'Attack: he is there until frame {go} and gone at the release, frame {go + 1}'); check(size[-1] > .5, 'Attack: a goblin sits there again at the end'); at = [stand['seat'][1, 3] - np.linalg.inv(b['body']) [1, :3] @ b['seat'][:3, 3] for b in B]
tip = [np.degrees(np.arcsin(np.clip(b['body'][2, 1], -1, 1))) for b in B]; check(30 < max(tip) < 40, f'Attack: the machine tips {max(tip):.0f} degrees over its wheels, frame {int(np.argmax(tip)) + 1}')
m = C[go - 1][of('goblin')].mean(0); print(f'     Attack: he leaves {-m[1]:.2f} m in front of the middle, {m[2]:.2f} m over the ground')
blow = dict(map(tuple, next(t for t in load(ROOT + '/content/mechanics/attack-rate.json')['tables'] if t['id'] == 'blow-seconds')['rows']))[pace.speed_of('gobshooter')]; mine = (len(C) - 1) / info['Attack']['fps']; check(.9 < blow / mine < 1.1, f'Attack: lasts {mine:.2f} s, the game wants {blow}')
sits = crossing(me, C[0], part, ('goblin',)).get(('goblin', 'seat'), 0); hit = {i + 1: x for i in range(34, 48) if (x := {k: n for k, n in crossing(me, C[i], part, ('goblin',)).items() if n > (sits + 40 if k[1] == 'seat' and i > 45 else 0)})}; check(not hit, f'Attack: the next goblin comes over winch and seat, not through them {hit or ""}'); x = max(crossing(me, p, part, ('seat',)).get(('seat', 'bow'), 0) for p in C[21:32]); print(f'     Attack: {x} faces of the seat in the bow when it is shot')
B, C = data['Death']; hit = {i + 1: x for i in range(3, len(C)) if (x := {k: n for k, n in crossing(me, C[i], part).items() if k[1] != 'body' or i > 9})}; check(not hit, f'Death: the wheels pass through nothing, only their hubs slide off the axle {hit or ""}')
ends = [(p[of('body') & (co0[:, 1] > 1.3), 2].min(), p[of('body') & (co0[:, 1] < -1.0), 2].min()) for p in C]; check(max(ends[-1]) < .025, f'Death: tail foot and nose both lie on the ground ({ends[-1][0] * 100:.1f} and {ends[-1][1] * 100:.1f} cm)')
hit = {i + 1: x for i in range(4, len(C)) if (x := {k: n for k, n in crossing(me, C[i], part, ('goblin',)).items() if i > 8 or n > sits + 40})}; check(not hit, f'Death: he is thrown clear {hit or ""}')
hang = [C[25:, (cord == 1) & (co0[:, 0] * k > 0)][..., 2].min(1) for k in (1, -1)]; check(max(h.max() for h in hang) < .012, f'Death: both torn ends lie on the ground ({hang[0].max() * 100:.1f} and {hang[1].max() * 100:.1f} cm)')
check(gap(stand, B[0]) < 1e-3, 'Death: starts on Idle frame 1'); check(np.abs(C[-1] - C[-6]).max() < .005, 'Death: lies still at the end'); check(C[-1][of('goblin')][:, 2].max() < .50 and C[-1][of('goblin')][:, 2].min() < .02, f'Death: he lies on the ground, {C[-1][of("goblin")][:, 2].max():.2f} m high'); body = C[-1][of('body')]; check(body[body[:, 1] < -1][:, 2].min() < .05, f'Death: the beam lies on its nose ({body[body[:, 1] < -1][:, 2].min() * 100:.1f} cm)')
z = [b['spine_02'][2, 3] for b in B]; v = np.diff(z); top = int(np.argmax(z[:16])); end = next(i for i in range(top, len(z)) if z[i] < .30); check(all(b < a + .004 for a, b in zip(v[top:end - 2], v[top + 1:end - 1])), f'Death: he falls faster and faster until he lands, frames {top + 1} to {end + 1} {(v[top:end] * 100).round().tolist()} cm a frame'); step = np.abs(np.diff(C, axis=0)).max((1, 2)); print(f'     Death: fastest point {step.max() * 100:.0f} cm at frame {step.argmax() + 1}'); bones = {b.name for b in rig.data.bones}
for path in fbx:
    c = os.path.basename(path)[:-4].split('_')[-1]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=path); r = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); n = r.animation_data.action.frame_range; sc = bpy.context.scene
    check({b.name for b in r.data.bones} == bones and round(n[1] - n[0]) == info[c]['frames'][1] - 1, f'{c}.fbx: same bones, {info[c]["frames"][1]} frames'); worst = turned = 0
    for k in (0, len(data[c][0]) // 3, len(data[c][0]) * 2 // 3, len(data[c][0]) - 1):
        sc.frame_set(round(n[0]) + k)
        for b in bones: g = np.array(r.matrix_world @ r.pose.bones[b].matrix); w = data[c][0][k][b]; worst = max(worst, np.linalg.norm(g[:3, 3] - w[:3, 3])); turned = max(turned, np.abs(g[:3, :3] - w[:3, :3]).max())
    check(worst < .003 and turned < .01, f'{c}.fbx: same poses, turns and sizes as the source ({worst * 1000:.1f} mm, {turned:.3f})')
print('RESULT', 'failed: ' + '; '.join(bad) if bad else 'passed'); sys.exit(bool(bad))
