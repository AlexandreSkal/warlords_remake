"""Give the joined Titan its own skeleton and weights (T540; method of the Firebat, T527).

blender -b --factory-startup --python-exit-code 1 -P rig.py -- <dir with atdx-joined.blend> <out dir>
Its bones are in titan.py, `root` on top as in every unit. Weights of the men come from `tpose`, where each point lay in the T-pose.
Throne, poles and the king's lap are stiff on `body`; pads, helmet, hammer and shields on the bone that carries them.
"""
import os, sys
import bpy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
from titan import BONES, MEN, MIDDLE, PAIR, PARTS, pose

src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'atdx-joined.blend'))
o = bpy.data.objects['Titan']; me = o.data; co = np.array([v.co for v in me.vertices]); n = len(co)
part = np.array([d.value for d in me.attributes['part'].data]); T = np.array([d.vector for d in me.attributes['tpose'].data])

data = bpy.data.armatures.new('Armature'); rig = bpy.data.objects.new('Armature', data); bpy.context.scene.collection.objects.link(rig)
bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
for name, parent, at, axes in BONES:
    e = data.edit_bones.new(name); e.head = at; e.tail = at + axes.col[1] * .10; e.align_roll(axes.col[2])
    if parent: e.parent = data.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')

names = [b[0] for b in BONES]; W = {k: np.zeros(n) for k in names}; of = lambda k: part == PARTS.index(k); ramp = pose.ramp
def take(left, bone, share):
    """The bone gets its share of what is left; returns the rest."""
    W[bone] += left * share; return left * (1 - share)

for name in ('throne', 'pole_l', 'pole_r'): W['body'][of(name)] = 1
# Standard: the two cloths swing from the cross bar; pole, iron cone and bar ends are stiff (T559: the cone and the ends used to swing too)
cloth = of('standard') & (abs(co[:, 0]) > .145) & (abs(co[:, 0]) < .55) & (abs(co[:, 1] - .715) < .035) & (co[:, 2] < 5.25); W['banner'] += cloth; W['body'] += of('standard') & ~cloth
for s in 'lr': W[f'clavicle_{s}'][of(f'pad_{s}')] = 1
W['head'][of('helmet')] = 1; W['hand_r'][of('hammer')] = 1

# ---------------------------------------------------------------- king
x, y, z = T.T; left = of('king').astype(float); rad, high, _ = pose.in_pads(np.stack([-co[:, 1], co[:, 0], co[:, 2]], 1))
for s, k in (('l', 1), ('r', -1)):
    side, a = y * k > 0, abs(y); arm = side * ramp(a, .125, .205) * np.maximum(ramp(z, .10, .15), ramp(a, .18, .20)) * (z > .0)
    under = side * (1 - ramp(rad, .98, 1.12)) * ramp(high, -.35, -.10); arm = arm * (1 - under)                           # what lies under the pad goes with it
    fore, hand = ramp(a, .270 - .028, .270 + .028), ramp(a, .372 - .016, .372 + .016); mine = left * arm; left = left - mine
    mine = take(mine, f'hand_{s}', hand); mine = take(mine, f'lowerarm_{s}', fore); take(mine, f'upperarm_{s}', 1)
    left = take(left, f'clavicle_{s}', side * np.maximum(under, ramp(a, .075, .135) * ramp(z, .10, .20)))
left = take(left, 'head', ramp(z, .262, .300) * (abs(y) < .09)); left = take(left, 'spine_02', ramp(z, .070, .150)); left = take(left, 'spine_01', ramp(z, -.010, .050)); W['body'] += left

# ---------------------------------------------------------------- bearers
for m in MEN:
    pair = PAIR[m[0]]; W[f'{pair}_arm'][of(f'shield_{m}')] = 1; left = of(f'bearer_{m}').astype(float); mid = pose.OUT * (1 if m[1] == 'l' else -1); X = co[:, 0] - mid; Z = co[:, 2]
    arm = ramp(y, .110, .180) * np.maximum(ramp(z, .12, .165), ramp(y, .150, .17)) * (z > .0); left = take(left, f'{pair}_arm', arm)
    beard = ramp(z, .06, .27) * ramp(-abs(y), -.085, -.05) * ramp(x, .045, .07); braid = ramp(z, .12, .28) * ramp(-abs(y), -.05, -.03) * ramp(-x, .085, .11)
    left = take(left, f'head_{m}', np.maximum.reduce([ramp(z, .245, .285) * (abs(y) < .10), beard, braid]))
    legs = left * (1 - ramp(Z, .70, .92)); left = left - legs
    for s, k in (('l', 1), ('r', -1)):
        leg = legs * ramp(X * k, -.03, .03); leg = take(leg, f'{pair}_foot_{s}', 1 - ramp(Z, .14, .22)); leg = take(leg, f'{pair}_calf_{s}', 1 - ramp(Z, .38, .60)); take(leg, f'{pair}_thigh_{s}', 1)
    W[pair] += left

M = np.stack([W[k] for k in names], 1); M[M < .01] = 0; rest = np.argsort(M, 1)[:, :-4]; np.put_along_axis(M, rest, 0, 1); M /= M.sum(1, keepdims=True)
for i, k in enumerate(names):
    g = o.vertex_groups.new(name=k)
    for v in np.flatnonzero(M[:, i]): g.add([int(v)], float(M[v, i]), 'REPLACE')
o.parent = rig; o.modifiers.new('Armature', 'ARMATURE').object = rig

bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.render.fps = 24
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'atdx.blend'), compress=True); bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'atdx.glb'), export_format='GLB', export_animations=False)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SK_Titan.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
                         use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
print('RIGGED', len(data.bones), 'bones; points without weight', int((M.sum(1) < .99).sum()), {k: int((M[:, i] > .01).sum()) for i, k in enumerate(names)})
