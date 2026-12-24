"""Put the shared humanoid skeleton in the joined Dwarven Smith and weight it (T213).

blender -b -P rig.py -- <dir with smith-joined.blend> <out dir>
Bones, parents and axes come from art/pipeline/skeletons/humanoid.json; the joints are
his own. The weights follow the bands of the Dwarf Crossbow. New here is the long apron:
in front of the legs it is told apart from the trousers and follows both thighs, mixed
over the middle, so a raised knee takes the leather with it. Cap on head, tongs on
pelvis and one hammer on each hand are rigid.
"""
import os, sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '../../../../pipeline/tools'), os.path.join(HERE, '../../dwarf-infantry/light')]
from humanoid_rig import build_armature, BONES
from bake import _pixels

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'smith-joined.blend'))
o = bpy.data.objects['DwarvenSmith']; me = o.data; n = len(me.vertices)
co = np.array([v.co for v in me.vertices]); part = np.array([d.value for d in me.attributes['part'].data]); X, Y, Z = co.T; skin = part == 0


def middle(axis, at, keep, width=.03):
    k = skin & keep & (abs(co[:, axis] - at) < width); assert k.sum() > 5, (axis, at); return (co[k].min(0) + co[k].max(0)) / 2


leg, arm = (lambda z: middle(2, z, (X > .02) & (X < .3))), (lambda x: middle(0, x, (Z > .9) & (abs(X) < .62)))
cuff, ankle, el, wr = leg(.25), leg(.17), arm(.455), arm(.600)
J = {'pelvis': (0, .005, .674), 'spine_01': (0, .008, .754), 'spine_02': (0, .016, .865), 'spine_03': (0, .030, .976), 'neck_01': (0, .045, 1.105), 'head': (0, .035, 1.170),
     'clavicle_l': (.048, .040, 1.080), 'upperarm_l': (.206, .058, 1.040), 'lowerarm_l': (.415, el[1], el[2] + .003), 'hand_l': (.610, wr[1], 1.026),
     'thigh_l': (.105, .005, .627), 'calf_l': (.150, cuff[1] - .006, .350), 'foot_l': (ankle[0], ankle[1] + .005, .105), 'ball_l': (ankle[0] + .006, -.095, .032)}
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
# colour of every vertex, read a little inside its faces
px = _pixels(bpy.data.images['smith_color']); size = px.shape[0]; rgb = np.zeros((n, 3)); cnt = np.zeros(n); uv = me.uv_layers[0].data
for p in me.polygons:
    c = np.mean([uv[l].uv for l in p.loop_indices], axis=0)
    for l in p.loop_indices:
        u = np.array(uv[l].uv) * .6 + c * .4; i = me.loops[l].vertex_index; rgb[i] += px[int(u[1] * size) % size, int(u[0] * size) % size, :3]; cnt[i] += 1
rgb /= cnt[:, None]; edges = np.array([e.vertices[:] for e in me.edges])
def around(f):
    s, c = np.zeros(n), np.zeros(n)
    for a, b in ((0, 1), (1, 0)): np.add.at(s, edges[:, a], f[edges[:, b]]); np.add.at(c, edges[:, a], 1)
    return s / np.maximum(c, 1)
# beard, braids with their rings and hair follow the head and rest on chest and back lower down
copper = (rgb[:, 0] - rgb[:, 2] > .22) & (rgb[:, 0] > .30); ring = (rgb.max(1) - rgb.min(1) < .08) & (rgb.max(1) > .42)
hair = skin & (abs(X) < .15) & (Z > .93) & ((copper & ((Y < -.05) | (Z > 1.09))) | (ring & (abs(X) < .105) & (Y < -.13) & (Z > .97)))
for _ in range(3): a = around(hair * 1.); hair = skin & (Z > .93) & (abs(X) < .16) & ((hair & (a > .3)) | (a > .7))
share = ramp(Z, .93, 1.10); W = np.where(hair[:, None], only(head=share, spine_03=1 - share), W)
W[skin & (Z > 1.19) & (abs(X) < .2)] = only(head=1.)[0]
for s, q in ((1, 'l'), (-1, 'r')):                               # arms; the wide sleeve goes with the arm down to its lower edge
    d = X * s; w = chain(d, [('spine_03', None, (.092, .185)), ('clavicle_' + q, (.092, .185), (.175, .262)), ('upperarm_' + q, (.175, .262), (.395, .450)), ('lowerarm_' + q, (.395, .450), (.590, .622)), ('hand_' + q, (.590, .622), None)])
    low = ramp(Z, .88, .985); on = (ramp(d, .100, .19) * (low + (1 - low) * ramp(d, .205, .29)))[:, None]; free = (~hair & (Z > .80))[:, None]
    W = np.where(free, W * (1 - on) + w * on, W)

# --- legs and apron -----------------------------------------------------------------------------------------------------
# From the axis of a leg the first cloth met is the trousers, what lies behind it is the apron
tree = BVHTree.FromPolygons([Vector(v) for v in co], [tuple(p.vertices) for p in me.polygons if skin[p.vertices[0]]])
brown = rgb[:, 0] - rgb[:, 2] > .055; apron = np.zeros(n, bool); low_ = skin & (Z < .735)
T, C, A = (np.array(J[k]) for k in ('thigh_l', 'calf_l', 'foot_l'))
for i in np.flatnonzero(low_ & (Z > .27)):
    s = 1 if X[i] > 0 else -1; a, b = (C, T) if Z[i] > C[2] else (A, C); t = (Z[i] - a[2]) / (b[2] - a[2]); axis = a + (b - a) * min(t, 1); c = Vector((s * axis[0], axis[1], Z[i])); d = Vector(co[i]) - c; hit = tree.ray_cast(c, d.normalized())
    behind = hit[0] and hit[3] < d.length - .006
    apron[i] = behind or (brown[i] and Y[i] < .13 and (Y[i] < -.09 or abs(X[i]) > .19))
for _ in range(2): a = around(apron * 1.); apron = low_ & (Z > .27) & ((apron & (a > .25)) | (a > .8))
legs = low_ & ~apron
for s, q in ((1, 'l'), (-1, 'r')):
    own = legs & (X * s >= 0); w = chain(-Z, [('pelvis', None, (-.70, -.56)), ('thigh_' + q, (-.70, -.56), (-.40, -.31)), ('calf_' + q, (-.40, -.31), (-.145, -.085)), ('foot_' + q, (-.145, -.085), None)])
    toe = (ramp(-Y, .055, .115) * (Z < .11))[:, None]; b = only(**{'ball_' + q: 1.}); W = np.where(own[:, None], w * (1 - toe) + b * toe, W)
r = ramp(X, -.05, .05) * ramp(Z, .52, .66) + ramp(X, -.012, .012) * (1 - ramp(Z, .52, .66)); w = (legs & (abs(X) < .05) & (Z > .45))          # the seat closes between the thighs
if w.any():
    t = ramp(-Z, -.70, -.56); W = np.where(w[:, None], only(pelvis=1 - t, thigh_l=t * r, thigh_r=t * (1 - r)), W)
t = ramp(-Z, -.72, -.50) * .95; r = ramp(X, -.13, .13)
W = np.where(apron[:, None], only(pelvis=1 - t, thigh_l=t * r, thigh_r=t * (1 - r)), W)
stiff = hair | (Z < .28)
for _ in range(4):
    m = np.stack([around(W[:, i]) for i in range(len(names))], 1); W = np.where(stiff[:, None], W, .5 * W + .5 * m)
for s, q in ((1, 'l'), (-1, 'r')): W[X * s > .620] = only(**{'hand_' + q: 1.})[0]
for k, b in ((1, 'head'), (2, 'pelvis'), (3, 'hand_r'), (4, 'hand_l')): W[part == k] = only(**{b: 1.})[0]
low = np.argsort(-W, axis=1)[:, 4:]; np.put_along_axis(W, low, 0, axis=1); W[W < .01] = 0; W /= W.sum(1, keepdims=True)
o.vertex_groups.clear()
for i, k in enumerate(names):
    g = o.vertex_groups.new(name=k)
    for v in np.flatnonzero(W[:, i]): g.add([int(v)], float(W[v, i]), 'REPLACE')
at = me.attributes.new('cloth', 'INT', 'POINT')                  # 1 beard and hair, 2 trousers and boots, 3 apron: for verify.py
for i in range(n): at.data[i].value = 1 if hair[i] else 2 if legs[i] else 3 if apron[i] else 0
o.parent = rig; mod = o.modifiers.new('Armature', 'ARMATURE'); mod.object = rig
print('hair and beard', int(hair.sum()), 'legs', int(legs.sum()), 'apron', int(apron.sum()))

bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.render.fps = 24
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'dwarven-smith.blend'), compress=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'dwarven-smith.glb'), export_format='GLB', export_animations=False)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SK_DwarvenSmith.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
                         use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
print('RIGGED', len(rig.data.bones), 'bones')
