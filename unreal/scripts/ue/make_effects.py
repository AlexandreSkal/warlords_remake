"""The materials of the effects (T280): M_FxPuff draws fire, smoke, dust,
drops and sparks, M_FxStain what stays on the ground, M_FxTrail
the air behind an arrow (T290), M_FxShaft the arrow itself (T611), M_FxStone rocks (T640), M_FxIce shards of ice (T662), M_FxThrown the goblin of the Gobshooter (T675), M_FxBoulder the boulder of a Troll (T679), M_FxShock lightning on the ground (T582). The breath and burning bodies play the
fire-*.png films of content/effects (T536). Their looks are the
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
# The normal of a flat face as it lies on the screen, whichever way its material turned it.
FLAT = """float3 at = Parameters.WorldPosition_CamRelative;
float3 n = normalize(cross(ddx(at), ddy(at)) + 1e-9);
return dot(n, Parameters.CameraVector) < 0.0 ? -n : n;"""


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


def fire(g, name, file):
    """A film of burning gas, from scripts/blender/make_fire.py (T536)."""
    path = os.path.realpath(os.path.join(HERE, "../../../content/effects", file))
    film = matgraph.import_textures({name: (path, "mask")}, FOLDER[:-1])[name]
    film.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_BC7)  # soft light would show bands
    film.set_editor_property("never_stream", True)  # the engine cannot tell how large a puff is, and would load a small one
    unreal.EditorAssetLibrary.save_loaded_asset(film)
    return (g.node(unreal.MaterialExpressionTextureObject, texture=film, sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR), "")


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
    }, {"return": 3, "Look": 4})
    g.out(place, MP.MP_WORLD_POSITION_OFFSET)
    room = g.op(unreal.MaterialExpressionSubtract, g.node(unreal.MaterialExpressionSceneDepth), g.node(unreal.MaterialExpressionPixelDepth))
    look = g.hlsl(code("fx_puff_look.ush"), {
        "UV": (uv, ""),
        "Look": (to_pixel(g, place, "Look"), ""),
        "Strength": (to_pixel(g, numbers(g, 13, 1)), ""),
        "Room": (room, ""),
        "Jets": fire(g, "T_FxFireJet", "fire-jet.png"),
        "Billows": fire(g, "T_FxFireBillow", "fire-billow.png"),
        "Licks": fire(g, "T_FxFireLick", "fire-lick.png"),
        "Glow": (g.scalar("Glow", 0.42), ""),
        "Bright": (g.scalar("Bright", 1.0), ""),
        "Blood": (g.vector("Blood", (0.06, 0.003, 0.003)), ""),
        "Smoke": (g.vector("Smoke", (0.018, 0.017, 0.016)), ""),
        "Dust": (g.vector("Dust", (0.17, 0.14, 0.10)), ""),
    }, {"return": 3, "Opacity": 1})
    g.out(look, MP.MP_EMISSIVE_COLOR)
    g.out(look, MP.MP_OPACITY, "Opacity")
    matgraph.finish(m)


def seen(g):
    """The place on the ground behind this pixel: farther along the line of sight."""
    return g.hlsl("return Eye + (P - Eye) * (Behind / max(Here, 1.0));", {
        "P": (g.node(unreal.MaterialExpressionWorldPosition), ""),
        "Eye": (g.node(unreal.MaterialExpressionCameraPositionWS), ""),
        "Behind": (g.node(unreal.MaterialExpressionSceneDepth), ""),
        "Here": (g.node(unreal.MaterialExpressionPixelDepth), "")}, {"return": 3})


def stain():
    m, g = begin("M_FxStain", unreal.BlendMode.BLEND_MODULATE)
    m.set_editor_property("disable_depth_test", True)  # the box may stand behind a bump
    where = seen(g)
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


def trail():
    m, g = begin("M_FxTrail", unreal.BlendMode.BLEND_ALPHA_COMPOSITE)
    m.set_editor_property("two_sided", True)
    uv = g.node(unreal.MaterialExpressionTextureCoordinate)
    place = g.hlsl(code("fx_trail_place.ush"), {
        "UV": (uv, ""),
        "P": (g.node(unreal.MaterialExpressionWorldPosition,
                     world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS), ""),
        "Eye": (g.node(unreal.MaterialExpressionCameraPositionWS), ""),
        "Time": (g.node(unreal.MaterialExpressionTime), ""),
        "Birth": (numbers(g, 0, 4), ""),
        "Goal": (numbers(g, 4, 4), ""),
        "Form": (numbers(g, 8, 4), ""),
    }, {"return": 3, "Air": 3})
    g.out(place, MP.MP_WORLD_POSITION_OFFSET)
    look = g.hlsl(code("fx_trail_look.ush"), {
        "UV": (uv, ""),
        "Air": (to_pixel(g, place, "Air"), ""),
        "Seed": (to_pixel(g, numbers(g, 3, 1)), ""),
        "Strength": (g.scalar("Strength", 1.0), ""),
        "Pale": (g.vector("Pale", (0.40, 0.38, 0.34)), ""),
    }, {"return": 3, "Opacity": 1})
    g.out(look, MP.MP_EMISSIVE_COLOR)
    g.out(look, MP.MP_OPACITY, "Opacity")
    matgraph.finish(m)


def shaft(flies):
    """Arrows and bolts (T611): iron, wood and feathers from the colours of the corners, the feathers in the colour of the side.
    M_FxFlight carries one along its way by the clock, so the engine knows how fast it is and keeps its thin shaft sharp;
    M_FxShaft is for those that stick."""
    m = matgraph.material(FOLDER + ("M_FxFlight" if flies else "M_FxShaft"))
    m.set_editor_property("two_sided", True)
    m.set_editor_property("used_with_instanced_static_meshes", True)
    g = matgraph.Graph(m)
    uv = g.node(unreal.MaterialExpressionTextureCoordinate)
    if flies:
        m.set_editor_property("tangent_space_normal", False)
        across = g.node(unreal.MaterialExpressionTextureCoordinate, coordinate_index=1)
        place = g.hlsl(code("fx_flight_place.ush"), {
            "UV": (uv, ""),
            "Across": (across, ""),
            "P": (g.node(unreal.MaterialExpressionWorldPosition,
                         world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS), ""),
            "Eye": (g.node(unreal.MaterialExpressionCameraPositionWS), ""),
            "Time": (g.node(unreal.MaterialExpressionTime), ""),
            "Birth": (numbers(g, 0, 4), ""),
            "Goal": (numbers(g, 4, 4), ""),
            "Form": (numbers(g, 8, 4), ""),
        }, {"return": 3})
        # Its faces are flat: each is as it lies on the screen, whichever way the arrow turns.
        g.out(g.hlsl(FLAT, {"UV": (uv, "")}, {"return": 3}), MP.MP_NORMAL)
    else:
        place = g.hlsl(code("fx_shaft_place.ush"), {
            "UV": (uv, ""),
            "Time": (g.node(unreal.MaterialExpressionTime), ""),
            "Life": (numbers(g, 0, 2), ""),
        }, {"return": 3})
    g.out(place, MP.MP_WORLD_POSITION_OFFSET)
    paint = g.hlsl("""float feather = step(0.5, UV.y);
float iron = (1.0 - feather) * saturate((min(Own.b, Own.r) - Own.r * 0.8) * 40.0);
Metal = iron * 0.25;
Rough = lerp(0.95, 0.42, iron);
return lerp(Own, lerp(Own * 0.45, Side * 0.8 + 0.012, 0.86), feather);""", {
        "UV": (uv, ""),
        "Own": (g.node(unreal.MaterialExpressionVertexColor), ""),
        "Side": (to_pixel(g, numbers(g, 12 if flies else 2, 3)), ""),
    }, {"return": 3, "Metal": 1, "Rough": 1})
    g.out(paint, MP.MP_BASE_COLOR)
    g.out(paint, MP.MP_METALLIC, "Metal")
    g.out(paint, MP.MP_ROUGHNESS, "Rough")
    matgraph.finish(m)


def stone():
    """Rocks that are torn out, thrown and broken (T640). The card moves them all the way, like the arrows."""
    m = matgraph.material(FOLDER + "M_FxStone")
    m.set_editor_property("used_with_instanced_static_meshes", True)
    m.set_editor_property("tangent_space_normal", False)
    g = matgraph.Graph(m)
    xy = g.node(unreal.MaterialExpressionTextureCoordinate)
    zw = g.node(unreal.MaterialExpressionTextureCoordinate, coordinate_index=1)
    place = g.hlsl(code("fx_stone_place.ush"), {
        "XY": (xy, ""),
        "ZW": (zw, ""),
        "P": (g.node(unreal.MaterialExpressionWorldPosition,
                     world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS), ""),
        "Time": (g.node(unreal.MaterialExpressionTime), ""),
        "Birth": (numbers(g, 0, 4), ""),
        "Way": (numbers(g, 4, 4), ""),
        "Life": (numbers(g, 8, 4), ""),
        "Form": (numbers(g, 12, 2), ""),
    }, {"return": 3})
    g.out(place, MP.MP_WORLD_POSITION_OFFSET)
    g.out(g.hlsl(FLAT, {"UV": (xy, "")}, {"return": 3}), MP.MP_NORMAL)
    look = g.hlsl(code("fx_stone_look.ush"), {
        "XY": (xy, ""),
        "ZW": (zw, ""),
        "Seed": (to_pixel(g, numbers(g, 12, 1)), ""),
        "Dark": (g.vector("Dark", (0.045, 0.041, 0.036)), ""),
        "Pale": (g.vector("Pale", (0.19, 0.172, 0.148)), ""),
    }, {"return": 3})
    g.out(look, MP.MP_BASE_COLOR)
    g.out(g.scalar("Rough", 0.93), MP.MP_ROUGHNESS)
    matgraph.finish(m)


def ice():
    """Shards that form in the air, fly and break (T662). The card moves them all the way, like the rocks."""
    m = matgraph.material(FOLDER + "M_FxIce")
    m.set_editor_property("used_with_instanced_static_meshes", True)
    m.set_editor_property("tangent_space_normal", False)
    g = matgraph.Graph(m)
    xy = g.node(unreal.MaterialExpressionTextureCoordinate)
    zw = g.node(unreal.MaterialExpressionTextureCoordinate, coordinate_index=1)
    place = g.hlsl(code("fx_ice_place.ush"), {
        "XY": (xy, ""),
        "ZW": (zw, ""),
        "P": (g.node(unreal.MaterialExpressionWorldPosition,
                     world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS), ""),
        "Time": (g.node(unreal.MaterialExpressionTime), ""),
        "Birth": (numbers(g, 0, 4), ""),
        "Way": (numbers(g, 4, 4), ""),
        "Life": (numbers(g, 8, 4), ""),
        "Aim": (numbers(g, 12, 3), ""),
        "Form": (numbers(g, 15, 2), ""),
    }, {"return": 3})
    g.out(place, MP.MP_WORLD_POSITION_OFFSET)
    flat = g.hlsl(FLAT, {"UV": (xy, "")}, {"return": 3})
    g.out(flat, MP.MP_NORMAL)
    look = g.hlsl(code("fx_ice_look.ush"), {
        "XY": (xy, ""),
        "ZW": (zw, ""),
        "Way": (flat, ""),
        "Seed": (to_pixel(g, numbers(g, 15, 1)), ""),
        "Deep": (g.vector("Deep", (0.05, 0.19, 0.36)), ""),
        "Pale": (g.vector("Pale", (0.62, 0.82, 0.95)), ""),
        "Glow": (g.scalar("Glow", 0.55), ""),
    }, {"return": 3, "Light": 3})
    g.out(look, MP.MP_BASE_COLOR)
    g.out(look, MP.MP_EMISSIVE_COLOR, "Light")
    g.out(g.scalar("Rough", 0.16), MP.MP_ROUGHNESS)
    matgraph.finish(m)


def boulder():
    """What a Troll throws (T679): his own boulder with its own picture. The processor moves it: there are few."""
    m = matgraph.material(FOLDER + "M_FxBoulder")
    m.set_editor_property("used_with_instanced_static_meshes", True)
    g = matgraph.Graph(m)
    path = os.path.realpath(os.path.join(HERE, "../../../content/effects/boulder.png"))
    skin = matgraph.import_textures({"T_FxBoulder": (path, "color")}, FOLDER[:-1])["T_FxBoulder"]
    unreal.EditorAssetLibrary.save_loaded_asset(skin)
    # painted as M_LightUnit paints the one in his hand, or it changes colour as it leaves
    look = g.hlsl(code("light_unit_color.ush"), {
        "Paint": (g.node(unreal.MaterialExpressionTextureSample, texture=skin), "RGB"),
        "Team": (g.vector("Team", (0.0, 0.0, 0.0)), ""),
        "Bump": (g.vector("Bump", (0.0, 0.0, 1.0)), ""),
        "Facing": (g.node(unreal.MaterialExpressionVertexNormalWS), ""),
    }, {"return": 3})
    g.out(look, MP.MP_BASE_COLOR)
    g.out(g.scalar("Rough", 0.85), MP.MP_ROUGHNESS)
    matgraph.finish(m)


def thrown():
    """Somebody who is shot out of a machine (T675): his own picture, his cloth in the colour of the side as M_LightUnit
    draws it. The card moves and turns him all the way and lays him down, like the arrows."""
    file = os.path.realpath(os.path.join(HERE, "../../../content/effects/goblin-color.png"))
    paint = matgraph.import_textures({"T_FxGoblin": (file, "color")}, FOLDER[:-1])["T_FxGoblin"]
    paint.set_editor_property("never_stream", True)  # the instance is as large as his way, so the engine would load a small one
    unreal.EditorAssetLibrary.save_loaded_asset(paint)
    m = matgraph.material(FOLDER + "M_FxThrown")
    m.set_editor_property("used_with_instanced_static_meshes", True)
    m.set_editor_property("tangent_space_normal", False)
    g = matgraph.Graph(m)
    place = g.hlsl(code("fx_thrown_place.ush"), {
        "XY": (g.node(unreal.MaterialExpressionTextureCoordinate, coordinate_index=1), ""),
        "ZW": (g.node(unreal.MaterialExpressionTextureCoordinate, coordinate_index=2), ""),
        "P": (g.node(unreal.MaterialExpressionWorldPosition,
                     world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS), ""),
        "Own": (g.node(unreal.MaterialExpressionVertexNormalWS), ""),
        "Time": (g.node(unreal.MaterialExpressionTime), ""),
        "Birth": (numbers(g, 0, 4), ""),
        "Goal": (numbers(g, 4, 4), ""),
        "Form": (numbers(g, 8, 4), ""),
        "Rest": (numbers(g, 12, 4), ""),
    }, {"return": 3, "Turned": 3})
    g.out(place, MP.MP_WORLD_POSITION_OFFSET)
    facing = to_pixel(g, place, "Turned")
    g.out(facing, MP.MP_NORMAL)
    look = g.hlsl(code("light_unit_color.ush"), {
        "Paint": (g.tex(paint), "RGB"),
        "Team": (to_pixel(g, numbers(g, 16, 3)), ""),
        "Bump": (g.vector("Bump", (0.0, 0.0, 1.0)), ""),
        "Facing": (facing, ""),
    }, {"return": 3})
    g.out(look, MP.MP_BASE_COLOR)
    g.out(g.scalar("Rough", 0.85), MP.MP_ROUGHNESS)
    matgraph.finish(m)


def shape(name, look):
    """A mesh of scripts/blender/make_arrows.py, make_rocks.py, make_ice.py, make_boulder.py or make_goblin.py."""
    task, ui = unreal.AssetImportTask(), unreal.FbxImportUI()
    for key, value in dict(import_mesh=True, import_as_skeletal=False, mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH,
                           import_materials=False, import_textures=False, import_animations=False).items():
        ui.set_editor_property(key, value)
    data = ui.get_editor_property("static_mesh_import_data")
    for key, value in dict(combine_meshes=True, auto_generate_collision=False, generate_lightmap_u_vs=False, remove_degenerates=False,
                           vertex_color_import_option=unreal.VertexColorImportOption.REPLACE).items():
        data.set_editor_property(key, value)
    source = os.path.realpath(os.path.join(HERE, "../../../content/effects", name[5:].lower() + ".fbx"))
    for key, value in dict(filename=source, destination_path=FOLDER[:-1], destination_name=name, automated=True, replace_existing=True, save=False, options=ui).items():
        task.set_editor_property(key, value)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    mesh = unreal.EditorAssetLibrary.load_asset(FOLDER + name)
    if not isinstance(mesh, unreal.StaticMesh):
        raise RuntimeError(f"{name} did not import")
    mesh.set_material(0, unreal.load_asset(FOLDER + look))
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)
    print("shape", name, mesh.get_bounding_box())


def shock():
    m, g = begin("M_FxShock", unreal.BlendMode.BLEND_ADDITIVE)
    m.set_editor_property("disable_depth_test", True)
    look = g.hlsl(code("fx_shock.ush"), {
        "Seen": (seen(g), ""),
        "Time": (g.node(unreal.MaterialExpressionTime), ""),
        "Born": (to_pixel(g, numbers(g, 0, 4)), ""),
        "Life": (to_pixel(g, numbers(g, 4, 4)), ""),
        "Bright": (g.scalar("Bright", 1.0), ""),
    }, {"return": 3})
    g.out(look, MP.MP_EMISSIVE_COLOR)
    matgraph.finish(m)


puff()
stain()
trail()
shaft(False)
shaft(True)
stone()
ice()
thrown()
shock()
boulder()
for each, wears in (("SM_FxArrow", "M_FxShaft"), ("SM_FxBolt", "M_FxShaft"), ("SM_FxSpear", "M_FxShaft"), ("SM_FxBand", "M_FxTrail"), ("SM_FxRock", "M_FxStone"), ("SM_FxIce", "M_FxIce"), ("SM_FxBoulder", "M_FxBoulder"), ("SM_FxGoblin", "M_FxThrown")):
    shape(each, wears)
print("effects made")
