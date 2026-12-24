"""Put the shared humanoid skeleton in the joined RuneLord and weight it (T214).

blender -b --python-exit-code 1 -P rig.py -- <dir with runelord-joined.blend> <out dir>
Bones, parents and axes come from art/pipeline/skeletons/humanoid.json; the joints are his own.
Same bands as the Dwarf Crossbow (T207). The staff is rigid on hand_r; beard and hair follow the
head above and the trunk below; mail skirt and both ends of the sash follow the thighs in part.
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
bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'runelord-joined.blend'))
o = bpy.data.objects['RuneLord']; me = o.data; n = len(me.vertices)
co = np.array([v.co for v in me.vertices]); part = np.array([d.value for d in me.attributes['part'].data]); X, Y, Z = co.T; skin = part == 0


def middle(axis, at, keep, width=.03):
    k = skin & keep & (abs(co[:, axis] - at) < width); assert k.sum() > 5, (axis, at); return (co[k].min(0) + co[k].max(0)) / 2


leg, arm = (lambda z: middle(2, z, (X > .07) & (X < .3) & (abs(Y) < .125))), (lambda x: middle(0, x, Z > .9))
knee, ankle, sh, el, wr = leg(.33), leg(.15), arm(.29), arm(.42), arm(.60)
J = {'pelvis': (0, .004, .674), 'spine_01': (0, .004, .754), 'spine_02': (0, .010, .865), 'spine_03': (0, .024, .976), 'neck_01': (0, .034, 1.105), 'head': (0, .018, 1.175),
     'clavicle_l': (.048, .028, 1.080), 'upperarm_l': (.206, sh[1], 1.045), 'lowerarm_l': (.409, el[1], el[2]), 'hand_l': (.600, wr[1], wr[2]),
     'thigh_l': (.125, .004, .627), 'calf_l': (knee[0], knee[1] - .004, .341), 'foot_l': (ankle[0], ankle[1] + .005, .095), 'ball_l': (ankle[0] + .006, -.105, .029)}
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


TRUNK = [('pelvis', None, (.67, .76)), ('spine_01', (.67, .76), (.76, .87)), ('spine_02', (.76, .87), (.87, .975))]
W = chain(Z, TRUNK + [('spine_03', (.87, .975), (1.055, 1.105)), ('neck_01', (1.055, 1.105), (1.105, 1.16)), ('head', (1.105, 1.16), None)])
back = chain(Z, TRUNK + [('spine_03', (.87, .975), None)])
# mean colour round every vertex: beard and hair are light grey, the mail is dark
px = _pixels(bpy.data.images['runelord_color']); size = px.shape[0]; rgb = np.zeros((n, 3)); cnt = np.zeros(n); uv = me.uv_layers[0].data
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
light = (rgb.max(1) - rgb.min(1) < .10) & (rgb.max(1) > .36)
beard = (abs(X) < .125) & (Y < -.10) & (Z > .85) & (light | ((abs(X) < .06) & (Y < -.165) & (Z > .93)))              # with the tablet on the middle braid
mane = (abs(X) < .19) & (Y > -.10) & (Z > .93) & light
hair = skin & (beard | mane)
for _ in range(3): a = around(hair * 1.); hair = skin & (Z > .85) & (abs(X) < .19) & ((hair & (a > .3)) | (a > .65))
share = ramp(Z, 1.05, 1.17)[:, None]; W = np.where(hair[:, None], back * (1 - share) + only(head=1.) * share, W)
W[skin & (Z > 1.19) & (abs(X) < .2)] = only(head=1.)[0]
for s, q in ((1, 'l'), (-1, 'r')):                               # arms; low on the side the mail stays with the chest
    d = X * s; w = chain(d, [('spine_03', None, (.084, .183)), ('clavicle_' + q, (.084, .183), (.175, .267)), ('upperarm_' + q, (.175, .267), (.360, .445)), ('lowerarm_' + q, (.360, .445), (.572, .600)), ('hand_' + q, (.572, .600), None)])
    low = ramp(Z, .87, .975); on = (ramp(d, .092, .19) * (low + (1 - low) * ramp(d, .25, .40)))[:, None]; free = (~hair & (Z > .78))[:, None]
    W = np.where(free, W * (1 - on) + w * on, W)
legs = np.zeros(n, bool)
for s, q in ((1, 'l'), (-1, 'r')):                               # legs inside the mail
    d = X * s; wide = np.hypot(Y - .008, d - .172); own = skin & (d > .035) & ((Z < .125) | ((Z < .375) & (wide < .13)) | ((Z < .52) & (d < .245) & (np.hypot(Y - .004, d - .150) < .118)))
    w = chain(-Z, [('thigh_' + q, None, (-.385, -.30)), ('calf_' + q, (-.385, -.30), (-.13, -.075)), ('foot_' + q, (-.13, -.075), None)])
    toe = (ramp(-Y, .065, .125) * (Z < .10))[:, None]; b = only(**{'ball_' + q: 1.}); W = np.where(own[:, None], w * (1 - toe) + b * toe, W); legs |= own
skirt = skin & (Z < .715) & ~legs; t = ramp(-Z, -.70, -.40) * .80; r = ramp(X, -.12, .12)
W = np.where(skirt[:, None], only(pelvis=1 - t, thigh_l=t * r, thigh_r=t * (1 - r)), W)
stiff = legs | hair
for _ in range(6):
    m = np.stack([around(W[:, i]) for i in range(len(names))], 1); W = np.where(stiff[:, None], W, .5 * W + .5 * m)
for s, q in ((1, 'l'), (-1, 'r')): W[X * s > .598] = only(**{'hand_' + q: 1.})[0]
W[part == 1] = only(hand_r=1.)[0]
low = np.argsort(-W, axis=1)[:, 4:]; np.put_along_axis(W, low, 0, axis=1); W[W < .01] = 0; W /= W.sum(1, keepdims=True)
o.vertex_groups.clear()
for i, k in enumerate(names):
    g = o.vertex_groups.new(name=k)
    for v in np.flatnonzero(W[:, i]): g.add([int(v)], float(W[v, i]), 'REPLACE')
o.parent = rig; mod = o.modifiers.new('Armature', 'ARMATURE'); mod.object = rig
print('hair and beard', int(hair.sum()), 'legs', int(legs.sum()), 'mail and sash below the belt', int(skirt.sum()))
if '--show' in sys.argv:                                         # paint the groups to look at them
    vc = me.color_attributes.new('groups', 'FLOAT_COLOR', 'POINT')
    for i in range(n): vc.data[i].color = (1, .1, .1, 1) if hair[i] else (.1, 1, .1, 1) if legs[i] else (.1, .2, 1, 1) if skirt[i] else (.6, .6, .6, 1)
    nt = me.materials[0].node_tree; a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'groups'
    nt.links.new(a.outputs[0], next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color']); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'show.blend')); sys.exit()

bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.render.fps = 24
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'runelord.blend'), compress=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'runelord.glb'), export_format='GLB', export_animations=False)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SK_RuneLord.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
                         use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
print('RIGGED', len(rig.data.bones), 'bones')
