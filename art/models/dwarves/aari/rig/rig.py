"""Give the joined Griffon its own skeleton and weights (T507).

blender -b --factory-startup --python-exit-code 1 -P rig.py -- <dir with griffon-joined.blend> <out dir>
Four legs and two wings do not fit the humanoid skeleton; the bones are in griffon.py, `root` on top as in every unit.
Wing roots stay on the chest inside the body, so a beat opens no gap. The ankle bands stay stiff on the leg above the paw.
"""
import os, sys
import bpy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
from griffon import BONES, FRONT, HIND, MOUTH, PARTS

src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'griffon-joined.blend'))
o = bpy.data.objects['Griffon']; me = o.data; co = np.array([v.co for v in me.vertices]); n = len(co); X, Y, Z = co.T
part, lip = (np.array([d.value for d in me.attributes[k].data]) for k in ('part', 'jaw'))

data = bpy.data.armatures.new('Armature'); rig = bpy.data.objects.new('Armature', data); bpy.context.scene.collection.objects.link(rig)
bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
for name, parent, at, axes in BONES:
    e = data.edit_bones.new(name); e.head = at; e.tail = at + axes.col[1] * .1; e.align_roll(axes.col[2])
    if parent: e.parent = data.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')

names = [b[0] for b in BONES]; W = {k: np.zeros(n) for k in names}
def ramp(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def chain(share, first, keys):
    """keys: (bone, how far along, from, to): the weight moves on to this bone between the two places."""
    left = share.astype(float); rest = first
    for bone, along, a, b in keys: t = ramp(along, a, b); W[rest] += left * (1 - t); left = left * t; rest = bone
    W[rest] += left
def past(at, way): way = np.array(way) / np.linalg.norm(way); return (Y - at[0]) * way[0] + (Z - at[1]) * way[1]      # metres beyond a joint, seen from the side
skin = part == 0
tail = np.where(skin, ramp(Y, .90, .98) * (abs(X) < .085) * np.where(Z < .62, Y > .93, 1), 0)
chain(tail, 'tail_01', [('tail_02', -Z, -.79, -.65), ('tail_03', -Z, -.51, -.37)])
legs = np.zeros(n)
for s, k in (('l', 1), ('r', -1)):
    side = skin & (X * k > 0)
    fore = side & (Y < -.05) & (Y > -.8); y0 = FRONT[0][1][1]                                       # low: the whole leg; higher: the shoulder, not the mane before it or the belly behind
    amount = np.where(fore, np.where(Z < .52, 1, ramp(-Z, -.95, -.62) * (1 - ramp(abs(Y - y0), .13, .27)) * ramp(X * k, .04, .15)), 0)
    amount *= np.where(Z > .44, np.where(Y < -.60, ramp(X * k, .09, .14), ramp(X * k, .02, .08)), 1); legs += amount      # the tip of the mane hangs between the legs
    chain(amount, f'upperarm_{s}', [(f'lowerarm_{s}', -Z, -.62, -.46), (f'hand_{s}', -Z, -.135, -.075)])
    rear = side & (Y > .3); y0 = HIND[0][1][1]
    amount = np.where(rear, np.where(Z < .58, 1, ramp(-Z, -1.02, -.66) * (1 - ramp(y0 - Y, .10, .30)) * ramp(X * k, .02, .13)), 0) * (1 - tail); legs += amount
    chain(amount, f'thigh_{s}', [(f'calf_{s}', past((.60, .64), (.18, -.98)), -.09, .09), (f'foot_{s}', past((.85, .42), (.34, -.94)), -.06, .06), (f'ball_{s}', -Z, -.125, -.07)])
    chain(part == PARTS.index(f'wing_{s}'), 'spine_02', [(f'wing_{s}_01', X * k, .12, .24), (f'wing_{s}_02', X * k, .50, .74), (f'wing_{s}_03', X * k, .97, 1.21), (f'wing_{s}_04', X * k, 1.28, 1.46)])
trunk = np.where(skin, 1 - legs - tail, 0); low = np.interp(Y, *zip(*((y, z) for y, z in MOUTH)))      # the mouth line
beak = np.where(lip == 1, 1, (Z < low - .003) * ramp(-Y, .865, .93)) * (skin & (Y < -.86) & (Z > 1.1) & ~((Y < -1.0725) | ((Y < -1.0717) & (lip == 0))))
chain(trunk * (1 - beak), 'pelvis', [('spine_01', -Y, -.45, -.05), ('spine_02', -Y, -.05, .25), ('neck_01', past((-.42, 1.08), (-.86, .51)), -.13, .15), ('head', past((-.76, 1.25), (-.95, .31)), -.08, .05)])
W['jaw'] += trunk * beak
M = np.stack([W[k] for k in names], 1); M[M < .01] = 0
E = np.array([e.vertices[:] for e in me.edges]); a, b = E.T; near = np.maximum(np.bincount(np.r_[a, b], minlength=n), 1)[:, None]
soft = (skin * ramp(Z, .40, .56) * (1 - ramp(Z, .95, 1.05)) * ramp(Y, -.80, -.70) * (1 - ramp(Y, .85, .92)) * .6)[:, None]      # crotch, belly and armpits: share with the neighbours
for _ in range(8):
    mean = np.zeros_like(M); np.add.at(mean, a, M[b]); np.add.at(mean, b, M[a]); M = M * (1 - soft) + mean / near * soft
M[M < .01] = 0; top = np.argsort(-M, 1)[:, 4:]; np.put_along_axis(M, top, 0, 1); M /= M.sum(1, keepdims=True)            # the engine takes four bones a point
for i, k in enumerate(names):
    g = o.vertex_groups.new(name=k)
    for v in np.flatnonzero(M[:, i]): g.add([int(v)], float(M[v, i]), 'REPLACE')
o.parent = rig; o.modifiers.new('Armature', 'ARMATURE').object = rig

bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.render.fps = 24
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'griffon.blend'), compress=True); bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'griffon.glb'), export_format='GLB', export_animations=False)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SK_Griffon.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
                         use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
print('RIGGED', len(data.bones), 'bones')
