"""High detail Ore Mine: the solid of its approved views with its materials baked (T360).

    blender -b --factory-startup --python-exit-code 1 -P make_high.py -- <out dir> <pyramid|works|front> [pixels] [level-2|level-3]
    blender -b --factory-startup --python-exit-code 1 -P make_high.py -- <out dir> join [level-2|level-3]

One process for each part, each with its own picture set, so they can run together; `join` writes ore-mine-high.glb.
Metres, front -Y, ground 0. Only the source of the detail and the model to compare with.
"""
import math
import sys
import time
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
OUT, PART, *rest = sys.argv[sys.argv.index("--") + 1:]
LEVEL = next((n for n in (2, 3) if f"level-{n}" in rest), 1)
SIZE = next((int(a) for a in rest if a.isdigit()), 4096)
NAME = f"ore-mine-level-{LEVEL}-high" if LEVEL > 1 else "ore-mine-high"
PARTS = {"works": ("vat", "upper", "lower", "bars", "roller", "line", "tub-", "metal", "rocks", "hood", "prop", "chimney"),
         "front": ("cart", "ore", "keg", "rail", "sleeper", "jamb", "stone", "tube", "buttress", "tongue", "bench")}
Path(OUT).mkdir(parents=True, exist_ok=True)
if PART == "join":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for p in ("pyramid", "works", "front"):
        bpy.ops.import_scene.gltf(filepath=f"{OUT}/high-{p}.glb")
    bpy.ops.export_scene.gltf(filepath=f"{OUT}/{NAME}.glb", export_format="GLB", export_image_format="JPEG", export_image_quality=88)
    print("TRIANGLES", sum(len(q.vertices) - 2 for o in bpy.data.objects if o.type == "MESH" for q in o.data.polygons))
    raise SystemExit
import pieces as P  # noqa: E402

_, mine = P.run(3, neutral=False, level=LEVEL)
part = lambda p: next((k for k, v in PARTS.items() if p.group.startswith(v)), "pyramid")
here = []
for p in mine:
    if part(p) == PART:
        here.append(P.detailed(p.obj, p.closed))
        p.obj.hide_render = True
s = bpy.context.scene
high = P.join(here, "high-" + PART)
high.hide_render = False
used = {m for m in high.data.materials if m}
P.prepare(used)
high.data.uv_layers.new(name="UVMap")
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.0004)
bpy.ops.object.mode_set(mode="OBJECT")
print(f"UNWRAPPED {PART} {time.process_time():.0f} s", sum(len(p.vertices) - 2 for p in high.data.polygons), "triangles", flush=True)
s.render.engine, s.cycles.device, s.cycles.samples = "CYCLES", "CPU", 4
s.render.threads_mode, s.render.threads = "FIXED", 8
s.render.bake.margin = 4
bpy.ops.object.select_all(action="DESELECT")
high.select_set(True)
bpy.context.view_layer.objects.active = high
pictures = {}
for kind in P.KINDS if PART == "works" else P.KINDS[:3]:
    im = pictures[kind] = bpy.data.images.new(f"{PART}_{kind}", SIZE, SIZE)
    im.colorspace_settings.name = "sRGB" if kind in ("color", "glow") else "Non-Color"
    P.show(used, kind, im)
    bpy.ops.object.bake(type="NORMAL" if kind == "normal" else "EMIT")
    im.pack()
    print(f"BAKED {PART} {kind} {time.process_time():.0f} s", flush=True)
high.data.materials.clear()
high.data.materials.append(P.painted("mine-" + PART, pictures, False))
high.data.polygons.foreach_set("material_index", [0] * len(high.data.polygons))
bpy.ops.export_scene.gltf(filepath=f"{OUT}/high-{PART}.glb", use_selection=True, export_format="GLB", export_image_format="AUTO")
print("DONE", PART)
