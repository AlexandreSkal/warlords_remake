"""Put the shared humanoid skeleton in a joined Human and weight it (T607, method of the Peasant, T303).

blender -b --python-exit-code 1 -P rig.py -- <unit> <dir with <unit>-joined.blend> <out dir> [--show]
Bones, parents and axes come from art/pipeline/skeletons/humanoid.json; joints and bands from ../<unit>/rig/unit.py.
Cloth below the belt follows both thighs, mixed over the middle. The piece in the right hand has a bone of its own,
`weapon_r` under `hand_r`: +Y to its head, +Z to its flat side (as the RuneLord, T218). A bow (`bow` in unit.py) is `weapon_l` and has
two more: `string`, the middle of its string, and `arrow`, which waits in the quiver on `spine_03`. `hang`: an apron with bones of its own (hang.py). --show paints the groups.
`reshape` in unit.py: function (x, y, z, held) of all points that gives them new places at the very end: longer arms, a smaller belly (T727).
"""
import json, os, runpy, sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '../../../pipeline/tools'), os.path.join(HERE, '../../dwarves/dwarf-infantry/light')]
from humanoid_rig import build_armature, BONES
from bake import _pixels
sys.path.insert(0, HERE)
import hang

unit, src, out = sys.argv[sys.argv.index('--') + 1:][:3]; U = runpy.run_path(os.path.join(os.environ.get('KIT_UNITS', os.path.join(HERE, '..')), unit, 'rig/unit.py'))['U']; N, Q = U['name'], U['joints']; MAIN = U.get('hand', 'r')
os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(src, unit + '-joined.blend'))
o = bpy.data.objects[N]; me = o.data; n = len(me.vertices)
co = np.array([v.co for v in me.vertices]); part = np.array([d.value for d in me.attributes['part'].data]); X, Y, Z = co.T; worn = np.array([d.value for d in me.attributes['worn'].data]) if 'worn' in me.attributes else np.zeros(n, int); skin = (part == 0) & (worn == 0)        # worn: loose pieces with a bone of their own (T703)


CLOAK = U['cloak'](X, Y, Z) if 'cloak' in U else np.zeros(n, bool)                # hangs behind him, not part of the limbs
def middle(axis, at, keep, width=U.get('slice', .03)):                 # slice: wider where a light arm has few points (T643)
    k = skin & ~CLOAK & keep & (abs(co[:, axis] - at) < width); assert k.sum() > 5, (axis, at); return (co[k].min(0) + co[k].max(0)) / 2


leg, arm = (lambda z: middle(2, z, (X > U.get('leg_x', (.02, .3))[0]) & (X < U.get('leg_x', (.02, .3))[1]))), (lambda x: middle(0, x, Z > 1.2))
knee, ankle, el, wr = leg(Q['knee']), leg(Q['ankle']), arm(Q['elbow']), arm(Q['wrist'])
T = U['trunk']; J = {**T, 'lowerarm_l': (Q['el'], el[1] + .004, el[2]), 'hand_l': (Q['wr'], wr[1] - .004, wr[2]), 'calf_l': (knee[0], knee[1] - .006, Q['knee']), 'foot_l': (ankle[0], ankle[1] + .006, .100), 'ball_l': (ankle[0] + .012, -.090, .030)}
Z0 = {k: v[2] for k, v in T.items()}
print('JOINTS', {k: tuple(round(float(c), 3) for c in v) for k, v in J.items()})
rig = build_armature(J)

names = [b['name'] for b in BONES]; ix = {k: i for i, k in enumerate(names)}
def ramp(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def chain(t, keys):
    r = np.zeros((n, len(names)))
    for k, a, b in keys: r[:, ix[k]] += (ramp(t, *a) if a else 1.) * (1 - ramp(t, *b) if b else 1.)
    return r
def only(**k):
    r = np.zeros((n, len(names)))
    for b, w in k.items(): r[:, ix[b]] = w
    return r


def band(a, w=.055): return (Z0[a] - w, Z0[a] + w)
B_ = U.get('bend', .055); S1, S2, S3, NK, HD = band('spine_01', B_), band('spine_02', B_), band('spine_03', B_), band('neck_01', .025), band('head', .030)
W = chain(Z, [('pelvis', None, S1), ('spine_01', S1, S2), ('spine_02', S2, S3), ('spine_03', S3, NK), ('neck_01', NK, HD), ('head', HD, None)])
W[skin & (Z > Z0['head'] + .03)] = only(head=1.)[0]
chin = skin & (Z > Z0['neck_01'] + .035) & (abs(X) < .15) & ((Y < -.035) | (np.hypot(X, Y - .03) > .085)); W[chin] = only(head=1.)[0]        # chin, and what hangs from cap or hood
# mean colour round every vertex: blue wool, ochre trousers
px = _pixels(bpy.data.images[unit.replace('-', '_') + '_color']) if unit.replace('-', '_') + '_color' in bpy.data.images else np.zeros((4, 4, 4)); size = px.shape[0]; rgb = np.zeros((n, 3)); cnt = np.zeros(n); uv = me.uv_layers[0].data
for p in me.polygons:
    q = [np.array(uv[l].uv) for l in p.loop_indices]; c = np.mean(q, axis=0)
    for l, u in zip(p.loop_indices, q):
        i = me.loops[l].vertex_index
        for t in (.3, .5, .7): w = u * t + c * (1 - t); rgb[i] += px[int(w[1] * size) % size, int(w[0] * size) % size, :3]; cnt[i] += 1
rgb /= cnt[:, None]; edges = np.array([e.vertices[:] for e in me.edges])
def around(f):
    s, c = np.zeros(n), np.zeros(n)
    for a, b in ((0, 1), (1, 0)): np.add.at(s, edges[:, a], f[edges[:, b]]); np.add.at(c, edges[:, a], 1)
    return s / np.maximum(c, 1)
no = np.array([v.normal for v in me.vertices])

# --- arms: skin and top of the sleeve with the bone; low cloth stays partly with the chest ------------------------------
ARM_LOW, SLACK, END = U['low_sleeve'], U['slack'], U['sleeve_end']; A, B = J['lowerarm_l'][0], J['hand_l'][0]                                       # the cloth below this height is loose; how much of it stays with the chest
sleeve = skin & (Z > 1.10) & (abs(X) > .15) & (abs(X) < END)
BROAD, TOP = U.get('broad', 1), U.get('arm_top', 1.45)              # wide shoulders; how high the plates on them reach
PIT, SIDE = U.get('pit', ((1.08, 1.22), (.17, .22)))                 # from which height the chest follows the arm, and from how far out below it: higher and wider for a barrel of a trunk (T668)
for s, q in ((1, 'l'), (-1, 'r')):
    d = X * s / BROAD; A, B = J['lowerarm_l'][0] / BROAD, J['hand_l'][0] / BROAD; w = chain(d, [('spine_03', None, (.085, .165)), ('clavicle_' + q, (.085, .165), (.150, .235)), ('upperarm_' + q, (.150, .235), (A - .030, A + .035)), ('lowerarm_' + q, (A - .030, A + .035), (B - .025, B + .010)), ('hand_' + q, (B - .025, B + .010), None)])
    cloth = sleeve & (d > 0) & (d < END / BROAD)
    slack = np.where(cloth, SLACK * ramp(-Z, -ARM_LOW, -(ARM_LOW - .13)), 0)[:, None]; w = w * (1 - slack) + only(spine_03=1.) * slack
    low = ramp(Z, *PIT); on = (ramp(d, .085, .17) * (low + (1 - low) * ramp(d, *SIDE)))[:, None]; free = (skin & (Z > 1.0) & (Z < TOP))[:, None]
    W = np.where(free, W * (1 - on) + w * on, W)

# --- legs and the skirt of tunic and jerkin -------------------------------------------------------------------------------
T, C, A = (np.array(J[k]) for k in ('thigh_l', 'calf_l', 'foot_l'))
HEM, WAIST = U['hem'], U['waist']; ochre = U['trousers'](rgb); LOW = HEM - .05; legs = skin & (Z < LOW) if 'legs' not in U else skin & U['legs'](*((X, Y, Z, rgb) if U.get('robe') or U.get('tint') else (X, Y, Z))); tree = BVHTree.FromPolygons([Vector(v) for v in co], [tuple(p.vertices) for p in me.polygons if skin[p.vertices[0]]])
for i in np.flatnonzero(skin & (Z >= LOW) & (Z < .86)) if 'legs' not in U else ():          # trousers inside the tunic: they look away from the axis of the leg and have cloth in front of them
    s = 1 if X[i] > 0 else -1; t = (Z[i] - C[2]) / (T[2] - C[2]); a = C + (T - C) * t; d = Vector((X[i] - s * a[0], Y[i] - a[1], 0)); r = d.length; d.normalize()
    hit = tree.ray_cast(Vector(co[i]) + d * .004, d, .16)[0]; legs[i] = np.dot(d, no[i]) > .1 and r < .15 and (hit is not None or (r < .118 and ochre[i] and Z[i] < HEM + .02))
for _ in range(2 if 'legs' not in U else 0): a = around(legs * 1.); legs = skin & ((Z < LOW) | ((Z < .86) & ((legs & (a > .3)) | (a > .8))))
if U.get('robe'):                                                                # trousers whose colour runs into that of the robe: they look away from the leg and have cloth in front of them
    for i in np.flatnonzero(skin & ~legs & (Z < .92) & (rgb[:, 0] < U['dim'])):
        s = 1 if X[i] > 0 else -1; t = (Z[i] - C[2]) / (T[2] - C[2]); a = C + (T - C) * t; d = Vector((X[i] - s * a[0], Y[i] - a[1], 0)); d.normalize()
        legs[i] = np.dot(d, no[i]) > -.2 and tree.ray_cast(Vector(co[i]) + d * .004, d, .22)[0] is not None
    for _ in range(2): a = around(legs * 1.); legs = legs & (a > .15) | (skin & (Z < .92) & (a > .75))
cloth = skin & (Z < WAIST) & ~legs
if 'tuck' in U:                                                                  # the thigh right behind a flap of cloth goes back a little, or a bent leg comes through it
    x, y, lo, hi, by = U['tuck']; k = skin & (abs(X) < x) & (Z > lo) & (Z < hi) & (Y > y) & (Y < .02); legs |= k; cloth &= ~k; print('tucked', int(k.sum()))        # y: before it is the flap
    for i in np.flatnonzero(k): me.vertices[i].co.y += by * float(ramp(Z[i], lo, lo + .06)) * float(ramp(.02 - Y[i], 0, .05))
for i in np.flatnonzero(legs & (Z > HEM - .01)) if 'legs' not in U else ():                       # nobody sees the trousers in there: thinner, so that a step does not push them through the cloth
    s = 1 if X[i] > 0 else -1; a = C + (T - C) * (Z[i] - C[2]) / (T[2] - C[2]); k = 1 - .30 * float(ramp(Z[i], HEM - .01, HEM + .08)); me.vertices[i].co = (s * a[0] + (X[i] - s * a[0]) * k, a[1] + (Y[i] - a[1]) * k, Z[i])
for s, q in ((1, 'l'), (-1, 'r')):
    own = legs & (X * s >= 0); w = chain(-Z, [('pelvis', None, (-.95, -.80)), ('thigh_' + q, (-.95, -.80), (-Q['knee'] - .055, -Q['knee'] + .055)), ('calf_' + q, (-Q['knee'] - .055, -Q['knee'] + .055), (-.155, -.085)), ('foot_' + q, (-.155, -.085), None)])
    toe = (ramp(-Y, .055, .115) * (Z < .12))[:, None]; b = only(**{'ball_' + q: 1.}); W = np.where(own[:, None], w * (1 - toe) + b * toe, W)
t = ramp(-Z, -WAIST + .02, -HEM) * .97; half = .03 if U.get('robe') else .085; r = ramp(X, -half, half)       # a robe is open in front and behind: each half goes with its leg
W = np.where(cloth[:, None], W * (1 - t[:, None]) + only(thigh_l=r, thigh_r=1 - r) * t[:, None], W)
stiff = legs & ((Z < .3) | bool(U.get('robe')))
for _ in range(3):
    m = np.stack([around(W[:, i]) for i in range(len(names))], 1); W = np.where(stiff[:, None], W, .5 * W + .5 * m)
if U.get('robe'):                                                                # a robe to the ankles: below the knee it follows the shins in part, or they would come out behind
    k = (ramp(-Z, -Q['knee'] - .19, -Q['knee'] + .35) * (U['robe'] + (1 - U['robe']) * ramp(Y, -.16, .14)))[:, None]; W = np.where(cloth[:, None], W * (1 - k) + only(calf_l=r, calf_r=1 - r) * k, W)
    for i in np.flatnonzero(legs & (Z > .24)):                                   # and the trousers in it are thinner
        s = 1 if X[i] > 0 else -1; a = C + (T - C) * (Z[i] - C[2]) / (T[2] - C[2]); f = 1 - .42 * float(ramp(Z[i], .24, .34)) - .22 * float(ramp(Z[i], .42, .55)); me.vertices[i].co = (s * a[0] + (X[i] - s * a[0]) * f, a[1] + (Y[i] - a[1]) * f, Z[i])
    lining, thick = np.zeros(n), np.zeros(n)                                     # the inside of the robe lies so close to its outside that a bent knee brings it through: farther in
    for i in np.flatnonzero(cloth & (Z < .93)):
        s = 1 if X[i] > 0 else -1; d = Vector((X[i] - s * .05, Y[i], 0)); d.normalize(); hit = tree.ray_cast(Vector(co[i]) - Vector(no[i]) * .003, -Vector(no[i]), .06)
        if np.dot(d, no[i]) < -.35 and hit[0] is not None: lining[i], thick[i] = 1, hit[3]
    for _ in range(2): lining = np.where(lining > 0, .5 * lining + .5 * around(lining), 0)
    for i in np.flatnonzero(lining): me.vertices[i].co = Vector(co[i]) + Vector(no[i]) * max(0, U['lining'] - thick[i]) * float(lining[i])
    print('lining', int((lining > 0).sum()), 'was', np.round(np.percentile(thick[lining > 0], [5, 50, 95]), 3))
    who = np.flatnonzero(cloth); f = ramp(Z, .38, .52)[:, None]; near = W.copy()     # above the knee they move as the cloth over them, or a thigh that lifts comes through it
    for i in np.flatnonzero(legs & (Z > .38)):
        d = np.linalg.norm(co[who] - co[i], axis=1) + 1. * (X[who] * X[i] < 0); j = np.argsort(d)[:6]; g = 1 / (d[j] + .01); near[i] = (W[who[j]] * g[:, None]).sum(0) / g.sum()
    W = np.where((legs & (Z > .38))[:, None], W * (1 - f) + near * f, W)
    pit = skin & (abs(X) > .11) & (abs(X) < .25) & (Z > 1.02) & (Z < 1.24)           # a wide robe under the arm: softer from the chest to the sleeve
    for _ in range(5): W = np.where(pit[:, None], .4 * W + .6 * np.stack([around(W[:, i]) for i in range(len(names))], 1), W)
if 'fork' in U:                                                                  # wide trousers that hang between the legs: softer from one thigh to the other
    fork = legs & (Z > U['fork'][0]) & (abs(X) < U['fork'][1])
    for _ in range(4): W = np.where(fork[:, None], .4 * W + .6 * np.stack([around(W[:, i]) for i in range(len(names))], 1), W)
for s, q in ((1, 'l'), (-1, 'r')): W[X * s > J['hand_l'][0] + .010] = only(**{'hand_' + q: 1.})[0]
for mask, bone in U.get('rigid', []):
    k = skin & mask(*((X, Y, Z, rgb) if U.get('robe') or U.get('tint') else (X, Y, Z)))
    if callable(bone): W[k] = only(**bone(X, Y, Z))[k]; continue                 # weights that change over the part
    W[skin & mask(*((X, Y, Z, rgb) if U.get('robe') or U.get('tint') else (X, Y, Z)))] = only(**(bone if isinstance(bone, dict) else {bone: 1.}))[0]
if 'hump' in U:                                                                  # a back higher than the head: what is no head there goes with the back (T673)
    k = skin & U['hump'](X, Y, Z); W[k, ix['spine_03']] += W[k][:, [ix['neck_01'], ix['head']]].sum(1); W[np.ix_(k, [ix['neck_01'], ix['head']])] = 0
for where, times in U.get('melt', []):                                            # skin that goes over from one bone to the next too fast: the same weights over more rows (T673)
    k = (skin & where(X, Y, Z))[:, None]
    for _ in range(times): W = np.where(k, .4 * W + .6 * np.stack([around(W[:, i]) for i in range(len(names))], 1), W)
for lump in U.get('lumps', []): k = skin & lump(X, Y, Z); W[k] = W[k].mean(0)       # hard knobs that move as one piece, or they stretch into blades (T673)
for i, w in enumerate(U.get('worn', {}).values()):
    k = worn == i + 1; b = w['bone']
    if b == 'skin': W[k] = W[np.flatnonzero(skin)[[np.linalg.norm(co[skin] - c, axis=1).argmin() for c in co[k]]]]; continue
    W[k] = only(**b(X, Y, Z))[k] if callable(b) else only(**(b if isinstance(b, dict) else {b: 1.}))[0]
if 'locks' in U:                                                                 # loose pieces that lie whole in this place, such as locks of hair: each moves as one, or it is drawn long between head and back (T680)
    k = skin & U['locks'](X, Y, Z); piece_of = np.arange(n)
    while True:
        low_ = np.minimum(piece_of[edges[:, 0]], piece_of[edges[:, 1]]); new_ = piece_of.copy(); np.minimum.at(new_, edges[:, 0], low_); np.minimum.at(new_, edges[:, 1], low_)
        if (new_ == piece_of).all(): break
        piece_of = new_
    own_ = [q for q in np.unique(piece_of[k]) if k[piece_of == q].all()]; print('locks', len(own_))
    for q in own_: W[piece_of == q] = W[piece_of == q].mean(0)
W[part > 0] = 0; W[part > 0, 0] = 1
low = np.argsort(-W, axis=1)[:, 4:]; np.put_along_axis(W, low, 0, axis=1); W[W < .01] = 0; W /= W.sum(1, keepdims=True)
o.vertex_groups.clear(); strip = hang.strip(U, o, co, skin) if 'hang' in U else np.zeros(n, bool)
for i, k in enumerate(names):
    g = o.vertex_groups.new(name=k)
    for v in np.flatnonzero(W[:, i] * (part == 0) * ~strip): g.add([int(v)], float(W[v, i]), 'REPLACE')
kind = np.zeros(n, int); g = json.load(open(os.path.join(src, 'grip.json')))['staff']; frame = np.array([g['front'], np.cross(g['up'], g['front']), g['up']])
if 'bow' in U:                                                   # 1 string, 2 its middle, 3 arrow: found by the shape of the loose pieces
    own = (co - np.array(g['at'])) @ frame.T; label = np.arange(n); e1 = edges[(part[edges] == 1).all(1)]
    while True:
        low = np.minimum(label[e1[:, 0]], label[e1[:, 1]]); new = label.copy(); np.minimum.at(new, e1[:, 0], low); np.minimum.at(new, e1[:, 1], low)
        if (new == label).all(): break
        label = new
    shelf, brace = U['bow']['shelf'], U['bow']['brace']
    for l in np.unique(label[part == 1]):
        k = label == l; size, mid = np.ptp(own[k], axis=0), (own[k].min(0) + own[k].max(0)) / 2
        if size[2] > 1 and size[1] < .012: kind[k] = 1
        elif size[2] < .05 and abs(mid[2] - shelf) < .016: kind[k] = 3
    kind[(kind == 1) & (abs(own[:, 2] - shelf) < .02)] = 2; print('bow', [int((kind == i).sum()) for i in range(4)])
    a, b = (np.array(p) for p in U['bow']['quiver']); d = (b - a) / np.linalg.norm(b - a); side = np.cross(d, (0, 1, 0)); side /= np.linalg.norm(side)
    q = own[kind == 3] - (-brace, 0, shelf); co[kind == 3] = a + q @ np.array([d, np.cross(side, d), side])
    for i in np.flatnonzero(kind == 3): me.vertices[i].co = co[i]
    nock = np.array(g['at']) + np.array([-brace, 0, shelf]) @ frame
for name, k in (('weapon_' + MAIN, (part == 1) * (kind != 2) * (kind != 3)), ('weapon_' + ('r' if MAIN == 'l' else 'l'), part == 2), ('string', kind == 2), ('arrow', kind == 3)):
    if k.any(): o.vertex_groups.new(name=name).add([int(v) for v in np.flatnonzero(k)], 1., 'REPLACE')
if strip.any(): hang.weigh(U, o, co, strip); cloth, legs, sleeve = cloth & ~strip, legs & ~strip, sleeve & ~strip
at = me.attributes.new('cloth', 'INT', 'POINT')                  # 1 sleeves, 2 trousers and boots, 3 skirt: for verify.py
for i in range(n): at.data[i].value = 1 if sleeve[i] else 2 if legs[i] else 3 if cloth[i] else 0
bpy.ops.object.mode_set(mode='EDIT')
def extra(name, at, up, front, parent): e = rig.data.edit_bones.new(name); e.head = Vector(at); e.tail = e.head + Vector(up) * .08; e.align_roll(Vector(front)); e.parent = rig.data.edit_bones[parent]; e.use_connect = False
if U.get('piece'): extra('weapon_' + MAIN, g['at'], g['up'], g['front'], 'hand_' + MAIN)
if U.get('other') and 'strap' not in U['other']: q = 'r' if MAIN == 'l' else 'l'; h = json.load(open(os.path.join(src, 'grip.json')))['second']; extra('weapon_' + q, h['at'], h['up'], h['front'], 'hand_' + q)
if 'bow' in U: extra('string', nock, g['up'], g['front'], 'weapon_' + MAIN); extra('arrow', a, d, side, 'spine_03')
if 'hang' in U: hang.bones(U, rig)
hands_ = json.load(open(os.path.join(src, 'grip.json')))
if 'reshape' in U:                                               # other proportions, once joints and weights are found on the model as it came; bones keep their axes (T727)
    bend = lambda p, held=False: Vector(U['reshape'](*np.array(p, float).reshape(1, 3).T, np.array([held]))[0])
    me.vertices.foreach_set('co', U['reshape'](*np.array([v.co for v in me.vertices]).T, part > 0).ravel())
    for e, to in [(e, bend(e.head, e.name.startswith(('weapon', 'hand'))) - e.head) for e in rig.data.edit_bones]: assert not e.use_connect, e.name; tail = e.tail + to; e.head += to; e.tail = tail
    for h in hands_.values(): h['at'] = list(bend(h['at'], True))
bpy.ops.object.mode_set(mode='OBJECT'); o.parent = rig; mod = o.modifiers.new('Armature', 'ARMATURE'); mod.object = rig
print('sleeves', int(sleeve.sum()), 'legs', int(legs.sum()), 'skirt', int(cloth.sum()))
if '--show' in sys.argv:
    vc = me.color_attributes.new('groups', 'FLOAT_COLOR', 'POINT')
    for i in range(n): vc.data[i].color = (1, .1, .1, 1) if sleeve[i] else (.1, 1, .1, 1) if legs[i] else (.1, .2, 1, 1) if cloth[i] else (.6, .6, .6, 1)
    nt = me.materials[0].node_tree; a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'groups'
    nt.links.new(a.outputs[0], next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color']); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'show.blend')); sys.exit()

bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.render.fps = 24
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, unit + '.blend'), compress=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(out, unit + '.glb'), export_format='GLB', export_animations=False)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, f'SK_{N}.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
                         use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
print('RIGGED', len(rig.data.bones), 'bones')
if os.path.abspath(src) != os.path.abspath(out): json.dump(hands_, open(os.path.join(out, 'grip.json'), 'w'), indent=1)
