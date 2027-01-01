"""Check the rig and the clips of a Human (T607, checks of the Peasant T303 and the RuneLord T216).

blender -b --python-exit-code 1 -P verify.py -- <unit> <rig dir> <out dir of make_clips.py> [A_*.fbx from export.py]
... -P verify.py -- <unit> <rig dir> --rig [SK_*.fbx]      only the rig, before it has clips (T643)
`locks` in unit.py: thin hair, too thin to tell its inside from its outside, so no arm is measured against these loose pieces (T680).
`round` in unit.py: a piece like a boulder, that points nowhere and lies on one point (T679). `stands=False`: a unit that is off the ground in his Idle.
The rig: shared bones, limits of the unit standard, weights, textures. The clips: ground, cuts, wrists, jumps, loops, feet, pace.
"""
import json, os, runpy, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../pipeline/tools'))
import pace
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import hang; ROOT = os.path.normpath(os.path.join(HERE, '../../../..')); unit, src, out, *fbx = sys.argv[sys.argv.index('--') + 1:]; load = lambda p: json.load(open(p))
U = runpy.run_path(os.path.join(os.environ.get('KIT_UNITS', os.path.join(HERE, '..')), unit, 'rig/unit.py'))['U']; ONLY = out == '--rig'; C = {} if ONLY else runpy.run_path(os.path.join(os.environ.get('KIT_UNITS', os.path.join(HERE, '..')), unit, 'animation/keys.py')); limit = load(ROOT + '/content/art/unit-standard.json')['limits']; shared = load(ROOT + '/art/pipeline/skeletons/humanoid.json')
info = {} if ONLY else load(os.path.join(out, 'clips.json')); GAITS = [c for c in info if 'strideMetres' in info[c]]; bad = []


def check(ok, text):
    print('ok  ' if ok else 'FAIL', text)
    if not ok: bad.append(text)


M, F = ('l', 'r') if U.get('hand') == 'l' else ('r', 'l'); EXTRA = {} if not U.get('piece') else {f'weapon_{M}': f'hand_{M}', **({'string': f'weapon_{M}', 'arrow': 'spine_03'} if 'bow' in U else {}), **({f'weapon_{F}': f'hand_{F}'} if U.get('other') else {}), **hang.parents(U)}
def rigged(where):
    rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE']; meshes = [o for o in bpy.data.objects if o.type == 'MESH']; bones = {b.name: b.parent.name if b.parent else None for b in rigs[0].data.bones}
    check(len(rigs) == 1 and rigs[0].name == shared['object'] and len(meshes) <= limit['meshes'] and len(meshes[0].data.materials) <= limit['materials'], f'{where}: one armature, one mesh, one material')
    check(bones == {**{b['name']: b['parent'] for b in shared['bones']}, **EXTRA} and len(bones) <= limit['bones'], f'{where}: the shared bones and {", ".join(EXTRA) or "no other"}, {len(bones)} in all')
    n = sum(len(p.vertices) - 2 for p in meshes[0].data.polygons); check(n <= limit['triangles'], f'{where}: {n} triangles, limit {limit["triangles"]}'); return rigs[0], meshes[0]


bpy.ops.wm.open_mainfile(filepath=os.path.join(src, unit + '.blend')); rig, o = rigged('blend'); me = o.data
check(max(abs(x) for b in shared['bones'] for r in (rig.data.bones[b['name']].matrix_local.to_3x3() - Matrix(b['axes'])) for x in r) < .01, 'bone axes equal the shared ones')
z = np.array([v.co.z for v in me.vertices]); own = np.array([d.value for d in me.attributes['part'].data]) == 0; check(abs(z[own].min()) < .004 and abs(z[own].max() - U['height']) < .01, f'feet on the floor, {z[own].max():.2f} m tall')
ws = [[g.weight for g in v.groups if g.weight > 0] for v in me.vertices]; check(all(0 < len(w) <= 4 and abs(sum(w) - 1) < 1e-3 for w in ws), 'every vertex weighted, at most 4 bones, sum 1')
slug = unit.replace('-', '_'); size = {i.name: i.size[0] for i in bpy.data.images if i.users and i.size[0]}; check(size == {slug + '_color': limit['colorTexture'], slug + '_normal': limit['otherTexture'], slug + '_orm': limit['otherTexture']}, f'one texture set at the sizes of the standard {size}')
uv = np.array([l.uv for l in me.uv_layers[0].data]); check(len(me.uv_layers) == 1 and uv.min() >= -1e-4 and uv.max() <= 1.0001, 'one UV set inside the picture')
if ONLY:
    for path in fbx: bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=path); rigged('fbx')
    print('RESULT', 'failed: ' + '; '.join(bad) if bad else 'passed'); sys.exit(bool(bad))
bpy.ops.wm.open_mainfile(filepath=os.path.join(out, unit + '-clips.blend'))
rig, mesh, sc = bpy.data.objects['Armature'], bpy.data.objects[U['name']], bpy.context.scene
names = {g.index: g.name for g in mesh.vertex_groups}; part = np.array([d.value for d in mesh.data.attributes['part'].data])       # 0 body, 1 staff
main = np.array([names[max(v.groups, key=lambda g: g.weight).group] for v in mesh.data.vertices]); arm = np.array([n.startswith(('hand', 'lowerarm', 'upperarm')) for n in main])
wood, skin, held = main == f'weapon_{M}', part == 0, part > 0; hand_l = np.isin(main, [f'hand_{F}']) & skin; fore_l = np.isin(main, [f'hand_{F}', f'lowerarm_{F}']) & skin
faces = [tuple(p.vertices) for p in mesh.data.polygons]; group = lambda keep: [f for f in faces if all(keep[i] for i in f)]
back = np.zeros(len(part), bool) if 'bow' not in U else skin & np.array([d.value == list(U['worn']).index('quiver') + 1 for d in mesh.data.attributes['worn'].data]) if 'quiver' in U.get('worn', {}) else skin & U['rigid'][0][0](*np.array([v.co for v in mesh.data.vertices]).T); back |= hang.strip({'hang': dict(mask=U['locks'])}, mesh, np.array([v.co for v in mesh.data.vertices]), skin) if 'locks' in U else False; trunk, staff = group(skin & ~arm & ~back), group(held & (main != 'arrow'))
edges = np.array([e.vertices[:] for e in mesh.data.edges]); edges = edges[skin[edges].all(1)]; length = lambda p: np.linalg.norm(p[edges[:, 0]] - p[edges[:, 1]], axis=1)
co0 = np.array([v.co for v in mesh.data.vertices]); rest = length(co0)
HAS = bool(EXTRA); hold0 = np.array(rig.data.bones[f'weapon_{M}'].head_local - rig.data.bones[f'hand_{M}'].head_local) if HAS else None; bind = {b.name: np.array(b.matrix_local)[:3, :3] for b in rig.data.bones}


def inside(tree, pts):
    """Share of the points 1 to 12 cm inside a surface; deeper ones are far in front of the open armholes, not inside."""
    n = 0
    for p in pts: h, nr, _, d = tree.find_nearest(p); n += .01 < d < .12 and (p - h).dot(nr) < 0
    return n / len(pts)


def wrist(b, s):
    """Bend between forearm and hand, in degrees; both are straight in the T-pose."""
    x = np.array(rig.data.bones['hand_' + s].head_local - rig.data.bones['lowerarm_' + s].head_local); d = [b[n][:3, :3] @ bind[n].T @ x for n in ('lowerarm_' + s, 'hand_' + s)]
    return np.degrees(np.arccos(np.clip(d[0] @ d[1] / np.linalg.norm(d[0]) / np.linalg.norm(d[1]), -1, 1)))


def sample(clip):
    empty = C['CLIPS'][clip].get('gone', (0, 0)); rest_ = [f for f in staff if not wood[f[0]]]          # what is left in his hands while the piece flies
    rig.animation_data.action = bpy.data.actions[clip]; B, V, cuts = [], [], []
    for f in range(info[clip]['frames'][0], info[clip]['frames'][1] + 1):
        sc.frame_set(f); m = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); co = co.reshape(-1, 3); V.append(co)
        pts = [Vector(c) for c in co]; t = BVHTree.FromPolygons(pts, trunk); mine = rest_ if empty[0] <= f <= empty[1] else staff; w = BVHTree.FromPolygons(pts, mine) if HAS and mine else None; b = {b.name: np.array(b.matrix) for b in rig.pose.bones}; B.append(b)
        cuts.append((len(w.overlap(t)) if w else 0, inside(t, [pts[i] for i in np.flatnonzero(fore_l)]), (length(co) - rest).max(), max(wrist(b, 'l'), wrist(b, 'r')), min(w.find_nearest(pts[i])[3] for i in np.flatnonzero(hand_l)) if w else 0))
    return B, np.array(V), np.array(cuts)


gap = lambda a, b: max(np.abs(a[n] - b[n]).max() for n in a); at = lambda B, n: np.array([b[n][:3, 3] for b in B])
data = {c: sample(c) for c in info}
if 'Burst' in data: B, V, cuts = data['Burst']; k = info['Burst']['events']['burst']; check(V[k][:, 2].max() < -.5, 'Burst: nothing left above the ground after the burst'); data['Burst'] = (B[:k], V[:k], cuts[:k])
stand = data['Idle'][0][0]
if 'hang' in U:                                                                  # an apron: no leg comes through it, and it does not flap (T680)
    strip = np.char.startswith(main.astype(str), 'apron'); ahead = [tuple(p.vertices) for p in mesh.data.polygons if strip[p.vertices[0]] and p.normal.y < -.8]
    for c, (B, V, cuts) in data.items():
        far = np.array([hang.through(U, mesh, v, ahead) for v in V]); check(far.max() < .035, f'{c}: a leg comes {far.max() * 100:.1f} cm through the apron at most (frame {far.argmax() + 1})')
        turn_ = max(np.degrees(np.arccos(np.clip((np.trace(a[n][:3, :3].T @ b[n][:3, :3]) - 1) / 2, -1, 1))) for a, b in zip(B, B[1:]) for n in hang.names(U)); check(turn_ < 30, f'{c}: the apron turns {turn_:.0f} degrees between two frames at most')
top = lambda v: v.argmax() + 1
for c, (B, V, cuts) in data.items():
    check(all(np.allclose(b['root'], B[0]['root']) for b in B), f'{c}: in place, root does not move')
    for who, name, deep in ((skin, 'body', .03), *(((wood, 'piece', .01),) if HAS else ())):
        if name == 'body' and (U.get('robe') or 'rags' in U) and c == 'Death':                    # the hem of a robe goes into the ground when he kneels and lies on it; nobody sees it there
            hem = np.array([d.value for d in mesh.data.attributes['cloth'].data]) == 3; hem &= co0[:, 2] < U.get('rags', 9); low = V[:, hem, 2].min(1); check(low.min() > -.18, f'{c}: hem of the robe {-low.min() * 100:.1f} cm in the ground at most (frame {low.argmin() + 1})'); who = who & ~hem
        low = V[:, who, 2].min(1); check(low.min() > -deep, f'{c}: {name} not in the ground (lowest {low.min() * 100:.1f} cm at frame {low.argmin() + 1})')
    room = C.get('LIMITS', {}).get(c, {})                                       # captured blows and falls are faster than keyed ones (T648)
    n = cuts[:, 0]
    if HAS: check(n.max() <= room.get('cross', 0), f'{c}: piece crosses trunk, head or legs in {n.max():.0f} faces (frame {top(n)})')
    n = cuts[:, 1]; check(n.max() <= room.get('inside', .12), f'{c}: {n.max():.0%} of the other forearm and hand inside the body at most (frame {top(n)})')
    n = cuts[:, 2]; check(n.max() < room.get('stretch', U.get('stretch', .11)), f'{c}: skin stretches {n.max() * 100:.1f} cm at most (frame {top(n)})')
    n = cuts[:, 3]; check(n.max() < room.get('wrist', 80), f'{c}: wrists bend {n.max():.0f} degrees at most (frame {top(n)})')
    for p, most in ((True, room.get('arm', .30)), (False, room.get('trunk', .30 if c in GAITS else .20))):
        ns = [n for n in B[0] if n not in EXTRA and n.startswith(('hand', 'lowerarm', 'upperarm')) == p]; jump = max(np.linalg.norm(np.diff(at(B, n), axis=0), axis=1).max() for n in ns); check(jump < most, f'{c}: no {"arm" if p else "trunk or leg"} jumps between frames ({jump * 100:.0f} cm)')
    worst = max((np.degrees(np.arccos(np.clip((np.trace(a[n][:3, :3].T @ b[n][:3, :3]) - 1) / 2, -1, 1))), n, i + 1) for i, (a, b) in enumerate(zip(B, B[1:])) for n in a if n not in EXTRA)
    if 'jerk' in room:                                                           # an elbow or hand that flips for a frame or two reads as a flicker (T727)
        way = lambda a, b, n: np.array((lambda q: q.axis * q.angle if q.angle < np.pi else q.axis * (q.angle - 2 * np.pi))(Matrix(b[n][:3, :3] @ a[n][:3, :3].T).to_quaternion()))
        turn = {n: np.degrees([way(a, b, n) for a, b in zip(B, B[1:])]) for n in B[0] if n not in EXTRA}; most = max((np.linalg.norm(np.diff(t, axis=0), axis=1).max(), n, np.linalg.norm(np.diff(t, axis=0), axis=1).argmax() + 2) for n, t in turn.items())
        check(most[0] < room['jerk'], f'{c}: no bone jerks, its turn changes by {most[0]:.0f} degrees from frame to frame at most ({most[1]} at frame {most[2]})')
    check(worst[0] < room.get('spin', 50), f'{c}: no bone spins between frames ({worst[0]:.0f} degrees, {worst[1]} at frame {worst[2]})')
for c in (*GAITS, *(c for c in info if info[c]['loop'] and c not in GAITS)):
    L, k = data[c][0], len(data[c][0]) - 1; check(gap(L[0], L[-1]) < 1e-3, f'{c}: last frame equals the first')
    bend = lambda i, b: np.linalg.norm(L[(i + 1) % k][b][:3, 3] - 2 * L[i % k][b][:3, 3] + L[(i - 1) % k][b][:3, 3]); inner = max(bend(i, b) for i in range(1, k - 1) for b in L[0]); seam = max(bend(i, b) for i in (0, k - 1) for b in L[0])
    check(seam <= max(1.1 * inner, .002), f'{c}: no jerk where the loop closes ({seam * 100:.1f} cm, inside {inner * 100:.1f} cm)')
for s in 'lr' if U.get('stands', True) else (): z = data['Idle'][1][:, np.isin(main, [f'foot_{s}', f'ball_{s}']) & skin, 2].min(1); check(np.abs(z).max() < .01, f'Idle: foot_{s} stands on the ground in every frame (off by {np.abs(z).max() * 100:.1f} cm at most, frame {np.abs(z).argmax() + 1})')
parts = [c for c in info if 'part' in C['CLIPS'][c]]                            # blows of a chain: each begins where the one before ends, not on Idle (T727)
for a, b in zip(parts, parts[1:] + parts[:1]): check(gap(data[a][0][-1], data[b][0][0]) < 1e-3, f'{b}: begins where {a} ends')
for c in [c for c in info if C['CLIPS'][c].get('both')]:                          # a forearm wound up against its hand pinches the wrist like a wet cloth (T727)
    def wound(b, s):
        h, l = 'hand_' + s, 'lowerarm_' + s; x = np.array(rig.data.bones[h].head_local - rig.data.bones[l].head_local); x /= np.linalg.norm(x)
        q = Matrix((b[l][:3, :3] @ bind[l].T).T @ b[h][:3, :3] @ bind[h].T).to_quaternion(); a = np.degrees(2 * np.arctan2(np.dot(q[1:], x), q[0])); return abs((a + 180) % 360 - 180)
    n = np.array([max(wound(b, 'l'), wound(b, 'r')) for b in data[c][0]]); check(n.max() < 45, f'{c}: a wrist is wound up by {n.max():.0f} degrees at most (frame {top(n)})')
for c in [c for c in info if c not in (*GAITS, *parts, 'Idle', 'Death', 'Burst') and not info[c]['loop']]: check(gap(stand, data[c][0][0]) < 1e-3 and gap(stand, data[c][0][-1]) < 1e-3, f'{c}: starts and ends on Idle frame 1')
check(gap(stand, data['Death'][0][0]) < 1e-3, 'Death: starts on Idle frame 1')
if 'Burst' in data: check(gap(stand, data['Burst'][0][0]) < 1e-3, 'Burst: starts on Idle frame 1')


def contact(V, who, speed, n):
    """Steps in which the lowest point of these vertices stays on the ground, and how much it slides against it."""
    v = V[:, who]; low = v[:, :, 2].argmin(1); z = v[:, :, 2].min(1); on = [i for i in range(n) if z[i] < .004 and z[i + 1] < .004]
    return len(on), max((np.abs(v[i + 1, low[i], :2] - v[i, low[i], :2] - (0, speed)).max() for i in on), default=9)


for c in GAITS:
    B, V, _ = data[c]; n = info[c]['frames'][1] - 1; speed = info[c]['strideMetres'] / n
    for s in 'lr':
        on, slip = contact(V, np.isin(main, [f'foot_{s}', f'ball_{s}']), speed, n); check(on >= C.get('LIMITS', {}).get(c, {}).get('ground', {'Run': .14}.get(c, .4)) * n and slip < .02, f'{c}: foot_{s} moves with the ground, {on} of {n} steps, worst {slip * 100:.1f} cm per frame')
    up = np.mean([b['head'][:3, :3] @ bind['head'].T @ [0, 0, 1] for b in B], 0); a = np.degrees(np.arctan2(-up[1], up[2])); check(abs(a) < 10, f'{c}: the head looks ahead (leans {a:.0f} degrees)')
for c in info if HAS else ():                                                    # the piece leaves the hand only when he dies
    B = data[c][0]; far = np.array([np.linalg.norm(b[f'hand_{M}'][:3, :3] @ bind[f'hand_{M}'].T @ hold0 + b[f'hand_{M}'][:3, 3] - b[f'weapon_{M}'][:3, 3]) for b in B])
    if U.get('other') and c != 'Death': k = np.array(rig.data.bones[f'weapon_{F}'].head_local - rig.data.bones[f'hand_{F}'].head_local); check(max(np.linalg.norm(b[f'hand_{F}'][:3, :3] @ bind[f'hand_{F}'].T @ k + b[f'hand_{F}'][:3, 3] - b[f'weapon_{F}'][:3, 3]) for b in B) < .002, f'{c}: what the other hand holds stays in it')
    if C['CLIPS'][c].get('gone'): a, b = C['CLIPS'][c]['gone']; far[a - 1:b] = 0
    if 'lies' in C['CLIPS'][c]: a, b = C['CLIPS'][c]['lies']; far[a - 1:b] = 0            # laid down
    check(far.max() < .002 + C.get('LIMITS', {}).get(c, {}).get('slip', 0) if c != 'Death' else far[:C['DROPS'] - 1].max() < .002 and far[-1] > .15, f'{c}: the piece is {far.max() * 100:.0f} cm from the hand at most')
own = {c: info[c]['strideMetres'] * U.get('size', 1) * 100 / (info[c]['frames'][1] - 1) * info[c]['fps'] for c in GAITS}
check(*pace.fitting(own, pace.of_unit(unit)))

if HAS:
    W = np.flatnonzero(wood); y = co0[W, 1]; head, butt = W[y < y.min() + .30], W[y > y.max() - .05]
    axis = lambda v: (lambda d: d / np.linalg.norm(d))(v[head].mean(0) - v[butt].mean(0))
    event = info['Attack']['events']; B, V, cuts = data['Attack']; hit = list(event.values())[0] - 1; d = axis(V[hit])
    if 'release' in event and C['CLIPS']['Attack'].get('gone'):                  # thrown: it flies on where it pointed, and the hand is empty until he takes the next one
        size = np.array([np.linalg.norm(b[f'weapon_{M}'][:3, 0]) for b in B]); a, b = C['CLIPS']['Attack']['gone']
        if not U.get('round'): check(-d[1] > .88, f'Attack: the piece points ahead when he throws it, frame {hit + 1} ({np.degrees(np.arccos(min(-d[1], 1))):.0f} degrees off)')
        if C.get('OVERHAND'):                                                     # over the shoulder (owner, T648): drawn behind him and coming forward higher than his shoulder all the way
            hand = at(B, f'hand_{M}'); sh = at(B, f'upperarm_{M}'); back_ = (hand - sh)[:, 1].argmax(); check(back_ < hit and (hand - sh)[back_, 1] > .15 and (hand - sh)[back_:hit + 1, 2].min() > 0 and hand[back_:hit + 1, 2].max() > at(B, 'head')[back_:hit + 1, 2].max(), f'Attack: thrown over the shoulder: drawn {(hand - sh)[back_, 1] * 100:.0f} cm behind it (frame {back_ + 1}), then never lower than {(hand - sh)[back_:hit + 1, 2].min() * 100:.0f} cm above it')
        reach = -at(B, f'hand_{M}')[:, 1]; check(C.get('OVERHAND') or reach[hit] > reach.max() - (.12 if C.get('SWINGS') else .03), f'Attack: the hand is farthest ahead at that frame ({reach[hit]:.2f} of {reach.max():.2f} m)')
        check(a == hit + 2 and (size[a - 1:b] < .01).all() and np.allclose(np.r_[size[:a - 1], size[b:]], 1, atol=1e-3), f'Attack: the hand is empty from frame {a} to {b} and full on the others')
    if 'hit' in event:
        for c in [c for c in info if c.startswith('Attack') and 'hit' in info[c].get('events', {})]:          # a unit can have a second blow (T727)
            V = data[c][1]; hit = info[c]['events']['hit'] - 1; d = axis(V[hit])
            check(-d[1] > (.75 if C.get('SWINGS') else .88), f'{c}: the piece points ahead when it hits, frame {hit + 1} ({np.degrees(np.arccos(min(-d[1], 1))):.0f} degrees off)')
            reach = -V[:, head, 1].mean(1); check(reach[hit] > reach.max() - (.12 if C.get('SWINGS') else .02), f'{c}: its head is farthest at that frame ({reach[hit]:.2f} of {reach.max():.2f} m)')
B, V, cuts = data['Attack']; event = info['Attack']['events']
if not HAS and 'release' in event:                                                # bare hands: farthest ahead when the magic leaves them
    reach = -np.minimum(at(B, 'hand_l')[:, 1], at(B, 'hand_r')[:, 1]); i = event['release'] - 1; check(reach[i] > reach.max() - .03, f'Attack: the hands are farthest ahead when he lets go ({reach[i]:.2f} of {reach.max():.2f} m)')
for c, (a, b) in C.get('BOTH', {}).items(): n = data[c][2][a - 1:b, 4]; check(n.max() < .018, f'{c}: the other hand stays on the piece, frames {a}-{b} ({n.max() * 100:.1f} cm)')
B, V, _ = data['Death']; high = np.percentile(V[-1][skin][:, 2], 99); check(at(B, 'head')[-1, 2] < U.get('neck', .7 * U.get('flat', .50)) and high < U.get('flat', .50), f'Death: ends flat on the ground (head {at(B, "head")[-1, 2]:.2f}, highest {high:.2f} m)')

if 'RESTS' in C:                                                                  # his weight lies on the ground, he does not hang over it (T679)
    cloth_ = np.array([d.value for d in mesh.data.attributes['cloth'].data]) == 3; low = {k: V[-1][skin & ~cloth_ & np.isin(main, v), 2].min() for k, v in dict(belly=['spine_01', 'spine_02', 'spine_03'], left_hand=['hand_l'], right_hand=['hand_r'], left_thigh=['thigh_l'], right_thigh=['thigh_r']).items()}
    check(max(low.values()) < C['RESTS'], 'Death: he lies on the ground: ' + ', '.join(f'{k} {v * 100:.1f}' for k, v in low.items()) + ' cm')

if HAS: top_ = V[:, wood][:, :, 2].max(1); ball = U.get('ball', 0); check(top_[-1] < max(.24, 2 * ball + .02, U.get('tall', 0) * 2.2 if U.get('round') else 0), f'Death: the piece lies flat ({top_[-1] * 100:.0f} cm high)'); ends = V[-1][head][:, 2].min(), V[-1][butt][:, 2].min(); check(ends[0] < .03 and (U.get('round') or ends[1] < .03 + ball) and np.abs(V[-1] - V[-8]).max() < .005, f'Death: both ends of the piece lie on the ground ({ends[0] * 100:.1f} and {ends[1] * 100:.1f} cm) and nothing moves at the end')
bones = {b.name for b in rig.data.bones}
for path in fbx:
    if os.path.basename(path).startswith('SK_'): bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=path); rigged('fbx'); continue
    c = os.path.basename(path)[:-4].split('_')[-1]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=path)
    r = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); n = r.animation_data.action.frame_range; sc = bpy.context.scene
    check({b.name for b in r.data.bones} == bones and round(n[1] - n[0]) == info[c]['frames'][1] - 1, f'{c}.fbx: same bones, {info[c]["frames"][1]} frames'); worst = 0
    for k in (0, len(data[c][0]) // 2, len(data[c][0]) - 1):
        sc.frame_set(round(n[0]) + k); worst = max(worst, max(np.linalg.norm(np.array(r.matrix_world @ r.pose.bones[b].head) - data[c][0][k][b][:3, 3]) for b in bones))
    check(worst < .003, f'{c}.fbx: same poses as the source ({worst * 1000:.1f} mm)')
print('RESULT', 'failed: ' + '; '.join(bad) if bad else 'passed'); sys.exit(bool(bad))
