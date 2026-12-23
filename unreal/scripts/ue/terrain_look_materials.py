"""Ground, grass and grass types of the terrain look study (T146).

Runs inside the editor after assets/fetch_polyhaven.py,
terrain/make_terrain_look.py, blender/grass_tufts.py and import_nature.py.
The blending is HLSL text in the .ush files next to this script, so it can
be read and reviewed; the material graph only feeds it.
"""
import importlib
import os
import sys

import unreal

HERE = os.path.dirname(os.path.abspath(sys.argv[0]))
sys.path.insert(0, HERE)
import matgraph  # noqa: E402
import import_nature  # noqa: E402
importlib.reload(matgraph)
importlib.reload(import_nature)

SRC = matgraph.source_dir()
ROOT = "/Game/Warlords/TerrainLook"
MESHES = "/Game/Warlords/Nature/Meshes"
eal = unreal.EditorAssetLibrary
MP = unreal.MaterialProperty
# short name in the shader -> (Poly Haven ground, centimetres per tile)
GROUND = {"Turf": ("leafy_grass", 420), "Mud": ("brown_mud_03", 520), "Clod": ("brown_mud_02", 450),
          "Burnt": ("burned_ground_01", 380), "Stony": ("brown_mud_rocks_01", 330)}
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
    for ph, _ in GROUND.values():
        for short, kind in (("diff", "color"), ("nor_dx", "normal"), ("arm", "mask")):
            files[f"T_{ph}_{short}"] = (os.path.join(SRC, "PolyHaven", ph, f"{ph}_{short}_2k.jpg"), kind)
    have = {n: eal.load_asset(f"{ROOT}/Textures/{n}") for n in files if eal.does_asset_exist(f"{ROOT}/Textures/{n}")}
    if len(have) == len(files) and "--reimport" not in sys.argv:
        return have
    return matgraph.import_textures(files, f"{ROOT}/Textures")


def grass_types(meshes):
    # mesh, tufts per 100 m2 (a 10 x 10 m square), scale range, cull distance (cm), shadow
    spec = {
        "GT_Meadow": [(meshes["grass_short"], 650, (0.8, 1.35), 16000, True),
                      (meshes["grass_mid"], 480, (0.7, 1.3), 16000, True)],
        "GT_Tall": [(meshes["grass_tall"], 130, (0.7, 1.25), 16000, True),
                    (eal.load_asset(f"{MESHES}/SM_weed_plant_02_a"), 25, (1.2, 2.4), 12000, True)],
        "GT_Stones": [(eal.load_asset(f"{MESHES}/SM_namaqualand_stones_01_{k}"), 22, (0.7, 2.6), 14000, True)
                      for k in "abcde"],
    }
    out = {}
    for name, rows in spec.items():
        path = f"{ROOT}/{name}"
        gt = eal.load_asset(path) if eal.does_asset_exist(path) else matgraph.tools.create_asset(
            name, ROOT, unreal.LandscapeGrassType, unreal.LandscapeGrassTypeFactory())
        kinds = []
        for mesh, density, (lo, hi), cull, shadow in rows:
            if mesh is None:
                raise RuntimeError(f"{name}: mesh missing")
            v = unreal.GrassVariety()
            v.set_editor_property("grass_mesh", mesh)
            v.set_editor_property("grass_density", unreal.PerPlatformFloat(density))
            v.set_editor_property("grass_density_quality", unreal.PerQualityLevelFloat(density))
            for key in ("start_cull_distance", "end_cull_distance"):
                far = int(cull * (0.8 if key.startswith("start") else 1))
                v.set_editor_property(key, unreal.PerPlatformInt(far))
                v.set_editor_property(key + "_quality", unreal.PerQualityLevelInt(far))
            v.set_editor_property("scale_x", unreal.FloatInterval(lo, hi))
            v.set_editor_property("random_rotation", True)
            v.set_editor_property("align_to_surface", True)
            v.set_editor_property("cast_dynamic_shadow", shadow)
            kinds.append(v)
        gt.set_editor_property("grass_varieties", kinds)
        eal.save_loaded_asset(gt)
        out[name] = gt
    return out


def ground(tex, types):
    m = matgraph.material(f"{ROOT}/M_TerrainLook")
    g = matgraph.Graph(m)
    inputs = {}
    for layer in ("Road", "Dead", "Grass"):
        inputs["W" + layer] = (g.node(unreal.MaterialExpressionLandscapeLayerSample, parameter_name=layer,
                                      preview_weight=1.0 if layer == "Grass" else 0.0), "")
    for name, cm in NOISE.items():
        inputs[name] = (g.tex(tex["T_Macro"], world_uv(g, cm)), "R")
    for key, (ph, cm) in GROUND.items():
        uv = world_uv(g, cm)
        inputs[key + "C"] = (g.tex(tex[f"T_{ph}_diff"], uv), "RGB")
        inputs[key + "N"] = (g.tex(tex[f"T_{ph}_nor_dx"], uv), "RGB")
        inputs[key + "A"] = (g.tex(tex[f"T_{ph}_arm"], uv), "RGB")
    e = g.hlsl(shader("terrain_look_ground.ush"), inputs,
               {"return": 3, "OutNormal": 3, "OutRough": 1, "OutAO": 1, "OutMeadow": 1, "OutTall": 1, "OutStones": 1})
    g.out(e, MP.MP_BASE_COLOR, "return")
    g.out(e, MP.MP_NORMAL, "OutNormal")
    g.out(e, MP.MP_ROUGHNESS, "OutRough")
    g.out(e, MP.MP_AMBIENT_OCCLUSION, "OutAO")
    out = g.node(unreal.MaterialExpressionLandscapeGrassOutput, grass_types=[
        matgraph.struct(unreal.GrassInput, name=n, grass_type=types[t]) for n, t in
        (("Meadow", "GT_Meadow"), ("Tall", "GT_Tall"), ("Stones", "GT_Stones"))])
    for n in ("Meadow", "Tall", "Stones"):
        g.link(e, "Out" + n, out, n)
    matgraph.finish(m)
    log("M_TerrainLook built")


def grass(tex):
    m = matgraph.material(f"{ROOT}/M_GrassBlade")
    m.set_editor_property("two_sided", True)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
    m.set_editor_property("used_with_instanced_static_meshes", True)
    g = matgraph.Graph(m)
    uv = g.node(unreal.MaterialExpressionTextureCoordinate)
    noise = {n: (g.tex(tex["T_Macro"], world_uv(g, NOISE[n])), "R") for n in ("NoiseBig", "NoiseMid")}
    inputs = {"UV": (uv, ""), "Rand": (g.node(unreal.MaterialExpressionPerInstanceRandom), ""), **noise}
    e = g.hlsl(shader("terrain_look_grass.ush"), inputs, {"return": 3, "OutSub": 3})
    g.out(e, MP.MP_BASE_COLOR, "return")
    g.out(e, MP.MP_SUBSURFACE_COLOR, "OutSub")
    g.out(g.const(0.62), MP.MP_ROUGHNESS)
    g.out(g.const(0.25), MP.MP_SPECULAR)
    wp = g.node(unreal.MaterialExpressionWorldPosition, world_position_shader_offset=
                unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
    wind = g.hlsl(shader("terrain_look_wind.ush"),
                  {"UV": (uv, ""), "P": (wp, ""), "T": (g.node(unreal.MaterialExpressionTime), ""),
                   "Strength": (g.scalar("WindStrength", 1.0), "")}, {"return": 3})
    g.out(wind, MP.MP_WORLD_POSITION_OFFSET)
    matgraph.finish(m)
    out = {}
    for name in TUFTS:
        target = f"{ROOT}/SM_{name}"
        if eal.does_asset_exist(target) and "--reimport" not in sys.argv:
            out[name] = eal.load_asset(target)
            continue
        mesh = import_nature.import_mesh(os.path.join(SRC, "TerrainLook/grass", name + ".fbx"), target)
        mesh.set_material(0, m)
        nanite = mesh.get_editor_property("nanite_settings")
        nanite.set_editor_property("enabled", False)
        mesh.set_editor_property("nanite_settings", nanite)
        eal.save_loaded_asset(mesh)
        size = mesh.get_bounds().box_extent * 2
        log(f"SM_{name}: {size.x:.0f} x {size.y:.0f} x {size.z:.0f} cm")
        out[name] = mesh
    return out


# The scanned rocks are sandy yellow; this ground needs dark stone.
rock = eal.load_asset("/Game/Warlords/Nature/Materials/MI_RockMoss")
unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(
    rock, "Tint", unreal.LinearColor(0.22, 0.24, 0.27, 1))
eal.save_loaded_asset(rock)
tex = textures()
ground(tex, grass_types(grass(tex)))
