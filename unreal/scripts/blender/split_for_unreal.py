"""Split a multi-object FBX into one Unreal-ready FBX per mesh.

  blender -b --python split_for_unreal.py -- in.fbx out_dir

Keeps LOD0 (or LOD-less) meshes only, moves each to the origin (Poly Haven
puts each object's origin at its base), converts metres to centimetres
(scene unit 0.01, mesh scaled x100, transforms applied) and writes
<out_dir>/<object name without _LOD0>.fbx with material slots but no
textures: the Unreal side builds its own materials.
"""
import os
import sys

import bpy

src, out_dir = sys.argv[sys.argv.index("--") + 1:][:2]
os.makedirs(out_dir, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=src)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 0.01

meshes = [o for o in bpy.data.objects if o.type == "MESH"
          and ("_LOD" not in o.name or o.name.endswith("_LOD0"))]
for o in bpy.data.objects:
    if o not in meshes:
        bpy.data.objects.remove(o, do_unlink=True)

for o in meshes:
    name = o.name.replace("_LOD0", "")
    for other in meshes:
        other.hide_set(other is not o)
        other.select_set(other is o)
    bpy.context.view_layer.objects.active = o
    o.location = (0, 0, 0)
    o.scale = (100, 100, 100)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    z = min(v.co.z for v in o.data.vertices)
    path = os.path.join(out_dir, f"{name}.fbx")
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_NONE", axis_forward="-Y", axis_up="Z",
                             mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False,
                             path_mode="STRIP")
    d = o.dimensions
    print(f"split {name}: {len(o.data.polygons)} faces, {d.x:.0f} x {d.y:.0f} x {d.z:.0f} cm, base z {z:.0f}")
