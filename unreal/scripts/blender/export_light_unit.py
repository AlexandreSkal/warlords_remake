"""Export a unit made by the ten art steps for Unreal: one mesh, its clips and
its three textures (T177).

blender -b --factory-startup --python-exit-code 1 -P export_light_unit.py -- <clips.blend> <unit .json> <out dir>

Centimetres with bone scale 1, or retargeted and GPU clips shrink (T126).
Writes SK_<name>.fbx (mesh and all clips) and T_<name>_{color,normal,orm}.png.
"""
import json
import os
import sys

import bpy

blend, spec, out = sys.argv[sys.argv.index('--') + 1:]
spec = json.load(open(spec))
name, out = spec['name'], os.path.abspath(out)
bpy.ops.wm.open_mainfile(filepath=blend)
os.makedirs(out, exist_ok=True)
rig = bpy.data.objects['Armature']
meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.find_armature() == rig]
assert len(meshes) == 1 and len(meshes[0].material_slots) == 1, 'one mesh with one material (art step 7)'
mesh = meshes[0]
missing = set(spec['clips']) - {a.name for a in bpy.data.actions}
assert not missing, f'clips not in the blend: {missing}'

for image in bpy.data.images:
    kind = image.name.rsplit('_', 1)[-1]
    kind = {'BC': 'color', 'N': 'normal', 'ORM': 'orm'}.get(kind, kind)
    if kind in spec['textures']:
        image.file_format = 'PNG'
        image.save(filepath=os.path.join(out, f'T_{name}_{kind}.png'))

for action in list(bpy.data.actions):
    if action.name not in spec['clips']:
        bpy.data.actions.remove(action)
rig.animation_data.action = None
for bone in rig.pose.bones:
    bone.matrix_basis.identity()
bpy.context.scene.unit_settings.scale_length = 0.01
rig.scale = (100, 100, 100)
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
for o in (rig, mesh):
    o.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
for action in bpy.data.actions:
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    if fc.data_path.endswith('.location'):
                        for k in fc.keyframe_points:
                            for v in (k.co, k.handle_left, k.handle_right):
                                v[1] *= 100
                        fc.update()
rig.animation_data.action = bpy.data.actions[spec['idle']]
rig.animation_data.action_slot = rig.animation_data.action.slots[0]
heights = [(mesh.matrix_world @ v.co).z for v in mesh.data.vertices]
bpy.ops.export_scene.fbx(
    filepath=os.path.join(out, f'SK_{name}.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'},
    apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', add_leaf_bones=False, bake_anim=True,
    bake_anim_use_all_actions=True, bake_anim_use_nla_strips=False, bake_anim_force_startend_keying=True,
    bake_anim_simplify_factor=0.0, path_mode='STRIP', mesh_smooth_type='FACE')
print('EXPORT', json.dumps({'height': round(max(heights) - min(heights), 1), 'triangles': sum(len(p.vertices) - 2 for p in mesh.data.polygons),
                            'bones': len(rig.data.bones), 'clips': {a.name: [round(x) for x in a.frame_range] for a in bpy.data.actions}}))
