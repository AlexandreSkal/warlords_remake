"""The finished Citadel for the game (T183).

    blender -b -P make_light.py -- <dir with the pictures of paint.py> <out dir> [view ...]

Writes citadel-light.glb, citadel-light.blend, citadel-lights.json (where the
warm lights go) and light-*.png by day and at dusk. With views, only those pictures.
"""
import json, os, sys
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render, shape

tex, out, *only = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
o = shape.to_object(shape.finished(), "Citadel", bpy); o.data.materials.append(render.material(tex))
o.data.calc_loop_triangles(); tris = len(o.data.loop_triangles)
if not only:
    o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, "citadel-light.glb"), use_selection=True, export_format="GLB", export_tangents=True, export_image_format="JPEG", export_image_quality=90)
    with open(os.path.join(out, "citadel-lights.json"), "w") as f: json.dump([{"kind": n, "position": [round(float(x), 2) for x in p], "strength": k} for n, p, k in shape.lights()], f, indent=1)
s, cam = render.stage(1120, 760, tex); lamps = render.lamps(shape.lights())
VIEWS = {"game": ((0, -.4, 2.3), 0, 38, 23), "back": ((0, 0, 2.3), 180, 38, 23), "side": ((0, 0, 2.3), 48, 30, 22), "door": ((0, -4.4, 2.0), 14, 16, 10.5), "join": ((-2.6, -3, 3.0), -14, 26, 9), "roof": ((0, 0, 6.6), 20, 42, 9.5)}
for when in ("day", "dusk"):
    getattr(render, when)()
    for l, (_, _, k) in zip(lamps, shape.lights()): l.data.energy = 60 * k * (1.6 if when == "dusk" else .5)
    for name, v in VIEWS.items():
        if only and f"{when}-{name}" not in only: continue
        render.look(cam, *v); render.shot(os.path.join(out, f"light-{when}-{name}.png"))
if not only: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "citadel-light.blend"), compress=True)
print("STATS " + json.dumps({"triangles": tris, "size": [round(x, 2) for x in o.dimensions]}))
