"""The two materials of the effects (T280): M_FxPuff draws fire, smoke, dust,
drops and sparks, M_FxStain what stays on the ground. Their looks are the
fx_*.ush files beside this one. Run by scripts/headless.sh after a change.
The numbers of each instance are those of Game/Effects/WarEffects.cpp."""
import importlib
import os
import sys

import unreal

HERE = os.path.dirname(os.path.abspath(sys.argv[0]))
sys.path.insert(0, HERE)
import matgraph  # noqa: E402

importlib.reload(matgraph)
MP = unreal.MaterialProperty
FOLDER = "/Game/Warlords/Effects/"


def code(name):
    return open(os.path.join(HERE, name)).read()


def numbers(g, first, count):
    """Numbers first..first+count of the instance as one value."""
    whole = None
    for i in range(first, first + count):
        e = g.node(unreal.MaterialExpressionPerInstanceCustomData, data_index=i)
        if whole is None:
            whole = e
        else:
            joined = g.node(unreal.MaterialExpressionAppendVector)
            g.link(whole, "", joined, "A")
            g.link(e, "", joined, "B")
            whole = joined
    return whole


def to_pixel(g, e, out=""):
    """Worked out at the corners, read in the pixels."""
    v = g.node(unreal.MaterialExpressionVertexInterpolator)
    g.link(e, out, v, "VS")
    return v


def begin(name, blend):
    m = matgraph.material(FOLDER + name)
    m.set_editor_property("blend_mode", blend)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("used_with_instanced_static_meshes", True)
    return m, matgraph.Graph(m)


def puff():
    m, g = begin("M_FxPuff", unreal.BlendMode.BLEND_ALPHA_COMPOSITE)
    m.set_editor_property("two_sided", True)
    uv = g.node(unreal.MaterialExpressionTextureCoordinate)
    place = g.hlsl(code("fx_puff_place.ush"), {
        "UV": (uv, ""),
        "P": (g.node(unreal.MaterialExpressionWorldPosition,
                     world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS), ""),
        "Time": (g.node(unreal.MaterialExpressionTime), ""),
        "Birth": (numbers(g, 0, 4), ""),
        "Speed": (numbers(g, 4, 4), ""),
        "Shape": (numbers(g, 8, 4), ""),
        "Seed": (numbers(g, 12, 2), ""),
    }, {"return": 3, "Look": 3})
    g.out(place, MP.MP_WORLD_POSITION_OFFSET)
    room = g.op(unreal.MaterialExpressionSubtract, g.node(unreal.MaterialExpressionSceneDepth), g.node(unreal.MaterialExpressionPixelDepth))
    look = g.hlsl(code("fx_puff_look.ush"), {
        "UV": (uv, ""),
        "Look": (to_pixel(g, place, "Look"), ""),
        "Strength": (to_pixel(g, numbers(g, 13, 1)), ""),
        "Room": (room, ""),
        "Glow": (g.scalar("Glow", 0.42), ""),
        "Blood": (g.vector("Blood", (0.06, 0.003, 0.003)), ""),
        "Smoke": (g.vector("Smoke", (0.018, 0.017, 0.016)), ""),
        "Dust": (g.vector("Dust", (0.17, 0.14, 0.10)), ""),
    }, {"return": 3, "Opacity": 1})
    g.out(look, MP.MP_EMISSIVE_COLOR)
    g.out(look, MP.MP_OPACITY, "Opacity")
    matgraph.finish(m)


def stain():
    m, g = begin("M_FxStain", unreal.BlendMode.BLEND_MODULATE)
    m.set_editor_property("disable_depth_test", True)  # the box may stand behind a bump
    # The place on the ground behind this pixel: farther along the line of sight.
    where = g.hlsl("return Eye + (P - Eye) * (Behind / max(Here, 1.0));", {
        "P": (g.node(unreal.MaterialExpressionWorldPosition), ""),
        "Eye": (g.node(unreal.MaterialExpressionCameraPositionWS), ""),
        "Behind": (g.node(unreal.MaterialExpressionSceneDepth), ""),
        "Here": (g.node(unreal.MaterialExpressionPixelDepth), "")}, {"return": 3})
    look = g.hlsl(code("fx_stain.ush"), {
        "Seen": (where, ""),
        "Time": (g.node(unreal.MaterialExpressionTime), ""),
        "Born": (to_pixel(g, numbers(g, 0, 4)), ""),
        "Life": (to_pixel(g, numbers(g, 4, 4)), ""),
        "Form": (to_pixel(g, numbers(g, 8, 2)), ""),
        "Fresh": (g.vector("Fresh", (0.95, 0.075, 0.06)), ""),
        "Dry": (g.vector("Dry", (0.62, 0.14, 0.10)), ""),
    }, {"return": 3})
    g.out(look, MP.MP_EMISSIVE_COLOR)
    matgraph.finish(m)


puff()
stain()
print("effects made")
