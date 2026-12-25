"""Put the shared humanoid skeleton in the joined Minotaur, give the flail its own bones and weight all of it (T308).

blender -b --python-exit-code 1 -P rig.py -- <dir with minotaur-joined.blend and grip.json> <out dir> [--show]
Bones, parents and axes come from art/pipeline/skeletons/humanoid.json; the joints are his own.
Seven more bones, 30 in all (limit 35), and the 23 shared ones do not change: `weapon_r` under `hand_r`, where
the hand closes, +Y to the chain (as the Dwarf Lord's, T219); `chain_01` to `chain_05`, one for each link, each
under the one before and starting where the two links touch; `chain_06`, the ball. Left alone they follow the hand.
The coat hangs from the shoulders; below the belt it follows both thighs, mixed at the back, and each front
half goes with its own leg. Horns, ears and muzzle are stiff on `head`; the mane follows the head above and the
back below. --show paints the groups to look at them.
"""
import json, os, shutil, sys
import bpy
import numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '../../../../pipeline/tools'), os.path.join(HERE, '../../../dwarves/dwarf-infantry/light')]
from humanoid_rig import build_armature, BONES
from bake import _pixels

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(out, exist_ok=True); grip = json.load(open(os.path.join(src, 'grip.json')))
bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'minotaur-joined.blend'))
o = bpy.data.objects['Minotaur']; me = o.data; n = len(me.vertices); num = lambda k: np.array([d.value for d in me.attributes[k].data])
co = np.array([v.co for v in me.vertices]); link = num('link'); X, Y, Z = co.T; skin = link == 0


def middle(axis, at, keep, width=.04):
    k = skin & keep & (abs(co[:, axis] - at) < width); assert k.sum() > 5, (axis, at); return (co[k].min(0) + co[k].max(0)) / 2


leg, arm = (lambda z: middle(2, z, (X > .02) & (X < .5))), (lambda x: middle(0, x, Z > 1.3))
shin, ankle, el, wr = leg(.36), leg(.17), arm(.61), arm(.88)
J = {'pelvis': (0, .010, .960), 'spine_01': (0, .008, 1.070), 'spine_02': (0, .006, 1.210), 'spine_03': (0, .020, 1.360), 'neck_01': (0, .070, 1.560), 'head': (0, .010, 1.700),
     'clavicle_l': (.050, .040, 1.540), 'upperarm_l': (.310, .080, 1.570), 'lowerarm_l': (.610, el[1] + .010, el[2]), 'hand_l': (.905, wr[1] - .004, wr[2]),
     'thigh_l': (.185, .010, .900), 'calf_l': (.255, -.005, .500), 'foot_l': (ankle[0], ankle[1] + .010, .120), 'ball_l': (ankle[0] + .008, -.090, .035)}
print('JOINTS', {k: tuple(round(float(c), 3) for c in v) for k, v in J.items()})
rig = build_armature(J)
bpy.ops.object.mode_set(mode='EDIT'); eb = rig.data.edit_bones; g = grip['r']; along, up = Vector(g['along']), Vector((0, 0, 1)); parent = eb['hand_r']; EXTRA = ['weapon_r'] + [f'chain_{i:02d}' for i in range(1, 7)]
for name, at in zip(EXTRA, [g['at']] + grip['flail']['joints']):
    e = eb.new(name); e.head = Vector(at); e.tail = e.head + along * .08; e.align_roll(up); e.parent = parent; e.use_connect = False; parent = e
bpy.ops.object.mode_set(mode='OBJECT')

names = [b['name'] for b in BONES] + EXTRA; ix = {k: i for i, k in enumerate(names)}
def ramp(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def chain(t, keys):
    r = np.zeros((n, len(names)))
    for k, a, b in keys: r[:, ix[k]] += (ramp(t, *a) if a else 1.) * (1 - ramp(t, *b) if b else 1.)
    return r
def only(**k):
    r = np.zeros((n, len(names)))
    for b, w in k.items(): r[:, ix[b]] = w
    return r


# mean colour round every vertex: blue felt and pale wool of the coat, brown coat of hair, ochre breeches
px = _pixels(bpy.data.images['minotaur_color']); size = px.shape[0]; rgb = np.zeros((n, 3)); cnt = np.zeros(n); uv = me.uv_layers[0].data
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
def even(k, times=2):
    for _ in range(times): a = around(k * 1.); k = (k & (a > .25)) | (a > .75)
    return k


felt = rgb[:, 2] > rgb[:, 0] * 1.05; wool = (rgb.sum(1) > np.percentile(rgb[skin & felt].sum(1), 50) * 1.4) & (rgb[:, 2] > rgb[:, 0] * .42) & (rgb[:, 0] > .30)
coat = even(skin & (Z > .70) & ((Z < 1.72) | ((Z < 1.78) & (abs(X) > .35))) & (abs(X) < .47) & (felt | wool) & ~((abs(X) < .13) & (Y < 0)), 3)
coat |= skin & (Z > .76) & (Z < 1.40) & ((Y > .10) | (abs(X) > .30)) & (abs(X) < .5)       # its muddy hem is brown too

# --- trunk, neck and head: the head reaches lower in front than at the nape ---------------------------------------------------------
W = chain(Z, [('pelvis', None, (.97, 1.09)), ('spine_01', (.97, 1.09), (1.09, 1.24)), ('spine_02', (1.09, 1.24), (1.24, 1.40)), ('spine_03', (1.24, 1.40), None)])
h = Z - .45 * Y; a, b = ramp(h, 1.56, 1.68), ramp(h, 1.64, 1.76); up_ = (skin & ~coat & (abs(X) < .36) & (Z > 1.42))[:, None]
W = np.where(up_, W * (1 - a)[:, None] + only(neck_01=1.) * (a * (1 - b))[:, None] + only(head=1.) * (a * b)[:, None], W)
W[skin & (Z > 1.80) & (Y < .16)] = only(head=1.)[0]
W[skin & ~coat & (Z > 1.60) & (Y < -.20) & (abs(X) < .36)] = only(head=1.)[0]
W[skin & ~coat & (Z > 1.72) & (abs(X) > .17) & (Y < .12)] = only(head=1.)[0]                 # ears and horns

# --- arms: they leave the coat at the wool of the armhole, which stays with the shoulder ----------------------------------------------
for s, q in ((1, 'l'), (-1, 'r')):
    d = X * s; w = chain(d, [('spine_03', None, (.12, .25)), ('clavicle_' + q, (.12, .25), (.30, .44)), ('upperarm_' + q, (.30, .44), (.555, .665)), ('lowerarm_' + q, (.555, .665), (.875, .930)), ('hand_' + q, (.875, .930), None)])
    ring = (coat & (d > 0))[:, None]; stay = chain(d, [('spine_03', None, (.16, .34)), ('clavicle_' + q, (.16, .34), None)]); w = np.where(ring, stay * .72 + w * .28, w)
    on = (ramp(d, .10, .22) * ramp(Z, 1.22, 1.44))[:, None]; free = (skin & (Z > 1.2) & (Z < 1.78) & ~((W[:, ix['head']] + W[:, ix['neck_01']]) > .5))[:, None]
    W = np.where(free, W * (1 - on) + w * on, W)

# --- legs, breeches and the skirt of the coat -----------------------------------------------------------------------------------------
legs = skin & (Z < 1.0) & ~coat; cloth = coat & (Z < 1.05)
for s, q in ((1, 'l'), (-1, 'r')):
    own = legs & (X * s >= 0); w = chain(-Z, [('pelvis', None, (-.98, -.80)), ('thigh_' + q, (-.98, -.80), (-.57, -.43)), ('calf_' + q, (-.57, -.43), (-.175, -.095)), ('foot_' + q, (-.175, -.095), None)])
    mid = (.5 * (1 - ramp(X * s, 0, .07)) * ramp(Z, .62, .76))[:, None]; other = 'thigh_' + ('r' if q == 'l' else 'l'); t = w[:, [ix['thigh_' + q]]] * mid; w = w - only(**{'thigh_' + q: 1.}) * t + only(**{other: 1.}) * t
    toe = (ramp(-Y, .060, .120) * (Z < .13))[:, None]; b = only(**{'ball_' + q: 1.}); W = np.where(own[:, None], w * (1 - toe) + b * toe, W)
    hems = (legs & (X * s >= 0) & (Z > .40) & (Z < .60) & (rgb[:, 0] > np.median(rgb[legs & (Z < .3)][:, 0]) * 1.8))[:, None]      # the rags hang from the thigh
    W = np.where(hems, W * .35 + only(**{'thigh_' + q: 1.}) * .65, W)
t = ramp(-Z, -1.03, -.78) * .90; r = np.where(Y < 0, ramp(X, -.03, .03), ramp(X, -.16, .16))
W = np.where(cloth[:, None], W * (1 - t[:, None]) + only(thigh_l=r, thigh_r=1 - r) * t[:, None], W)
stiff = (legs & (Z < .3)) | (W[:, ix['head']] > .99)
for _ in range(3):
    m = np.stack([around(W[:, i]) for i in range(len(names))], 1); W = np.where(stiff[:, None], W, .5 * W + .5 * m)
for s, q in ((1, 'l'), (-1, 'r')): W[skin & (X * s > .930)] = only(**{'hand_' + q: 1.})[0]
for i, b in enumerate(EXTRA): W[link == i + 1] = only(**{b: 1.})[0]
low = np.argsort(-W, axis=1)[:, 4:]; np.put_along_axis(W, low, 0, axis=1); W[W < .01] = 0; W /= W.sum(1, keepdims=True)
o.vertex_groups.clear()
for i, k in enumerate(names):
    vg = o.vertex_groups.new(name=k)
    for v in np.flatnonzero(W[:, i]): vg.add([int(v)], float(W[v, i]), 'REPLACE')
at = me.attributes.new('cloth', 'INT', 'POINT')                  # 1 upper coat, 2 legs and breeches, 3 skirt of the coat: for verify.py
for i in range(n): at.data[i].value = 3 if cloth[i] else 1 if coat[i] else 2 if legs[i] else 0
o.parent = rig; mod = o.modifiers.new('Armature', 'ARMATURE'); mod.object = rig
print('coat', int(coat.sum()), 'skirt', int(cloth.sum()), 'legs', int(legs.sum()))
if '--show' in sys.argv:
    vc = me.color_attributes.new('groups', 'FLOAT_COLOR', 'POINT'); hue = np.random.default_rng(3).random((len(names), 3)); c = W @ hue
    for i in range(n): vc.data[i].color = (*(c[i] if '--weights' in sys.argv else (.1, .2, 1) if cloth[i] else (1, .1, .1) if coat[i] else (.1, 1, .1) if legs[i] else (.6, .6, .6)), 1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'show.blend')); sys.exit()

bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.render.fps = 24
if os.path.abspath(src) != os.path.abspath(out): shutil.copy(os.path.join(src, 'grip.json'), out)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'minotaur.blend'), compress=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'minotaur.glb'), export_format='GLB', export_animations=False)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SK_Minotaur.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
                         use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
print('RIGGED', len(rig.data.bones), 'bones')
