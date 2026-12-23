"""Export a static GLB of a gear-tier model in one pose (T133).

blender -b dwarf-infantry.blend -P export_tier_glb.py -- out.glb --armor 1 --weapon 1 [--action Idle --frame 1]

Uses apply_tier.py next to the .blend to pick the gear, poses the rig on the
given action frame, and exports the visible meshes with the pose baked in
(no rig, no animation, JPEG textures). For the Hub's 3D view.
"""
import argparse, os, sys
import bpy

argv = sys.argv[sys.argv.index('--') + 1:]
parser = argparse.ArgumentParser()
parser.add_argument('out')
parser.add_argument('--armor', type=int, default=1)
parser.add_argument('--weapon', type=int, default=1)
parser.add_argument('--action', default='Idle')
parser.add_argument('--frame', type=int, default=1)
args = parser.parse_args(argv)

sys.path.insert(0, os.path.dirname(bpy.data.filepath))
import apply_tier  # noqa: E402

chosen = apply_tier.apply({'armor': args.armor, 'weapon': args.weapon})
scene = bpy.context.scene
rig = next(o for o in scene.objects if o.type == 'ARMATURE')
rig.animation_data_create().action = bpy.data.actions[args.action]
scene.frame_set(args.frame)
bpy.context.view_layer.update()
meshes = [obj for obj in scene.objects if obj.type == 'MESH' and obj.visible_get()]
# Gear follows bones through socket empties; the exporter drops parents that
# are not exported, so bake each piece's posed world matrix first. The body
# keeps its armature modifier, which export_apply bakes in the same pose.
for obj in meshes:
    if obj.parent is not None and obj.parent.type != 'ARMATURE':
        world = obj.matrix_world.copy()
        obj.parent = None
        obj.matrix_world = world
bpy.ops.object.select_all(action='DESELECT')
for obj in meshes:
    obj.select_set(True)
bpy.ops.export_scene.gltf(filepath=args.out, use_selection=True, export_apply=True, export_skins=False,
                          export_animations=False, export_image_format='JPEG')
print('EXPORTED', args.out, sorted(chosen.values()))
