"""Give the joined Eagle its own skeleton and weights (T351).

blender -b --factory-startup --python-exit-code 1 -P rig.py -- <dir with eagle-joined.blend> <out dir>
A bird has no arms to put in the humanoid skeleton; its bones are in bird.py, `root` on top as in every unit.
Wing roots stay on the chest inside the body, so a beat opens no gap. The tail opens as a fan over its three bones.
"""
import os, sys
import bpy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
from bird import BONES, LEG, PARTS

src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'eagle-joined.blend'))
o = bpy.data.objects['Eagle']; me = o.data; co = np.array([v.co for v in me.vertices]); n = len(co); X, Y, Z = co.T; part = np.array([d.value for d in me.attributes['part'].data])

data = bpy.data.armatures.new('Armature'); rig = bpy.data.objects.new('Armature', data); bpy.context.scene.collection.objects.link(rig)
bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
for name, parent, at, axes in BONES:
    e = data.edit_bones.new(name); e.head = at; e.tail = at + axes.col[1] * .08; e.align_roll(axes.col[2])
    if parent: e.parent = data.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')

names = [b[0] for b in BONES]; W = {k: np.zeros(n) for k in names}
def ramp(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def chain(who, along, first, keys, share=1.):
    """keys: (bone, from, to): the weight moves on to this bone between the two places."""
    left = np.where(who, share, 0.); rest = first
    for bone, a, b in keys: t = ramp(along, a, b); W[rest][:] += left * (1 - t); left = left * t; rest = bone
    W[rest][:] += left
skin = part == 0; legs = np.zeros(n)
for s, k in (('l', 1), ('r', -1)):
    x0, y0, _ = LEG[0][1]; near = 1 - ramp(np.hypot(X * k - x0, Y - y0), .046, .066)               # the thigh, not the belly between and before the legs
    amount = np.where(skin & (X * k > 0), np.where(Z < .165, 1, ramp(-Z, -.31, -.20) * near), 0); legs += amount
    chain(skin, -Z, f'thigh_{s}', [(f'calf_{s}', -.18, -.14), (f'foot_{s}', -.085, -.045)], amount)
    toe = W[f'foot_{s}'] * ramp(-Y, -.045, -.015); W[f'foot_{s}'] -= toe; W[f'ball_{s}'] += toe    # the three front toes
    chain(part == PARTS.index(f'wing_{s}'), X * k, 'spine_01', [(f'wing_{s}_01', .055, .115), (f'wing_{s}_02', .25, .41), (f'wing_{s}_03', .49, .67), (f'wing_{s}_04', .86, 1.06)])
chain(skin, -Y, 'pelvis', [('spine_01', -.14, -.02), ('neck_01', .09, .17), ('head', .18, .235)], 1 - legs)
tail = part == PARTS.index('tail'); fan = np.clip(np.arctan2(X, Y - .18) / np.arctan2(X, Y - .18)[tail].max(), -1, 1) * ramp(Y, .25, .33)
for k, w in (('tail', 1 - abs(fan)), ('tail_l', np.maximum(fan, 0)), ('tail_r', np.maximum(-fan, 0))): W[k] += np.where(tail, w, 0)
M = np.stack([W[k] for k in names], 1); M[M < .01] = 0; M /= M.sum(1, keepdims=True)
for i, k in enumerate(names):
    g = o.vertex_groups.new(name=k)
    for v in np.flatnonzero(M[:, i]): g.add([int(v)], float(M[v, i]), 'REPLACE')
o.parent = rig; o.modifiers.new('Armature', 'ARMATURE').object = rig

bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.render.fps = 24
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'eagle.blend'), compress=True); bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'eagle.glb'), export_format='GLB', export_animations=False)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SK_Eagle.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
                         use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
print('RIGGED', len(data.bones), 'bones')
