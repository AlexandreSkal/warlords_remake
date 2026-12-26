"""High detail Gold Mine: the solid of its approved views with its materials baked (T347).

    blender -b --factory-startup --python-exit-code 1 -P make_high.py -- <textures> <out dir> <tower|gear|heap|yard> [level-2|level-3] [pixels]
    blender -b --factory-startup --python-exit-code 1 -P make_high.py -- <textures> <out dir> join [level-2|level-3]

One process for each part, each with its own picture set; `join` writes gold-mine-high.glb with the four.
Metres, front -Y, ground 0. Only the source of the detail and the model to compare with; the light one is
baked straight from the solid (make_mine.py).
"""
import math
import random  # noqa: F401  (the building script seeds it)
import sys
import time
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "content/art/building-standard.json").exists())
CONCEPT = ROOT / "art/concepts/common"
sys.path[:0] = [str(HERE.parent), str(CONCEPT), str(CONCEPT / "gold-mine")]
TEX, OUT, PART, *rest = sys.argv[sys.argv.index("--") + 1:]
SIZE = next((int(a) for a in rest if a.isdigit()), 4096)
LEVEL = next((n for n in (2, 3) if f"level-{n}" in rest), 1)
SCRIPT = "build_level.py" if LEVEL > 1 else "build_mine.py"  # level 3: T397, level 2: T430
PARTS = {"gear": ("gate", "axle", "drum", "coil", "line", "bucket"), "heap": ("heap", "flow", "trough", "prop"), "yard": ("cart", "gold", "keg", "ladder", "spare")}
Path(OUT).mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
if PART == "join":
    for p in ("tower", "gear", "heap", "yard"):
        bpy.ops.import_scene.gltf(filepath=f"{OUT}/high-{p}.glb")
    bpy.ops.export_scene.gltf(filepath=f"{OUT}/gold-mine-{f'level-{LEVEL}-' * (LEVEL > 1)}high.glb", export_format="GLB", export_image_format="JPEG", export_image_quality=88)
    print("TRIANGLES", sum(len(q.vertices) - 2 for o in bpy.data.objects if o.type == "MESH" for q in o.data.polygons))
    raise SystemExit
code = (CONCEPT / "gold-mine" / SCRIPT).read_text().split("# ---------------------------------------------------------------- picture")[0]
sys.argv = [SCRIPT, "--", TEX, OUT, "3" if LEVEL == 1 else str(LEVEL), "none"]
exec(compile(code, SCRIPT, "exec"), {"__name__": "mine", "__file__": str(CONCEPT / "gold-mine" / SCRIPT)})
s = bpy.context.scene
part = lambda o: next((k for k, v in PARTS.items() if o["group"].startswith(v)), "tower")
mine = [o for o in s.objects if o.type == "MESH" and part(o) == PART]

import light_solid  # noqa: E402
high, used = light_solid.one_mesh(mine, "high")
for o in mine:
    bpy.data.objects.remove(o)
high.name = high.data.name = "high-" + PART
high.data.uv_layers.active = high.data.uv_layers.new(name="UVMap")
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.0004)
bpy.ops.object.mode_set(mode="OBJECT")
print(f"UNWRAPPED {PART} {time.process_time():.0f} s", sum(len(p.vertices) - 2 for p in high.data.polygons), "triangles", flush=True)

out = bpy.data.materials.new("mine-" + PART)
out.use_nodes = True
nt = out.node_tree
bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
s.render.engine, s.cycles.device, s.cycles.samples = "CYCLES", "CPU", 4
b = s.render.bake
b.margin = 4
bpy.ops.object.select_all(action="DESELECT")
high.select_set(True)
bpy.context.view_layer.objects.active = high
for m in used:
    m.node_tree.nodes.new("ShaderNodeEmission").name = "em"
    m.node_tree.nodes.new("ShaderNodeCombineColor").name = "orm"
    m.node_tree.nodes.new("ShaderNodeTexImage").name = "target"
pics = {}
for kind in ("color", "orm", "normal"):
    im = bpy.data.images.new(f"{PART}_{kind}", SIZE, SIZE)
    im.colorspace_settings.name = "sRGB" if kind == "color" else "Non-Color"
    pics[kind] = node = nt.nodes.new("ShaderNodeTexImage")
    node.image = im
    for m in used:
        N, L = m.node_tree.nodes, m.node_tree.links
        q, end = (next(n for n in N if n.type == k) for k in ("BSDF_PRINCIPLED", "OUTPUT_MATERIAL"))

        def feed(sock, to):
            if sock.links:
                L.new(sock.links[0].from_socket, to)
            else:
                v = sock.default_value
                to.default_value = tuple(v) if hasattr(v, "__len__") else v
        if kind == "color":
            feed(q.inputs["Base Color"], N["em"].inputs[0])
        elif kind == "orm":
            N["orm"].inputs[0].default_value = 1
            feed(q.inputs["Roughness"], N["orm"].inputs[1])
            feed(q.inputs["Metallic"], N["orm"].inputs[2])
            L.new(N["orm"].outputs[0], N["em"].inputs[0])
        N["target"].image = im
        N.active = N["target"]
        L.new((q if kind == "normal" else N["em"]).outputs[0], end.inputs[0])
    bpy.ops.object.bake(type="NORMAL" if kind == "normal" else "EMIT")
    im.pack()
    print(f"BAKED {PART} {kind} {time.process_time():.0f} s", flush=True)
sep, nm = nt.nodes.new("ShaderNodeSeparateColor"), nt.nodes.new("ShaderNodeNormalMap")
for a, c in ((pics["color"].outputs[0], bsdf.inputs["Base Color"]), (pics["orm"].outputs[0], sep.inputs[0]), (sep.outputs[1], bsdf.inputs["Roughness"]),
             (sep.outputs[2], bsdf.inputs["Metallic"]), (pics["normal"].outputs[0], nm.inputs["Color"]), (nm.outputs[0], bsdf.inputs["Normal"])):
    nt.links.new(a, c)
high.data.materials.clear()
high.data.materials.append(out)
high.data.polygons.foreach_set("material_index", [0] * len(high.data.polygons))
high.data.uv_layers.remove(high.data.uv_layers["grain"])
bpy.ops.export_scene.gltf(filepath=f"{OUT}/high-{PART}.glb", use_selection=True, export_format="GLB", export_image_format="AUTO")
print("DONE", PART)
