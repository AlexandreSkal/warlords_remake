"""Prepare the units for GPU animation (T151): RTSUnitRenderer draws every
unit whose Blueprint carries an RTSUnitClips component.

For each unit below: builds its meshes for instancing, lets their materials be
used that way, and adds RTSUnitClips with its clips. The speed
of the clips that move it is measured from its feet, so they do not slide, or from
the turn of the wheel named by `wheel` in the unit's file (bone, radius in cm). Its `at` says where
the wheels stand (cm to the front and to the side of the model, one of each pair): the machine leans with the ground there (T452).
`lies` says where a large body touches the ground once it is dead (cm of the game to its front and its right): it leans there (T678). Run
through headless.sh; safe to run again, also after a model was replaced.
A flier has no foot on the ground: `fly_speeds` in its file names the clips.json
of its clips, which says the `flySpeed` of each. `walk_speeds` does the same with `walkSpeed`, for feet
without the bones ball_l and ball_r; it is made smaller or larger with `size` (T571).
`lift` (cm, T719) lets a flier hang that much higher than its clips do; its capsule grows as much, so that clicks, arrows and
the life bar follow.
`attack_back` (T727) names the clip of the blow that follows `attack` in a row, each beginning where the other ends; `blow_blend` is
how many seconds such a unit takes from standing into a blow and out of it.
The units are those of unreal/units/*.json, made by import_light_unit.py; files named after the script do only those."""
import glob
import json
import math
import os
import sys

import unreal

UNITS = {}
eal = unreal.EditorAssetLibrary
REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), "..", "..", ".."))


def known_speeds(u):
    file, key_of, size = (u["fly_speeds"], "flySpeed", 1) if "fly_speeds" in u else (u.get("walk_speeds"), "walkSpeed", u.get("size", 1))
    if not file:
        return None
    clips = json.load(open(os.path.join(REPO, file)))
    return {slot: clips[u[key]][key_of] * size for slot, key in (("move", "move"), ("fast", "move_fast")) if key in u}


for file in [os.path.join(REPO, "unreal", f) for f in sys.argv[1:]] or sorted(glob.glob(os.path.join(REPO, "unreal", "units", "*.json"))):
    u = json.load(open(file))
    if eal.does_asset_exist(f"{u['folder']}/BP_{u['name']}Unit"):
        UNITS[f"{u['folder']}/BP_{u['name']}Unit"] = {
            "meshes": [f"{u['folder']}/SK_{n}" for n in (u["name"], *(piece["name"] for piece in u.get("gear", [])))],
            "idle": f"{u['folder']}/A_{u['name']}_{u['idle']}",
            "move": f"{u['folder']}/A_{u['name']}_{u['move']}",
            "fast": f"{u['folder']}/A_{u['name']}_{u['move_fast']}" if "move_fast" in u else None,
            "speeds": known_speeds(u),
            "wheel": u.get("wheel"),
            "lies": u.get("lies", ()),
            "forward": u.get("capsule", {}).get("forward", 0),
            "lift": u.get("lift", 0),
            "blow_blend": u.get("blow_blend", 0.2),
            "half": u.get("capsule", {}).get("half_height"),
            "others": {k: f"{u['folder']}/A_{u['name']}_{u[k]}" for k in ("attack", "attack_back", "idle_extra", "convert", "death", "get_up") if k in u},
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
    """How fast the ground passes under the foot that stands on it, in cm/s:
    at the ball of the foot, because the ankle turns over it in a run."""
    options = unreal.AnimPoseEvaluationOptions()
    options.set_editor_property("optional_skeletal_mesh", mesh)
    options.set_editor_property("extract_root_motion", False)
    length, steps = clip.get_play_length(), 60
    feet = {"ball_l": [], "ball_r": []}
    for i in range(steps):
        pose = unreal.AnimPoseExtensions.get_anim_pose_at_time(clip, length * i / steps, options)
        root = unreal.AnimPoseExtensions.get_bone_pose(pose, "root", unreal.AnimPoseSpaces.WORLD).translation
        for name, at in feet.items():
            at.append(unreal.AnimPoseExtensions.get_bone_pose(pose, name, unreal.AnimPoseSpaces.WORLD).translation - root)
    speeds = []
    for at in feet.values():
        low = min(p.z for p in at)
        for a, b in zip(at, at[1:]):
            if max(a.z, b.z) < low + 1:  # on the ground
                speeds.append((b - a).length2d() * steps / length)
    speeds.sort()
    return speeds[len(speeds) // 2]


def roll_speed(clip, mesh, wheel):
    """How fast the ground passes under a wheel that rolls without sliding, in cm/s."""
    options = unreal.AnimPoseEvaluationOptions()
    options.set_editor_property("optional_skeletal_mesh", mesh)
    length, steps = clip.get_play_length(), 60
    turns = [unreal.AnimPoseExtensions.get_bone_pose(unreal.AnimPoseExtensions.get_anim_pose_at_time(clip, length * i / steps, options),
                                                     wheel["bone"], unreal.AnimPoseSpaces.WORLD).rotation for i in range(steps + 1)]
    turned = 0.0
    for a, b in zip(turns, turns[1:]):
        same = abs(a.x * b.x + a.y * b.y + a.z * b.z + a.w * b.w)
        turned += 2 * math.acos(min(same, 1.0))
    return turned * wheel["radius"] / length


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
    mesh, speeds = eal.load_asset(spec["meshes"][0]), {}
    for slot in ("move", "fast"):
        clip = eal.load_asset(spec[slot]) if spec[slot] else None
        if not clip:
            speeds[slot] = 0
        elif spec["speeds"]:
            speeds[slot] = spec["speeds"][slot]
        else:
            speeds[slot] = roll_speed(clip, mesh, spec["wheel"]) if spec["wheel"] else ground_speed(clip, mesh)
        if clip and not 50 < speeds[slot] < 800:
            raise RuntimeError(f"{clip.get_name()}: ground speed {speeds[slot]:.0f} cm/s makes no sense")
        if clip:
            print(f"{bp.get_name()}: {clip.get_name()} covers {speeds[slot]:.0f} cm/s")
    if spec["fast"] and speeds["fast"] <= speeds["move"]:
        raise RuntimeError(f"{path}: move_fast is not faster than move")
    clips.set_editor_property("idle", eal.load_asset(spec["idle"]))
    clips.set_editor_property("move", eal.load_asset(spec["move"]))
    clips.set_editor_property("move_speed", speeds["move"])
    clips.set_editor_property("move_fast", eal.load_asset(spec["fast"]) if spec["fast"] else None)
    if spec["fast"]:
        clips.set_editor_property("move_fast_speed", speeds["fast"])
    clips.set_editor_property("wheels", [unreal.Vector2D(front + spec["forward"], side * way)
                                         for front, side in (spec["wheel"] or {}).get("at", ()) for way in (1, -1)])
    clips.set_editor_property("lies", [unreal.Vector2D(front, right) for front, right in spec["lies"]])
    clips.set_editor_property("lift", spec["lift"])
    clips.set_editor_property("blow_blend", spec["blow_blend"])
    for name, clip in spec["others"].items():
        clips.set_editor_property(name, eal.load_asset(clip))
    if spec["lift"]:  # from the size in its file, so that a second run changes nothing
        cdo = unreal.get_default_object(unreal.BlueprintEditorLibrary.generated_class(bp))
        room, body, half = cdo.get_editor_property("capsule_component"), cdo.get_editor_property("mesh"), spec["half"] + spec["lift"] / 2
        room.set_editor_property("capsule_half_height", half)
        at = body.get_editor_property("relative_location")
        body.set_editor_property("relative_location", unreal.Vector(at.x, at.y, -half))
        print(f"{bp.get_name()}: lifted {spec['lift']} cm, {2 * half:.0f} cm tall")
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp, only_if_is_dirty=False)


for blueprint, unit in UNITS.items():
    for mesh_path in unit["meshes"]:
        prepare(mesh_path)
    add_clips(blueprint, unit)
print("gpu units ready")
