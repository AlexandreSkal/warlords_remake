"""The light Citadel or a stage on grass from the game camera, with Dwarven Smiths for the size (T318).

    blender -b --factory-startup --python-exit-code 1 -P pictures.py -- <model.glb> <dir with ground_*.jpg> <dir of the Smith's clips> <out.png> <light|stage-1|stage-2>

The Smiths are the approved unit in its own clips; they have no clip of building work yet.
"""
import glob
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import render

GLB, GROUND, CLIPS, OUT, NAME = sys.argv[sys.argv.index("--") + 1:][:5]
bpy.ops.wm.read_factory_settings(use_empty=True)
s, cam = render.stage(1920, 1080, GROUND, reach=14.0)
bpy.ops.import_scene.gltf(filepath=GLB)
# x, y, turn (0 looks at the camera), clip, frame
MEN = {"light": [(-1.5, -14.5, 10, "Idle", 5), (1.2, -15.8, -30, "Walk", 9), (4.6, -13.8, 40, "Idle", 20), (-6.0, -14.2, -20, "Attack", 14)],
       "stage-1": [(-2.0, -8.4, 60, "Attack", 10), (-4.7, -14.6, 180, "Attack", 16), (5.2, -14.4, 180, "Attack", 6), (-9.2, -13.4, 60, "Walk", 9), (0.2, -14.6, 0, "Walk", 3), (-3.3, -5.0, 180, "Idle", 20), (-6.6, -5.0, 180, "Attack", 12)],
       "stage-2": [(-2.0, -8.4, 60, "Attack", 10), (-4.7, -14.6, 180, "Attack", 16), (5.2, -14.4, 180, "Attack", 6), (-9.2, -13.4, 60, "Walk", 9), (0.2, -14.6, 0, "Walk", 3), (-6.6, -5.2, 160, "Attack", 12), (0.6, -7.2, 200, "Idle", 20)]}[NAME]
for x, y, turn, clip, frame in MEN:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=glob.glob(f"{CLIPS}/{clip.lower()}/v*/{clip}.glb")[-1])
    new = [o for o in bpy.data.objects if o not in before]
    s.frame_set(frame)
    deps = bpy.context.evaluated_depsgraph_get()
    root = bpy.data.objects.new("man", None)
    s.collection.objects.link(root)
    for o in new:  # Keep the pose of this frame: the clips do not run together.
        if o.type == "MESH" and not o.name.startswith("Icosphere"):
            m = bpy.data.meshes.new_from_object(o.evaluated_get(deps), depsgraph=deps)
            c = bpy.data.objects.new("man part", m)
            s.collection.objects.link(c)
            c.matrix_world = o.matrix_world
            c.parent = root
    for o in new:
        bpy.data.objects.remove(o)
    root.location, root.rotation_euler.z = (x, y, 0), math.radians(turn)
render.day()
cam.data.angle = math.radians(54)
render.look(cam, (0, -2.6, 1.0), 0, 38, 46)
render.shot(OUT)
