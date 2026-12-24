"""Bring the trees of prepare_megaplants.py into /Game/Warlords/Trees as static
Nanite assemblies and give them leaves and bark (T178). Run with
  UE_ARGS=-EnablePlugins=InterchangeOpenUSD scripts/headless.sh "scripts/ue/import_megaplants.py <folder> [names]"
--look only makes the materials again.
"""
import glob
import importlib
import os
import sys

import unreal

sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
import matgraph  # noqa: E402
import tree_leaves  # noqa: E402

importlib.reload(matgraph)
importlib.reload(tree_leaves)
ROOT, STAGE = "/Game/Warlords/Trees", "/Game/Warlords/Trees/Sources/Megaplants"
MP, eal = unreal.MaterialProperty, unreal.EditorAssetLibrary
# colour of the leaves, or petals; the packs carry no pictures
LEAVES = {"Pine": (0.10, 0.135, 0.035), "Beech": (0.062, 0.092, 0.027), "Cherry": (0.62, 0.30, 0.39)}
BARK = {"Pine": (0.16, 0.10, 0.065), "Beech": (0.17, 0.15, 0.12), "Cherry": (0.10, 0.065, 0.05)}
# middle, half height and radius (cm) of the crown, for its light (crown_light.ush)
CROWN = {"Pine": (900, 230, 430), "Beech": (140, 130, 130), "Cherry": (380, 300, 380)}


def look(kind):
    made = {}
    for part, colour in (("Leaf", LEAVES[kind]), ("Bark", BARK[kind])):
        m = matgraph.material(f"{ROOT}/M_{kind}{part}")
        g = matgraph.Graph(m)
        # Light and dark tufts inside a crown, and trees that differ a little.
        size = 35.0 if part == "Leaf" else 8.0
        shade = g.hlsl("float n = frac(sin(dot(floor(P / Size), float3(12.99, 78.23, 37.72))) * 43758.5);\n"
                       "return Colour * lerp(0.7, 1.3, n) * lerp(0.85, 1.15, Rand);",
                       {"P": (g.node(unreal.MaterialExpressionWorldPosition), ""), "Size": (g.const(size), ""),
                        "Colour": (g.vector("Colour", colour), ""), "Rand": (g.node(unreal.MaterialExpressionPerInstanceRandom), "")},
                       {"return": 3})
        g.out(shade, MP.MP_BASE_COLOR)
        g.out(g.const(0.9), MP.MP_ROUGHNESS)
        g.out(g.const(0.05 if part == "Leaf" else 0.25), MP.MP_SPECULAR)
        if part == "Leaf":
            m.set_editor_property("two_sided", True)
            m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
            m.set_editor_property("tangent_space_normal", False)
            g.out(tree_leaves.crown_normal(g, CROWN[kind]), MP.MP_NORMAL)
            g.out(g.op(unreal.MaterialExpressionMultiply, shade, g.const(0.6)), MP.MP_SUBSURFACE_COLOR)
        m.set_editor_property("used_with_nanite", True)
        m.set_editor_property("used_with_voxels", True)  # or the default material shows, black
        m.set_editor_property("used_with_nanite_assemblies", True)
        m.set_editor_property("used_with_instanced_static_meshes", True)
        matgraph.finish(m)
        made[part] = m
    return made


def bring(file):
    name = os.path.basename(file)[:-5]
    pipe = unreal.EditorAssetLibrary.load_asset("/InterchangeOpenUSD/Pipelines/DefaultUSDAssetsPipeline") or \
        eal.load_asset("/Interchange/Pipelines/DefaultUSDAssetsPipeline")
    assets = unreal.duplicate_object(pipe, unreal.get_transient_package()) if hasattr(unreal, "duplicate_object") else pipe
    # Its distance field takes minutes for a tree of 15 million triangles, and
    # only soft far light would use it.
    assets.get_editor_property("mesh_pipeline").set_editor_property("distance_field_resolution_scale", 0.0)
    stack = unreal.InterchangePipelineStackOverride()
    stack.add_pipeline(assets)
    usd = eal.load_asset("/InterchangeOpenUSD/Pipelines/DefaultUSDPipeline") or eal.load_asset("/Interchange/Pipelines/DefaultUSDPipeline")
    if usd:
        stack.add_pipeline(usd)
    task = unreal.AssetImportTask()
    for key, value in dict(filename=file, destination_path=f"{STAGE}/{name}", automated=True, replace_existing=True, save=False, options=stack).items():
        task.set_editor_property(key, value)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    found = [p for p in eal.list_assets(f"{STAGE}/{name}", True) if p.endswith(f"/{name}.{name}")]
    if len(found) != 1:
        raise RuntimeError(f"{name}: expected one assembled mesh, got {found}")
    if eal.does_asset_exist(f"{ROOT}/SM_{name}"):
        eal.delete_asset(f"{ROOT}/SM_{name}")
    return name, eal.duplicate_asset(found[0], f"{ROOT}/SM_{name}")


unreal.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.USD 1")
looks = {kind: look(kind) for kind in LEAVES}
if "--look" not in sys.argv:
    for file in sorted(glob.glob(os.path.join(sys.argv[1], "*.usdc"))):
        if sys.argv[2:] and os.path.basename(file)[:-5] not in sys.argv[2:]:
            continue
        name, mesh = bring(file)
        for i, slot in enumerate(mesh.static_materials):
            mesh.set_material(i, looks[name.split("_")[0]]["Leaf" if "Leaf" in str(slot.material_slot_name) else "Bark"])
        nanite = mesh.get_editor_property("nanite_settings")
        nanite.set_editor_property("shape_preservation", unreal.NaniteShapePreservation.VOXELIZE)
        mesh.set_editor_property("nanite_settings", nanite)
        eal.save_loaded_asset(mesh)
        eal.save_directory(f"{STAGE}/{name}", False, True)  # the tree is built from the twigs there: keep them
        size = mesh.get_bounding_box()
        size = (size.max - size.min) / 100
        print(f"LOOK tree {name}: {size.x:.1f} x {size.y:.1f} x {size.z:.1f} m, {len(mesh.static_materials)} materials, "
              f"{mesh.get_num_triangles(0)} triangles in the fallback")
