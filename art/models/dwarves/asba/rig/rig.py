"""Give the joined Battering Ram its own skeleton and weights (T426, from the Ballista, T314).

blender -b --factory-startup --python-exit-code 1 -P rig.py -- <dir with asba-joined.blend> <out dir>
A machine cannot use the humanoid skeleton; its bones are in machine.py, `root` on top as in every unit.
Nothing bends: each loose piece is stiff on one bone (`bone_of`).
"""
import collections, os, sys
import bpy
import numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
from machine import BONES, PARTS, SCALE, bone_of

src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'asba-joined.blend'))
o = bpy.data.objects['BatteringRam']; me = o.data; n = len(me.vertices); part = [d.value for d in me.attributes['part'].data]

data = bpy.data.armatures.new('Armature'); rig = bpy.data.objects.new('Armature', data); bpy.context.scene.collection.objects.link(rig)
bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
for name, parent, at in BONES:
    e = data.edit_bones.new(name); e.head = at; e.tail = at + Vector((0, .15, 0)); e.align_roll(Vector((0, 0, 1)))
    if parent: e.parent = data.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')

near = [[] for _ in range(n)]; seen = set(); of = collections.defaultdict(list); pieces = collections.Counter()
for e in me.edges: a, b = e.vertices; near[a].append(b); near[b].append(a)
for i in range(n):
    if i in seen: continue
    piece = [i]; seen.add(i)
    for j in piece:
        for k in near[j]:
            if k not in seen: seen.add(k); piece.append(k)
    c = np.array([me.vertices[j].co for j in piece]) / SCALE; bone = bone_of(PARTS[part[i]], Vector((c.min(0) + c.max(0)) / 2)); of[bone] += piece; pieces[bone] += 1
for name, *_ in BONES:
    g = o.vertex_groups.new(name=name)
    if of[name]: g.add(of[name], 1, 'REPLACE')
o.parent = rig; o.modifiers.new('Armature', 'ARMATURE').object = rig

bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.render.fps = 24
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'asba.blend'), compress=True); bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'asba.glb'), export_format='GLB', export_animations=False)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SK_BatteringRam.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
                         use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
print('RIGGED', len(data.bones), 'bones; loose pieces', dict(pieces))
