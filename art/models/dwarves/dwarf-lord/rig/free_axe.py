"""Give the poleaxe of the rigged Dwarf Lord a bone of its own, so that it can slide in his hands and fall from them as in WBC2 (T219).

blender -b --python-exit-code 1 -P free_axe.py -- <dir with dwarf-lord.blend and grip.json of rig.py> <out dir>
Adds `weapon_r` under `hand_r`, where the hand closes: +Y to the axe head, +Z to one blade (the
convention of the RuneLord's staff, T218). Left alone it follows the hand, so clips without this
bone still fit. The 23 shared bones do not change.
"""
import json, os, shutil, sys
import bpy
from mathutils import Vector

src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'dwarf-lord.blend')); g = json.load(open(os.path.join(src, 'grip.json')))['axe']
rig, o = bpy.data.objects['Armature'], bpy.data.objects['DwarfLord']
bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
e = rig.data.edit_bones.new('weapon_r'); e.head = Vector(g['at']); e.tail = e.head + Vector(g['front']) * .08; e.align_roll(Vector(g['edge'])); e.parent = rig.data.edit_bones['hand_r']; e.use_connect = False
bpy.ops.object.mode_set(mode='OBJECT')
axe = [i for i, d in enumerate(o.data.attributes['part'].data) if d.value == 2]
o.vertex_groups['hand_r'].remove(axe); o.vertex_groups.new(name='weapon_r').add(axe, 1., 'REPLACE')
if os.path.abspath(src) != os.path.abspath(out): shutil.copy(os.path.join(src, 'grip.json'), out)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'dwarf-lord.blend'), compress=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'dwarf-lord.glb'), export_format='GLB', export_animations=False, export_tangents=True)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SK_DwarfLord.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
                         use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
print('FREED', len(axe), 'vertices,', len(rig.data.bones), 'bones')
