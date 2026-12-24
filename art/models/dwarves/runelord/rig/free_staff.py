"""Give the staff of the rigged RuneLord a bone of its own, so that it can fly off as in WBC2 (T218).

blender -b --python-exit-code 1 -P free_staff.py -- <dir with runelord.blend and grip.json of rig.py> <out dir>
Adds `weapon_r` under `hand_r`, where the hand closes: +Y to the head of the staff, +Z to its rune.
Left alone it follows the hand, so clips without this bone still fit. The 23 shared bones do not change.
"""
import json, os, shutil, sys
import bpy
from mathutils import Vector

src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'runelord.blend')); g = json.load(open(os.path.join(src, 'grip.json')))['staff']
rig, o = bpy.data.objects['Armature'], bpy.data.objects['RuneLord']
bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
e = rig.data.edit_bones.new('weapon_r'); e.head = Vector(g['at']); e.tail = e.head + Vector(g['up']) * .08; e.align_roll(Vector(g['front'])); e.parent = rig.data.edit_bones['hand_r']; e.use_connect = False
bpy.ops.object.mode_set(mode='OBJECT')
staff = [i for i, d in enumerate(o.data.attributes['part'].data) if d.value == 1]
o.vertex_groups['hand_r'].remove(staff); o.vertex_groups.new(name='weapon_r').add(staff, 1., 'REPLACE')
if os.path.abspath(src) != os.path.abspath(out): shutil.copy(os.path.join(src, 'grip.json'), out)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'runelord.blend'), compress=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'runelord.glb'), export_format='GLB', export_animations=False)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SK_RuneLord.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
                         use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
print('FREED', len(staff), 'vertices,', len(rig.data.bones), 'bones')
