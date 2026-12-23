"""Add Skeleton units to the Strategy sample level (T126 spike).

Runs inside the editor after setup_skeleton2.py. Creates BP_SkeletonUnit,
a child of the sample's BP_StrategyUnit that uses the Tripo Skeleton mesh
and its retargeted Anim Blueprint, and places COUNT of them in a row on
the floor at the player start, where the strategy camera opens.
Re-running replaces them.

The sample's construction script swaps the mesh for Manny or Quinn, so
BP_SkeletonUnit overrides it with ue/dsl/BP_SkeletonUnit.dsl, written
through Unreal MCP (BlueprintToolsets.BlueprintDslToolset.Write); Python
cannot edit Blueprint graphs. Write the DSL before spawning units.
"""
import unreal

ROOT = "/Game/Warlords/Skeleton2"
UNIT_PARENT = "/Game/Variant_Strategy/Blueprints/BP_StrategyUnit"
MESH = ROOT + "/Skeleton2_UE"
ABP = ROOT + "/Anims/ABP_Unarmed_Skel2"
COUNT = 5
SPACING = 160.0
LABEL = "Skeleton_Unit"

eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def log(msg):
    print(f"[skeleton-units] {msg}")


def unit_blueprint():
    path = f"{ROOT}/BP_SkeletonUnit"
    if eal.does_asset_exist(path):
        bp = eal.load_asset(path)
    else:
        factory = unreal.BlueprintFactory()
        factory.set_editor_property("parent_class", eal.load_blueprint_class(UNIT_PARENT))
        bp = tools.create_asset("BP_SkeletonUnit", ROOT, unreal.Blueprint, factory)
    cls = unreal.BlueprintEditorLibrary.generated_class(bp)
    comp = unreal.get_default_object(cls).get_editor_property("mesh")
    comp.set_skeletal_mesh_asset(eal.load_asset(MESH))
    comp.set_editor_property("anim_class", unreal.BlueprintEditorLibrary.generated_class(eal.load_asset(ABP)))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp, only_if_is_dirty=False)
    log(f"blueprint {path}")
    return cls


def floor_z(world, x, y, z_from):
    hit = unreal.SystemLibrary.line_trace_single(
        world, unreal.Vector(x, y, z_from + 500), unreal.Vector(x, y, z_from - 2000),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
    if hit is None:
        return None
    t = hit.to_tuple()
    return t[4].z if t[0] else None  # (blocking_hit, ..., location, ...)


def main():
    cls = unit_blueprint()
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    actors = eas.get_all_level_actors()
    for a in actors:
        if a.get_actor_label().startswith(LABEL):
            eas.destroy_actor(a)
    anchor = next(a for a in actors if isinstance(a, unreal.PlayerStart))
    base = anchor.get_actor_location()
    half_height = unreal.get_default_object(cls).get_editor_property("capsule_component").get_scaled_capsule_half_height()
    log(f"anchor {anchor.get_actor_label()} at {base}")
    placed = 0
    for i in range(COUNT):
        x = base.x + SPACING * (i - (COUNT - 1) / 2.0)
        y = base.y
        z = floor_z(world, x, y, base.z)
        if z is None:
            log(f"no floor at ({x:.0f}, {y:.0f}), skipped")
            continue
        a = eas.spawn_actor_from_class(cls, unreal.Vector(x, y, z + half_height + 2.0), unreal.Rotator(0, 0, 0))
        a.set_actor_label(f"{LABEL}_{i + 1}")
        placed += 1
    log(f"placed {placed} Skeleton units")
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log("saved")


main()
