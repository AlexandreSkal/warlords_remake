"""Give BP_SkeletonUnit a Response Animation made for its skeleton (T134).

Runs inside the editor (scripts/run_py.sh) after setup_skeleton2.py,
add_skeleton_units.py and setup_dwarf_infantry.py.

The Strategy sample plays a unit's Response Animation when another unit
reaches it (and on the unit that arrives). BP_SkeletonUnit inherited the
sample's MF_Emote_FingerGuns, an animation of the Manny skeleton; played
on the Skeleton's own skeleton the pose falls apart and the Skeleton drops
to the floor. This retargets the dwarf's one-handed Attack (T132) onto the
Skeleton through auto-generated IK Rigs and sets it as the response.
"""
import unreal

DWARF = "/Game/Warlords/DwarfInfantry/SK_DwarfInfantry"
DWARF_ATTACK = "/Game/Warlords/DwarfInfantry/SK_DwarfInfantryDwarfRig_Attack"
SKEL_ROOT = "/Game/Warlords/Skeleton2"
SKEL_MESH = SKEL_ROOT + "/Skeleton2_UE"
SKEL_UNIT = SKEL_ROOT + "/BP_SkeletonUnit"
OUT = SKEL_ROOT + "/Anims/FromDwarf"

eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()


def log(msg):
    print(f"[skeleton-response] {msg}")


def make_asset(name, cls, factory):
    path = f"{OUT}/{name}"
    if eal.does_asset_exist(path):
        return eal.load_asset(path), False
    return tools.create_asset(name, OUT, cls, factory), True


def find_attack():
    if not eal.does_directory_exist(OUT):
        return None
    for p in eal.list_assets(OUT, recursive=True):
        a = eal.load_asset(p)
        if isinstance(a, unreal.AnimSequence) and "Attack" in a.get_name():
            return a
    return None


def main():
    dwarf, skel = eal.load_asset(DWARF), eal.load_asset(SKEL_MESH)
    attack = find_attack()
    if attack:
        log(f"already retargeted: {attack.get_path_name()}")
    else:
        src, n1 = make_asset("IK_Dwarf_Source", unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
        dst, n2 = make_asset("IK_Skeleton2_FromDwarf", unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
        rtg, n3 = make_asset("RTG_Dwarf_To_Skeleton2", unreal.IKRetargeter, unreal.IKRetargetFactory())
        if n1 and n2 and n3:
            res = unreal.IKRetargetBatchOperation.auto_generate_retarget_assets(dwarf, skel, src, dst, rtg)
            log(f"templates: source={res.get_editor_property('source_template_name')} "
                f"target={res.get_editor_property('target_template_name')}")
            for a in (src, dst, rtg):
                eal.save_loaded_asset(a)
        inputs = unreal.IKRetargetBatchOperationInputs()
        inputs.set_editor_property("assets_to_retarget", [eal.find_asset_data(DWARF_ATTACK)])
        inputs.set_editor_property("source_mesh", dwarf)
        inputs.set_editor_property("target_mesh", skel)
        inputs.set_editor_property("ik_retarget_asset", rtg)
        inputs.set_editor_property("include_referenced_assets", False)
        inputs.set_editor_property("target_path", OUT)
        inputs.set_editor_property("suffix", "_Skel2")
        for r in unreal.IKRetargetBatchOperation.run_batch_retarget_with_results(inputs):
            log(f"retarget {r.get_editor_property('source_asset').asset_name} -> {r.get_editor_property('status')}")
        eal.save_directory(OUT)
        attack = find_attack()
        if not attack:
            raise RuntimeError("no retargeted Attack")
    if attack.get_editor_property("skeleton") != skel.get_editor_property("skeleton"):
        raise RuntimeError("retargeted Attack is not on the Skeleton's skeleton")
    bp = eal.load_asset(SKEL_UNIT)
    cdo = unreal.get_default_object(unreal.BlueprintEditorLibrary.generated_class(bp))
    cdo.set_editor_property("Response Animation", attack)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp, only_if_is_dirty=False)
    log(f"BP_SkeletonUnit Response Animation = {attack.get_path_name()}")


main()
