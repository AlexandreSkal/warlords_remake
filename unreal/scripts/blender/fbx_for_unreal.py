"""Re-export a rigged FBX for Unreal: apply transforms, set height, clean units.

Usage: blender -b --python fbx_for_unreal.py -- <in.fbx> <out.fbx> [height_m]

Tripo FBX files import into Unreal with a 0.01 bone scale that retargeted
animations drop (the mesh shrinks 100x). Re-exporting in centimetres (scene
unit scale 0.01, transforms applied, no FBX scale) gives a skeleton whose
bones have scale 1.
"""
import sys
import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
src, dst = args[0], args[1]
height = float(args[2]) if len(args) > 2 else None

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=src)
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
meshes = [o for o in bpy.data.objects if o.type == "MESH"]

def mesh_height():
    zs = [(o.matrix_world @ Vector(c)).z for o in meshes for c in o.bound_box]
    return max(zs) - min(zs)

h0 = mesh_height()
if height:
    k = height / h0
    arm.scale = (arm.scale[0] * k, arm.scale[1] * k, arm.scale[2] * k)
    bpy.context.view_layer.update()

# Work in centimetres: Unreal reads 1 unit = 1 cm with no scale on the
# armature, so every bone is stored in cm with scale 1.
bpy.context.scene.unit_settings.scale_length = 0.01
arm.scale = (arm.scale[0] * 100, arm.scale[1] * 100, arm.scale[2] * 100)
bpy.context.view_layer.update()
bpy.ops.object.select_all(action="SELECT")
bpy.context.view_layer.objects.active = arm
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
print(f"INFO height {h0:.3f} m -> {mesh_height():.1f} cm")
print(f"INFO actions {[a.name for a in bpy.data.actions]}")

bpy.ops.export_scene.fbx(
    filepath=dst,
    use_selection=False,
    apply_unit_scale=True,
    apply_scale_options="FBX_SCALE_NONE",
    add_leaf_bones=False,
    bake_anim=True,
    bake_anim_use_all_actions=True,
    bake_anim_use_nla_strips=False,
    path_mode="COPY",
    embed_textures=True,
    mesh_smooth_type="FACE",
)
print(f"INFO wrote {dst}")
