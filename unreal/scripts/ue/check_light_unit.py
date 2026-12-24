"""In a window-less -game run: look at one kind of unit (T177). Started like
capture_look.py, with LOOK_CHECK=check_light_unit.py; LOOK_UNITS picks it,
as in check_gpu_units.py. Pictures standing at four zooms, running and
attacking; checks that each unit is drawn on the GPU, runs at its speed and
takes clicks."""
import math
import os

import unreal

OUT = os.environ["LOOK_OUT"]
NAME = os.environ.get("LOOK_UNITS", "DwarfRunner/BP_DwarfRunnerUnit")
KIND = unreal.load_class(None, f"/Game/Warlords/{NAME}.{NAME.split('/')[1]}_C")
s = {"n": 0, "top": 0.0}


def spot(right, up, z=0):
    a = math.radians(135)
    return unreal.Vector(100 * (up * math.cos(a) - right * math.sin(a)), 100 * (up * math.sin(a) + right * math.cos(a)), z)


def units():
    return [c for c in unreal.ObjectIterator(unreal.Character)
            if c.get_world() and c.get_class() == KIND and not c.get_name().startswith("Default__")]


def player():
    return unreal.GameplayStatics.get_player_controller(units()[0], 0)


def command(text):
    unreal.SystemLibrary.execute_console_command(player(), text)


def check(ok, text):
    print(f"LOOK {'ok  ' if ok else 'FAIL'} {text}")


def look(width):
    all_ = [u.get_actor_location() for u in units()]
    pawn = player().get_controlled_pawn()
    z = pawn.get_actor_location().z
    pawn.set_actor_location(unreal.Vector(sum(p.x for p in all_) / len(all_), sum(p.y for p in all_) / len(all_), z), False, False)
    pawn.get_component_by_class(unreal.CameraComponent).set_ortho_width(width)


def shot(name):
    command(f'HighResShot 1920x1080 filename="{OUT}/{name}.png"')


def drawn():
    meshes = [u.get_editor_property("mesh") for u in units()]
    groups = [c for c in unreal.ObjectIterator(unreal.InstancedSkinnedMeshComponent)
              if c.get_world() and c.get_instance_count() and c.get_skinned_asset() == meshes[0].get_skinned_asset()]
    count = sum(c.get_instance_count() for c in groups)
    check(len(groups) == 1 and count == len(meshes) and not any(m.is_visible() for m in meshes),
          f"{count} of {len(meshes)} drawn on the GPU in {len(groups)} group, own meshes hidden")
    check(not any(m.is_component_tick_enabled() for m in meshes), "own skeletons do not tick")
    found = 0
    for u in units():
        at = u.get_actor_location() - unreal.Vector(0, 0, 80)
        hit = unreal.SystemLibrary.sphere_trace_single_for_objects(
            player(), at, at + unreal.Vector(0, 0, 350), 50, [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY3], True, [],
            unreal.DrawDebugTrace.NONE, True)
        found += hit is not None and hit.to_tuple()[9] == u
    check(found == len(units()), f"a click finds {found} of {len(units())}")


def run():
    for u in units():
        p, by = u.get_actor_location(), spot(14, 0)
        u.get_controller().move_to_location(unreal.NavigationSystemV1.project_point_to_navigation(
            u, unreal.Vector(p.x + by.x, p.y + by.y, p.z), None, None, unreal.Vector(300, 300, 1000)))


def ran():
    want = units()[0].get_editor_property("character_movement").get_editor_property("max_walk_speed")
    check(abs(s["top"] - want) < 0.05 * want, f"runs at {s['top']:.0f} cm/s of {want:.0f}")


def attack():
    for u in units():
        u.call_method("Interaction Behavior")


plan = {300: lambda: look(600), 360: drawn}
at = 400
for width in (600, 1200, 3000, 6000):
    plan.update({at: lambda w=width: look(w), at + 45: lambda w=width: shot(f"zoom_{w}")})
    at += 60
plan[at] = lambda: look(1000)
plan[at + 20] = run
for i in range(16):
    plan[at + 60 + i * 2] = lambda i=i: (look(1000), shot(f"run_{i:02d}"))
plan[at + 95] = ran
plan[at + 260] = lambda: look(800)
plan[at + 280] = attack
for i in (6, 12, 17, 22, 30):  # 30 frames a second
    plan[at + 280 + i] = lambda i=i: shot(f"attack_{i:02d}")


def tick(_):
    s["n"] += 1
    try:
        if s["n"] > at + 20:
            s["top"] = max(s["top"], max(u.get_velocity().length() for u in units()))
        if s["n"] in plan:
            plan[s["n"]]()
        elif s["n"] == max(plan) + 20:
            print("LOOK DONE")
            command("quit")
    except Exception as err:
        print("LOOK FAILED", repr(err))
        unreal.unregister_slate_post_tick_callback(handle)
        unreal.SystemLibrary.execute_console_command(None, "quit")


handle = unreal.register_slate_post_tick_callback(tick)
