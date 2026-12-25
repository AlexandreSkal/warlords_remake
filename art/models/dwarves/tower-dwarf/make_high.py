"""High detail Dwarf Tower: the solid of its approved sides with its materials baked (T361).

    blender -b --factory-startup --python-exit-code 1 -P make_high.py -- <out dir> [pixels]

Two picture sets: `masonry` (clay, iron, bands) and `timber` (crowns, windows, rivets). Writes
tower-dwarf-high.glb: metres, front -Y, ground 0. Only the source of the detail and the model to
compare with; make_light.py bakes from the same pieces.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
import baking
import pieces

OUT, *rest = sys.argv[sys.argv.index("--") + 1:]
OUT, SIZE = Path(OUT), int(rest[0]) if rest else 4096
OUT.mkdir(parents=True, exist_ok=True)
stages, _ = pieces.load()
high = list(dict.fromkeys(o for p in stages[3] for o in p.high))
timber = {"timber", "frame", "slot", "rivet"}
parts = {"masonry": [o for o in high if o.name.split(".")[0] not in timber], "timber": [o for o in high if o.name.split(".")[0] in timber]}
done = []
for part, objects in parts.items():
    print(part, len(objects), "pieces", flush=True)
    for o in bpy.context.scene.objects:
        o.hide_render = True
    # Neighbours stay in the scene: the dirt in corners comes from them.
    for o in high:
        o.hide_render = o in objects
    o, mats = baking.one_mesh([(x, Matrix()) for x in objects], "high-" + part)
    o.name = o.data.name = "high-" + part
    o.hide_render = False
    o.data.uv_layers.active = o.data.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.0004)
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    baking.ready().margin = 6
    for kind in baking.KINDS:
        im = baking.picture(f"{part}_{kind}", kind, SIZE)
        baking.show(mats, kind)
        for m in mats:
            m.node_tree.nodes["target"].image = im
            m.node_tree.nodes.active = m.node_tree.nodes["target"]
        baking.bake(kind)
        baking.save(im, OUT / f"{part}_{kind}.png", kind)
    done.append(o)
bpy.ops.object.select_all(action="DESELECT")
for o, part in zip(done, parts):
    me = o.data
    me.materials.clear()
    me.materials.append(baking.material("tower-" + part, OUT / part))
    me.polygons.foreach_set("material_index", [0] * len(me.polygons))
    for a in [a.name for a in me.attributes if a.name in ("place", "metres", "height", "below", "grain", "tone", "up", "rust", "edge")]:
        me.attributes.remove(me.attributes[a])
    o.select_set(True)
print("TRIANGLES", sum(len(p.vertices) - 2 for o in done for p in o.data.polygons))
bpy.ops.export_scene.gltf(filepath=str(OUT / "tower-dwarf-high.glb"), use_selection=True, export_format="GLB", export_image_format="JPEG", export_image_quality=90)
print("DONE high")
