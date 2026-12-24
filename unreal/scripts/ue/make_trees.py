"""Grow the forest's trees and shrubs with the engine's Procedural Vegetation
Editor and store them as static Nanite meshes in /Game/Warlords/Trees (T178).
Runs in scripts/headless.sh. The starting points are the samples that come
with the engine; each tree changes the seed, the height in metres or the
growth. Names after the script grow only those trees."""
import sys

import unreal

ROOT, SAMPLES = "/Game/Warlords/Trees", "/ProceduralVegetationEditor/SampleAssets/StarterContent"
LEAF = ("DeciduousTree_01/PVE_Sample_Deciduous_Tree_01", "ProceduralVegetationGrower_0")
SPRUCE = ("ConiferTree_01/PVE_Sample_Conifer_Tree_01", "ProceduralVegetationGrower_2")
SHRUB = ("Deciduous_Shrub_01/PVE_Sample_Deciduous_Shrub_01", "ProceduralVegetationGrower_0")
# name: sample and the grower that shapes it, seed, height (None keeps the sample's)
TREES = {
    "Leaf_A": (LEAF, 7023, None), "Leaf_B": (LEAF, 101, None), "Leaf_C": (LEAF, 2024, 15.0),
    "Spruce_A": (SPRUCE, 9296, None), "Spruce_B": (SPRUCE, 77, None), "Spruce_C": (SPRUCE, 512, 24.0),
    "Shrub_A": (SHRUB, None, None), "Shrub_B": (SHRUB, 31, None),
}
pve = unreal.get_editor_subsystem(unreal.ProceduralVegetationEditorSubsystem)
eal = unreal.EditorAssetLibrary
todo = [n for n in TREES if not sys.argv[1:] or n in sys.argv[1:]]
now = {}


def start(name):
    (sample, grower), seed, height = TREES[name]
    path = f"{ROOT}/Sources/PVE_{name}"
    if eal.does_asset_exist(path):
        eal.delete_asset(path)
    graph = pve.create_graph(f"PVE_{name}", f"{ROOT}/Sources", unreal.load_asset(f"{SAMPLES}/{sample}"))
    node = next(n for n in graph.get_editor_property("nodes") if n.get_name() == grower).get_settings()
    params = node.get_editor_property("grower_params")
    if seed is not None:
        params.set_editor_property("random_seed", seed)
    if height:
        growth = params.get_editor_property("trunk_growth")
        growth.set_editor_property("plant_target_length", height)
        params.set_editor_property("trunk_growth", growth)
    node.set_editor_property("grower_params", params)
    now.update(name=name, graph=graph, step="grow", result=pve.execute_graph(graph))


def export():
    entry = pve.get_export_settings(now["graph"])[0]
    out = entry.get_editor_property("settings")
    folder = unreal.DirectoryPath()
    folder.set_editor_property("path", ROOT)
    out.set_editor_property("content_browser_folder", folder)
    out.set_editor_property("mesh_name", "SM_" + now["name"])
    out.set_editor_property("export_mesh_type", unreal.PVExportMeshType.STATIC_MESH)
    now.update(step="export", result=pve.export_with_settings(now["graph"], entry.get_editor_property("node_name"), out, True, True))


# Leaf colour of each plant (0.5 is the sample's own colour), so that a wood is
# not one flat green and stays readable under the low sun.
TINTS = {"Leaf_A": (0.66, 0.72, 0.42), "Leaf_B": (0.80, 0.74, 0.36), "Leaf_C": (0.58, 0.68, 0.46),
         "Spruce_A": (0.60, 0.66, 0.54), "Spruce_B": (0.66, 0.68, 0.48), "Spruce_C": (0.56, 0.64, 0.58),
         "Shrub_A": (0.66, 0.70, 0.42), "Shrub_B": (0.74, 0.70, 0.40)}


def tint(name):
    """Give a grown tree leaves of its own colour."""
    mel, mesh, path = unreal.MaterialEditingLibrary, unreal.load_asset(f"{ROOT}/SM_{name}"), f"{ROOT}/MI_{name}"
    slot, leaves = next((i, m.material_interface) for i, m in enumerate(mesh.static_materials)
                        if "Foliage" in m.material_interface.get_name() or m.material_interface.get_name() == "MI_" + name)
    if eal.does_asset_exist(path):
        own = eal.load_asset(path)
    else:
        own = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            "MI_" + name, ROOT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mel.set_material_instance_parent(own, leaves)
    if not mel.set_material_instance_vector_parameter_value(own, "BaseColor Tint Leaves", unreal.LinearColor(*TINTS[name], 0)):
        raise RuntimeError("the sample material has no leaf tint any more")
    mel.update_material_instance(own)
    if leaves != own:
        mesh.set_material(slot, own)
    eal.save_loaded_asset(own)
    eal.save_loaded_asset(mesh)


def busy():
    """One look per frame; False when every tree is done."""
    if now:
        if not now["result"].get_editor_property("is_complete"):
            return True
        if now["result"].get_editor_property("error"):
            raise RuntimeError(f"{now['name']} {now['step']}: {now['result'].get_error()}")
        if now["step"] == "grow":
            export()
            return True
        mesh = unreal.load_asset(f"{ROOT}/SM_{now['name']}")
        size = mesh.get_bounding_box()
        print(f"LOOK tree {now['name']}: {(size.max - size.min) / 100} m, {mesh.get_num_triangles(0)} triangles in the fallback")
        eal.save_loaded_asset(now["graph"].get_outer())
        tint(now["name"])
        now.clear()
    if not todo:
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(False, True)
        return False
    start(todo.pop(0))
    return True


later = iter(busy, False)  # headless_steps.py goes on with it tick by tick
