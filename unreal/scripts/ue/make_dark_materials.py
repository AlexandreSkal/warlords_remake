"""Import the Dark Plains ground textures and build the terrain and water
materials (T126 spike). Runs inside the editor (scripts/run_py.sh) after
scripts/assets/fetch_polyhaven.py and scripts/terrain/make_dark_textures.py.

M_DarkPlains_Landscape: four weight-blended layers of scanned CC0
Poly Haven ground (Land = sparse grass, Shore = mud with leaves,
Mountain = mossy rock, Forest = pine needles), each sampled at two
scales against tiling, plus a large procedural brightness variation.
M_DarkWater: opaque, near-black, glossy water with two panning ripple
normals, so lakes read as dark mirrors under Lumen reflections.
"""
import importlib
import os
import sys

import unreal

sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
import matgraph  # noqa: E402
importlib.reload(matgraph)
from matgraph import Graph  # noqa: E402

SRC = matgraph.source_dir()
TEX_DIR = "/Game/Warlords/Terrain/Textures"
MAT_DIR = "/Game/Warlords/Terrain"
# landscape layer, Poly Haven ground, roughness scale, brightness (the
# needle floor is lighter than the grass and made forests read as clearings)
LAYERS = (("Land", "sparse_grass", 1.0, 1.0), ("Shore", "brown_mud_leaves_01", 0.8, 0.85),
          ("Mountain", "mossy_rock", 1.0, 0.9), ("Forest", "forest_leaves_04", 1.0, 0.5))
NEAR_M, FAR_M, MACRO_M = 4.0, 17.0, 160.0  # metres per texture tile


def log(msg):
    print(f"[dark-materials] {msg}")


def textures():
    files = {
        "T_Macro": (os.path.join(SRC, "Terrain/Textures/T_Macro.png"), "mask"),
        "T_Ripple_N": (os.path.join(SRC, "Terrain/Textures/T_Ripple_N.png"), "normal"),
    }
    for _, ph, _, _ in LAYERS:
        folder = os.path.join(SRC, "PolyHaven", ph)
        for short, kind in (("diff", "color"), ("nor_dx", "normal"), ("arm", "mask")):
            files[f"T_{ph}_{short}"] = (os.path.join(folder, f"{ph}_{short}_2k.jpg"), kind)
    tex = matgraph.import_textures(files, TEX_DIR)
    log(f"imported {len(tex)} textures")
    return tex


def landscape_material(tex):
    m = matgraph.material(f"{MAT_DIR}/M_DarkPlains_Landscape")
    g = Graph(m)
    near = g.node(unreal.MaterialExpressionLandscapeLayerCoords, mapping_scale=NEAR_M)
    far = g.node(unreal.MaterialExpressionLandscapeLayerCoords, mapping_scale=FAR_M, mapping_rotation=37.0)
    macro = g.tex(tex["T_Macro"], g.node(unreal.MaterialExpressionLandscapeLayerCoords, mapping_scale=MACRO_M))

    color = normal = rough = ao = None

    def acc(total, value, w, out=""):
        part = g.op(unreal.MaterialExpressionMultiply, value, w, a_out=out)
        return part if total is None else g.op(unreal.MaterialExpressionAdd, total, part)

    for layer, ph, rscale, bright in LAYERS:
        w = g.node(unreal.MaterialExpressionLandscapeLayerSample, parameter_name=layer,
                   preview_weight=1.0 if layer == "Land" else 0.0)
        diff = g.lerp(g.tex(tex[f"T_{ph}_diff"], near), g.tex(tex[f"T_{ph}_diff"], far), 0.4, "RGB", "RGB")
        arm = g.tex(tex[f"T_{ph}_arm"], near)
        color = acc(color, g.op(unreal.MaterialExpressionMultiply, diff, g.const(bright)), w)
        normal = acc(normal, g.tex(tex[f"T_{ph}_nor_dx"], near), w, "RGB")
        rough = acc(rough, g.op(unreal.MaterialExpressionMultiply, arm, g.const(rscale), a_out="G"), w)
        ao = acc(ao, arm, w, "R")

    shade = g.lerp(g.const(0.75), g.const(1.15), macro, alpha_out="R")
    g.out(g.op(unreal.MaterialExpressionMultiply, color, shade), unreal.MaterialProperty.MP_BASE_COLOR)
    g.out(normal, unreal.MaterialProperty.MP_NORMAL)
    g.out(rough, unreal.MaterialProperty.MP_ROUGHNESS)
    g.out(ao, unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
    matgraph.finish(m)
    log("M_DarkPlains_Landscape built")


def water_material(tex):
    m = matgraph.material(f"{MAT_DIR}/M_DarkWater")
    g = Graph(m)
    normals = []
    for tiling, sx, sy in ((90.0, 0.004, 0.002), (37.0, -0.002, 0.003)):
        uv = g.node(unreal.MaterialExpressionTextureCoordinate, u_tiling=tiling, v_tiling=tiling)
        pan = g.node(unreal.MaterialExpressionPanner, speed_x=sx, speed_y=sy)
        g.link(uv, "", pan, "Coordinate")
        normals.append(g.tex(tex["T_Ripple_N"], pan))
    ripple = g.op(unreal.MaterialExpressionAdd, normals[0], normals[1], "RGB", "RGB")
    flat = g.node(unreal.MaterialExpressionConstant3Vector, constant=unreal.LinearColor(0, 0, 1, 0))
    g.out(g.node(unreal.MaterialExpressionConstant3Vector, constant=unreal.LinearColor(0.02, 0.026, 0.03, 1)),
          unreal.MaterialProperty.MP_BASE_COLOR)
    g.out(g.lerp(flat, ripple, 0.35), unreal.MaterialProperty.MP_NORMAL)
    g.out(g.const(0.03), unreal.MaterialProperty.MP_ROUGHNESS)
    g.out(g.const(0.6), unreal.MaterialProperty.MP_SPECULAR)
    matgraph.finish(m)
    log("M_DarkWater built")


def main():
    tex = textures()
    landscape_material(tex)
    water_material(tex)


main()
