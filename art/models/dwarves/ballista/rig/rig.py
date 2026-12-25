"""Give the joined Ballista its own skeleton and weights (T314).

blender -b --factory-startup --python-exit-code 1 -P rig.py -- <dir with ballista-joined.blend> <out dir>
A machine cannot use the humanoid skeleton; its bones are in machine.py, `root` on top as in every unit.
Every part is stiff on its own bone. Only the limbs of the bow bend, over three bones a side; the string
hangs between the tips of the limbs and the bone `string`, so it stays straight and follows both.
"""
import os, sys
import bpy
import numpy as np
from mathutils import Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
from machine import BONES, PARTS, SCALE

src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'ballista-joined.blend'))
o = bpy.data.objects['Ballista']; me = o.data; n = len(me.vertices); co = np.array([v.co for v in me.vertices]) / SCALE; part = np.array([d.value for d in me.attributes['part'].data])

data = bpy.data.armatures.new('Armature'); rig = bpy.data.objects.new('Armature', data); bpy.context.scene.collection.objects.link(rig)
bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
for name, parent, at, axes in BONES:
    e = data.edit_bones.new(name); e.head = at; e.tail = at + axes.col[1] * .15; e.align_roll(axes.col[2])
    if parent: e.parent = data.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')

names = [b[0] for b in BONES]; ix = {k: i for i, k in enumerate(names)}; W = np.zeros((n, len(names)))
for i, k in enumerate(PARTS):
    if k != 'bow': W[part == i, ix[k]] = 1
# the string is the shell of the bow that reaches the lock
near = [[] for _ in range(n)]
for e in me.edges: a, b = e.vertices; near[a].append(b); near[b].append(a)
bow = np.flatnonzero(part == PARTS.index('bow')); todo = [int(bow[co[bow, 1].argmax()])]; string = set(todo)
while todo:
    for j in near[todo.pop()]:
        if j not in string: string.add(j); todo.append(j)
def ramp(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
for i in bow:
    x, y, z = co[i]; s = 'l' if x > 0 else 'r'; x = abs(x)
    if i in string: W[i, ix['string'] if y > 0 else ix[f'bow_{s}_03']] = 1; continue
    a, b, c = ramp(x, .08, .20), ramp(x, .54, .74), ramp(x, .90, 1.06)                       # the cord of the bindings, up to .54, stays in one piece
    for k, w in (('stock', 1 - a), (f'bow_{s}_01', a * (1 - b)), (f'bow_{s}_02', b * (1 - c)), (f'bow_{s}_03', b * c)): W[i, ix[k]] = w
W[W < .01] = 0; W /= W.sum(1, keepdims=True)
for i, k in enumerate(names):
    g = o.vertex_groups.new(name=k)
    for v in np.flatnonzero(W[:, i]): g.add([int(v)], float(W[v, i]), 'REPLACE')
at = me.attributes.new('cord', 'INT', 'POINT')                                                # for verify.py; a group is called string already
for i in string: at.data[i].value = 1
o.parent = rig; o.modifiers.new('Armature', 'ARMATURE').object = rig

bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.render.fps = 24
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'ballista.blend'), compress=True); bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'ballista.glb'), export_format='GLB', export_animations=False)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SK_Ballista.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
                         use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
print('RIGGED', len(data.bones), 'bones; string', len(string), 'points')
