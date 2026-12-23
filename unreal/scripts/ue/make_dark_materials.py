"""Import the Dark Plains ground textures and build the terrain and water
materials (T126 spike). Runs inside the editor (scripts/run_py.sh) after
scripts/terrain/make_dark_textures.py.

M_DarkPlains_Landscape: three weight-blended layers (Land = grass,
Shore = mud, Mountain = rock), each sampled at two scales against tiling,
plus a large macro brightness variation.
M_DarkWater: opaque, near-black, glossy water with two panning ripple
normals, so lakes read as dark mirrors under Lumen reflections.
"""
import os

import unreal

PROJECT_DIR = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
SRC = os.path.join(PROJECT_DIR, "SourceArt/Terrain/Textures")
TEX_DIR = "/Game/Warlords/Terrain/Textures"
MAT_DIR = "/Game/Warlords/Terrain"
LAYERS = (("Land", "Grass", 0.92), ("Shore", "Mud", 0.55), ("Mountain", "Rock", 0.85))

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()


def log(msg):
    print(f"[dark-materials] {msg}")


def import_textures():
    tasks = []
    for f in sorted(os.listdir(SRC)):
        if f.endswith(".png"):
            t = unreal.AssetImportTask()
            t.set_editor_property("filename", os.path.join(SRC, f))
            t.set_editor_property("destination_path", TEX_DIR)
            t.set_editor_property("replace_existing", True)
            t.set_editor_property("automated", True)
            t.set_editor_property("save", False)
            tasks.append(t)
    tools.import_asset_tasks(tasks)
    tex = {}
    for t in tasks:
        name = os.path.splitext(os.path.basename(t.filename))[0]
        a = eal.load_asset(f"{TEX_DIR}/{name}")
        if name.endswith("_N"):
            a.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
            a.set_editor_property("srgb", False)
        elif name == "T_Macro":
            a.set_editor_property("srgb", False)
        eal.save_loaded_asset(a)
        tex[name] = a
    log(f"imported {len(tex)} textures")
    return tex


def material(name):
    path = f"{MAT_DIR}/{name}"
    if eal.does_asset_exist(path):
        m = eal.load_asset(path)
        mel.delete_all_material_expressions(m)
    else:
        m = tools.create_asset(name, MAT_DIR, unreal.Material, unreal.MaterialFactoryNew())
    return m


class Graph:
    def __init__(self, m):
        self.m = m
        self.y = 0

    def node(self, cls, x=-600, **props):
        e = mel.create_material_expression(self.m, cls, x, self.y)
        self.y += 140
        for k, v in props.items():
            e.set_editor_property(k, v)
        return e

    def link(self, a, out, b, inp):
        if not mel.connect_material_expressions(a, out, b, inp):
            raise RuntimeError(f"connect {a.get_name()}.{out} -> {b.get_name()}.{inp} failed")

    def const(self, v):
        return self.node(unreal.MaterialExpressionConstant, r=v)

    def op(self, cls, a, b, a_out="", b_out=""):
        e = self.node(cls)
        self.link(a, a_out, e, "A")
        self.link(b, b_out, e, "B")
        return e

    def tex(self, texture, uv, normal=False):
        e = self.node(unreal.MaterialExpressionTextureSample, texture=texture)
        if normal:
            e.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        self.link(uv, "", e, "UVs")
        return e

    def out(self, e, prop, out=""):
        if not mel.connect_material_property(e, out, prop):
            raise RuntimeError(f"connect to {prop} failed")


def landscape_material(tex):
    m = material("M_DarkPlains_Landscape")
    g = Graph(m)
    near = g.node(unreal.MaterialExpressionLandscapeLayerCoords, mapping_scale=6.0)
    far = g.node(unreal.MaterialExpressionLandscapeLayerCoords, mapping_scale=29.0)
    macro_uv = g.node(unreal.MaterialExpressionLandscapeLayerCoords, mapping_scale=160.0)
    macro = g.tex(tex["T_Macro"], macro_uv)

    color = normal = rough = None
    for layer, tname, roughness in LAYERS:
        w = g.node(unreal.MaterialExpressionLandscapeLayerSample, parameter_name=layer, preview_weight=1.0 if layer == "Land" else 0.0)
        a_near = g.tex(tex[f"T_{tname}_A"], near)
        a_far = g.tex(tex[f"T_{tname}_A"], far)
        blend = g.node(unreal.MaterialExpressionLinearInterpolate, const_alpha=0.5)
        g.link(a_near, "RGB", blend, "A")
        g.link(a_far, "RGB", blend, "B")
        n = g.tex(tex[f"T_{tname}_N"], near, normal=True)
        c_w = g.op(unreal.MaterialExpressionMultiply, blend, w)
        n_w = g.op(unreal.MaterialExpressionMultiply, n, w, a_out="RGB")
        r_w = g.op(unreal.MaterialExpressionMultiply, g.const(roughness), w)
        color = c_w if color is None else g.op(unreal.MaterialExpressionAdd, color, c_w)
        normal = n_w if normal is None else g.op(unreal.MaterialExpressionAdd, normal, n_w)
        rough = r_w if rough is None else g.op(unreal.MaterialExpressionAdd, rough, r_w)

    shade = g.node(unreal.MaterialExpressionLinearInterpolate)
    g.link(g.const(0.7), "", shade, "A")
    g.link(g.const(1.15), "", shade, "B")
    g.link(macro, "R", shade, "Alpha")
    g.out(g.op(unreal.MaterialExpressionMultiply, color, shade), unreal.MaterialProperty.MP_BASE_COLOR)
    g.out(normal, unreal.MaterialProperty.MP_NORMAL)
    g.out(rough, unreal.MaterialProperty.MP_ROUGHNESS)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    log("M_DarkPlains_Landscape built")


def water_material(tex):
    m = material("M_DarkWater")
    g = Graph(m)
    normals = []
    for tiling, sx, sy in ((90.0, 0.004, 0.002), (37.0, -0.002, 0.003)):
        uv = g.node(unreal.MaterialExpressionTextureCoordinate, u_tiling=tiling, v_tiling=tiling)
        pan = g.node(unreal.MaterialExpressionPanner, speed_x=sx, speed_y=sy)
        g.link(uv, "", pan, "Coordinate")
        normals.append(g.tex(tex["T_Ripple_N"], pan, normal=True))
    ripple = g.op(unreal.MaterialExpressionAdd, normals[0], normals[1], "RGB", "RGB")
    flat = g.node(unreal.MaterialExpressionConstant3Vector, constant=unreal.LinearColor(0, 0, 1, 0))
    calm = g.node(unreal.MaterialExpressionLinearInterpolate, const_alpha=0.35)
    g.link(flat, "", calm, "A")
    g.link(ripple, "", calm, "B")
    g.out(g.node(unreal.MaterialExpressionConstant3Vector, constant=unreal.LinearColor(0.02, 0.026, 0.03, 1)),
          unreal.MaterialProperty.MP_BASE_COLOR)
    g.out(calm, unreal.MaterialProperty.MP_NORMAL)
    g.out(g.const(0.03), unreal.MaterialProperty.MP_ROUGHNESS)
    g.out(g.const(0.6), unreal.MaterialProperty.MP_SPECULAR)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    log("M_DarkWater built")


def main():
    tex = import_textures()
    landscape_material(tex)
    water_material(tex)


main()
