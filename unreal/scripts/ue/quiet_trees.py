"""Import the quiet trees (T263, blender/quiet_trees.py) into
/Game/Warlords/QuietTrees: ordinary meshes with three levels of detail, no
Nanite, so nothing of the engine's far (voxel) leaves that blinked (T235).
Runs in scripts/headless.sh. --look only makes the materials again.
--map [all] makes L_QuietTrees out of L_TerrainLook, with quiet trees in place
of the present ones on the right half of the map (or everywhere)."""
import glob
import importlib
import math
import os
import random
import sys

import unreal

sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
import matgraph  # noqa: E402

importlib.reload(matgraph)
MP = unreal.MaterialProperty
eal, mel = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
SRC = os.path.join(matgraph.source_dir(), "QuietTrees")
ROOT = "/Game/Warlords/QuietTrees"
NATURE = "/Game/Warlords/Nature/Textures"
MAP, FROM = "/Game/Warlords/Maps/L_QuietTrees", "/Game/Warlords/Maps/L_TerrainLook"
# Crowns: how much of the scan's own green stays, the colour over it, and how
# much trees differ. War for Westeros: near black, bluish, darker than grass.
KEEP_GREEN, NEEDLES, BARK = 0.45, (0.85, 1.02, 1.00), (0.60, 0.57, 0.56)
# Trees of today -> heights in metres and the quiet ones that take their place.
SWAP = {"Spruce": (("Pine_Tall", 5), ("Pine_Mid", 4), ("Pine_Old", 1.5), ("Pine_Dead", 0.3)),
        "Leaf": (("Pine_Mid", 5), ("Pine_Tall", 3), ("Pine_Old", 2), ("Pine_Dead", 0.4)),
        "Pine": (("Pine_Old", 3), ("Pine_Dead", 1)),
        "Beech": (("Pine_Young", 1),), "Shrub": (("Pine_Young", 1),), "fir_sapling": (("Pine_Young", 1),)}
SCALE = {"Pine_Tall": (0.68, 0.86), "Pine_Mid": (0.66, 0.90), "Pine_Old": (0.66, 0.84), "Pine_Dead": (0.6, 0.8), "Pine_Young": (0.35, 0.75)}


def materials():
    tex = matgraph.import_textures({
        "T_PineBranch_diff": (f"{SRC}/pine_branch_diff.png", "color"),
        "T_PineBranch_alpha": (f"{SRC}/pine_branch_alpha.png", "mask")}, ROOT)
    a = tex["T_PineBranch_alpha"]
    # Small mips keep as much leaf as the full picture, or far trees go bald.
    a.set_editor_property("do_scale_mips_for_alpha_coverage", True)
    a.set_editor_property("alpha_coverage_thresholds", unreal.Vector4(0.4, 0.4, 0.4, 0.4))
    eal.save_loaded_asset(a)
    out = {}
    for name in ("M_PineNeedles", "M_PineBark"):
        leaf = name == "M_PineNeedles"
        m = matgraph.material(f"{ROOT}/{name}")
        g = matgraph.Graph(m)
        m.set_editor_property("used_with_instanced_static_meshes", True)
        picture = g.tex(tex["T_PineBranch_diff"] if leaf else eal.load_asset(f"{NATURE}/T_fir_tree_01_bark_diff"))
        grey = g.node(unreal.MaterialExpressionDesaturation)
        g.link(picture, "RGB", grey, "")
        g.link(g.scalar("LessColour", 1 - KEEP_GREEN if leaf else 0.4), "", grey, "Fraction")
        colour = g.op(unreal.MaterialExpressionMultiply, grey, g.vector("Colour", NEEDLES if leaf else BARK))
        # Each tree a little lighter or darker than the next.
        vary = g.lerp(g.const(0.8), g.const(1.2), g.node(unreal.MaterialExpressionPerInstanceRandom))
        colour = g.op(unreal.MaterialExpressionMultiply, colour, vary)
        colour = g.op(unreal.MaterialExpressionMultiply, colour, g.node(unreal.MaterialExpressionVertexColor), b_out="R")
        g.out(colour, MP.MP_BASE_COLOR)
        g.out(g.const(0.95), MP.MP_ROUGHNESS)
        g.out(g.const(0.1), MP.MP_SPECULAR)
        if leaf:
            m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
            m.set_editor_property("opacity_mask_clip_value", 0.4)
            m.set_editor_property("two_sided", True)
            # The crown's direction from the mesh; not turned over on the back of a card.
            m.set_editor_property("tangent_space_normal", False)
            g.out(g.node(unreal.MaterialExpressionVertexNormalWS), MP.MP_NORMAL)
            g.out(g.tex(tex["T_PineBranch_alpha"]), MP.MP_OPACITY_MASK, "R")
        matgraph.finish(m)
        out["needles" if leaf else "bark"] = m
    return out


def meshes(mats):
    sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    for path in sorted(glob.glob(f"{SRC}/*_LOD0.fbx")):
        name = os.path.basename(path)[:-len("_LOD0.fbx")]
        t, ui = unreal.AssetImportTask(), unreal.FbxImportUI()
        ui.set_editor_property("import_mesh", True)
        ui.set_editor_property("import_as_skeletal", False)
        ui.set_editor_property("import_materials", False)
        ui.set_editor_property("import_textures", False)
        d = ui.get_editor_property("static_mesh_import_data")
        d.set_editor_property("normal_import_method", unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
        d.set_editor_property("vertex_color_import_option", unreal.VertexColorImportOption.REPLACE)
        d.set_editor_property("auto_generate_collision", False)
        d.set_editor_property("generate_lightmap_u_vs", False)
        d.set_editor_property("build_nanite", False)
        for k, v in dict(filename=path, destination_path=ROOT, destination_name=f"SM_{name}", replace_existing=True,
                         automated=True, save=False, factory=unreal.FbxFactory(), options=ui).items():
            t.set_editor_property(k, v)
        matgraph.tools.import_asset_tasks([t])
        mesh = eal.load_asset(f"{ROOT}/SM_{name}")
        nanite = mesh.get_editor_property("nanite_settings")
        nanite.set_editor_property("enabled", False)
        mesh.set_editor_property("nanite_settings", nanite)
        for lod in (1, 2):
            if sub.import_lod(mesh, lod, path.replace("_LOD0", f"_LOD{lod}")) != lod:
                raise RuntimeError(f"{name}: level {lod} did not import")
        sub.set_lod_screen_sizes(mesh, [1.0, 0.22, 0.10])
        for i, slot in enumerate(mesh.get_editor_property("static_materials")):
            mesh.set_material(i, mats["needles" if "needle" in str(slot.get_editor_property("material_slot_name")) else "bark"])
        eal.save_loaded_asset(mesh)
        box = mesh.get_bounding_box()
        print(f"quiet {name}: {[round(v / 100, 1) for v in (box.max - box.min).to_tuple()]} m, "
              f"triangles {[mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())]}, slots {len(mesh.static_materials)}")


def swap_map(everywhere):
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    les.load_level(FROM)
    if eal.does_asset_exist(MAP):
        eal.delete_asset(MAP)
    unreal.EditorLoadingAndSavingUtils.save_map(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(), MAP)
    les.load_level(MAP)
    holder = next(a for a in eas.get_all_level_actors() if a.get_actor_label() == "Scatter")
    rng, new, kept = random.Random(263), {}, 0
    for comp in holder.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent):
        name = comp.static_mesh.get_name()[3:]
        kind = next((k for k in SWAP if name.startswith(k)), None)
        if not kind:
            continue
        stay = []
        for i in range(comp.get_instance_count()):
            at = comp.get_instance_transform(i, True)
            p = at.translation
            right = (-p.x * math.sin(math.radians(135)) + p.y * math.cos(math.radians(135))) / 100
            if not everywhere and right < 1:
                stay.append(at)
                continue
            pick = rng.choices([n for n, _ in SWAP[kind]], [w for _, w in SWAP[kind]])[0]
            s = rng.uniform(*SCALE[pick])
            new.setdefault(pick, []).append(unreal.Transform(p, unreal.Rotator(0, 0, rng.uniform(0, 360)), unreal.Vector(s, s, s * rng.uniform(0.92, 1.1))))
        kept += len(stay)
        comp.clear_instances()
        if stay:
            comp.add_instances(stay, False, True)
    sds, lib = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem), unreal.SubobjectDataBlueprintFunctionLibrary
    for name, items in new.items():
        root = sds.k2_gather_subobject_data_for_instance(holder)[0]
        handle, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.HierarchicalInstancedStaticMeshComponent))
        comp = lib.get_object(lib.get_data(handle))
        comp.set_static_mesh(eal.load_asset(f"{ROOT}/SM_{name}"))
        comp.add_instances(items, False, True)
        comp.set_editor_property("mobility", unreal.ComponentMobility.STATIC)
        comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    les.save_current_level()
    print("quiet map:", {k: len(v) for k, v in new.items()}, "trees left as they were:", kept)


if "--map" in sys.argv:
    swap_map("all" in sys.argv)
else:
    made = materials()
    if "--look" not in sys.argv:
        meshes(made)
