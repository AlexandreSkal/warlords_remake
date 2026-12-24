"""Ground, grass and grass types of the terrain look study (T146).

Runs inside the editor after assets/fetch_polyhaven.py,
terrain/make_terrain_look.py, blender/grass_tufts.py and import_nature.py.
The blending is HLSL text in the .ush files next to this script, so it can
be read and reviewed; the material graph only feeds it.
"""
import importlib
import json
import math
import os
import sys

import unreal

HERE = os.path.dirname(os.path.abspath(sys.argv[0]))
sys.path.insert(0, HERE)
import light_unit_material  # noqa: E402
import matgraph  # noqa: E402
import import_nature  # noqa: E402
importlib.reload(matgraph)
importlib.reload(import_nature)

SRC = matgraph.source_dir()
ROOT = "/Game/Warlords/TerrainLook"
MESHES = "/Game/Warlords/Nature/Meshes"
eal = unreal.EditorAssetLibrary
MP = unreal.MaterialProperty
# short name in the shader -> Poly Haven ground (tile sizes are in the shader)
GROUND = {"Turf": "leafy_grass", "Mud": "brown_mud_03", "Clod": "brown_mud_02", "Burnt": "burned_ground_01",
          "Stony": "brown_mud_rocks_01", "Sand": "aerial_beach_01", "Dry": "dry_ground_rocks", "Snow": "snow_02",
          "Leaf": "forest_leaves_04"}
NOISE = {"NoiseBig": 6100, "NoiseMid": 1450, "NoiseFine": 310}
TUFTS = ("grass_short", "grass_mid", "grass_tall")


def log(msg):
    print(f"[terrain-look] {msg}")


def shader(name):
    return open(os.path.join(HERE, name)).read()


def world_uv(g, cm, include_offsets=True):
    wp = g.node(unreal.MaterialExpressionWorldPosition)
    if not include_offsets:
        wp.set_editor_property("world_position_shader_offset",
                               unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
    xy = g.node(unreal.MaterialExpressionComponentMask, r=True, g=True, b=False, a=False)
    g.link(wp, "", xy, "")
    return g.op(unreal.MaterialExpressionDivide, xy, g.const(float(cm)))


def textures():
    files = {"T_Macro": (os.path.join(SRC, "Terrain/Textures/T_Macro.png"), "mask")}
    for ph in GROUND.values():
        for short, kind in (("diff", "color"), ("nor_dx", "normal"), ("arm", "mask")):
            files[f"T_{ph}_{short}"] = (os.path.join(SRC, "PolyHaven", ph, f"{ph}_{short}_2k.jpg"), kind)
    have = {n: eal.load_asset(f"{ROOT}/Textures/{n}") for n in files if eal.does_asset_exist(f"{ROOT}/Textures/{n}")}
    if len(have) == len(files) and "--reimport" not in sys.argv:
        return have
    return matgraph.import_textures(files, f"{ROOT}/Textures")


def grass_types(meshes, mats):
    """Most of the meadow stands still; a taller part of it moves, which is
    what the eye follows. Rows: mesh, material, tufts per 100 m2 (a 10 x 10 m
    square), scale range, shadow."""
    near, stones = 16000, 14000
    weed = eal.load_asset(f"{MESHES}/SM_weed_plant_02_a")
    spec = {
        "GT_Meadow": [(meshes["grass_short"], "M_GrassStill", 420, (0.8, 1.35), near, False),
                      (meshes["grass_mid"], "M_GrassStill", 170, (0.7, 1.2), near, True),
                      (meshes["grass_mid"], "M_GrassBlade", 170, (0.9, 1.4), near, True)],
        "GT_Tall": [(meshes["grass_tall"], "M_GrassBlade", 130, (0.7, 1.25), near, True),
                    (weed, None, 25, (1.2, 2.2), 12000, True)],
        "GT_Dry": [(meshes["grass_tall"], "MI_GrassStraw", 90, (0.7, 1.4), near, True)],
        "GT_Reeds": [(meshes["grass_tall"], "MI_GrassReed", 170, (1.1, 2.6), near, True)],
        "GT_Stones": [(eal.load_asset(f"{MESHES}/SM_namaqualand_stones_01_{k}"), None, 22, (0.7, 2.6), stones, True)
                      for k in "abcde"],
    }
    out = {}
    for name, rows in spec.items():
        path = f"{ROOT}/{name}"
        gt = eal.load_asset(path) if eal.does_asset_exist(path) else matgraph.tools.create_asset(
            name, ROOT, unreal.LandscapeGrassType, unreal.LandscapeGrassTypeFactory())
        kinds = []
        for mesh, mat, density, (lo, hi), cull, shadow in rows:
            if mesh is None:
                raise RuntimeError(f"{name}: mesh missing")
            v = matgraph.struct(
                unreal.GrassVariety, grass_mesh=mesh, override_materials=[mats[mat]] if mat else [],
                grass_density=unreal.PerPlatformFloat(density), grass_density_quality=unreal.PerQualityLevelFloat(density),
                scale_x=unreal.FloatInterval(lo, hi), random_rotation=True, align_to_surface=True,
                cast_dynamic_shadow=shadow)
            for key in ("start_cull_distance", "end_cull_distance"):
                far = int(cull * (0.8 if key.startswith("start") else 1))
                v.set_editor_property(key, unreal.PerPlatformInt(far))
                v.set_editor_property(key + "_quality", unreal.PerQualityLevelInt(far))
            kinds.append(v)
        gt.set_editor_property("grass_varieties", kinds)
        eal.save_loaded_asset(gt)
        out[name] = gt
    return out


def zone_at(g, name):
    """World x, y and radius (cm) of a zone, as make_terrain_look.py laid it out."""
    (right, up), radius = json.load(open(os.path.join(SRC, "TerrainLook/scatter.json")))["zones"][name]
    a = math.radians(135)
    return g.node(unreal.MaterialExpressionConstant3Vector, constant=unreal.LinearColor(
        100 * (up * math.cos(a) - right * math.sin(a)), 100 * (up * math.sin(a) + right * math.cos(a)), 100 * radius, 0))


def ground(tex, types):
    m = matgraph.material(f"{ROOT}/M_TerrainLook")
    g = matgraph.Graph(m)
    inputs = {"P": (g.node(unreal.MaterialExpressionWorldPosition), ""),
              "DesertAt": (zone_at(g, "Desert"), ""), "SnowAt": (zone_at(g, "Snow"), "")}
    for layer in ("Grass", "Forest", "Desert", "Snow", "Swamp", "Dead", "Road"):
        inputs["W" + layer] = (g.node(unreal.MaterialExpressionLandscapeLayerSample, parameter_name=layer,
                                      preview_weight=1.0 if layer == "Grass" else 0.0), "")
    for name, cm in NOISE.items():
        inputs[name] = (g.tex(tex["T_Macro"], world_uv(g, cm)), "R")
    for key, ph in GROUND.items():
        for letter, short in (("C", "diff"), ("N", "nor_dx"), ("A", "arm")):
            t = tex[f"T_{ph}_{short}"]
            inputs[key + letter] = (g.node(unreal.MaterialExpressionTextureObject, texture=t,
                                           sampler_type=matgraph.KINDS[matgraph.kind_of(t)][3]), "")
    inputs["LookTint"] = light_unit_material.look(g, "GroundTint")
    inputs["LookShade"] = light_unit_material.look(g, "GroundShade")
    grasses = ("Meadow", "Tall", "Stones", "Dry", "Reeds")
    e = g.hlsl(shader("terrain_look_ground.ush"), inputs,
               {"return": 3, "OutNormal": 3, "OutRough": 1, "OutAO": 1, **{"Out" + n: 1 for n in grasses}})
    g.out(e, MP.MP_BASE_COLOR, "return")
    g.out(e, MP.MP_NORMAL, "OutNormal")
    g.out(e, MP.MP_ROUGHNESS, "OutRough")
    g.out(e, MP.MP_AMBIENT_OCCLUSION, "OutAO")
    out = g.node(unreal.MaterialExpressionLandscapeGrassOutput, grass_types=[
        matgraph.struct(unreal.GrassInput, name=n, grass_type=types["GT_" + n]) for n in grasses])
    for n in grasses:
        g.link(e, "Out" + n, out, n)
    matgraph.finish(m)
    log("M_TerrainLook built")


def water():
    """Murky water that thins out at the shore, for the lake and the swamp."""
    ripple = matgraph.import_textures(
        {"T_Ripple_N": (os.path.join(SRC, "Terrain/Textures/T_Ripple_N.png"), "normal")}, f"{ROOT}/Textures")["T_Ripple_N"]
    m = matgraph.material(f"{ROOT}/M_LookWater")
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_SINGLE_LAYER_WATER)
    g = matgraph.Graph(m)
    normals = []
    for cm, sx, sy in ((900, 0.018, 0.010), (380, -0.014, 0.020)):
        pan = g.node(unreal.MaterialExpressionPanner, speed_x=sx, speed_y=sy)
        g.link(world_uv(g, cm), "", pan, "Coordinate")
        normals.append(g.tex(ripple, pan))
    flat = g.node(unreal.MaterialExpressionConstant3Vector, constant=unreal.LinearColor(0, 0, 1, 0))
    g.out(g.lerp(flat, g.lerp(normals[0], normals[1], 0.5, "RGB", "RGB"), 0.4), MP.MP_NORMAL)
    g.out(g.const(0.05), MP.MP_ROUGHNESS)
    g.out(g.const(0.5), MP.MP_SPECULAR)
    g.out(g.const(0.0), MP.MP_OPACITY)  # 1, the default, hides the volume under a black skin
    body = g.node(unreal.MaterialExpressionSingleLayerWaterMaterialOutput)
    # per centimetre: red dies first, so depth turns the mud green, then dark
    for name, rgb in (("ScatteringCoefficients", (0.00022, 0.00042, 0.00040)), ("AbsorptionCoefficients", (0.0150, 0.0080, 0.0095))):
        g.link(g.node(unreal.MaterialExpressionConstant3Vector, constant=unreal.LinearColor(*rgb, 0)), "", body, name)
    matgraph.finish(m)
    log("M_LookWater built")


def blade(name, tex, wind):
    m = matgraph.material(f"{ROOT}/{name}")
    m.set_editor_property("two_sided", True)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
    m.set_editor_property("used_with_instanced_static_meshes", True)
    g = matgraph.Graph(m)
    uv = g.node(unreal.MaterialExpressionTextureCoordinate)
    noise = {n: (g.tex(tex["T_Macro"], world_uv(g, NOISE[n])), "R") for n in ("NoiseBig", "NoiseMid")}
    inputs = {"UV": (uv, ""), "Rand": (g.node(unreal.MaterialExpressionPerInstanceRandom), ""),
              "Tint": (g.vector("Tint", (1.0, 1.0, 1.0)), ""),
              "LookTint": light_unit_material.look(g, "GrassTint"), **noise}
    e = g.hlsl(shader("terrain_look_grass.ush"), inputs, {"return": 3, "OutSub": 3})
    g.out(e, MP.MP_BASE_COLOR, "return")
    g.out(e, MP.MP_SUBSURFACE_COLOR, "OutSub")
    g.out(g.const(0.62), MP.MP_ROUGHNESS)
    g.out(g.const(0.25), MP.MP_SPECULAR)
    if wind:
        wp = g.node(unreal.MaterialExpressionWorldPosition, world_position_shader_offset=
                    unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
        g.out(g.hlsl(shader("terrain_look_wind.ush"),
                     {"UV": (uv, ""), "P": (wp, ""), "T": (g.node(unreal.MaterialExpressionTime), ""),
                      "Strength": (g.scalar("WindStrength", 1.0), "")}, {"return": 3}), MP.MP_WORLD_POSITION_OFFSET)
    matgraph.finish(m)
    return m


def grass(tex):
    mats = {"M_GrassBlade": blade("M_GrassBlade", tex, True), "M_GrassStill": blade("M_GrassStill", tex, False)}
    for name, tint in (("MI_GrassStraw", (1.9, 1.25, 0.95)), ("MI_GrassReed", (0.95, 0.72, 0.60))):
        path = f"{ROOT}/{name}"
        mi = eal.load_asset(path) if eal.does_asset_exist(path) else matgraph.tools.create_asset(
            name, ROOT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        matgraph.mel.set_material_instance_parent(mi, mats["M_GrassBlade"])
        matgraph.mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(*tint, 1))
        eal.save_loaded_asset(mi)
        mats[name] = mi
    out = {}
    for name in TUFTS:
        target = f"{ROOT}/SM_{name}"
        if eal.does_asset_exist(target) and "--reimport" not in sys.argv:
            out[name] = eal.load_asset(target)
            continue
        mesh = import_nature.import_mesh(os.path.join(SRC, "TerrainLook/grass", name + ".fbx"), target)
        mesh.set_material(0, mats["M_GrassBlade"])
        nanite = mesh.get_editor_property("nanite_settings")
        nanite.set_editor_property("enabled", False)
        mesh.set_editor_property("nanite_settings", nanite)
        eal.save_loaded_asset(mesh)
        size = mesh.get_bounds().box_extent * 2
        log(f"SM_{name}: {size.x:.0f} x {size.y:.0f} x {size.z:.0f} cm")
        out[name] = mesh
    return out, mats


# The scanned rocks are sandy yellow; this ground needs dark stone.
rock = eal.load_asset("/Game/Warlords/Nature/Materials/MI_RockMoss")
unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(
    rock, "Tint", unreal.LinearColor(0.22, 0.24, 0.27, 1))
eal.save_loaded_asset(rock)
tex = textures()
ground(tex, grass_types(*grass(tex)))
water()
