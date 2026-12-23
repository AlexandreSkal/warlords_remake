"""Make the Tripo Skeleton 2 a playable Third Person character (T126 spike).

Runs inside the editor (scripts/run_py.sh). Steps, each skipped when its
result already exists:
1. import SourceArt/Skeleton2/Skeleton2_UE.fbx as a skeletal mesh. That
   file comes from scripts/blender/fbx_for_unreal.py, which bakes the
   1.80 m height and removes the 0.01 bone scale of the Tripo export;
2. auto-generate IK Rigs and an IK Retargeter from the template Manny;
3. retarget ABP_Unarmed and the animations it uses onto the Skeleton;
4. create BP_Skeleton2Character (child of BP_ThirdPersonCharacter) using
   the Skeleton mesh and the retargeted Anim Blueprint at scale 1, and
   make it the Third Person game mode's pawn.
"""
import os
import unreal

PROJECT_DIR = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
FBX = os.path.join(PROJECT_DIR, "SourceArt/Skeleton2/Skeleton2_UE.fbx")
ROOT = "/Game/Warlords/Skeleton2"
ANIMS = ROOT + "/Anims"
MANNY = "/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple"
ABP_UNARMED = "/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed"
TP_CHARACTER = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
TP_GAMEMODE = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode"

eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()


def log(msg):
    print(f"[skeleton2] {msg}")


def find_skeletal_mesh(folder):
    for path in eal.list_assets(folder, recursive=False):
        asset = eal.load_asset(path)
        if isinstance(asset, unreal.SkeletalMesh):
            return asset
    return None


def import_mesh():
    mesh = find_skeletal_mesh(ROOT) if eal.does_directory_exist(ROOT) else None
    if mesh:
        log(f"mesh already imported: {mesh.get_path_name()}")
        return mesh
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", FBX)
    task.set_editor_property("destination_path", ROOT)
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("save", True)
    tools.import_asset_tasks([task])
    log(f"imported: {list(task.get_editor_property('imported_object_paths'))}")
    mesh = find_skeletal_mesh(ROOT)
    if not mesh:
        raise RuntimeError("no skeletal mesh after import")
    return mesh


def mesh_height(mesh):
    box = mesh.get_bounds().box_extent
    return box.z * 2.0


def make_asset(name, folder, cls, factory):
    path = f"{folder}/{name}"
    if eal.does_asset_exist(path):
        return eal.load_asset(path), False
    return tools.create_asset(name, folder, cls, factory), True


def retarget_assets(manny, mesh):
    src_rig, new1 = make_asset("IK_Manny_Source", ROOT, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
    dst_rig, new2 = make_asset("IK_Skeleton2", ROOT, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
    rtg, new3 = make_asset("RTG_Manny_To_Skeleton2", ROOT, unreal.IKRetargeter, unreal.IKRetargetFactory())
    if new1 and new2 and new3:
        res = unreal.IKRetargetBatchOperation.auto_generate_retarget_assets(manny, mesh, src_rig, dst_rig, rtg)
        log(f"templates: source={res.get_editor_property('source_template_name')} "
            f"target={res.get_editor_property('target_template_name')}")
        for a in (src_rig, dst_rig, rtg):
            eal.save_loaded_asset(a)
    else:
        log("retarget assets already exist")
    return rtg


def retarget_anims(manny, mesh, rtg):
    existing = [p for p in eal.list_assets(ANIMS, recursive=True)] if eal.does_directory_exist(ANIMS) else []
    if any("ABP_Unarmed" in p for p in existing):
        log("animations already retargeted")
    else:
        inputs = unreal.IKRetargetBatchOperationInputs()
        inputs.set_editor_property("assets_to_retarget", [unreal.EditorAssetLibrary.find_asset_data(ABP_UNARMED)])
        inputs.set_editor_property("source_mesh", manny)
        inputs.set_editor_property("target_mesh", mesh)
        inputs.set_editor_property("ik_retarget_asset", rtg)
        inputs.set_editor_property("include_referenced_assets", True)
        inputs.set_editor_property("target_path", ANIMS)
        inputs.set_editor_property("suffix", "_Skel2")
        results = unreal.IKRetargetBatchOperation.run_batch_retarget_with_results(inputs)
        for r in results:
            log(f"retarget {r.get_editor_property('source_asset')} -> "
                f"{r.get_editor_property('status')} {r.get_editor_property('retargeted_asset')}")
        eal.save_directory(ANIMS)
    for p in eal.list_assets(ANIMS, recursive=True):
        a = eal.load_asset(p)
        if isinstance(a, unreal.AnimBlueprint):
            return a
    raise RuntimeError("no retargeted Anim Blueprint")


def character(mesh, abp, scale):
    path = f"{ROOT}/BP_Skeleton2Character"
    if eal.does_asset_exist(path):
        bp = eal.load_asset(path)
    else:
        factory = unreal.BlueprintFactory()
        factory.set_editor_property("parent_class", eal.load_blueprint_class(TP_CHARACTER))
        bp = tools.create_asset("BP_Skeleton2Character", ROOT, unreal.Blueprint, factory)
    cls = unreal.BlueprintEditorLibrary.generated_class(bp)
    cdo = unreal.get_default_object(cls)
    comp = cdo.get_editor_property("mesh")
    comp.set_skeletal_mesh_asset(mesh)
    comp.set_editor_property("anim_class", unreal.BlueprintEditorLibrary.generated_class(abp))
    comp.set_editor_property("relative_scale3d", unreal.Vector(scale, scale, scale))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp)
    log(f"character: {path} scale={scale:.3f}")

    gm = eal.load_asset(TP_GAMEMODE)
    gm_cdo = unreal.get_default_object(unreal.BlueprintEditorLibrary.generated_class(gm))
    gm_cdo.set_editor_property("default_pawn_class", cls)
    eal.save_loaded_asset(gm)
    log("game mode pawn set to BP_Skeleton2Character")


def main():
    manny = eal.load_asset(MANNY)
    mesh = import_mesh()
    height = mesh_height(mesh)
    log(f"imported height {height:.1f} cm, Manny {mesh_height(manny):.1f} cm")
    rtg = retarget_assets(manny, mesh)
    abp = retarget_anims(manny, mesh, rtg)
    character(mesh, abp, 1.0)
    log("done")


main()
