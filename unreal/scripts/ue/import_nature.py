"""Import the Poly Haven trees, dead wood and rocks for Dark Plains (T126).

Runs inside the editor (scripts/run_py.sh) after
scripts/assets/fetch_polyhaven.py and scripts/blender/split_for_unreal.py
(one FBX per mesh in SourceArt/PolyHaven/<asset>/ue/).

- Textures go to /Game/Warlords/Nature/Textures with compression per map
  type (Poly Haven model normals are OpenGL, so green is flipped).
- Two master materials: M_PH_Surface (bark, wood, rock) and M_PH_Foliage
  (masked, two-sided foliage shading for needle twigs), one instance per
  asset part.
- Meshes go to /Game/Warlords/Nature/Meshes/SM_<name> with Nanite on and
  the instances assigned by material slot name; the importer's own
  materials are discarded. Meshes already there are kept (the large firs
  take minutes to build); pass --reimport to replace them.
"""
import glob
import importlib
import os
import sys

import unreal

sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
import matgraph  # noqa: E402
importlib.reload(matgraph)
from matgraph import Graph  # noqa: E402

SRC = os.path.join(matgraph.source_dir(), "PolyHaven")
ROOT = "/Game/Warlords/Nature"
TEX_DIR, MAT_DIR, MESH_DIR = f"{ROOT}/Textures", f"{ROOT}/Materials", f"{ROOT}/Meshes"
# instance -> (master, Poly Haven asset, texture part or None)
INSTANCES = {
    "MI_FirTree_Bark": ("surface", "fir_tree_01", "bark"),
    "MI_FirTree_Twig": ("foliage", "fir_tree_01", "twig"),
    "MI_FirSapling_Branches": ("surface", "fir_sapling_medium", "branches"),
    "MI_FirSapling_Twigs": ("foliage", "fir_sapling_medium", "twigs"),
    "MI_DeadTrunk": ("surface", "dead_tree_trunk_02", None),
    "MI_Stump": ("surface", "tree_stump_01", None),
    "MI_RockMoss": ("surface", "rock_moss_set_01", None),
    "MI_Stones": ("surface", "namaqualand_stones_01", None),
    "MI_Boulder": ("surface", "namaqualand_boulder_03", None),
    "MI_DryBranch": ("surface", "dry_branches_medium_01", None),
    "MI_Weed": ("foliage", "weed_plant_02", None),
}
# Darker than the scans: the needles' two-sided lighting and the pale
# bark read too bright under the cold dark-fantasy grade.
TINTS = {"MI_FirTree_Twig": (0.35, 0.45, 0.3), "MI_FirSapling_Twigs": (0.35, 0.45, 0.3),
         "MI_FirTree_Bark": (0.5, 0.5, 0.5), "MI_FirSapling_Branches": (0.5, 0.5, 0.5),
         "MI_Stones": (0.3, 0.3, 0.32), "MI_Boulder": (0.75, 0.62, 0.48), "MI_DryBranch": (0.45, 0.42, 0.4), "MI_Weed": (0.4, 0.45, 0.3)}
# The big firs' needles are modelled geometry; their alpha map is for a
# different atlas layout and would cut most needles away (Poly Haven's own
# Blender material does not use it).
NO_OPACITY = {"MI_FirTree_Twig"}
# Poly Haven asset -> (instance for twig slots, instance for the rest)
SLOTS = {
    "fir_tree_01": ("MI_FirTree_Twig", "MI_FirTree_Bark"),
    "fir_sapling_medium": ("MI_FirSapling_Twigs", "MI_FirSapling_Branches"),
    "dead_tree_trunk_02": (None, "MI_DeadTrunk"),
    "tree_stump_01": (None, "MI_Stump"),
    "rock_moss_set_01": (None, "MI_RockMoss"),
    "namaqualand_stones_01": (None, "MI_Stones"),
    "namaqualand_boulder_03": (None, "MI_Boulder"),
    "dry_branches_medium_01": (None, "MI_DryBranch"),
    "weed_plant_02": (None, "MI_Weed"),
}
FOLIAGE_SHAPE = unreal.NaniteShapePreservation.VOXELIZE
MAPS = (("diff", "color", "BaseColor"), ("nor_gl", "normal_gl", "Normal"),
        ("rough", "mask", "Roughness"), ("alpha", "mask", "Opacity"))

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = matgraph.tools


def log(msg):
    print(f"[nature] {msg}")


def texture_files():
    """{instance: {parameter: texture asset name}} and the files to import."""
    files, params = {}, {}
    for inst, (_, asset, part) in INSTANCES.items():
        stem = f"{asset}_{part}" if part else asset
        params[inst] = {}
        for short, kind, param in MAPS:
            found = sorted(glob.glob(os.path.join(SRC, asset, "textures", f"{stem}_{short}_*")))
            if not found or (param == "Opacity" and inst in NO_OPACITY):
                continue
            name = f"T_{stem}_{short}"
            files[name] = (found[0], kind)
            params[inst][param] = name
    return files, params


def master(name, foliage, tex):
    m = matgraph.material(f"{MAT_DIR}/{name}")
    if foliage:
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
        m.set_editor_property("two_sided", True)
        m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
    g = Graph(m)
    base = g.op(unreal.MaterialExpressionMultiply, g.tex(tex["color"], param="BaseColor"),
                g.vector("Tint", (1.0, 1.0, 1.0)), a_out="RGB")
    g.out(base, unreal.MaterialProperty.MP_BASE_COLOR)
    g.out(g.tex(tex["normal"], param="Normal"), unreal.MaterialProperty.MP_NORMAL, "RGB")
    rough = g.op(unreal.MaterialExpressionMultiply, g.tex(tex["mask"], param="Roughness"),
                 g.scalar("RoughnessScale", 1.0), a_out="R")
    g.out(rough, unreal.MaterialProperty.MP_ROUGHNESS)
    if foliage:
        use = g.node(unreal.MaterialExpressionStaticSwitchParameter, parameter_name="UseOpacityMask",
                     default_value=True)
        g.link(g.tex(tex["mask"], param="Opacity"), "R", use, "True")
        g.link(g.const(1.0), "", use, "False")
        g.out(use, unreal.MaterialProperty.MP_OPACITY_MASK)
        g.out(g.op(unreal.MaterialExpressionMultiply, base, g.const(0.5)),
              unreal.MaterialProperty.MP_SUBSURFACE_COLOR)
    matgraph.finish(m)
    return m


def instance(name, parent, params, tex):
    path = f"{MAT_DIR}/{name}"
    mi = eal.load_asset(path) if eal.does_asset_exist(path) else tools.create_asset(
        name, MAT_DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, parent)
    for param, tex_name in params.items():
        mel.set_material_instance_texture_parameter_value(mi, param, tex[tex_name])
    tint = TINTS.get(name, (1.0, 1.0, 1.0))
    mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(*tint, 1.0))
    if parent.get_editor_property("blend_mode") == unreal.BlendMode.BLEND_MASKED:
        mel.set_material_instance_static_switch_parameter_value(mi, "UseOpacityMask", "Opacity" in params)
    mel.update_material_instance(mi)
    eal.save_loaded_asset(mi)
    return mi


def import_mesh(fbx, target):
    """Import one FBX through a scratch folder and keep only its static
    mesh, renamed to target. The importer also makes a material per slot,
    and one of them can take the mesh's own name."""
    scratch = f"{ROOT}/_Import"
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", fbx)
    t.set_editor_property("destination_path", scratch)
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("automated", True)
    t.set_editor_property("save", False)
    tools.import_asset_tasks([t])
    meshes = [p for p in t.get_editor_property("imported_object_paths")
              if isinstance(eal.load_asset(p), unreal.StaticMesh)]
    if len(meshes) != 1:
        raise RuntimeError(f"{fbx}: expected one static mesh, got {meshes}")
    if eal.does_asset_exist(target):
        eal.delete_asset(target)
    if not eal.rename_asset(meshes[0].split(".")[0], target):
        raise RuntimeError(f"could not rename {meshes[0]} to {target}")
    eal.delete_directory(scratch)
    return eal.load_asset(target)


def main():
    files, params = texture_files()
    tex = matgraph.import_textures(files, TEX_DIR)
    log(f"imported {len(tex)} textures")
    sample = {"color": tex[params["MI_FirSapling_Twigs"]["BaseColor"]],
              "normal": tex[params["MI_FirSapling_Twigs"]["Normal"]],
              "mask": tex[params["MI_FirSapling_Twigs"]["Opacity"]]}
    masters = {"surface": master("M_PH_Surface", False, sample),
               "foliage": master("M_PH_Foliage", True, sample)}
    mis = {n: instance(n, masters[kind], params[n], tex) for n, (kind, _, _) in INSTANCES.items()}
    log(f"materials: {', '.join(mis)}")

    reimport = "--reimport" in sys.argv  # also replaces meshes already imported
    for asset, (twig_mi, other_mi) in SLOTS.items():
        for fbx in sorted(glob.glob(os.path.join(SRC, asset, "ue", "*.fbx"))):
            name = os.path.splitext(os.path.basename(fbx))[0]
            target = f"{MESH_DIR}/SM_{name}"
            fresh = reimport or not eal.does_asset_exist(target)
            mesh = import_mesh(fbx, target) if fresh else eal.load_asset(target)
            nanite = mesh.get_editor_property("nanite_settings")
            # Plain Nanite simplifies thin needles away at RTS distances;
            # foliage meshes are voxelized instead (Nanite Foliage).
            shape = FOLIAGE_SHAPE if twig_mi else unreal.NaniteShapePreservation.NONE
            if not nanite.get_editor_property("enabled") or nanite.get_editor_property("shape_preservation") != shape:
                nanite.set_editor_property("enabled", True)
                nanite.set_editor_property("shape_preservation", shape)
                mesh.set_editor_property("nanite_settings", nanite)
            slots = mesh.get_editor_property("static_materials")
            for i, slot in enumerate(slots):
                slot_name = str(slot.get_editor_property("material_slot_name")).lower()
                mesh.set_material(i, mis[twig_mi if twig_mi and "twig" in slot_name else other_mi])
            eal.save_loaded_asset(mesh)
            log(f"SM_{name}: {'imported' if fresh else 'kept'}, {len(slots)} slots, nanite {shape}")


if __name__ == "__main__":
    main()
