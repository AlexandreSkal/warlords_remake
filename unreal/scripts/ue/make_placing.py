"""The see-through look of a building in the hand of the player (T569): /Game/Warlords/Buildings/M_Placing.

WarBuildingLook::InHand puts it on every part of the model, with the picture `color` of the part's own material, or its
plain colour. Each frame draws other points of the model and the smoothing between frames (TSR) blends them. Unlike a
translucent material, the near walls cover most of the far ones. Run through headless.sh; safe to run again."""
import os
import sys

import unreal

sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
import matgraph  # noqa: E402

P = unreal.MaterialProperty
m = matgraph.material("/Game/Warlords/Buildings/M_Placing")
m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
g = matgraph.Graph(m)
paint = g.tex(unreal.load_asset("/Engine/EngineResources/WhiteSquareTexture"), param="color")
flat, tint = g.vector("Flat", (1, 1, 1)), g.vector("Tint", (0.1, 0.9, 0.2))
share = g.scalar("TintShare", 0.12)
look = g.hlsl("float3 own = Paint * Flat; return lerp(own, Tint * (0.25 + dot(own, float3(0.3, 0.59, 0.11))), Share);",
              {"Paint": (paint, "RGB"), "Flat": (flat, ""), "Tint": (tint, ""), "Share": (share, "")}, {"return": 3})
g.out(look, P.MP_BASE_COLOR)
g.out(g.hlsl("return Look * 0.25;", {"Look": (look, "")}, {"return": 3}), P.MP_EMISSIVE_COLOR)  # seen at night too
g.out(g.const(0.9), P.MP_ROUGHNESS)
dither = g.node(unreal.MaterialExpressionMaterialFunctionCall,
                material_function=unreal.load_asset("/Engine/Functions/Engine_MaterialFunctions02/Utility/DitherTemporalAA"))
g.link(g.scalar("Opacity", 0.6), "", dither, "Alpha Threshold")
g.out(dither, P.MP_OPACITY_MASK, "Result")
matgraph.finish(m)
print("look of a building in hand made")
