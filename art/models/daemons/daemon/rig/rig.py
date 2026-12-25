"""Put the shared humanoid skeleton in the joined Daemon, give wings and lash their own bones and weight all of it (T309).

blender -b --python-exit-code 1 -P rig.py -- <dir with daemon-joined.blend and grip.json> <out dir> [--show]
Bones, parents and axes come from art/pipeline/skeletons/humanoid.json; the joints are his own.
Twelve more bones, 35 in all (the limit), and the 23 shared ones do not change:
  wing_l_01 to _03 and wing_r_01 to _03 under spine_03: the root between the shoulder blades, the wrist with the
  claw, and the outer half of the fan. +Y to the next one, +Z to his back; a turn about his long axis beats the wing.
  whip_01 to whip_06 under hand_r: the lash. The handle is stiff on hand_r. Left alone they follow the hand.
Belt and gold mask are stiff on the pelvis; the cloth follows both thighs, mixed over the middle.
--show paints the weights to look at them.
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
bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'daemon-joined.blend'))
o = bpy.data.objects['Daemon']; me = o.data; n = len(me.vertices)
co = np.array([v.co for v in me.vertices]); part = np.array([d.value for d in me.attributes['part'].data]); X, Y, Z = co.T; skin = part == 0


def middle(axis, at, keep, width=.05):
    k = skin & keep & (abs(co[:, axis] - at) < width); assert k.sum() > 5, (axis, at); return (co[k].min(0) + co[k].max(0)) / 2


leg, arm = (lambda z: middle(2, z, (X > .02) & (X < .7))), (lambda x: middle(0, x, Z > 1.8))
knee, ankle, sh, el, wr = leg(.84), leg(.30), arm(.55), arm(.84), arm(1.26)
J = {'pelvis': (0, .060, 1.450), 'spine_01': (0, .060, 1.610), 'spine_02': (0, .070, 1.760), 'spine_03': (0, .100, 1.930), 'neck_01': (0, .110, 2.230), 'head': (0, .030, 2.340),
     'clavicle_l': (.070, .130, 2.170), 'upperarm_l': (.430, sh[1], 2.160), 'lowerarm_l': (.840, el[1] + .015, el[2]), 'hand_l': (1.280, wr[1], wr[2]),
     'thigh_l': (.235, .070, 1.300), 'calf_l': (knee[0], knee[1], .850), 'foot_l': (ankle[0], ankle[1] + .030, .230), 'ball_l': (ankle[0] + .020, -.160, .070)}
print('JOINTS', {k: tuple(round(float(c), 3) for c in v) for k, v in J.items()})
rig = build_armature(J)

# --- wings and lash -------------------------------------------------------------------------------------------------------------------
wing = part == 1
def on_wing(x, z): k = np.flatnonzero(wing); return (x, float(Y[k[np.argsort((X[k] - x) ** 2 + (Z[k] - z) ** 2)[:6]]].mean()), z)
W3 = [(.150, grip['wing']['back'] - .03, 2.080), on_wing(.720, 3.380), on_wing(1.480, 3.080), on_wing(2.150, 2.200)]
WINGS = [[f'wing_{s}_{i:02d}' for i in (1, 2, 3)] for s in 'lr']; LASH = [f'whip_{i:02d}' for i in range(1, 7)]
start, end = Vector(grip['whip']['start']), Vector(grip['whip']['end']); rings = np.linspace((.2275 - .164) / (1 - .164), 1, 13)      # the even rings of the lash, parts of its length
bpy.ops.object.mode_set(mode='EDIT'); eb = rig.data.edit_bones
def add(names, points, up, parent):
    for name, a, b in zip(names, points, points[1:]):
        e = eb.new(name); e.head = Vector(a); e.tail = e.head + (Vector(b) - Vector(a)).normalized() * .16; e.align_roll(Vector(up)); e.parent = parent; e.use_connect = False; parent = e
for s, names in zip((1, -1), WINGS): add(names, [(s * x, y, z) for x, y, z in W3], (0, 1, 0), eb['spine_03'])
add(LASH, [start.lerp(end, t) for t in rings[::2]], (0, 0, 1), eb['hand_r'])
bpy.ops.object.mode_set(mode='OBJECT')

EXTRA = WINGS[0] + WINGS[1] + LASH; names = [b['name'] for b in BONES] + EXTRA; ix = {k: i for i, k in enumerate(names)}
def ramp(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def chain(t, keys):
    r = np.zeros((n, len(names)))
    for k, a, b in keys: r[:, ix[k]] += (ramp(t, *a) if a else 1.) * (1 - ramp(t, *b) if b else 1.)
    return r
def only(**k):
    r = np.zeros((n, len(names)))
    for b, w in k.items(): r[:, ix[b]] = w
    return r


# mean colour round every vertex: blue cloth, gold belt
px = _pixels(bpy.data.images['daemon_color']); size = px.shape[0]; rgb = np.zeros((n, 3)); cnt = np.zeros(n); uv = me.uv_layers[0].data
for p in me.polygons:
    q = [np.array(uv[l].uv) for l in p.loop_indices]; c = np.mean(q, axis=0)
    for l, u in zip(p.loop_indices, q):
        i = me.loops[l].vertex_index
        for t in (.3, .5, .7): w = u * t + c * (1 - t); rgb[i] += px[int(w[1] * size) % size, int(w[0] * size) % size, :3]; cnt[i] += 1
rgb /= np.maximum(cnt, 1)[:, None]; edges = np.array([e.vertices[:] for e in me.edges])
def around(f):
    s, c = np.zeros(n), np.zeros(n)
    for a, b in ((0, 1), (1, 0)): np.add.at(s, edges[:, a], f[edges[:, b]]); np.add.at(c, edges[:, a], 1)
    return s / np.maximum(c, 1)
def even(k, times=2):
    for _ in range(times): a = around(k * 1.); k = (k & (a > .25)) | (a > .75)
    return k


cloth = even(skin & (Z > .80) & (Z < 1.54) & (abs(X) < .62) & (rgb[:, 2] > rgb[:, 0] * .95))
gold = even(skin & (Z > 1.22) & (Z < 1.80) & (abs(X) < .5) & ~cloth & (rgb[:, 1] > rgb[:, 0] * .55) & (rgb[:, 0] > rgb[:, 2] * 1.4), 3) | (skin & (Z > 1.50) & (Z < 1.63) & (abs(X) < .5))

# --- trunk, neck and head: the head hangs in front of the shoulders, so the neck is cut along a leaning line; under the chin what looks up is chest ----------------------------------
W = chain(Z, [('pelvis', None, (1.60, 1.68)), ('spine_01', (1.60, 1.68), (1.68, 1.84)), ('spine_02', (1.68, 1.84), (1.82, 2.02)), ('spine_03', (1.82, 2.02), None)])
s_ = -.88 * (Y - .04) + .48 * (Z - 2.33); front = np.where(np.array([v.normal.z for v in me.vertices]) > .25, ramp(Z, 2.23, 2.28), ramp(Z, 2.12, 2.16)); a, b = ramp(s_, -.17, -.05) * front, ramp(s_, -.07, .03) * front
up = (skin & (abs(X) < .24) & (Z > 2.10))[:, None]
W = np.where(up, W * (1 - a)[:, None] + only(neck_01=1.) * (a * (1 - b))[:, None] + only(head=1.) * (a * b)[:, None], W)

# --- arms ------------------------------------------------------------------------------------------------------------------------------------
for s, q in ((1, 'l'), (-1, 'r')):
    d = X * s; w = chain(d, [('spine_03', None, (.12, .32)), ('clavicle_' + q, (.12, .32), (.34, .60)), ('upperarm_' + q, (.34, .60), (.755, .925)), ('lowerarm_' + q, (.755, .925), (1.225, 1.300)), ('hand_' + q, (1.225, 1.300), None)])
    on = (ramp(d, .12, .30) * np.maximum(ramp(Z, 1.72, 2.02), ramp(d, .50, .56)) * (1 - np.minimum(W[:, ix['head']] + W[:, ix['neck_01']], 1)))[:, None]; free = (skin & (Z > 1.7))[:, None]
    W = np.where(free, W * (1 - on) + w * on, W)

# --- legs, belt and cloth ----------------------------------------------------------------------------------------------------------------------
legs = skin & (Z < 1.45) & ~cloth & ~gold
for s, q in ((1, 'l'), (-1, 'r')):
    own = legs & (X * s >= 0); w = chain(-Z, [('pelvis', None, (-1.42, -1.18)), ('thigh_' + q, (-1.42, -1.18), (-.95, -.74)), ('calf_' + q, (-.95, -.74), (-.34, -.18)), ('foot_' + q, (-.34, -.18), None)])
    claws = ramp(-Y, -.02, .06) * (Z < .56); w = w * (1 - claws)[:, None] + only(**{'foot_' + q: 1.}) * claws[:, None]        # the claws on the instep go with the foot
    toe = (ramp(-Y, .10, .22) * (1 - ramp(Z, .18, .24)))[:, None]; W = np.where(own[:, None], w * (1 - toe) + only(**{'ball_' + q: 1.}) * toe, W)
t = ramp(-Z, -1.50, -1.16) * .92; r = ramp(X, -.16, .16)
W = np.where(cloth[:, None], only(pelvis=1.) * (1 - t[:, None]) + only(thigh_l=r, thigh_r=1 - r) * t[:, None], W)
W[gold] = only(pelvis=1.)[0]
stiff = gold | (W[:, ix['head']] > .99) | (legs & (Z < .5) & (Y < 0)) | ~skin
for _ in range(3):
    m = np.stack([around(W[:, i]) for i in range(len(names))], 1); W = np.where(stiff[:, None], W, .5 * W + .5 * m)
for s, q in ((1, 'l'), (-1, 'r')): W[skin & (X * s > 1.310)] = only(**{'hand_' + q: 1.})[0]

# --- wings and whip ----------------------------------------------------------------------------------------------------------------------------
for k, s, (w1, w2, w3) in ((1, 1, WINGS[0]), (3, -1, WINGS[1])):
    w = chain(X * s, [('spine_03', None, (.10, .24)), (w1, (.10, .24), (.52, .98)), (w2, (.52, .98), (1.18, 1.78)), (w3, (1.18, 1.78), None)]); W[part == k] = w[part == k]
t = (co - np.array(start)) @ np.array((end - start).normalized()) / (end - start).length; lash = part == 2
W[lash] = only(hand_r=1.)[lash]
for i in np.flatnonzero(lash & (t > rings[0] - .02)):
    j = int(abs(rings - t[i]).argmin()); mine = LASH[min(j // 2, 5)]; W[i] = 0
    if j % 2 or j == 12: W[i, ix[mine]] = 1                      # between two joints; a ring on a joint is shared by both bones
    else: W[i, ix[mine]] = .5; W[i, ix[LASH[j // 2 - 1] if j else 'hand_r']] = .5
low = np.argsort(-W, axis=1)[:, 4:]; np.put_along_axis(W, low, 0, axis=1); W[W < .01] = 0; W /= W.sum(1, keepdims=True)
o.vertex_groups.clear()
for i, k in enumerate(names):
    vg = o.vertex_groups.new(name=k)
    for v in np.flatnonzero(W[:, i]): vg.add([int(v)], float(W[v, i]), 'REPLACE')
at = me.attributes.new('cloth', 'INT', 'POINT')                  # 1 belt and mask, 2 legs, 3 cloth: for verify.py
for i in range(n): at.data[i].value = 1 if gold[i] else 3 if cloth[i] else 2 if legs[i] else 0
o.parent = rig; mod = o.modifiers.new('Armature', 'ARMATURE'); mod.object = rig
print('gold', int(gold.sum()), 'cloth', int(cloth.sum()), 'legs', int(legs.sum()))
if '--show' in sys.argv:
    vc = me.color_attributes.new('groups', 'FLOAT_COLOR', 'POINT'); hue = np.random.default_rng(5).random((len(names), 3)); c = W @ hue
    for i in range(n): vc.data[i].color = (*c[i], 1)
    nt = me.materials[0].node_tree; a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'groups'
    nt.links.new(a.outputs[0], next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color']); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'show.blend')); sys.exit()

bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.render.fps = 24
if os.path.abspath(src) != os.path.abspath(out): shutil.copy(os.path.join(src, 'grip.json'), out)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'daemon.blend'), compress=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'daemon.glb'), export_format='GLB', export_animations=False)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SK_Daemon.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
                         use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
print('RIGGED', len(rig.data.bones), 'bones')
