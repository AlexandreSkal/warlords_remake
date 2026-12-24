"""Prepare the units for GPU animation (T151): RTSUnitRenderer draws every
unit whose Blueprint carries an RTSUnitClips component.

For each unit below: builds its meshes for instancing, lets their materials be
used that way, and adds RTSUnitClips with the idle and moving clips. The speed
of the moving clip is measured from its feet, so they do not slide. Run
through headless.sh; safe to run again, also after a model was replaced.
Units made by import_light_unit.py come from unreal/units/*.json."""
import glob
import json
import os
import sys

import unreal

DWARF, SKELETON = "/Game/Warlords/DwarfInfantry", "/Game/Warlords/Skeleton2"
UNITS = {
    f"{DWARF}/BP_DwarfUnit": {
        "meshes": [f"{DWARF}/SK_DwarfInfantry"] + [
            f"{DWARF}/Gear/{g}/SK_DwarfInfantry_{g}" for g in ("helmet_t1", "helmet_t2", "axe_t1", "axe_t2", "shield_t1")],
        "idle": f"{DWARF}/Anims/MM_Idle_Dwarf",
        "move": f"{DWARF}/Anims/MF_Unarmed_Walk_Fwd_Dwarf",
    },
    f"{SKELETON}/BP_SkeletonUnit": {
        "meshes": [f"{SKELETON}/Skeleton2_UE"],
        "idle": f"{SKELETON}/Anims/MM_Idle_Skel2",
        "move": f"{SKELETON}/Anims/MF_Unarmed_Jog_Fwd_Skel2",
    },
}
eal = unreal.EditorAssetLibrary
for file in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), "..", "..", "units", "*.json"))):
    u = json.load(open(file))
    if eal.does_asset_exist(f"{u['folder']}/BP_{u['name']}Unit"):
        UNITS[f"{u['folder']}/BP_{u['name']}Unit"] = {
            "meshes": [f"{u['folder']}/SK_{u['name']}"],
            "idle": f"{u['folder']}/A_{u['name']}_{u['idle']}",
            "move": f"{u['folder']}/A_{u['name']}_{u['move']}",
        }
materials = unreal.MaterialEditingLibrary
USAGE = unreal.MaterialUsage.MATUSAGE_INSTANCED_SKINNED_MESH
editor = unreal.SkeletalMeshEditorSubsystem
lib = unreal.SubobjectDataBlueprintFunctionLibrary


def prepare(path):
    mesh = eal.load_asset(path)
    for lod in range(editor.get_lod_count(mesh)):
        settings = editor.get_lod_build_settings(mesh, lod)
        if not settings.get_editor_property("optimize_for_instancing"):
            settings.set_editor_property("optimize_for_instancing", True)
            editor.set_lod_build_settings(mesh, lod, settings)
    eal.save_loaded_asset(mesh)
    # On our own material instance: its base belongs to the engine.
    for slot in mesh.get_editor_property("materials"):
        material = slot.get_editor_property("material_interface")
        if not materials.has_material_usage(material, USAGE):
            materials.set_material_usage_override(material, USAGE)
            eal.save_loaded_asset(material, only_if_is_dirty=False)


def ground_speed(clip, mesh):
    """How fast the ground passes under the foot that stands on it, in cm/s."""
    options = unreal.AnimPoseEvaluationOptions()
    options.set_editor_property("optional_skeletal_mesh", mesh)
    options.set_editor_property("extract_root_motion", False)
    length, steps = clip.get_play_length(), 60
    feet = {"foot_l": [], "foot_r": []}
    for i in range(steps):
        pose = unreal.AnimPoseExtensions.get_anim_pose_at_time(clip, length * i / steps, options)
        root = unreal.AnimPoseExtensions.get_bone_pose(pose, "root", unreal.AnimPoseSpaces.WORLD).translation
        for name, at in feet.items():
            at.append(unreal.AnimPoseExtensions.get_bone_pose(pose, name, unreal.AnimPoseSpaces.WORLD).translation - root)
    speeds = []
    for at in feet.values():
        low = min(p.z for p in at)
        for a, b in zip(at, at[1:]):
            if max(a.z, b.z) < low + 1.5:  # flat on the ground
                speeds.append((b - a).length() * steps / length)
    speeds.sort()
    return speeds[len(speeds) // 2]


def add_clips(path, spec):
    bp = eal.load_asset(path)
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    handles = sds.k2_gather_subobject_data_for_blueprint(bp)
    clips = next((lib.get_associated_object(lib.get_data(h)) for h in handles
                  if isinstance(lib.get_associated_object(lib.get_data(h)), unreal.RTSUnitClips)), None)
    if clips is None:
        handle, why = sds.add_new_subobject(unreal.AddNewSubobjectParams(
            parent_handle=handles[0], new_class=unreal.RTSUnitClips, blueprint_context=bp))
        if not lib.is_handle_valid(handle):
            raise RuntimeError(f"could not add RTSUnitClips to {path}: {why}")
        clips = lib.get_associated_object(lib.get_data(handle))
    move = eal.load_asset(spec["move"])
    speed = ground_speed(move, eal.load_asset(spec["meshes"][0]))
    if not 50 < speed < 800:
        raise RuntimeError(f"{move.get_name()}: ground speed {speed:.0f} cm/s makes no sense")
    clips.set_editor_property("idle", eal.load_asset(spec["idle"]))
    clips.set_editor_property("move", move)
    clips.set_editor_property("move_speed", speed)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp, only_if_is_dirty=False)
    print(f"{bp.get_name()}: {move.get_name()} covers {speed:.0f} cm/s")


for blueprint, unit in UNITS.items():
    for mesh_path in unit["meshes"]:
        prepare(mesh_path)
    add_clips(blueprint, unit)
print("gpu units ready")
