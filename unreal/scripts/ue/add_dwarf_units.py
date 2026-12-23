"""Place Dwarf Infantry units beside the Skeletons on the open level (T134).

Runs inside the editor after setup_dwarf_infantry.py and after
ue/dsl/BP_DwarfUnit.dsl is written through Unreal MCP
(BlueprintToolsets.BlueprintDslToolset.Write). Places COUNT BP_DwarfUnit
in a row on the floor, ROW_OFFSET in front of the player start (the
Skeletons stand on the start line). Re-running replaces them.
"""
import unreal

ROOT = "/Game/Warlords/DwarfInfantry"
COUNT = 5
SPACING = 140.0
ROW_OFFSET = -300.0   # cm along Y from the player start
LABEL = "Dwarf_Unit"

eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def log(msg):
    print(f"[dwarf-units] {msg}")


def unit_class():
    path = f"{ROOT}/BP_DwarfUnit"
    if not eal.does_asset_exist(path):
        raise RuntimeError("run setup_dwarf_infantry.py first")
    return unreal.BlueprintEditorLibrary.generated_class(eal.load_asset(path))


def floor_z(world, x, y, z_from):
    hit = unreal.SystemLibrary.line_trace_single(
        world, unreal.Vector(x, y, z_from + 500), unreal.Vector(x, y, z_from - 2000),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
    if hit is None:
        return None
    t = hit.to_tuple()
    return t[4].z if t[0] else None  # (blocking_hit, ..., location, ...)


def main():
    cls = unit_class()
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
        y = base.y + ROW_OFFSET
        z = floor_z(world, x, y, base.z)
        if z is None:
            log(f"no floor at ({x:.0f}, {y:.0f}), skipped")
            continue
        a = eas.spawn_actor_from_class(cls, unreal.Vector(x, y, z + half_height + 2.0), unreal.Rotator(0, 0, 0))
        a.set_actor_label(f"{LABEL}_{i + 1}")
        placed += 1
    log(f"placed {placed} Dwarf units")
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log("saved")


main()
