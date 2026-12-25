"""Put the shared humanoid skeleton in the joined Human Peasant and weight it (T303).

blender -b --python-exit-code 1 -P rig.py -- <dir with peasant-joined.blend> <out dir> [--show]
Bones, parents and axes come from art/pipeline/skeletons/humanoid.json; the joints are his own.
Same bands as the RuneLord (T214). New here are the wide open sleeves: their lower half follows the
arm only in part, so it folds beside the chest when the arm hangs instead of going through it.
Tunic and jerkin below the belt follow both thighs, mixed over the middle; the knife goes with
the cloth it lies on. The hammer is rigid on hand_r. --show paints the groups to look at them.
"""
import os, sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '../../../../pipeline/tools'), os.path.join(HERE, '../../../dwarves/dwarf-infantry/light')]
from humanoid_rig import build_armature, BONES
from bake import _pixels

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'peasant-joined.blend'))
o = bpy.data.objects['Peasant']; me = o.data; n = len(me.vertices)
co = np.array([v.co for v in me.vertices]); part = np.array([d.value for d in me.attributes['part'].data]); X, Y, Z = co.T; skin = part == 0


def middle(axis, at, keep, width=.03):
    k = skin & keep & (abs(co[:, axis] - at) < width); assert k.sum() > 5, (axis, at); return (co[k].min(0) + co[k].max(0)) / 2


leg, arm = (lambda z: middle(2, z, (X > .02) & (X < .3))), (lambda x: middle(0, x, Z > 1.2))
knee, ankle, el, wr = leg(.47), leg(.16), arm(.475), arm(.675)
J = {'pelvis': (0, .010, .945), 'spine_01': (0, .008, 1.035), 'spine_02': (0, .006, 1.140), 'spine_03': (0, .012, 1.255), 'neck_01': (0, .034, 1.420), 'head': (0, .026, 1.495),
     'clavicle_l': (.030, .010, 1.375), 'upperarm_l': (.180, .040, 1.335), 'lowerarm_l': (.445, el[1] + .004, el[2]), 'hand_l': (.690, wr[1] - .004, wr[2]),
     'thigh_l': (.095, .008, .890), 'calf_l': (knee[0], knee[1] - .006, .475), 'foot_l': (ankle[0], ankle[1] + .006, .100), 'ball_l': (ankle[0] + .012, -.090, .030)}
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


W = chain(Z, [('pelvis', None, (.94, 1.05)), ('spine_01', (.94, 1.05), (1.05, 1.17)), ('spine_02', (1.05, 1.17), (1.17, 1.29)), ('spine_03', (1.17, 1.29), (1.390, 1.435)), ('neck_01', (1.390, 1.435), (1.44, 1.50)), ('head', (1.44, 1.50), None)])
W[skin & (Z > 1.50)] = only(head=1.)[0]
chin = skin & (Z > 1.43) & (Y < -.035) & (abs(X) < .1); W[chin] = only(head=1.)[0]
# mean colour round every vertex: blue wool, ochre trousers
px = _pixels(bpy.data.images['peasant_color']); size = px.shape[0]; rgb = np.zeros((n, 3)); cnt = np.zeros(n); uv = me.uv_layers[0].data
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
ARM_LOW, SLACK = 1.30, .62                                       # the cloth below this height is loose; how much of it stays with the chest
sleeve = skin & (Z > 1.10) & (abs(X) > .15) & (abs(X) < .445)
for s, q in ((1, 'l'), (-1, 'r')):
    d = X * s; w = chain(d, [('spine_03', None, (.085, .165)), ('clavicle_' + q, (.085, .165), (.150, .235)), ('upperarm_' + q, (.150, .235), (.415, .480)), ('lowerarm_' + q, (.415, .480), (.665, .700)), ('hand_' + q, (.665, .700), None)])
    cloth = sleeve & (d > 0) & (d < .44); w = np.where((cloth & (d > .30))[:, None], only(**{'upperarm_' + q: 1.}), w)
    slack = np.where(cloth, SLACK * ramp(-Z, -ARM_LOW, -(ARM_LOW - .13)), 0)[:, None]; w = w * (1 - slack) + only(spine_03=1.) * slack
    low = ramp(Z, 1.08, 1.22); on = (ramp(d, .085, .17) * (low + (1 - low) * ramp(d, .17, .22)))[:, None]; free = (skin & (Z > 1.0) & (Z < 1.45))[:, None]
    W = np.where(free, W * (1 - on) + w * on, W)

# --- legs and the skirt of tunic and jerkin -------------------------------------------------------------------------------
T, C, A = (np.array(J[k]) for k in ('thigh_l', 'calf_l', 'foot_l'))
ochre = rgb[:, 0] > rgb[:, 2] * 1.25; legs = skin & (Z < .60); tree = BVHTree.FromPolygons([Vector(v) for v in co], [tuple(p.vertices) for p in me.polygons if skin[p.vertices[0]]])
for i in np.flatnonzero(skin & (Z >= .60) & (Z < .86)):          # trousers inside the tunic: they look away from the axis of the leg and have cloth in front of them
    s = 1 if X[i] > 0 else -1; t = (Z[i] - C[2]) / (T[2] - C[2]); a = C + (T - C) * t; d = Vector((X[i] - s * a[0], Y[i] - a[1], 0)); r = d.length; d.normalize()
    hit = tree.ray_cast(Vector(co[i]) + d * .004, d, .16)[0]; legs[i] = np.dot(d, no[i]) > .1 and r < .15 and (hit is not None or (r < .118 and ochre[i] and Z[i] < .67))
for _ in range(2): a = around(legs * 1.); legs = skin & ((Z < .60) | ((Z < .86) & ((legs & (a > .3)) | (a > .8))))
cloth = skin & (Z < .99) & ~legs
for i in np.flatnonzero(legs & (Z > .63)):                       # nobody sees the trousers in there: thinner, so that a step does not push them through the cloth
    s = 1 if X[i] > 0 else -1; a = C + (T - C) * (Z[i] - C[2]) / (T[2] - C[2]); k = 1 - .30 * float(ramp(Z[i], .63, .72)); me.vertices[i].co = (s * a[0] + (X[i] - s * a[0]) * k, a[1] + (Y[i] - a[1]) * k, Z[i])
for s, q in ((1, 'l'), (-1, 'r')):
    own = legs & (X * s >= 0); w = chain(-Z, [('pelvis', None, (-.95, -.80)), ('thigh_' + q, (-.95, -.80), (-.53, -.42)), ('calf_' + q, (-.53, -.42), (-.155, -.085)), ('foot_' + q, (-.155, -.085), None)])
    toe = (ramp(-Y, .055, .115) * (Z < .12))[:, None]; b = only(**{'ball_' + q: 1.}); W = np.where(own[:, None], w * (1 - toe) + b * toe, W)
t = ramp(-Z, -.97, -.76) * .97; r = ramp(X, -.085, .085)
W = np.where(cloth[:, None], W * (1 - t[:, None]) + only(thigh_l=r, thigh_r=1 - r) * t[:, None], W)
stiff = legs & (Z < .3)
for _ in range(3):
    m = np.stack([around(W[:, i]) for i in range(len(names))], 1); W = np.where(stiff[:, None], W, .5 * W + .5 * m)
for s, q in ((1, 'l'), (-1, 'r')): W[X * s > .700] = only(**{'hand_' + q: 1.})[0]
W[part == 1] = only(hand_r=1.)[0]
low = np.argsort(-W, axis=1)[:, 4:]; np.put_along_axis(W, low, 0, axis=1); W[W < .01] = 0; W /= W.sum(1, keepdims=True)
o.vertex_groups.clear()
for i, k in enumerate(names):
    g = o.vertex_groups.new(name=k)
    for v in np.flatnonzero(W[:, i]): g.add([int(v)], float(W[v, i]), 'REPLACE')
at = me.attributes.new('cloth', 'INT', 'POINT')                  # 1 sleeves, 2 trousers and boots, 3 skirt: for verify.py
for i in range(n): at.data[i].value = 1 if sleeve[i] else 2 if legs[i] else 3 if cloth[i] else 0
o.parent = rig; mod = o.modifiers.new('Armature', 'ARMATURE'); mod.object = rig
print('sleeves', int(sleeve.sum()), 'legs', int(legs.sum()), 'skirt', int(cloth.sum()))
if '--show' in sys.argv:
    vc = me.color_attributes.new('groups', 'FLOAT_COLOR', 'POINT')
    for i in range(n): vc.data[i].color = (1, .1, .1, 1) if sleeve[i] else (.1, 1, .1, 1) if legs[i] else (.1, .2, 1, 1) if cloth[i] else (.6, .6, .6, 1)
    nt = me.materials[0].node_tree; a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'groups'
    nt.links.new(a.outputs[0], next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color']); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'show.blend')); sys.exit()

bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.render.fps = 24
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'peasant.blend'), compress=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'peasant.glb'), export_format='GLB', export_animations=False)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SK_Peasant.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
                         use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
print('RIGGED', len(rig.data.bones), 'bones')
