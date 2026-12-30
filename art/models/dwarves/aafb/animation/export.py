"""One FBX (skeleton and keys) and one GLB (with the mesh) per clip (T541; from the Dragon, T510).

blender -b -P export.py -- <out dir of make_clips.py> [<unit: firebat> <FBX name: Firebat>]
"""
import json, os, sys
import bpy

args = sys.argv[sys.argv.index('--') + 1:]; out, unit, fbx = args if len(args) == 3 else (args[0], 'firebat', 'Firebat'); blend = os.path.join(out, f'{unit}-clips.blend')
for name, c in json.load(open(os.path.join(out, 'clips.json'))).items():
    bpy.ops.wm.open_mainfile(filepath=blend); rig, sc = bpy.data.objects['Armature'], bpy.context.scene
    for a in list(bpy.data.actions):
        if a.name != name: bpy.data.actions.remove(a)
    rig.animation_data.action = bpy.data.actions[name]; sc.frame_start, sc.frame_end = c['frames']; sc.render.fps = c['fps']
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, f'{name}.glb'), export_format='GLB', export_animation_mode='ACTIVE_ACTIONS', export_image_format='JPEG')
    bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); bpy.context.view_layer.objects.active = rig
    bpy.ops.export_scene.fbx(filepath=os.path.join(out, f'A_{fbx}_{name}.fbx'), use_selection=True, object_types={'ARMATURE'}, add_leaf_bones=False,
                             use_armature_deform_only=False, bake_anim=True, bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False,
                             bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0)
