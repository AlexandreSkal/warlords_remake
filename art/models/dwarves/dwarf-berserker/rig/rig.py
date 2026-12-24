"""Put the shared humanoid skeleton in the joined Dwarf Berserker and weight it (T228).

blender -b -P rig.py -- <dir with berserker-joined.blend> <out dir>
Bones, parents and axes come from art/pipeline/skeletons/humanoid.json; the joints are his own. Helmet rigid
on head, each blade rigid on its forearm. The shoulder plates turn with the upper arm only in part, as plates
strapped to the shoulder. The front and back cloths follow both thighs, mixed over the middle.
"""
import os, sys
import bpy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '../../../../pipeline/tools')]
from humanoid_rig import build_armature, BONES

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'berserker-joined.blend'))
o = bpy.data.objects['DwarfBerserker']; me = o.data; n = len(me.vertices)
co = np.array([v.co for v in me.vertices]); part = np.array([d.value for d in me.attributes['part'].data]); X, Y, Z = co.T; skin = part == 0


def middle(axis, at, keep, width=.03):
    k = skin & keep & (abs(co[:, axis] - at) < width); assert k.sum() > 5, (axis, at); return (co[k].min(0) + co[k].max(0)) / 2


leg, arm = (lambda z: middle(2, z, (X > .10) & (X < .32) & (abs(Y) < .125))), (lambda x: middle(0, x, Z > .9))
knee, ankle, el, wr = leg(.36), leg(.16), arm(.415), arm(.60)
J = {'pelvis': (0, .000, .690), 'spine_01': (0, .000, .770), 'spine_02': (0, .006, .870), 'spine_03': (0, .020, .975), 'neck_01': (0, .034, 1.110), 'head': (0, .020, 1.180),
     'clavicle_l': (.050, .034, 1.085), 'upperarm_l': (.215, .034, 1.060), 'lowerarm_l': (.412, el[1], 1.045), 'hand_l': (.612, wr[1], 1.045),
     'thigh_l': (.125, .000, .625), 'calf_l': (knee[0], knee[1] - .004, .355), 'foot_l': (ankle[0], ankle[1] + .01, .100), 'ball_l': (ankle[0] + .006, -.100, .030)}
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


edges = np.array([e.vertices[:] for e in me.edges])
def around(f):
    s, c = np.zeros(n), np.zeros(n)
    for a, b in ((0, 1), (1, 0)): np.add.at(s, edges[:, a], f[edges[:, b]]); np.add.at(c, edges[:, a], 1)
    return s / np.maximum(c, 1)

W = chain(Z, [('pelvis', None, (.69, .77)), ('spine_01', (.69, .77), (.77, .87)), ('spine_02', (.77, .87), (.87, .98)), ('spine_03', (.87, .98), (1.10, 1.16)), ('neck_01', (1.10, 1.16), (1.16, 1.19)), ('head', (1.16, 1.19), None)])
plate = np.zeros(n, bool)
for s, q in ((1, 'l'), (-1, 'r')):
    d = X * s; w = chain(d, [('spine_03', None, (.10, .18)), ('clavicle_' + q, (.10, .18), (.18, .27)), ('upperarm_' + q, (.18, .27), (.375, .445)), ('lowerarm_' + q, (.375, .445), (.600, .622)), ('hand_' + q, (.600, .622), None)])
    low = ramp(Z, .88, .975); on = (ramp(d, .10, .19) * (low + (1 - low) * ramp(d, .22, .32)))[:, None]; W = np.where((Z > .80)[:, None], W * (1 - on) + w * on, W)
    iron = skin & (d > .155) & (d < .37) & (Z > 1.0) & (np.hypot(Y - .034, Z - 1.045) > .088)      # outside the sleeve
    plate |= iron; t = ramp(d, .15, .24); W = np.where(iron[:, None], only(**{'spine_03': .35 * (1 - t), 'clavicle_' + q: .65 - .20 * t, 'upperarm_' + q: .55 * t}), W)

# --- legs with the plates round the thighs, and the two cloths ------------------------------------------------------------
cloth = skin & (Z > .165) & (Z < .705) & (abs(X) < .175) & ((Y < -.131) | (Y > .136))
legs = skin & (Z < .70) & ~cloth
for s, q in ((1, 'l'), (-1, 'r')):
    own = legs & (X * s >= 0); w = chain(-Z, [('pelvis', None, (-.70, -.55)), ('thigh_' + q, (-.70, -.55), (-.405, -.315)), ('calf_' + q, (-.405, -.315), (-.145, -.085)), ('foot_' + q, (-.145, -.085), None)])
    toe = (ramp(-Y, .060, .120) * (Z < .12))[:, None]; b = only(**{'ball_' + q: 1.}); W = np.where(own[:, None], w * (1 - toe) + b * toe, W)
r = ramp(X, -.05, .05); w = legs & (abs(X) < .05) & (Z > .45); t = ramp(-Z, -.70, -.55)       # the seat closes between the thighs
W = np.where(w[:, None], only(pelvis=1 - t, thigh_l=t * r, thigh_r=t * (1 - r)), W)
t = ramp(-Z, -.72, -.46) * .92; r = ramp(X, -.14, .14)
W = np.where(cloth[:, None], only(pelvis=1 - t, thigh_l=t * r, thigh_r=t * (1 - r)), W)
stiff = (skin & (Z < .30)) | plate
for _ in range(4):
    m = np.stack([around(W[:, i]) for i in range(len(names))], 1); W = np.where(stiff[:, None], W, .5 * W + .5 * m)
for s, q in ((1, 'l'), (-1, 'r')):
    d = X * s; W[skin & (d > .625)] = only(**{'hand_' + q: 1.})[0]; W[skin & (d > .465) & (d < .597)] = only(**{'lowerarm_' + q: 1.})[0]
for k, b in ((1, 'head'), (2, 'lowerarm_l'), (3, 'lowerarm_r')): W[part == k] = only(**{b: 1.})[0]
low = np.argsort(-W, axis=1)[:, 4:]; np.put_along_axis(W, low, 0, axis=1); W[W < .01] = 0; W /= W.sum(1, keepdims=True)
o.vertex_groups.clear()
for i, k in enumerate(names):
    g = o.vertex_groups.new(name=k)
    for v in np.flatnonzero(W[:, i]): g.add([int(v)], float(W[v, i]), 'REPLACE')
at = me.attributes.new('cloth', 'INT', 'POINT')                  # 1 shoulder plates, 2 legs, 3 cloths: for verify.py
for i in range(n): at.data[i].value = 1 if plate[i] else 2 if legs[i] else 3 if cloth[i] else 0
o.parent = rig; mod = o.modifiers.new('Armature', 'ARMATURE'); mod.object = rig
print('shoulder plates', int(plate.sum()), 'legs', int(legs.sum()), 'cloth', int(cloth.sum()))

bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.render.fps = 24
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'dwarf-berserker.blend'), compress=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'dwarf-berserker.glb'), export_format='GLB', export_animations=False, export_tangents=True)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SK_DwarfBerserker.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
                         use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
print('RIGGED', len(rig.data.bones), 'bones')
