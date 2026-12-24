"""Put the shared humanoid skeleton in the joined Dwarf Lord and weight it (T212).

blender -b -P rig.py -- <dir with lord-joined.blend> <out dir>
Bones, parents and axes come from art/pipeline/skeletons/humanoid.json; the joints are his own.
Helm rigid on head and poleaxe on hand_r; the mane goes over to the upper spine at its lower
end; the shoulder plates turn with the upper arms, each lower plate more than the one above.
"""
import os, sys
import bpy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '../../../../pipeline/tools'), os.path.join(HERE, '../../dwarf-infantry/light')]
from humanoid_rig import build_armature, BONES
from bake import _pixels

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'lord-joined.blend'))
o = bpy.data.objects['DwarfLord']; me = o.data; n = len(me.vertices)
co = np.array([v.co for v in me.vertices]); part = np.array([d.value for d in me.attributes['part'].data]); X, Y, Z = co.T; skin = part == 0


def middle(axis, at, keep, width=.03):
    k = skin & keep & (abs(co[:, axis] - at) < width); assert k.sum() > 5, (axis, at); return (co[k].min(0) + co[k].max(0)) / 2


leg, arm = (lambda z: middle(2, z, (X > .02) & (X < .3))), (lambda x: middle(0, x, Z > .9))
knee, ankle, el, wr = leg(.31), leg(.16), arm(.43), arm(.59)
J = {'pelvis': (0, .000, .700), 'spine_01': (0, .000, .780), 'spine_02': (0, .006, .880), 'spine_03': (0, .020, .985), 'neck_01': (0, .034, 1.115), 'head': (0, .018, 1.185),
     'clavicle_l': (.050, .034, 1.085), 'upperarm_l': (.215, .036, 1.055), 'lowerarm_l': (.412, el[1], 1.045), 'hand_l': (.606, wr[1], 1.045),
     'thigh_l': (.115, .000, .640), 'calf_l': (knee[0], knee[1] - .004, .335), 'foot_l': (ankle[0], ankle[1], .095), 'ball_l': (ankle[0] + .006, -.100, .029)}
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


W = chain(Z, [('pelvis', None, (.70, .79)), ('spine_01', (.70, .79), (.79, .89)), ('spine_02', (.79, .89), (.89, .99)), ('spine_03', (.89, .99), (1.09, 1.14)), ('neck_01', (1.09, 1.14), (1.14, 1.19)), ('head', (1.14, 1.19), None)])
# The brown beard lies on dark iron: it follows the head above and rests on the chest lower down
px = _pixels(bpy.data.images['lord_color']); size = px.shape[0]; rgb = np.zeros((n, 3)); cnt = np.zeros(n); uv = me.uv_layers[0].data
for p in me.polygons:
    c = np.mean([uv[l].uv for l in p.loop_indices], axis=0)
    for l in p.loop_indices:
        u = np.array(uv[l].uv) * .6 + c * .4; i = me.loops[l].vertex_index; rgb[i] += px[int(u[1] * size) % size, int(u[0] * size) % size, :3]; cnt[i] += 1
rgb /= np.maximum(cnt, 1)[:, None]; edges = np.array([e.vertices[:] for e in me.edges])
def around(f):
    s, c = np.zeros(n), np.zeros(n)
    for a, b in ((0, 1), (1, 0)): np.add.at(s, edges[:, a], f[edges[:, b]]); np.add.at(c, edges[:, a], 1)
    return s / np.maximum(c, 1)
box = skin & (abs(X) < .105) & (Y < -.05) & (Z > .90)
hair = box & (rgb[:, 0] > rgb[:, 2] * 1.35)
for _ in range(3): a = around(hair * 1.); hair = box & ((hair & (a > .3)) | (a > .7))
share = ramp(Z, .93, 1.12); W = np.where(hair[:, None], only(head=share, spine_03=1 - share), W)
W[skin & (Z > 1.21) & (abs(X) < .15)] = only(head=1.)[0]
for s, q in ((1, 'l'), (-1, 'r')):
    d = X * s; w = chain(d, [('spine_03', None, (.10, .17)), ('clavicle_' + q, (.10, .17), (.17, .27)), ('upperarm_' + q, (.17, .27), (.375, .450)), ('lowerarm_' + q, (.375, .450), (.590, .618)), ('hand_' + q, (.590, .618), None)])
    low = ramp(Z, .88, .975); on = (ramp(d, .10, .19) * (low + (1 - low) * ramp(d, .25, .36)))[:, None]; free = (~hair & (Z > .80))[:, None]
    W = np.where(free, W * (1 - on) + w * on, W)
legs = np.zeros(n, bool)
for s, q in ((1, 'l'), (-1, 'r')):                               # legs under the mail; the skirt follows the thighs only in part
    d = X * s; own = skin & (d > 0) & (Z < .42) & (np.hypot(Y - J['calf_l'][1], d - .155) < .125 + .1 * (Z < .2)); own &= (Z < .345) | (np.hypot(Y - .01, d - .150) < .108)
    w = chain(-Z, [('thigh_' + q, None, (-.375, -.29)), ('calf_' + q, (-.375, -.29), (-.135, -.08)), ('foot_' + q, (-.135, -.08), None)])
    toe = (ramp(-Y, .060, .120) * (Z < .11))[:, None]; b = only(**{'ball_' + q: 1.}); W = np.where(own[:, None], w * (1 - toe) + b * toe, W); legs |= own
skirt = skin & (Z < .74) & ~legs; t = ramp(-Z, -.74, -.38) * .85; r = ramp(X, -.11, .11)
W = np.where(skirt[:, None], only(pelvis=1 - t, thigh_l=t * r, thigh_r=t * (1 - r)), W)
stiff = legs | hair
for _ in range(5):
    m = np.stack([around(W[:, i]) for i in range(len(names))], 1); W = np.where(stiff[:, None], W, .5 * W + .5 * m)
for s, q in ((1, 'l'), (-1, 'r')): W[skin & (X * s > .614)] = only(**{'hand_' + q: 1.})[0]
W[part == 1] = only(head=1.)[0]; W[part == 2] = only(hand_r=1.)[0]
mane = (part == 1) & (Y > .055) & (Z < 1.22); s = ramp(Z, 1.04, 1.22); W = np.where(mane[:, None], only(head=s, spine_03=1 - s), W)
low = np.argsort(-W, axis=1)[:, 4:]; np.put_along_axis(W, low, 0, axis=1); W[W < .01] = 0; W /= W.sum(1, keepdims=True)
o.vertex_groups.clear()
for i, k in enumerate(names):
    g = o.vertex_groups.new(name=k)
    for v in np.flatnonzero(W[:, i]): g.add([int(v)], float(W[v, i]), 'REPLACE')
o.parent = rig; mod = o.modifiers.new('Armature', 'ARMATURE'); mod.object = rig
print('beard', int(hair.sum()), 'mane', int(mane.sum()), 'legs', int(legs.sum()), 'skirt', int(skirt.sum()))

bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.render.fps = 24
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'dwarf-lord.blend'), compress=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'dwarf-lord.glb'), export_format='GLB', export_animations=False, export_tangents=True)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SK_DwarfLord.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
                         use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
print('RIGGED', len(rig.data.bones), 'bones')
