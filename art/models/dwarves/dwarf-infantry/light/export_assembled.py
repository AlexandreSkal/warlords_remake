"""Key the ready stance as the action `Ready` and write a still GLB of it for the Hub (T168).

blender -b dwarf-infantry-t1.blend -P export_assembled.py -- <out.glb>
"""
import os, sys
import bpy
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../../../pipeline/tools')]
import poses
from humanoid_rig import BONES
rig = bpy.data.objects['Armature']; body = next(o for o in bpy.data.objects if o.type == 'MESH')
act = bpy.data.actions.get('Ready') or bpy.data.actions.new('Ready'); act.use_fake_user = True
rig.animation_data_create(); rig.animation_data.action = act; poses.apply(rig, poses.READY, BONES, frame=1)
bpy.context.scene.frame_start = bpy.context.scene.frame_end = 1; bpy.context.scene.frame_set(1); bpy.ops.wm.save_mainfile(compress=True)
bpy.ops.object.select_all(action='DESELECT'); body.select_set(True); bpy.context.view_layer.objects.active = body
bpy.ops.object.modifier_apply(modifier='Armature'); body.parent = None
bpy.ops.export_scene.gltf(filepath=sys.argv[sys.argv.index('--') + 1], use_selection=True, export_format='GLB', export_animations=False, export_skins=False, export_tangents=True)
