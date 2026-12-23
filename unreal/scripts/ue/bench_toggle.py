"""Turn off one kind of work on every unit, to price it (LOOK_SERIES step:
"py <path>/bench_toggle.py movement|anim|uro|gear|shadow|controller")."""
import sys

import unreal

what = sys.argv[1]
units = [c for c in unreal.ObjectIterator(unreal.Character) if not c.get_name().startswith("Default__") and c.get_world()]
n = 0
for u in units:
    if what == "movement":
        parts = u.get_components_by_class(unreal.CharacterMovementComponent)
    elif what in ("anim", "uro"):
        parts = u.get_components_by_class(unreal.SkeletalMeshComponent)
    elif what == "gear":
        parts = u.get_components_by_class(unreal.StaticMeshComponent)
    elif what == "shadow":
        parts = u.get_components_by_class(unreal.MeshComponent)
    elif what == "controller":
        parts = [u.get_controller()] if u.get_controller() else []
        u.set_actor_tick_enabled(False)
    for p in parts:
        n += 1
        if what == "shadow":
            p.set_cast_shadow(False)
        elif what == "uro":
            p.set_editor_property("enable_update_rate_optimizations", True)
        elif what == "gear":
            p.set_visibility(False)
        elif what == "controller":
            p.set_actor_tick_enabled(False)
        else:
            p.set_component_tick_enabled(False)
print(f"LOOK toggle {what}: {n} on {len(units)} units")
