"""Materials, plants and rocks of L_Westeros (T269), all in /Game/Warlords/Westeros.
Runs in scripts/headless.sh after make_leaf_sprays.py, westeros_plants.py,
split_for_unreal.py and make_westeros.py. --look makes only the materials,
--only=Fern,Agave takes only those plants again."""
import glob
import importlib
import os
import sys

import unreal

HERE = os.path.dirname(os.path.abspath(sys.argv[0]))
sys.path.insert(0, HERE)
import import_nature  # noqa: E402
import matgraph  # noqa: E402

importlib.reload(matgraph)
importlib.reload(import_nature)
MP, eal, mel = unreal.MaterialProperty, unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
SRC = matgraph.source_dir()
W, PH = f"{SRC}/Westeros", f"{SRC}/PolyHaven"
ROOT = "/Game/Warlords/Westeros"
LOOK = "/Game/Warlords/TerrainLook"
SIZE = 25200.0  # cm, side of the map

GROUND = {"Turf": "laid_grass", "Mud": "brown_mud_03", "Stony": "brown_mud_rocks_01", "Sand": "aerial_beach_01",
          "Dry": "dry_ground_rocks", "Gravel": "sandy_gravel_02", "Snow": "snow_02", "Cliff": "aerial_rocks_02", "Leaf": "forest_leaves_04"}
NOISE = {"NoiseBig": 6100, "NoiseMid": 1450, "NoiseFine": 310}
# Looks of leaves: picture -> look -> how much colour stays, two colours the
# single plants differ between, snow. Numbers over 1 lighten.
LEAVES = {
    "pine": {"": (0.45, (1.35, 1.65, 1.62), (1.05, 1.40, 1.30), 0), "snow": (0.35, (0.75, 0.92, 1.05), (0.60, 0.80, 0.95), 0.95)},
    "small": {"north": (0.45, (0.62, 0.78, 0.58), (0.46, 0.64, 0.52), 0), "snow": (0.35, (0.55, 0.66, 0.68), (0.44, 0.55, 0.58), 0.50),
              "south": (0.50, (1.15, 1.20, 0.72), (0.85, 1.00, 0.62), 0), "dry": (0.45, (1.05, 0.86, 0.52), (0.85, 0.75, 0.48), 0)},
    "narrow": {"south": (0.55, (0.62, 0.76, 0.54), (0.48, 0.64, 0.48), 0)},
    "broad": {"south": (0.55, (1.00, 1.10, 0.66), (0.78, 0.92, 0.58), 0), "autumn": (0.0, (2.10, 0.92, 0.22), (1.90, 1.15, 0.30), 0)},
    "needle": {"rust": (0.35, (3.1, 1.25, 0.62), (2.3, 1.50, 0.72), 0), "rose": (0.25, (3.4, 1.75, 1.90), (2.3, 1.75, 1.15), 0),
               "violet": (0.10, (1.95, 1.60, 2.85), (1.60, 1.70, 1.70), 0), "dry": (0.2, (2.3, 1.80, 0.95), (1.9, 1.6, 0.9), 0)},
    "fern": {"north": (0.6, (0.42, 0.50, 0.36), (0.36, 0.40, 0.26), 0), "south": (0.4, (0.85, 0.80, 0.42), (0.62, 0.68, 0.36), 0)},
    "aloe": {"sun": (0.6, (0.62, 0.70, 0.52), (0.50, 0.60, 0.46), 0)},
    "quiver": {"sun": (0.7, (0.90, 0.90, 0.72), (0.75, 0.80, 0.62), 0)},
    "agave": {"sun": (1.0, (0.13, 0.20, 0.13), (0.16, 0.21, 0.12), 0)},
}
PICTURE = {"Pine": "pine", "Bush": "small", "Thorn": "small", "Cypress": "narrow", "Crooked": "broad", "Heath": "needle", "Fern": "fern",
           "Quiver_A": "aloe", "Quiver_B": "quiver", "Agave": "agave"}
# Rock: colour that stays, tint, snow on top.
ROCKS = {"dark": (0.25, (0.40, 0.42, 0.45), 0), "snow": (0.20, (0.42, 0.45, 0.50), 1.0), "sun": (0.55, (1.05, 0.86, 0.60), 0)}
ROCK_FILES = ["rock_moss_set_01", "rock_moss_set_02", "rock_face_01", "rock_face_02", "namaqualand_boulder_03", "namaqualand_boulder_04",
              "namaqualand_boulder_05", "namaqualand_cliff_01", "dead_tree_trunk_02", "tree_stump_01"]
ONLY = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), None)  # plants to import again
PINES = "/Game/Warlords/QuietTrees"


def world_uv(g, cm):
    xy = g.node(unreal.MaterialExpressionComponentMask, r=True, g=True, b=False, a=False)
    g.link(g.node(unreal.MaterialExpressionWorldPosition), "", xy, "")
    return g.op(unreal.MaterialExpressionDivide, xy, g.const(float(cm)))


def biome(g, tex):
    """The picture of the environments, laid over the whole map."""
    uv = g.op(unreal.MaterialExpressionAdd, world_uv(g, SIZE), g.const(0.5))
    e = g.tex(tex, uv)
    e.set_editor_property("sampler_source", unreal.SamplerSourceMode.SSM_CLAMP_WORLD_GROUP_SETTINGS)
    return e


def have(files, where):
    """Import what is not there yet; --reimport takes all again."""
    out = {n: eal.load_asset(f"{where}/{n}") for n in files if eal.does_asset_exist(f"{where}/{n}") and "--reimport" not in sys.argv}
    new = {n: f for n, f in files.items() if n not in out}
    if new:
        out.update(matgraph.import_textures(new, where))
    return out


def ground_types():
    """A few tufts give the laid grass an outline: moss in the north, high straw in the south."""
    mats = {}
    for name, tint in (("MI_Moss", (0.62, 0.86, 0.62)), ("MI_Straw", (2.0, 1.55, 0.80)), ("MI_StrawPale", (2.9, 2.30, 1.35))):
        mats[name] = instance(name, eal.load_asset(f"{LOOK}/M_GrassStill"), vectors={"Tint": tint})
    short, mid, tall = (eal.load_asset(f"{LOOK}/SM_grass_{k}") for k in ("short", "mid", "tall"))
    stones = [eal.load_asset(f"/Game/Warlords/Nature/Meshes/SM_namaqualand_stones_01_{k}") for k in "abcde"]
    rows = {"Moss": [(short, "MI_Moss", 190, (0.9, 1.5), False), (mid, "MI_Moss", 80, (0.7, 1.4), True)],
            "Straw": [(mid, "MI_Straw", 170, (1.0, 1.9), True), (tall, "MI_Straw", 150, (1.0, 1.9), True), (tall, "MI_StrawPale", 80, (1.1, 2.2), True)],
            "Stones": [(s, None, 20, (0.6, 2.4), True) for s in stones]}
    out = {}
    for name, kinds in rows.items():
        path = f"{ROOT}/GT_West{name}"
        gt = eal.load_asset(path) if eal.does_asset_exist(path) else matgraph.tools.create_asset(
            f"GT_West{name}", ROOT, unreal.LandscapeGrassType, unreal.LandscapeGrassTypeFactory())
        made = []
        for mesh, mat, density, (lo, hi), shadow in kinds:
            v = matgraph.struct(unreal.GrassVariety, grass_mesh=mesh, override_materials=[mats[mat]] if mat else [],
                                grass_density=unreal.PerPlatformFloat(density), grass_density_quality=unreal.PerQualityLevelFloat(density),
                                scale_x=unreal.FloatInterval(lo, hi), random_rotation=True, align_to_surface=True, cast_dynamic_shadow=shadow)
            for key, far in (("start_cull_distance", 12500), ("end_cull_distance", 15500)):
                v.set_editor_property(key, unreal.PerPlatformInt(far))
                v.set_editor_property(key + "_quality", unreal.PerQualityLevelInt(far))
            made.append(v)
        gt.set_editor_property("grass_varieties", made)
        eal.save_loaded_asset(gt)
        out[name] = gt
    return out


def instance(name, parent, scalars=None, vectors=None, textures=None):
    path = f"{ROOT}/Materials/{name}"
    mi = eal.load_asset(path) if eal.does_asset_exist(path) else matgraph.tools.create_asset(
        name, f"{ROOT}/Materials", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, parent)
    for k, v in (scalars or {}).items():
        mel.set_material_instance_scalar_parameter_value(mi, k, float(v))
    for k, v in (vectors or {}).items():
        mel.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(*v, 1))
    for k, v in (textures or {}).items():
        mel.set_material_instance_texture_parameter_value(mi, k, v)
    mel.update_material_instance(mi)
    eal.save_loaded_asset(mi)
    return mi


def ground(shared):
    files = {}
    for ph in GROUND.values():
        folder = f"{SRC}/TerrainLook/laid_grass" if ph == "laid_grass" else f"{PH}/{ph}"
        for short, kind in (("diff", "color"), ("nor_dx", "normal"), ("arm", "mask")):
            files[f"T_{ph}_{short}"] = (sorted(glob.glob(f"{folder}/{ph}_{short}*"))[0], kind)
    tex = {}
    for name, spec in files.items():  # those of L_TerrainLook are used from there
        old = f"{LOOK}/Textures/{name}"
        tex[name] = eal.load_asset(old) if eal.does_asset_exist(old) else have({name: spec}, f"{ROOT}/Textures")[name]
    m = matgraph.material(f"{ROOT}/M_WestGround")
    g = matgraph.Graph(m)
    inputs = {"P": (g.node(unreal.MaterialExpressionWorldPosition), ""), "Biome": (biome(g, shared["T_WestBiome"]), "RGB")}
    for layer in ("Grass", "Forest", "Straw", "Sand", "Snow", "Rock", "Road"):
        if layer != "Grass":
            inputs["W" + layer] = (g.node(unreal.MaterialExpressionLandscapeLayerSample, parameter_name=layer, preview_weight=0.0), "")
    inputs["WGrass"] = (g.node(unreal.MaterialExpressionLandscapeLayerSample, parameter_name="Grass", preview_weight=1.0), "")
    macro = eal.load_asset(f"{LOOK}/Textures/T_Macro")
    for name, cm in NOISE.items():
        inputs[name] = (g.tex(macro, world_uv(g, cm)), "R")
    for key, ph in GROUND.items():
        for letter, short in (("C", "diff"), ("N", "nor_dx"), ("A", "arm")):
            t = tex[f"T_{ph}_{short}"]
            inputs[key + letter] = (g.node(unreal.MaterialExpressionTextureObject, texture=t, sampler_type=matgraph.KINDS[matgraph.kind_of(t)][3]), "")
    kinds = ("Moss", "Straw", "Stones")
    e = g.hlsl(open(f"{HERE}/westeros_ground.ush").read(), inputs, {"return": 3, "OutNormal": 3, "OutRough": 1, "OutAO": 1, **{"Out" + n: 1 for n in kinds}})
    for prop, out in ((MP.MP_BASE_COLOR, "return"), (MP.MP_NORMAL, "OutNormal"), (MP.MP_ROUGHNESS, "OutRough"), (MP.MP_AMBIENT_OCCLUSION, "OutAO")):
        g.out(e, prop, out)
    types = ground_types()
    out = g.node(unreal.MaterialExpressionLandscapeGrassOutput, grass_types=[
        matgraph.struct(unreal.GrassInput, name=n, grass_type=types[n]) for n in kinds])
    for n in kinds:
        g.link(e, "Out" + n, out, n)
    matgraph.finish(m)


def snow_over(g, colour, amount, facing, start=0.50):
    """facing: how much a point looks up, 0 to 1."""
    k = g.hlsl(f"return saturate((Up - {start} + (Lum - 0.20) * 1.6) * 2.6) * Amount;", {"Up": (facing, ""), "Lum": (colour, ""), "Amount": (amount, "")}, {"return": 1})
    white = g.node(unreal.MaterialExpressionConstant3Vector, constant=unreal.LinearColor(0.50, 0.55, 0.60, 0))
    return g.lerp(colour, white, k)


def up(g, normal):
    z = g.node(unreal.MaterialExpressionComponentMask, r=False, g=False, b=True, a=False)
    g.link(normal, "", z, "")
    return g.node(unreal.MaterialExpressionSaturate) if False else z


def leaf_master(diff, mask):
    m = matgraph.material(f"{ROOT}/Materials/M_WestLeaf")
    m.set_editor_property("used_with_instanced_static_meshes", True)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
    m.set_editor_property("opacity_mask_clip_value", 0.4)
    m.set_editor_property("two_sided", True)
    m.set_editor_property("tangent_space_normal", False)
    g = matgraph.Graph(m)
    grey = g.node(unreal.MaterialExpressionDesaturation)
    g.link(g.tex(diff, param="Picture"), "RGB", grey, "")
    g.link(g.scalar("LessColour", 0.5), "", grey, "Fraction")
    rand = g.node(unreal.MaterialExpressionPerInstanceRandom)
    tint = g.lerp(g.vector("Colour", (1, 1, 1)), g.vector("Colour2", (1, 1, 1)), rand)
    c = g.op(unreal.MaterialExpressionMultiply, grey, tint)
    c = g.op(unreal.MaterialExpressionMultiply, c, g.lerp(g.const(0.82), g.const(1.18), rand))
    normal = g.node(unreal.MaterialExpressionVertexNormalWS)
    c = snow_over(g, c, g.scalar("Snow", 0), up(g, normal), 0.12)
    c = g.op(unreal.MaterialExpressionMultiply, c, g.node(unreal.MaterialExpressionVertexColor), b_out="R")
    g.out(c, MP.MP_BASE_COLOR)
    g.out(g.const(0.92), MP.MP_ROUGHNESS)
    g.out(g.const(0.12), MP.MP_SPECULAR)
    g.out(normal, MP.MP_NORMAL)  # the crown's direction, see quiet_trees.py
    g.out(g.tex(mask, param="Mask"), MP.MP_OPACITY_MASK, "R")
    matgraph.finish(m)
    return m


def rock_master(diff, normal, mask):
    m = matgraph.material(f"{ROOT}/Materials/M_WestRock")
    m.set_editor_property("used_with_instanced_static_meshes", True)
    m.set_editor_property("used_with_nanite", True)
    g = matgraph.Graph(m)
    grey = g.node(unreal.MaterialExpressionDesaturation)
    g.link(g.tex(diff, param="BaseColor"), "RGB", grey, "")
    g.link(g.scalar("LessColour", 0.5), "", grey, "Fraction")
    c = g.op(unreal.MaterialExpressionMultiply, grey, g.vector("Colour", (1, 1, 1)))
    c = g.op(unreal.MaterialExpressionMultiply, c, g.lerp(g.const(0.8), g.const(1.2), g.node(unreal.MaterialExpressionPerInstanceRandom)))
    # Moss, or dust, on what looks up.
    facing = up(g, g.node(unreal.MaterialExpressionPixelNormalWS))
    c = snow_over(g, c, g.scalar("Snow", 0), facing)
    g.out(c, MP.MP_BASE_COLOR)
    g.out(g.tex(normal, param="Normal"), MP.MP_NORMAL, "RGB")
    g.out(g.tex(mask, param="Roughness"), MP.MP_ROUGHNESS, "R")
    matgraph.finish(m)
    return m


def water(shared):
    """The sea: green over the sand, dark further out, with foam along the shore."""
    ripple = eal.load_asset(f"{LOOK}/Textures/T_Ripple_N")
    m = matgraph.material(f"{ROOT}/M_WestSea")
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_SINGLE_LAYER_WATER)
    g = matgraph.Graph(m)
    waves = []
    for cm, sx, sy in ((1300, 0.020, 0.012), (520, -0.018, 0.024)):
        pan = g.node(unreal.MaterialExpressionPanner, speed_x=sx, speed_y=sy)
        g.link(world_uv(g, cm), "", pan, "Coordinate")
        waves.append(g.tex(ripple, pan))
    flat = g.node(unreal.MaterialExpressionConstant3Vector, constant=unreal.LinearColor(0, 0, 1, 0))
    g.out(g.lerp(flat, g.lerp(waves[0], waves[1], 0.5, "RGB", "RGB"), 0.75), MP.MP_NORMAL)
    macro = eal.load_asset(f"{LOOK}/Textures/T_Macro")
    drift = g.node(unreal.MaterialExpressionPanner, speed_x=0.010, speed_y=-0.014)
    g.link(world_uv(g, 700), "", drift, "Coordinate")
    foam = g.hlsl("float edge = saturate((Biome.b - 0.70) * 3.6);\n"
                  "float web = saturate(1 - abs(A - 0.5) * 9) * 0.6 + saturate((B - 0.52) * 7);\n"
                  "return saturate(edge * edge * web * 1.3 + saturate((Biome.b - 0.93) * 12) * 0.5 * B);",
                  {"Biome": (biome(g, shared["T_WestBiome"]), "RGB"), "A": (g.tex(macro, world_uv(g, 260)), "R"), "B": (g.tex(macro, drift), "R")}, {"return": 1})
    g.out(g.node(unreal.MaterialExpressionConstant3Vector, constant=unreal.LinearColor(0.62, 0.68, 0.68, 0)), MP.MP_BASE_COLOR)
    g.out(foam, MP.MP_OPACITY)
    g.out(g.lerp(g.const(0.06), g.const(0.8), foam), MP.MP_ROUGHNESS)
    g.out(g.const(0.5), MP.MP_SPECULAR)
    body = g.node(unreal.MaterialExpressionSingleLayerWaterMaterialOutput)
    for name, rgb in (("ScatteringCoefficients", (0.00014, 0.00062, 0.00062)), ("AbsorptionCoefficients", (0.0160, 0.0036, 0.0040))):
        g.link(g.node(unreal.MaterialExpressionConstant3Vector, constant=unreal.LinearColor(*rgb, 0)), "", body, name)
    matgraph.finish(m)


def grade(shared):
    m = matgraph.material(f"{ROOT}/M_WestGrade")
    m.set_editor_property("material_domain", unreal.MaterialDomain.MD_POST_PROCESS)
    m.set_editor_property("blendable_location", unreal.BlendableLocation.BL_SCENE_COLOR_BEFORE_DOF)
    g = matgraph.Graph(m)
    scene = g.node(unreal.MaterialExpressionSceneTexture, scene_texture_id=unreal.SceneTextureId.PPI_POST_PROCESS_INPUT0)
    rgb = g.node(unreal.MaterialExpressionComponentMask, r=True, g=True, b=True, a=False)
    g.link(scene, "Color", rgb, "")
    e = g.hlsl(open(f"{HERE}/westeros_grade.ush").read(), {"C": (rgb, ""), "Biome": (biome(g, shared["T_WestBiome"]), "RGB"), "Amount": (g.scalar("Amount", 1.0), "")}, {"return": 3})
    g.out(e, MP.MP_EMISSIVE_COLOR)
    matgraph.finish(m)


def plant_materials():
    files = {}
    for k in ("small", "narrow", "broad", "needle"):
        files[f"T_spray_{k}_diff"] = (f"{W}/spray_{k}_diff.png", "color")
        files[f"T_spray_{k}_alpha"] = (f"{W}/spray_{k}_alpha.png", "mask")
    files["T_fern_02_diff"] = (f"{PH}/fern_02/textures/fern_02_diff_1k.jpg", "color")
    files["T_fern_02_alpha"] = (f"{PH}/fern_02/textures/fern_02_alpha_1k.png", "mask")
    files["T_quiver_leaf_diff"] = (f"{PH}/quiver_tree_01/textures/quiver_tree_01_leaf_diff_1k.png", "color")
    files["T_quiver_trunk_diff"] = (f"{PH}/quiver_tree_01/textures/quiver_tree_01_trunk_diff_1k.png", "color")
    files["T_quiver_tree_02_diff"] = (f"{PH}/quiver_tree_02/textures/quiver_tree_02_diff_1k.jpg", "color")
    tex = have(files, f"{ROOT}/Textures")
    for n, t in tex.items():
        if n.endswith("_alpha"):  # far mips keep as much leaf as the full picture
            t.set_editor_property("do_scale_mips_for_alpha_coverage", True)
            t.set_editor_property("alpha_coverage_thresholds", unreal.Vector4(0.4, 0.4, 0.4, 0.4))
            eal.save_loaded_asset(t)
    white, solid = eal.load_asset("/Engine/EngineResources/WhiteSquareTexture"), None
    pictures = {k: (tex[f"T_spray_{k}_diff"], tex[f"T_spray_{k}_alpha"]) for k in ("small", "narrow", "broad", "needle")}
    pictures["pine"] = eal.load_asset(f"{PINES}/T_PineBranch_diff"), eal.load_asset(f"{PINES}/T_PineBranch_alpha")
    pictures["fern"] = tex["T_fern_02_diff"], tex["T_fern_02_alpha"]
    pictures["aloe"], pictures["agave"] = (tex["T_quiver_leaf_diff"], solid), (white, solid)
    pictures["quiver"] = tex["T_quiver_tree_02_diff"], solid
    master = leaf_master(*pictures["small"])
    for kind, looks in LEAVES.items():
        for look, (keep, one, two, snow) in looks.items():
            diff, mask = pictures[kind]
            mi = instance(f"MI_{kind}_{look or 'plain'}", master, {"LessColour": 1 - keep, "Snow": snow}, {"Colour": one, "Colour2": two},
                          {"Picture": diff, **({"Mask": mask} if mask else {})})
            if not mask:  # whole leaves of their own shape
                o = mi.get_editor_property("base_property_overrides")
                o.set_editor_property("override_blend_mode", True)
                o.set_editor_property("blend_mode", unreal.BlendMode.BLEND_OPAQUE)
                mi.set_editor_property("base_property_overrides", o)
                mel.update_material_instance(mi)
                eal.save_loaded_asset(mi)


def rock_materials():
    tex = {}
    for name in ROCK_FILES:
        found = {}
        for short, kind in (("diff", "color"), ("nor_gl", "normal_gl"), ("rough", "mask")):
            old = f"/Game/Warlords/Nature/Textures/T_{name}_{short}"
            if eal.does_asset_exist(old):
                found[short] = eal.load_asset(old)
            else:
                n = f"T_{name}_{short}"
                found[short] = have({n: (sorted(glob.glob(f"{PH}/{name}/textures/{name}_{short}_*"))[0], kind)}, f"{ROOT}/Textures")[n]
        tex[name] = found
    master = rock_master(*tex["rock_face_01"].values())
    for name, t in tex.items():
        for look, (keep, tint, snow) in ROCKS.items():
            instance(f"MI_{name}_{look}", master, {"LessColour": 1 - keep, "Snow": snow}, {"Colour": tint}, {"BaseColor": t["diff"], "Normal": t["nor_gl"], "Roughness": t["rough"]})
    bark = eal.load_asset("/Game/Warlords/Nature/Textures/T_fir_tree_01_bark_diff")
    flat, rough = tex["rock_face_01"]["nor_gl"], tex["rock_face_01"]["rough"]
    instance("MI_bark", master, {"LessColour": 0.6, "Snow": 0}, {"Colour": (0.55, 0.50, 0.46)}, {"BaseColor": bark, "Normal": flat, "Roughness": rough})
    instance("MI_bark_pale", master, {"LessColour": 0.5, "Snow": 0}, {"Colour": (0.85, 0.75, 0.62)},
             {"BaseColor": eal.load_asset(f"{ROOT}/Textures/T_quiver_trunk_diff"), "Normal": flat, "Roughness": rough})


def plant_meshes():
    sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    for path in sorted(glob.glob(f"{W}/*_LOD0.fbx")):
        name = os.path.basename(path)[:-len("_LOD0.fbx")]
        if ONLY and name not in ONLY:
            continue
        t, ui = unreal.AssetImportTask(), unreal.FbxImportUI()
        for k, v in dict(import_mesh=True, import_as_skeletal=False, import_materials=False, import_textures=False).items():
            ui.set_editor_property(k, v)
        d = ui.get_editor_property("static_mesh_import_data")
        for k, v in dict(normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS, vertex_color_import_option=unreal.VertexColorImportOption.REPLACE,
                         auto_generate_collision=False, generate_lightmap_u_vs=False, build_nanite=False).items():
            d.set_editor_property(k, v)
        for k, v in dict(filename=path, destination_path=f"{ROOT}/Meshes", destination_name=f"SM_{name}", replace_existing=True, automated=True, save=False,
                         factory=unreal.FbxFactory(), options=ui).items():
            t.set_editor_property(k, v)
        matgraph.tools.import_asset_tasks([t])
        mesh = eal.load_asset(f"{ROOT}/Meshes/SM_{name}")
        nanite = mesh.get_editor_property("nanite_settings")
        nanite.set_editor_property("enabled", False)
        mesh.set_editor_property("nanite_settings", nanite)
        for lod in (1, 2):
            if sub.import_lod(mesh, lod, path.replace("_LOD0", f"_LOD{lod}")) != lod:
                raise RuntimeError(f"{name}: level {lod} did not import")
        tall = "Heath" in name or "Fern" in name or "Agave" in name
        sub.set_lod_screen_sizes(mesh, [1.0, 0.10, 0.035] if tall else [1.0, 0.18, 0.08])
        kind = PICTURE.get(name) or PICTURE[name.split("_")[0]]
        for i, slot in enumerate(mesh.get_editor_property("static_materials")):
            leaf = "leaf" in str(slot.get_editor_property("material_slot_name"))
            look = next(iter(LEAVES[kind]))
            mesh.set_material(i, eal.load_asset(f"{ROOT}/Materials/" + (f"MI_{kind}_{look or 'plain'}" if leaf else "MI_bark_pale" if kind == "aloe" else "MI_bark")))
        eal.save_loaded_asset(mesh)
        print(f"west {name}: triangles {[mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())]}, slots {[str(s.get_editor_property('material_slot_name')) for s in mesh.static_materials]}")


def rock_meshes():
    for name in ROCK_FILES:
        for fbx in sorted(glob.glob(f"{PH}/{name}/ue/*.fbx")):
            part = os.path.splitext(os.path.basename(fbx))[0]
            target = f"{ROOT}/Meshes/SM_{part}"
            if eal.does_asset_exist(f"/Game/Warlords/Nature/Meshes/SM_{part}") or (eal.does_asset_exist(target) and "--reimport" not in sys.argv):
                continue
            mesh = import_nature.import_mesh(fbx, target)
            nanite = mesh.get_editor_property("nanite_settings")
            nanite.set_editor_property("enabled", True)
            mesh.set_editor_property("nanite_settings", nanite)
            mesh.set_material(0, eal.load_asset(f"{ROOT}/Materials/MI_{name}_sun"))
            eal.save_loaded_asset(mesh)
            print("west rock", part)


shared = matgraph.import_textures({"T_WestBiome": (f"{W}/map/biome.png", "mask")}, f"{ROOT}/Textures")
ground(shared)
water(shared)
grade(shared)
plant_materials()
rock_materials()
if "--look" not in sys.argv:
    plant_meshes()
    rock_meshes()
print("west look done")
