"""Ground, bare trees, golden leaves, fire, smoke and mist of L_Terrains (T663),
all in /Game/Warlords/Terrains. The rest comes from TerrainLook, Trees, Nature
and Westeros, which stay as they are. Runs in scripts/headless.sh after
terrain/make_terrains.py and blender/dead_trees.py. --look makes only materials."""
import glob
import importlib
import os
import sys

import unreal

HERE = os.path.dirname(os.path.abspath(sys.argv[0]))
sys.path.insert(0, HERE)
import import_nature  # noqa: E402
import matgraph  # noqa: E402
import tree_leaves  # noqa: E402

importlib.reload(matgraph)
importlib.reload(import_nature)
importlib.reload(tree_leaves)
MP, eal, mel = unreal.MaterialProperty, unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
SRC = f"{matgraph.source_dir()}/Terrains"
ROOT, LOOK, NATURE, TREES, WEST = (f"/Game/Warlords/{k}" for k in ("Terrains", "TerrainLook", "Nature", "Trees", "Westeros"))
SIZE = 37800.0  # cm, side of the map
# short name in the shader -> ground of L_TerrainLook
GROUND = {"Turf": "laid_grass", "Mud": "brown_mud_03", "Clod": "brown_mud_02", "Burnt": "burned_ground_01", "Stony": "brown_mud_rocks_01",
          "Sand": "aerial_beach_01", "Dry": "dry_ground_rocks", "Snow": "snow_02", "Leaf": "forest_leaves_04"}
NOISE = {"NoiseBig": 6100, "NoiseMid": 1450, "NoiseFine": 310}
LAYERS = ("Grass", "Forest", "Golden", "Gloom", "Desert", "Swamp", "Snow", "Burning", "Rock", "Road")
# Rock and dead wood besides the looks of westeros_look.py: colour that stays, tint
BURNT = (0.15, (0.17, 0.16, 0.16))
WOOD = {"grey": (0.15, (0.36, 0.34, 0.38)), "charred": (0.10, (0.10, 0.09, 0.09))}
# Golden crowns of the High Elves: a colour for each tree
GOLD = {"Leaf_A": (1.00, 0.60, 0.06), "Leaf_B": (1.00, 0.47, 0.05), "Leaf_C": (0.92, 0.68, 0.10)}
# kind of air: number in the shader, strength, colour
AIR = {"fire": (0, 1.1, (1, 1, 1)), "smoke": (1, 0.85, (0.030, 0.027, 0.026)), "mist": (2, 0.42, (0.17, 0.19, 0.20)), "sparks": (3, 1.6, (1, 1, 1))}


def world_uv(g, cm):
    xy = g.node(unreal.MaterialExpressionComponentMask, r=True, g=True, b=False, a=False)
    g.link(g.node(unreal.MaterialExpressionWorldPosition), "", xy, "")
    return g.op(unreal.MaterialExpressionDivide, xy, g.const(float(cm)))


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


def ground():
    own = matgraph.import_textures({"T_Zones": (f"{SRC}/zones.png", "mask"), "T_Crust": (f"{SRC}/cracks.png", "mask")}, f"{ROOT}/Textures")
    m = matgraph.material(f"{ROOT}/M_TerrainsGround")
    g = matgraph.Graph(m)
    zones = g.tex(own["T_Zones"], g.op(unreal.MaterialExpressionAdd, world_uv(g, SIZE), g.const(0.5)))
    zones.set_editor_property("sampler_source", unreal.SamplerSourceMode.SSM_CLAMP_WORLD_GROUP_SETTINGS)
    masks = matgraph.KINDS["mask"][3]
    inputs = {"P": (g.node(unreal.MaterialExpressionWorldPosition), ""), "T": (g.node(unreal.MaterialExpressionTime), ""), "Zones": (zones, "RGB"),
              "Crust": (g.node(unreal.MaterialExpressionTextureObject, texture=own["T_Crust"], sampler_type=masks), ""), "Glow": (g.scalar("Glow", 2.6), "")}
    for layer in LAYERS:
        # Grass is what the others leave; the landscape knows only layers its material reads.
        inputs["W" + layer] = (g.node(unreal.MaterialExpressionLandscapeLayerSample, parameter_name=layer, preview_weight=float(layer == "Grass")), "")
    macro = eal.load_asset(f"{LOOK}/Textures/T_Macro")
    for name, cm in NOISE.items():
        inputs[name] = (g.tex(macro, world_uv(g, cm)), "R")
    for key, ph in GROUND.items():
        for letter, short in (("C", "diff"), ("N", "nor_dx"), ("A", "arm")):
            t = eal.load_asset(f"{LOOK}/Textures/T_{ph}_{short}")
            inputs[key + letter] = (g.node(unreal.MaterialExpressionTextureObject, texture=t, sampler_type=matgraph.KINDS[matgraph.kind_of(t)][3]), "")
    grasses = ("Meadow", "Tall", "Stones", "Dry", "Reeds")
    e = g.hlsl(open(f"{HERE}/terrains_ground.ush").read(), inputs, {"return": 3, "OutNormal": 3, "OutGlow": 3, "OutRough": 1, "OutAO": 1, **{"Out" + n: 1 for n in grasses}})
    for prop, out in ((MP.MP_BASE_COLOR, "return"), (MP.MP_NORMAL, "OutNormal"), (MP.MP_EMISSIVE_COLOR, "OutGlow"), (MP.MP_ROUGHNESS, "OutRough"), (MP.MP_AMBIENT_OCCLUSION, "OutAO")):
        g.out(e, prop, out)
    out = g.node(unreal.MaterialExpressionLandscapeGrassOutput, grass_types=[
        matgraph.struct(unreal.GrassInput, name=n, grass_type=eal.load_asset(f"{LOOK}/GT_{n}")) for n in grasses])
    for n in grasses:
        g.link(e, "Out" + n, out, n)
    matgraph.finish(m)


def mire():
    """The water of the swamp: murky green, with duckweed that drifts together."""
    m = matgraph.material(f"{ROOT}/M_TerrainsMire")
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_SINGLE_LAYER_WATER)
    g = matgraph.Graph(m)
    ripple, macro = eal.load_asset(f"{LOOK}/Textures/T_Ripple_N"), eal.load_asset(f"{LOOK}/Textures/T_Macro")
    waves = []
    for cm, sx, sy in ((900, 0.010, 0.006), (380, -0.008, 0.011)):
        pan = g.node(unreal.MaterialExpressionPanner, speed_x=sx, speed_y=sy)
        g.link(world_uv(g, cm), "", pan, "Coordinate")
        waves.append(g.tex(ripple, pan))
    drift = g.node(unreal.MaterialExpressionPanner, speed_x=0.0012, speed_y=0.0008)
    g.link(world_uv(g, 1500), "", drift, "Coordinate")
    weed = g.hlsl("return saturate((Wide * 0.75 + Small * 0.45 - 0.60) * 9.0) * saturate(0.35 + Grain * 1.3);",
                  {"Wide": (g.tex(macro, drift), "R"), "Small": (g.tex(macro, world_uv(g, 330)), "R"), "Grain": (g.tex(macro, world_uv(g, 47)), "R")}, {"return": 1})
    green = g.node(unreal.MaterialExpressionConstant3Vector, constant=unreal.LinearColor(0.056, 0.076, 0.018, 0))
    flat = g.node(unreal.MaterialExpressionConstant3Vector, constant=unreal.LinearColor(0, 0, 1, 0))
    g.out(green, MP.MP_BASE_COLOR)
    g.out(weed, MP.MP_OPACITY)
    g.out(g.lerp(flat, g.lerp(waves[0], waves[1], 0.5, "RGB", "RGB"), 0.3), MP.MP_NORMAL)
    g.out(g.lerp(g.const(0.08), g.const(0.75), weed), MP.MP_ROUGHNESS)
    g.out(g.const(0.4), MP.MP_SPECULAR)
    body = g.node(unreal.MaterialExpressionSingleLayerWaterMaterialOutput)
    for name, rgb in (("ScatteringCoefficients", (0.00060, 0.00085, 0.00022)), ("AbsorptionCoefficients", (0.0150, 0.0100, 0.0260))):
        g.link(g.node(unreal.MaterialExpressionConstant3Vector, constant=unreal.LinearColor(*rgb, 0)), "", body, name)
    matgraph.finish(m)


def wood_and_rock():
    """Burnt twins of the rocks of Westeros, and the wood of the bare trees."""
    master = eal.load_asset(f"{WEST}/Materials/M_WestRock")
    for path in eal.list_assets(f"{WEST}/Materials", False):
        name = path.split(".")[-1]
        if name.startswith("MI_") and name.endswith("_dark"):
            old = eal.load_asset(path)
            pictures = {k: mel.get_material_instance_texture_parameter_value(old, k) for k in ("BaseColor", "Normal", "Roughness")}
            instance(name[:-len("dark")] + "burnt", master, {"LessColour": 1 - BURNT[0], "Snow": 0}, {"Colour": BURNT[1]}, pictures)
    bark = {k: eal.load_asset(f"{NATURE}/Textures/T_fir_tree_01_bark_{short}") for k, short in (("BaseColor", "diff"), ("Normal", "nor_gl"), ("Roughness", "rough"))}
    for name, (keep, tint) in WOOD.items():
        instance(f"MI_wood_{name}", master, {"LessColour": 1 - keep, "Snow": 0}, {"Colour": tint}, bark)


def golden_leaf():
    """The leaves of make_trees.py in another colour. Their own material turns every tint back to green."""
    m = matgraph.material(f"{ROOT}/Materials/M_GoldenLeaf")
    for k, v in dict(two_sided=True, blend_mode=unreal.BlendMode.BLEND_MASKED, shading_model=unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE, tangent_space_normal=False,
                     used_with_nanite=True, used_with_voxels=True, used_with_nanite_assemblies=True, used_with_instanced_static_meshes=True).items():
        m.set_editor_property(k, v)
    g = matgraph.Graph(m)
    picture = g.tex(mel.get_material_instance_texture_parameter_value(eal.load_asset(f"{TREES}/MI_Leaf_A"), "Base Color"), param="Picture")
    picture.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_VIRTUAL_COLOR)  # the sample's picture is a virtual one
    shade = g.hlsl("float n = frac(sin(dot(floor(P / 35.0), float3(12.99, 78.23, 37.72))) * 43758.5);\n"
                   "return Colour * (0.10 + 1.5 * dot(Own, float3(0.3, 0.59, 0.11))) * lerp(0.75, 1.25, n) * lerp(0.8, 1.2, Rand);",
                   {"P": (g.node(unreal.MaterialExpressionWorldPosition), ""), "Own": (picture, "RGB"), "Colour": (g.vector("Colour", (1, 0.6, 0.06)), ""),
                    "Rand": (g.node(unreal.MaterialExpressionPerInstanceRandom), "")}, {"return": 3})
    g.out(shade, MP.MP_BASE_COLOR)
    g.out(g.op(unreal.MaterialExpressionMultiply, shade, g.const(0.6)), MP.MP_SUBSURFACE_COLOR)
    g.out(picture, MP.MP_OPACITY_MASK, "A")
    g.out(g.const(0.9), MP.MP_ROUGHNESS)
    g.out(g.const(0.05), MP.MP_SPECULAR)
    g.out(tree_leaves.crown_normal(g), MP.MP_NORMAL)
    matgraph.finish(m)
    return m


def leaves():
    master = golden_leaf()
    for name, colour in GOLD.items():
        own = instance(f"MI_{name}_gold", master, vectors={"Colour": colour})
        tree_leaves.fit(own, eal.load_asset(f"{TREES}/SM_{name}"))
        eal.save_loaded_asset(own)
    instance("MI_Beech_gold", eal.load_asset(f"{TREES}/M_BeechLeaf"), vectors={"Colour": (0.36, 0.235, 0.02)})
    leaf = eal.load_asset(f"{WEST}/Materials/MI_small_north")
    path = f"{ROOT}/Materials/MI_small_mire"
    own = eal.load_asset(path) if eal.does_asset_exist(path) else eal.duplicate_asset(leaf.get_path_name(), path)
    for k, v in (("Colour", (0.75, 0.80, 0.36)), ("Colour2", (0.50, 0.62, 0.32))):
        mel.set_material_instance_vector_parameter_value(own, k, unreal.LinearColor(*v, 1))
    mel.update_material_instance(own)
    eal.save_loaded_asset(own)


def air():
    m = matgraph.material(f"{ROOT}/Materials/M_TerrainsAir")
    for k, v in dict(blend_mode=unreal.BlendMode.BLEND_ALPHA_COMPOSITE, shading_model=unreal.MaterialShadingModel.MSM_UNLIT, two_sided=True,
                     used_with_instanced_static_meshes=True).items():
        m.set_editor_property(k, v)
    g = matgraph.Graph(m)
    uv, time = g.node(unreal.MaterialExpressionTextureCoordinate), g.node(unreal.MaterialExpressionTime)
    kind = g.scalar("Kind", 0.0)
    to_world = dict(transform_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD, transform_source_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_INSTANCE)

    def corner(x):
        e = g.node(unreal.MaterialExpressionTransformPosition, **to_world)
        g.link(g.node(unreal.MaterialExpressionConstant3Vector, constant=unreal.LinearColor(x, 0, 0, 0)), "", e, "")
        return e

    def to_pixel(e, out=""):
        v = g.node(unreal.MaterialExpressionVertexInterpolator)
        g.link(e, out, v, "VS")
        return v
    foot = corner(0.0)
    size = g.hlsl("return length(B - A);", {"A": (foot, ""), "B": (corner(100.0), "")}, {"return": 1})
    here = g.node(unreal.MaterialExpressionWorldPosition, world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
    place = g.hlsl(open(f"{HERE}/terrains_air_place.ush").read(), {"UV": (uv, ""), "P": (here, ""), "Foot": (foot, ""), "Size": (size, ""), "Kind": (kind, "")}, {"return": 3, "Seed": 1})
    g.out(place, MP.MP_WORLD_POSITION_OFFSET)
    free = g.op(unreal.MaterialExpressionSubtract, g.node(unreal.MaterialExpressionSceneDepth), g.node(unreal.MaterialExpressionPixelDepth))
    film = g.node(unreal.MaterialExpressionTextureObject, texture=eal.load_asset("/Game/Warlords/Effects/T_FxFireLick"), sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    look = g.hlsl(open(f"{HERE}/terrains_air_look.ush").read(), {
        "UV": (uv, ""), "T": (time, ""), "Kind": (kind, ""), "Seed": (to_pixel(place, "Seed"), ""), "Size": (to_pixel(size), ""), "Room": (free, ""), "Film": (film, ""),
        "Strength": (g.scalar("Strength", 1.0), ""), "Colour": (g.vector("Colour", (0.1, 0.1, 0.1)), "")}, {"return": 3, "Opacity": 1})
    g.out(look, MP.MP_EMISSIVE_COLOR)
    g.out(look, MP.MP_OPACITY, "Opacity")
    matgraph.finish(m)
    for name, (number, strength, colour) in AIR.items():
        instance(f"MI_Air_{name}", m, {"Kind": number, "Strength": strength}, {"Colour": colour})
    path = f"{ROOT}/Meshes/SM_AirCard"
    card = eal.load_asset(path) if eal.does_asset_exist(path) else eal.duplicate_asset("/Engine/BasicShapes/Plane", path)
    for k in ("positive_bounds_extension", "negative_bounds_extension"):  # the card stands up, its mesh lies down
        card.set_editor_property(k, unreal.Vector(60, 60, 220))
    eal.save_loaded_asset(card)


def trees():
    for path in sorted(glob.glob(f"{SRC}/trees/*.fbx")):
        name = os.path.splitext(os.path.basename(path))[0]
        mesh = import_nature.import_mesh(path, f"{ROOT}/Meshes/SM_{name}")
        nanite = mesh.get_editor_property("nanite_settings")
        nanite.set_editor_property("enabled", True)
        nanite.set_editor_property("shape_preservation", unreal.NaniteShapePreservation.PRESERVE_AREA)  # far twigs do not vanish
        mesh.set_editor_property("nanite_settings", nanite)
        mesh.set_material(0, eal.load_asset(f"{ROOT}/Materials/MI_wood_grey"))
        eal.save_loaded_asset(mesh)
        size = mesh.get_bounds().box_extent * 2
        print(f"terrains {name}: {size.x:.0f} x {size.y:.0f} x {size.z:.0f} cm")


ground()
mire()
wood_and_rock()
leaves()
air()
if "--look" not in sys.argv:
    trees()
print("terrains look done")
