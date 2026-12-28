"""The walls with all their detail as models for the Hub (T592): the line with its gate, each material in its mean colour.

    blender -b --factory-startup -P make_high.py -- <textures> <out> <stone|wood>

What the pictures of the light walls were taken from (make_light.py) keeps its photographed materials in look.py.
"""
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
import kit  # noqa: E402

TEX, OUT, KIND = sys.argv[sys.argv.index("--") + 1:][:3]
kit.materials(TEX)
MESHES = kit.meshes(KIND)
scene = bpy.context.scene
for o in list(scene.collection.objects):
    scene.collection.objects.unlink(o)


def mean(m):
    """Of the picture of its colour, or the colour itself."""
    for n in m.node_tree.nodes if m.node_tree else ():
        if n.type == "TEX_IMAGE" and n.image and n.image.colorspace_settings.name == "sRGB":
            px = np.empty(len(n.image.pixels), np.float32)
            n.image.pixels.foreach_get(px)
            return tuple(px.reshape(-1, n.image.channels)[::97, :3].mean(0))
    shader = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m.node_tree else None
    return tuple(shader.inputs["Base Color"].default_value)[:3] if shader else (.3, .3, .3)


plain = {}


def of(m):
    if m.name not in plain:
        n = plain[m.name] = bpy.data.materials.new(m.name + "-plain")
        n.use_nodes = True
        shader = next(x for x in n.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
        c = [max(0, v) for v in mean(m)]
        shader.inputs["Base Color"].default_value = (*(((v + .055) / 1.055) ** 2.4 if v > .04 else v / 12.92 for v in c), 1)
        shader.inputs["Roughness"].default_value = .85
    return plain[m.name]


count = 0
for mesh, matrix in kit.scene(KIND, True):
    for p in MESHES[mesh][0]:
        for o in p.part.objects:
            n = bpy.data.objects.new(o.name, o.data)
            for i, m in enumerate(o.data.materials):
                if m and not m.name.endswith("-plain"):
                    o.data.materials[i] = of(m)
            n.matrix_world = matrix @ p.matrix @ o.matrix_world
            scene.collection.objects.link(n)
            n.select_set(True)
            count += sum(len(f.vertices) - 2 for f in o.data.polygons)
bpy.ops.export_scene.gltf(filepath=f"{OUT}/walls-{KIND}-high.glb", use_selection=True, export_format="GLB")
print("HIGH", KIND, count, "triangles", {k: [round(x, 3) for x in next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value[:3]] for k, m in plain.items()}, flush=True)
