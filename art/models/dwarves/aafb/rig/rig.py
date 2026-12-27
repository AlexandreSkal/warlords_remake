"""Give the joined Firebat its own skeleton and weights (T527; method of the Dragon, T506).

blender -b --factory-startup --python-exit-code 1 -P rig.py -- <dir with aafb-joined.blend> <out dir>
Its bones are in firebat.py, `root` on top as in every unit. A wing follows its arm from shoulder to tip; the skin behind
the arm also follows the finger, the more the nearer it is. The wing roots stay on the trunk inside the body.
"""
import os, sys
import bpy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
from firebat import ARM, BONES, EAR, FINGER, HINGE, PARTS, first

src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'aafb-joined.blend'))
o = bpy.data.objects['Firebat']; me = o.data; co = np.array([v.co for v in me.vertices]); n = len(co)
part, below = (np.array([d.value for d in me.attributes[k].data]) for k in ('part', 'jaw')); co = first(co, part > 0); X, Y, Z = co.T      # weights are set on the first shape

data = bpy.data.armatures.new('Armature'); rig = bpy.data.objects.new('Armature', data); bpy.context.scene.collection.objects.link(rig)
bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
for name, parent, at, axes in BONES:
    e = data.edit_bones.new(name); e.head = at; e.tail = at + axes.col[1] * .07; e.align_roll(axes.col[2])
    if parent: e.parent = data.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')

names = [b[0] for b in BONES]; W = {k: np.zeros(n) for k in names}
def ramp(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def chain(share, along, first, keys):
    """keys: (bone, from, to): the weight moves on to this bone between the two places."""
    left = share.copy(); rest = first
    for bone, a, b in keys: t = ramp(along, a, b); W[rest] += left * (1 - t); left = left * t; rest = bone
    W[rest] += left
def trunk(share): chain(share, -Y, 'pelvis', [('spine_01', -.10, .10), ('neck_01', .19, .28), ('head', .30, .36)])

skin = part == 0; ears = np.zeros(n); root, tip = map(np.array, EAR); way = (tip - root) / np.linalg.norm(tip - root)
for s, k in (('l', 1), ('r', -1)):
    p = co * (k, 1, 1); ear = np.where(skin & (p[:, 0] > .04) & (Y < -.29) & (Z > .20), ramp((p - root) @ way, -.01, .05), 0); W[f'ear_{s}'] += ear; ears += ear
    wing = part == PARTS.index(f'wing_{s}'); x, y, _ = p.T; behind = y - np.interp(x, *zip(*[(q[0], q[1]) for q in ARM]))
    # The arm turns at the shoulder. The skin beside the body gives way more slowly the further back it is, or it would tear out of the body.
    free = np.where(wing, ramp(x, .15 + .05 * ramp(behind, .02, .08), .25 + .09 * ramp(behind, .02, .14)), 0)
    held = free * ramp(behind, .03, .22) * (1 - ramp(abs(x - FINGER[0]), .03, .26)); W[f'wing_{s}_05'] += held
    claw = (behind < -.02) & (abs(x - ARM[2][0]) < .08); along = np.where(claw, ARM[2][0] + .09, x)              # the claw stays stiff, on the hand
    chain(free - held, along, f'wing_{s}_01', [(f'wing_{s}_02', .32, .48), (f'wing_{s}_03', .60, .73), (f'wing_{s}_04', .88, 1.12)]); trunk(np.where(wing, 1 - free, 0))
trunk(np.where(skin, 1 - ears, 0))
jaw = below * (1 - ramp(Y, HINGE[1] - .015, HINGE[1])); W['jaw'] += W['head'] * jaw; W['head'] *= 1 - jaw
M = np.stack([W[k] for k in names], 1); M[M < .01] = 0; rest = np.argsort(M, 1)[:, :-4]; np.put_along_axis(M, rest, 0, 1); M /= M.sum(1, keepdims=True)
for i, k in enumerate(names):
    g = o.vertex_groups.new(name=k)
    for v in np.flatnonzero(M[:, i]): g.add([int(v)], float(M[v, i]), 'REPLACE')
o.parent = rig; o.modifiers.new('Armature', 'ARMATURE').object = rig

bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.render.fps = 24
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'aafb.blend'), compress=True); bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'aafb.glb'), export_format='GLB', export_animations=False)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SK_Firebat.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
                         use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
print('RIGGED', len(data.bones), 'bones; points without weight', int((M.sum(1) < .99).sum()))
