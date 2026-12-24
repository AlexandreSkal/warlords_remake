"""Put the shared humanoid skeleton in the joined Dwarf Runner and weight it (T169).

blender -b -P rig.py -- <runner-joined.blend> <out dir>
Bones, parents and axes come from art/pipeline/skeletons/humanoid.json; only the
joint positions below are the Runner's own. Beard and hair follow the head;
satchel and rope hang from the pelvis by the loop and ride on the thigh below it.
"""
import math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '../../../../pipeline/tools'), os.path.join(HERE, '../../dwarf-infantry/light')]
from humanoid_rig import build_armature, BONES
from bake import _pixels

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=src)
o = bpy.data.objects['DwarfRunner']; me = o.data
co = np.array([v.co for v in me.vertices]); n = len(co)
gear = {g.name: np.zeros(n, bool) for g in o.vertex_groups}
for v in me.vertices:
    for g in v.groups:
        if g.weight > .5: gear[o.vertex_groups[g.group].name][v.index] = True
is_gear = np.any(list(gear.values()), axis=0); skin = ~is_gear


def middle(axis, at, keep, width=.025):
    """Middle of the limb cut across one axis."""
    k = skin & keep & (abs(co[:, axis] - at) < width); assert k.sum() > 5, (axis, at)
    return (co[k].min(0) + co[k].max(0)) / 2


left = co[:, 0] > .02
leg = lambda z: middle(2, z, left & (co[:, 0] < .30))
arm = lambda x: middle(0, x, left & (co[:, 2] > .80))
torso = lambda z: middle(2, z, abs(co[:, 0]) < .26)
hip, knee, ankle = leg(.45), leg(.37), leg(.17)
elbow, wrist = arm(.43), arm(.655)
J = {
    'pelvis': (0, torso(.72)[1], .715), 'spine_01': (0, torso(.80)[1] + .01, .80), 'spine_02': (0, torso(.90)[1] + .015, .90),
    'spine_03': (0, torso(1.02)[1] + .02, 1.02), 'neck_01': (0, .070, 1.145), 'head': (0, .060, 1.205),
    'clavicle_l': (.055, .055, 1.095), 'upperarm_l': (.195, arm(.30)[1], elbow[2] + .012),
    'lowerarm_l': (.43, elbow[1] + .006, elbow[2]), 'hand_l': (.655, wrist[1], wrist[2]),
    'thigh_l': (hip[0] - .012, torso(.72)[1], .635), 'calf_l': (knee[0], knee[1] - .006, .375), 'foot_l': (ankle[0], ankle[1] + .01, .125),
}
skull = skin & (co[:, 2] > 1.27); mid = (co[skull][:, 1].min() + co[skull][:, 1].max()) / 2; print('skull', co[skull].min(0).round(3), co[skull].max(0).round(3))
toe = skin & left & (co[:, 2] < .10); J['ball_l'] = (co[toe][:, 0].mean(), co[toe][:, 1].min() + .085, .035)
print('JOINTS', {k: tuple(round(float(c), 3) for c in v) for k, v in J.items()})
rig = build_armature(J)

names = [b['name'] for b in BONES]
# The game mesh is open in places, where heat weighting fails: weight a closed copy of the body and read it back.
hull = o.copy(); hull.data = me.copy(); bpy.context.scene.collection.objects.link(hull); hull.vertex_groups.clear()
bm = bmesh.new(); bm.from_mesh(hull.data); bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.flatnonzero(is_gear)], context='VERTS'); bm.to_mesh(hull.data); bm.free()
bpy.ops.object.select_all(action='DESELECT'); hull.select_set(True); bpy.context.view_layer.objects.active = hull
hull.data.remesh_voxel_size = .012; bpy.ops.object.voxel_remesh()
rig.select_set(True); bpy.context.view_layer.objects.active = rig
rig.data.bones['root'].use_deform = False                      # nothing may stick to the ground
bpy.ops.object.parent_set(type='ARMATURE_AUTO'); rig.data.bones['root'].use_deform = True
H = np.zeros((len(hull.data.vertices), len(names)))
for v in hull.data.vertices:
    for g in v.groups:
        nm = hull.vertex_groups[g.group].name
        if nm in names: H[v.index, names.index(nm)] = g.weight
print('closed copy', len(H), 'without weight', int((H.sum(1) < 1e-4).sum()))
assert (H.sum(1) > 1e-4).mean() > .97
kd = KDTree(len(H))
for v in hull.data.vertices:
    if H[v.index].sum() > 1e-4: kd.insert(v.co, v.index)
kd.balance(); W = np.zeros((n, len(names)))
for i in range(n):
    for _, j, dist in kd.find_n(co[i], 6): W[i] += H[j] / H[j].sum() / (dist + .003)
bpy.data.objects.remove(hull)
o.parent = rig; mod = o.modifiers.new('Armature', 'ARMATURE'); mod.object = rig
B = {k: i for i, k in enumerate(names)}

# Beard and hair: grey vertices of the head region are rigid with the head
bs = next(x for x in me.materials[0].node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
px = _pixels(bs.inputs['Base Color'].links[0].from_node.image); size = px.shape[0]; hue = np.zeros((n, 3)); cnt = np.zeros(n)
uv = me.uv_layers['UVMap'].data
for p in me.polygons:
    c = np.mean([uv[l].uv for l in p.loop_indices], axis=0)
    for l in p.loop_indices:
        u = np.array(uv[l].uv) * .7 + c * .3; hue[me.loops[l].vertex_index] += px[int(u[1] * size) % size, int(u[0] * size) % size, :3]; cnt[me.loops[l].vertex_index] += 1
hue /= cnt[:, None]; grey = (hue.max(1) - hue.min(1)) < .13
zone = skin & (abs(co[:, 0]) < .19) & (co[:, 2] > 1.0)
edges = np.array([e.vertices[:] for e in me.edges])
def around(f):
    s, c = np.zeros(n), np.zeros(n)
    for a, b in ((0, 1), (1, 0)): np.add.at(s, edges[:, a], f[edges[:, b]]); np.add.at(c, edges[:, a], 1)
    return s / np.maximum(c, 1)
beard = zone & grey
for _ in range(2): beard = zone & ((beard & (around(beard * 1.) > .3)) | (around(beard * 1.) > .75))
stiff = beard | (skin & (co[:, 2] > 1.235) & (abs(co[:, 0]) < .2))
W[stiff] = 0; W[stiff, B['head']] = 1
print('beard and hair', int(beard.sum()), 'head', int(stiff.sum()))

# Gear: the loop stays on the belt, the piece below rides on the thigh, or a raised knee would swallow it
for name, side in (('gear_satchel', 'r'), ('gear_rope', 'l')):
    k = gear[name]; z = co[k, 2]; t = np.clip((.735 - z) / .05, 0, 1)
    W[k] = 0; W[k, B['pelvis']] = 1 - t; W[k, B['thigh_' + side]] = t

low = np.argsort(-W, axis=1)[:, 4:]; np.put_along_axis(W, low, 0, axis=1); W[W < .01] = 0; W /= W.sum(1, keepdims=True)
o.vertex_groups.clear()
for i, nm in enumerate(names):
    g = o.vertex_groups.new(name=nm)
    for v in np.flatnonzero(W[:, i]): g.add([int(v)], float(W[v, i]), 'REPLACE')

# The Runner fights with his fists (T172): there are no finger bones, so the hands are closed in the mesh
KNUCKLE, TOP, PALM, BAR = .700, 1.068, 1.022, .010
half = (TOP - PALM) / 2; turn = BAR + half
for v in me.vertices:
    s_ = 1 if v.co.x > 0 else -1; d = abs(v.co.x)
    if is_gear[v.index] or d < .672 or not .9 < v.co.z < 1.15: continue
    if v.co.y < .006 and d < .728 and v.co.z < 1.045:          # thumb: down and across the closed fingers
        t = min(max((d - .672) / .03, 0), 1); piv = Vector((s_ * .676, -.004, 1.018)); q = v.co - piv
        q = Matrix.Rotation(s_ * math.radians(38) * t, 3, 'Y') @ q; q = Matrix.Rotation(s_ * math.radians(58) * t, 3, 'Z') @ q
        v.co = piv + q; continue
    along = d - KNUCKLE
    if along <= 0: continue
    h = min(max(v.co.z - (PALM + half) + along * .12, -half), half); a = min(along / (turn * .80), math.radians(225))
    v.co = Vector((s_ * (KNUCKLE + (turn + h) * math.sin(a)), v.co.y, PALM - BAR + (turn + h) * math.cos(a)))
me.update()
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.context.scene.render.fps = 24
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'dwarf-runner.blend'), compress=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'dwarf-runner.glb'), export_format='GLB', export_animations=False)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SK_DwarfRunner.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
                         use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
print('RIGGED', len(rig.data.bones), 'bones')
