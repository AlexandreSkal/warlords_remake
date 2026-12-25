"""The high detail Citadel as one GLB (T300).

    blender -b --factory-startup --python-exit-code 1 -P make_high.py -- <pictures of high_paint.py> <dir with the scans> <out.glb>

One mesh object per material, so the light model can bake from it. The gate is at -Y in Blender (+Z in the
file): look.py needs turn 0.
"""
import os
import sys

import bpy
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import high_shape

PICS, SCANS, OUT = sys.argv[sys.argv.index("--") + 1:][:3]
BRIGHT = 1.3  # Tones go up to this; the pictures are that much brighter, since a stored tone ends at 1.
relief = np.asarray(Image.open(f"{SCANS}/white_sandstone_bricks_disp.jpg").convert("L").resize((2048, 2048), Image.BOX), np.float32) / 255
bpy.ops.wm.read_factory_settings(use_empty=True)


def material(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = name != "cloth"
    t = m.node_tree
    bsdf = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    if name == "dark":
        bsdf.inputs["Base Color"].default_value = (.006, .006, .006, 1)
        bsdf.inputs["Roughness"].default_value = 1.0
        return m

    def tex(kind):
        n = t.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(f"{PICS}/{name}_{kind}.jpg")
        if kind != "color":
            n.image.colorspace_settings.name = "Non-Color"
        return n
    if name == "ember":
        bsdf.inputs["Base Color"].default_value = (.02, .015, .012, 1)
        t.links.new(tex("color").outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 1.0
        return m
    mix = t.nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    a, b, f = [i for i in mix.inputs if i.type == "RGBA"][0], [i for i in mix.inputs if i.type == "RGBA"][1], mix.inputs[0]
    f.default_value = 1
    tone = t.nodes.new("ShaderNodeVertexColor")
    tone.layer_name = "Tone"
    t.links.new(tex("color").outputs["Color"], a)
    t.links.new(tone.outputs["Color"], b)
    t.links.new([o for o in mix.outputs if o.type == "RGBA"][0], bsdf.inputs["Base Color"])
    sep = t.nodes.new("ShaderNodeSeparateColor")
    t.links.new(tex("orm").outputs["Color"], sep.inputs[0])
    t.links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
    t.links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])
    if os.path.exists(f"{PICS}/{name}_normal.jpg"):
        nm = t.nodes.new("ShaderNodeNormalMap")
        t.links.new(tex("normal").outputs["Color"], nm.inputs["Color"])
        t.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    return m


for name, d in high_shape.build(relief).items():
    co, no, uv, tone = (np.concatenate(d[k]).astype(np.float32) for k in ("co", "no", "uv", "tone"))
    quads = np.concatenate(d["quad"]).astype(np.int32)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(co))
    me.vertices.foreach_set("co", co.ravel())
    three = quads[:, 2] == quads[:, 3]  # Fans are written as quads with the last corner twice.
    use = np.ones(quads.shape, bool)
    use[three, 3] = False
    loops = quads[use]
    me.loops.add(len(loops))
    me.loops.foreach_set("vertex_index", loops)
    me.polygons.add(len(quads))
    me.polygons.foreach_set("loop_start", np.concatenate([[0], np.cumsum(use.sum(1))[:-1]]).astype(np.int32))
    me.update(calc_edges=True)
    me.uv_layers.new(name="UVMap").uv.foreach_set("vector", uv[loops].ravel())
    c = me.color_attributes.new("Tone", "BYTE_COLOR", "POINT")
    c.data.foreach_set("color", np.concatenate([np.clip(tone / BRIGHT, 0, 1), np.ones((len(co), 1), np.float32)], 1).astype(np.float32).ravel())
    me.materials.append(material(name))
    if me.validate():
        raise SystemExit(name + ": bad faces")
    me.normals_split_custom_set_from_vertices(no)
    o = bpy.data.objects.new("citadel-" + name, me)
    bpy.context.collection.objects.link(o)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", export_image_format="AUTO", export_tangents=False, export_apply=False,
                          export_vertex_color="MATERIAL", export_yup=True)
print("SIZE", os.path.getsize(OUT) >> 20, "MB")
