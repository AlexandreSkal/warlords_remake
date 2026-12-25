"""Put a GLB of the Quarry in place of the solid, so that character.py draws it with the light, the cameras
and the battle of the approved pictures (T363).

    blender -b --factory-startup --python-exit-code 1 -P stand.py -- <model.glb> <model.blend>
"""
import sys

import bpy

SRC, OUT = sys.argv[-2:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
mine = bpy.data.objects.new("mine", None)
bpy.context.scene.collection.objects.link(mine)
for o in [o for o in bpy.data.objects if o.type == "MESH"]:
    o.parent = mine
bpy.ops.wm.save_as_mainfile(filepath=OUT)
