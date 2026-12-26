"""High detail Quarry: the solid of its approved views, its colours baked on the points (T363).

    blender -b --factory-startup <work>/quarry.blend --python-exit-code 1 -P make_high.py -- <out.glb>

Metres, front -Y, ground 0. Only the source of the detail and the model to compare with: the light one is
baked straight from the solid (make_mine.py). Points lie 1 to 3 cm apart, wood at levels 2 and 3 up to 7 cm, close enough to hold the colours.
"""
import random
import sys
import time
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import light_set as ls

OUT = sys.argv[-1]
COARSE = 1.5 if "cart-3" in bpy.data.objects else 1.25 if "cart-2" in bpy.data.objects else 1  # levels 3 and 2: more carts, or the file is 190 MB
D, s = bpy.data.objects, bpy.context.scene
bpy.context.view_layer.update()
KIND = {"stone": "rock", "rock": "rock", "plank": "wood", "barrel": "wood", "ladder": "wood", "iron": "iron", "paint": "paint"}
LOOK = {"rock": (.9, 0), "wood": (.78, 0), "iron": (.55, .7), "paint": (.7, 0)}
groups = {}
for o in [o for o in s.objects if o.type == "MESH" and not o.hide_render]:
    groups.setdefault(KIND[o.data.materials[0].name], []).append(o)
s.render.engine, s.cycles.device, s.cycles.samples = "CYCLES", "CPU", 1
s.render.threads_mode, s.render.threads = "FIXED", 12
s.render.bake.target = "VERTEX_COLORS"
total, done = 0, []
for kind, some in groups.items():
    if kind == "rock":
        for o in some:
            n = len(o.data.polygons)
            if n > 4000:
                m = o.modifiers.new("fewer", "DECIMATE")
                m.ratio = .4 if n > 300000 else .2
    dense, used = ls.join([(o, o.matrix_world) for o in some], kind)
    if kind != "rock":
        b = bmesh.new()
        b.from_mesh(dense.data)
        bmesh.ops.triangulate(b, faces=b.faces)
        for _ in range(8):
            long = [e for e in b.edges if e.calc_length() > COARSE * (.05 if kind == "wood" else .07)]
            if not long:
                break
            bmesh.ops.subdivide_edges(b, edges=long, cuts=1, use_grid_fill=True)
            bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 3])
        b.to_mesh(dense.data)
        b.free()
    c = dense.data.color_attributes.new("Baked", "BYTE_COLOR", "POINT")
    dense.data.color_attributes.active_color = c
    ls.plug(used, "color")
    bpy.ops.object.select_all(action="DESELECT")
    dense.select_set(True)
    bpy.context.view_layer.objects.active = dense
    bpy.ops.object.bake(type="EMIT")
    m = bpy.data.materials.new("high-" + kind)
    m.use_nodes = True
    q = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    q.inputs["Roughness"].default_value, q.inputs["Metallic"].default_value = LOOK[kind]
    v = m.node_tree.nodes.new("ShaderNodeVertexColor")
    v.layer_name = "Baked"
    m.node_tree.links.new(v.outputs[0], q.inputs["Base Color"])
    dense.data.materials.clear()
    dense.data.materials.append(m)
    for name in [a.name for a in dense.data.color_attributes if a.name != "Baked"]:
        dense.data.color_attributes.remove(dense.data.color_attributes[name])
    while dense.data.uv_layers:
        dense.data.uv_layers.remove(dense.data.uv_layers[0])
    n = sum(len(p.vertices) - 2 for p in dense.data.polygons)
    total += n
    done.append(dense)
    print("BAKED", kind, n, f"{time.process_time():.0f} s", flush=True)
bpy.ops.object.select_all(action="DESELECT")
for o in done:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT, use_selection=True, export_format="GLB")
print("TRIANGLES", total, Path(OUT).stat().st_size >> 20, "MB")
