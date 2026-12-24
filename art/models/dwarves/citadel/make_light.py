"""The finished Citadel for the game (T183).

    blender -b -P make_light.py -- <dir with the baked pictures> <out dir>

Writes citadel-light.glb, citadel-light.blend and light-*.png.
"""
import json, os, sys
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render, shape

tex, out = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
o = shape.to_object(shape.finished(), "Citadel", bpy); o.data.materials.append(render.material(tex))
o.data.calc_loop_triangles(); tris = len(o.data.loop_triangles)
o.select_set(True); bpy.context.view_layer.objects.active = o
bpy.ops.export_scene.gltf(filepath=os.path.join(out, "citadel-light.glb"), use_selection=True, export_format="GLB", export_tangents=True, export_image_format="JPEG", export_image_quality=92)
s, cam = render.stage(960, 720)
for name, target, az, pitch, across in (("game", (0, 0, 2), 0, 38, 24), ("back", (0, 0, 2), 180, 38, 24), ("door", (0, -4, 2.2), 12, 14, 11), ("join", (4, -2, 3.2), 42, 28, 12)):
    render.look(cam, target, az, pitch, across); render.shot(os.path.join(out, f"light-{name}.png"))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "citadel-light.blend"), compress=True)
print("STATS " + json.dumps({"triangles": tris, "size": [round(x, 2) for x in o.dimensions]}))
