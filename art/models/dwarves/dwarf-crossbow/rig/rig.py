"""Put the shared humanoid skeleton in the joined Dwarf Crossbow and weight it (T207).

blender -b -P rig.py -- <dir with crossbow-joined.blend> <out dir>
Bones, parents and axes come from art/pipeline/skeletons/humanoid.json; the joints
are his own. The body has the build of the Dwarf Infantry, so the weights follow the
same bands. Hat on head, quiver on spine_03 and crossbow on hand_r are rigid.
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
bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'crossbow-joined.blend'))
o = bpy.data.objects['DwarfCrossbow']; me = o.data; n = len(me.vertices)
co = np.array([v.co for v in me.vertices]); part = np.array([d.value for d in me.attributes['part'].data]); X, Y, Z = co.T; skin = part == 0


def middle(axis, at, keep, width=.03):
    k = skin & keep & (abs(co[:, axis] - at) < width); assert k.sum() > 5, (axis, at); return (co[k].min(0) + co[k].max(0)) / 2


leg, arm = (lambda z: middle(2, z, (X > .02) & (X < .3))), (lambda x: middle(0, x, Z > .9))
knee, ankle, sh, el, wr = leg(.34), leg(.15), arm(.27), arm(.41), arm(.585)
J = {'pelvis': (0, .008, .674), 'spine_01': (0, .010, .754), 'spine_02': (0, .018, .865), 'spine_03': (0, .034, .976), 'neck_01': (0, .042, 1.105), 'head': (0, .022, 1.170),
     'clavicle_l': (.048, .030, 1.080), 'upperarm_l': (.206, sh[1], 1.050), 'lowerarm_l': (.409, el[1], el[2]), 'hand_l': (.606, wr[1], 1.045),
     'thigh_l': (.103, .008, .627), 'calf_l': (knee[0], knee[1] - .004, .341), 'foot_l': (ankle[0], ankle[1], .095), 'ball_l': (ankle[0] + .004, -.095, .029)}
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


W = chain(Z, [('pelvis', None, (.67, .76)), ('spine_01', (.67, .76), (.76, .87)), ('spine_02', (.76, .87), (.87, .975)), ('spine_03', (.87, .975), (1.055, 1.105)), ('neck_01', (1.055, 1.105), (1.105, 1.16)), ('head', (1.105, 1.16), None)])
# Hair and beard are grey, the coat is yellower and the shirt darker. They follow the head and rest on chest and back lower down
px = _pixels(bpy.data.images['crossbow_color']); size = px.shape[0]; rgb = np.zeros((n, 3)); cnt = np.zeros(n); uv = me.uv_layers[0].data
for p in me.polygons:
    c = np.mean([uv[l].uv for l in p.loop_indices], axis=0)
    for l in p.loop_indices:
        u = np.array(uv[l].uv) * .6 + c * .4; i = me.loops[l].vertex_index; rgb[i] += px[int(u[1] * size) % size, int(u[0] * size) % size, :3]; cnt[i] += 1
rgb /= cnt[:, None]; edges = np.array([e.vertices[:] for e in me.edges])
def around(f):
    s, c = np.zeros(n), np.zeros(n)
    for a, b in ((0, 1), (1, 0)): np.add.at(s, edges[:, a], f[edges[:, b]]); np.add.at(c, edges[:, a], 1)
    return s / np.maximum(c, 1)
grey = (rgb.max(1) - rgb.min(1) < .10) & (rgb.max(1) > .27)
front = (abs(X) < .10) & (Y < -.06) & (Z > .915); tail = (abs(X) < .042) & (Y < -.150) & (Z > .90) & (Z < 1.06)
hair = skin & (((front | ((abs(X) < .17) & (Y > -.06) & (Z > 1.06))) & grey) | tail)
for _ in range(3): a = around(hair * 1.); hair = skin & (Z > .90) & (abs(X) < .18) & ((hair & (a > .3)) | (a > .7))
share = ramp(Z, .93, 1.10); W = np.where(hair[:, None], only(head=share, spine_03=1 - share), W)
W[skin & (Z > 1.19) & (abs(X) < .2)] = only(head=1.)[0]
for s, q in ((1, 'l'), (-1, 'r')):                               # arms; the open side of the coat stays more with the chest the lower it is
    d = X * s; w = chain(d, [('spine_03', None, (.084, .183)), ('clavicle_' + q, (.084, .183), (.175, .267)), ('upperarm_' + q, (.175, .267), (.360, .432)), ('lowerarm_' + q, (.360, .432), (.580, .608)), ('hand_' + q, (.580, .608), None)])
    low = ramp(Z, .87, .975); on = (ramp(d, .092, .19) * (low + (1 - low) * ramp(d, .25, .40)))[:, None]; free = (~hair & (Z > .78))[:, None]
    W = np.where(free, W * (1 - on) + w * on, W)
legs = np.zeros(n, bool)
for s, q in ((1, 'l'), (-1, 'r')):                               # legs below the hem; the coat follows the thighs only in part
    d = X * s; own = skin & (d > 0) & (Z < .46) & (np.hypot(Y - J['calf_l'][1], d - .145) < .125 + .1 * (Z < .2)) ; own &= (Z < .415) | (np.hypot(Y - .01, d - .145) < .105)
    w = chain(-Z, [('thigh_' + q, None, (-.385, -.30)), ('calf_' + q, (-.385, -.30), (-.13, -.075)), ('foot_' + q, (-.13, -.075), None)])
    toe = (ramp(-Y, .055, .115) * (Z < .10))[:, None]; b = only(**{'ball_' + q: 1.}); W = np.where(own[:, None], w * (1 - toe) + b * toe, W); legs |= own
skirt = (Z < .715) & ~legs; t = ramp(-Z, -.70, -.42) * .78; r = ramp(X, -.10, .10)
W = np.where(skirt[:, None], only(pelvis=1 - t, thigh_l=t * r, thigh_r=t * (1 - r)), W)
stiff = legs | hair
for _ in range(6):
    m = np.stack([around(W[:, i]) for i in range(len(names))], 1); W = np.where(stiff[:, None], W, .5 * W + .5 * m)
for s, q in ((1, 'l'), (-1, 'r')): W[X * s > .604] = only(**{'hand_' + q: 1.})[0]
for k, b in ((1, 'head'), (2, 'spine_03'), (3, 'hand_r')): W[part == k] = only(**{b: 1.})[0]
low = np.argsort(-W, axis=1)[:, 4:]; np.put_along_axis(W, low, 0, axis=1); W[W < .01] = 0; W /= W.sum(1, keepdims=True)
o.vertex_groups.clear()
for i, k in enumerate(names):
    g = o.vertex_groups.new(name=k)
    for v in np.flatnonzero(W[:, i]): g.add([int(v)], float(W[v, i]), 'REPLACE')
o.parent = rig; mod = o.modifiers.new('Armature', 'ARMATURE'); mod.object = rig
print('hair and beard', int(hair.sum()), 'legs', int(legs.sum()), 'coat below the belt', int((skirt & skin).sum()))

bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.render.fps = 24
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'dwarf-crossbow.blend'), compress=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'dwarf-crossbow.glb'), export_format='GLB', export_animations=False)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SK_DwarfCrossbow.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
                         use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
print('RIGGED', len(rig.data.bones), 'bones')
