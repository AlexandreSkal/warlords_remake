"""The rain (T537): /Game/Warlords/Weather/M_Rain draws the drops, M_RainGround
what they do to the ground. Their looks are fx_rain_*.ush beside this file; the
numbers come from Game/Weather/WarWeather.cpp. Run through headless.sh, once in
each checkout and after a change; without it night still comes, but no drops."""
import importlib
import os
import sys

import unreal

HERE = os.path.dirname(os.path.abspath(sys.argv[0]))
sys.path.insert(0, HERE)
import matgraph  # noqa: E402

importlib.reload(matgraph)
MP = unreal.MaterialProperty
FOLDER = "/Game/Warlords/Weather/"


def code(name):
    return open(os.path.join(HERE, name)).read()


def rgb(g, name, value):
    return (g.vector(name, value), "")


def rain():
    m = matgraph.material(FOLDER + "M_Rain")
    for name, value in {"blend_mode": unreal.BlendMode.BLEND_TRANSLUCENT, "shading_model": unreal.MaterialShadingModel.MSM_UNLIT,
                        "two_sided": True, "used_with_instanced_static_meshes": True}.items():
        m.set_editor_property(name, value)
    g = matgraph.Graph(m)
    uv = g.node(unreal.MaterialExpressionTextureCoordinate)
    seed = None
    for i in range(4):
        e = g.node(unreal.MaterialExpressionPerInstanceCustomData, data_index=i)
        if seed is None:
            seed = e
        else:
            joined = g.node(unreal.MaterialExpressionAppendVector)
            g.link(seed, "", joined, "A")
            g.link(e, "", joined, "B")
            seed = joined
    place = g.hlsl(code("fx_rain_place.ush"), {
        "UV": (uv, ""),
        "P": (g.node(unreal.MaterialExpressionWorldPosition,
                     world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS), ""),
        "Eye": (g.node(unreal.MaterialExpressionCameraPositionWS), ""),
        "Seed": (seed, ""),
        "Centre": rgb(g, "Centre", (0, 0, 0)),
        "Fall": rgb(g, "Fall", (100, 0, -1200)),
        "Fallen": rgb(g, "Fallen", (0, 0, 0)),
        "Across": (g.scalar("Across", 6000.0), ""),
        "Share": (g.scalar("Share", 0.3), ""),
    }, {"return": 3, "Fade": 1})
    g.out(place, MP.MP_WORLD_POSITION_OFFSET)
    fade = g.node(unreal.MaterialExpressionVertexInterpolator)
    g.link(place, "Fade", fade, "VS")
    look = g.hlsl("""float across = 1.0 - abs(UV.x * 2.0 - 1.0), along = 1.0 - abs(UV.y * 2.0 - 1.0);
Opacity = saturate(Fade * saturate(across * 1.6) * saturate(along * 1.8) * Strength);
return Pale * Bright;""", {
        "UV": (uv, ""),
        "Fade": (fade, ""),
        "Strength": (g.scalar("Strength", 0.5), ""),
        "Pale": rgb(g, "Pale", (0.52, 0.59, 0.68)),
        "Bright": (g.scalar("Bright", 1.0), ""),
    }, {"return": 3, "Opacity": 1})
    g.out(look, MP.MP_EMISSIVE_COLOR)
    g.out(look, MP.MP_OPACITY, "Opacity")
    matgraph.finish(m)


def ground():
    m = matgraph.material(FOLDER + "M_RainGround")
    m.set_editor_property("material_domain", unreal.MaterialDomain.MD_POST_PROCESS)
    # Before the picture is averaged over frames, or the rings would shimmer.
    m.set_editor_property("blendable_location", unreal.BlendableLocation.BL_SCENE_COLOR_BEFORE_DOF)
    g = matgraph.Graph(m)
    scene = g.node(unreal.MaterialExpressionSceneTexture, scene_texture_id=unreal.SceneTextureId.PPI_POST_PROCESS_INPUT0)
    normal = g.node(unreal.MaterialExpressionSceneTexture, scene_texture_id=unreal.SceneTextureId.PPI_WORLD_NORMAL)
    look = g.hlsl(code("fx_rain_ground.ush"), {
        "P": (g.node(unreal.MaterialExpressionWorldPosition), ""),
        "Scene": (rgb3(g, scene), ""),
        "N": (rgb3(g, normal), ""),
        "Time": (g.node(unreal.MaterialExpressionTime), ""),
        "Wet": (g.scalar("Wet", 1.0), ""),
        "Rings": (g.scalar("Rings", 0.1), ""),
        "Wide": (g.scalar("Wide", 3500.0), ""),
        "Bright": (g.scalar("Bright", 1.0), ""),
        "Shine": rgb(g, "Shine", (0.62, 0.72, 0.85)),
    }, {"return": 3})
    g.out(look, MP.MP_EMISSIVE_COLOR)
    matgraph.finish(m)


def rgb3(g, texture):
    mask = g.node(unreal.MaterialExpressionComponentMask, r=True, g=True, b=True, a=False)
    g.link(texture, "Color", mask, "")
    return mask


rain()
ground()
print("weather made")
