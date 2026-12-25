"""Record what every unit in the Unreal project is made of (T153).

Run it after importing or changing a unit, in the project that has it:

    unreal/scripts/headless.sh <repo>/art/pipeline/tools/ue_unit_audit.py

Writes <repo>/content/art/unreal-units.json. The Hub compares it with
content/art/unit-standard.json and warns about units that skipped a step
(/production/unit-standard). A unit is any Character blueprint in
/Game/Warlords whose name ends in "Unit", so new ones cannot be missed.
Commit the file.
"""
import datetime
import json
import os
import re
import sys

import unreal

HERE = os.path.dirname(os.path.abspath(sys.argv[0]))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "content", "art", "unreal-units.json"))
ROOT = "/Game/Warlords"
registry = unreal.AssetRegistryHelpers.get_asset_registry()
meshes_api = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
clips_api = unreal.AnimationLibrary
mel = unreal.MaterialEditingLibrary


def triangles(mesh):
    """Triangles of the nearest version, as the editor's asset list shows them."""
    tag = unreal.EditorAssetLibrary.get_tag_values(mesh.get_path_name()).get("Triangles")
    return int(str(tag).replace(",", "")) if tag else None


def travel(clip):
    """How far (cm) the body still moves by itself in a clip, after the root
    lock, which only holds the top bone."""
    top = clip.get_editor_property("force_root_lock") or clip.get_editor_property("enable_root_motion")
    end = clips_api.get_sequence_length(clip) * 0.99
    far = 0.0
    for bone in ("root", state["hips"]):
        if bone == "root" and top and state["top"] == "root":
            continue
        a, b = (clips_api.get_bone_pose_for_time(clip, bone, t, False).translation for t in (0, end))
        far = max(far, ((a.x - b.x) ** 2 + (a.y - b.y) ** 2) ** 0.5)
    return round(far)


def clips_of(actor, anim_class):
    """Walking and running clips the unit plays: on the GPU (RTSUnitClips) and
    in its Anim Blueprint, which a light unit does not have."""
    gpu = actor.get_component_by_class(unreal.RTSUnitClips)
    found = [c for c in (gpu.get_editor_property(p) for p in ("move", "move_fast")) if c] if gpu else []
    todo, seen = [anim_class.get_path_name().split(".")[0]] if anim_class else [], set()
    options = unreal.AssetRegistryDependencyOptions()
    while todo:
        package = todo.pop()
        if package in seen or not package.startswith("/Game/"):
            continue
        seen.add(package)
        asset = unreal.load_asset(package)
        if isinstance(asset, unreal.AnimSequence):
            if asset not in found and re.search(r"walk|jog|run", asset.get_name(), re.I):
                found.append(asset)
        elif isinstance(asset, (unreal.AnimBlueprint, unreal.BlendSpace)):
            todo += [str(d) for d in registry.get_dependencies(package, options) or []]
    return found


def gaits(actor):
    """The ways the unit moves and the ground speed (cm/s) of each, as
    gpu_units.py measured it from the feet (T189)."""
    gpu = actor.get_component_by_class(unreal.RTSUnitClips)
    found = [(gpu.get_editor_property(p), gpu.get_editor_property(p + "_speed")) for p in ("move", "move_fast")] if gpu else []
    return [{"clip": clip.get_name().rsplit("_", 1)[-1], "speed": round(speed)} for clip, speed in found if clip]


def instanced(actor, parts):
    """Whether RTSUnitRenderer can draw the unit with its army: clips on the
    Blueprint, and every version of every mesh and material ready for it."""
    if not actor.get_component_by_class(unreal.RTSUnitClips):
        return False
    usage = unreal.MaterialUsage.MATUSAGE_INSTANCED_SKINNED_MESH
    return all(meshes_api.get_lod_build_settings(mesh, i).get_editor_property("optimize_for_instancing")
               for _, mesh in parts for i in range(meshes_api.get_lod_count(mesh))) and all(
        mel.has_material_usage(c.get_material(i), usage)
        for c, _ in parts for i in range(c.get_num_materials()))


def texture_sizes(parts):
    """Largest side in the game of the colour textures and of the others."""
    sizes = {"colorTexture": 0, "otherTexture": 0}
    for c, _ in parts:
        for i in range(c.get_num_materials()):
            m = c.get_material(i)
            for t in mel.get_used_textures(m) if isinstance(m, unreal.Material) else [
                    mel.get_material_instance_texture_parameter_value(m, name) for name in mel.get_texture_parameter_names(m)]:
                if isinstance(t, unreal.Texture2D):
                    # Not the size of the loaded texture: until it is ready that is a small stand-in.
                    size = unreal.EditorAssetLibrary.get_tag_values(t.get_path_name()).get("Dimensions")
                    side = max(int(n) for n in str(size).split("x")[:2])
                    kind = "colorTexture" if t.get_editor_property("srgb") else "otherTexture"
                    sizes[kind] = max(sizes[kind], min(side, t.get_editor_property("max_texture_size") or side))
    return sizes


state = {"top": None, "hips": None}
units = []
for data in registry.get_assets_by_path(ROOT, recursive=True):
    if str(data.asset_class_path.asset_name) != "Blueprint" or not str(data.asset_name).endswith("Unit"):
        continue
    actor = actors.spawn_actor_from_class(
        unreal.EditorAssetLibrary.load_blueprint_class(str(data.package_name)), unreal.Vector(0, 0, 5000))
    if not isinstance(actor, unreal.Character):
        actor and actors.destroy_actor(actor)
        continue
    parts = []
    for c in actor.get_components_by_class(unreal.SkeletalMeshComponent):
        mesh = c.get_editor_property("skeletal_mesh_asset")
        if mesh:
            parts.append((c, mesh))
    body = actor.get_editor_property("mesh")
    state["top"] = str(body.get_bone_name(0))
    state["hips"] = "pelvis" if body.get_bone_index("pelvis") >= 0 else "body"  # a machine (T377)
    lods = [meshes_api.get_lod_count(mesh) for _, mesh in parts]
    clips = clips_of(actor, body.get_editor_property("anim_class"))
    units.append({
        "blueprint": str(data.package_name),
        "name": str(data.asset_name),
        "meshes": len(parts),
        "materials": sum(max(1, c.get_num_materials()) for c, _ in parts),
        "bones": max(c.get_num_bones() for c, _ in parts),
        "topBone": state["top"],
        "triangles": sum(triangles(mesh) or 0 for _, mesh in parts),
        "vertices": sum(meshes_api.get_num_verts(mesh, 0) for _, mesh in parts),
        "farVertices": sum(meshes_api.get_num_verts(mesh, n - 1) for (_, mesh), n in zip(parts, lods)),
        "versions": min(lods),
        **texture_sizes(parts),
        "instanced": instanced(actor, parts),
        "walkSpeed": round(actor.get_editor_property("character_movement").get_editor_property("max_walk_speed")),
        "gaits": gaits(actor),
        "movingClips": sorted(c.get_name() for c in clips if travel(c) > 5),
    })
    actors.destroy_actor(actor)

units.sort(key=lambda u: u["blueprint"])
with open(OUT, "w") as f:
    json.dump({"format": "warlords-unreal-units", "version": 1,
               "audited": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
               "units": units}, f, indent=2)
    f.write("\n")
print(f"AUDIT {len(units)} units -> {OUT}")
