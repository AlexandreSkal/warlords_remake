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
        now.clear()
    if not todo:
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(False, True)
        return False
    start(todo.pop(0))
    return True


later = iter(busy, False)  # headless_steps.py goes on with it tick by tick
