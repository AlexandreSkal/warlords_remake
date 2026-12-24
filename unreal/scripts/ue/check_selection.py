"""In a window-less -game run: select units the way the drag box does, then
take pictures with the HUD on (T156). Started like capture_look.py, with
LOOK_CHECK=check_selection.py. LOOK_ARMY adds units and only times
them; LOOK_STILL=1 takes frames in a row, to see if rings shimmer;
LOOK_WALK=1 takes only the pictures in motion, with LOOK_CVARS."""
import math
import os
import time

import unreal

OUT = os.environ["LOOK_OUT"]
ARMY = int(os.environ.get("LOOK_ARMY", "0"))
s = {"n": 0}


def spot(right, up, z=0):
    a = math.radians(135)
    return unreal.Vector(100 * (up * math.cos(a) - right * math.sin(a)), 100 * (up * math.sin(a) + right * math.cos(a)), z)


def units():
    return [c for c in unreal.ObjectIterator(unreal.Character)
            if c.get_world() and not c.get_name().startswith("Default__") and isinstance(c.get_controller(), unreal.AIController)]


def player():
    return unreal.GameplayStatics.get_player_controller(units()[0], 0)


def select(some):
    pc = player()
    pc.call_method("Drag Select Result", (some,))
    held = pc.get_editor_property("Controlled Units")
    print(f"LOOK {'ok  ' if len(held) == len(some) else 'FAIL'} {len(held)} of {len(some)} selected")


def shot(name):
    unreal.SystemLibrary.execute_console_command(player(), f'shot showui filename="{OUT}/{name}.png"')


def walk():
    for u in units():
        p, by = u.get_actor_location(), spot(12, -3)
        u.get_controller().move_to_location(unreal.NavigationSystemV1.project_point_to_navigation(
            u, unreal.Vector(p.x + by.x, p.y + by.y, p.z), None, None, unreal.Vector(300, 300, 1000)))


def army():
    kinds = [unreal.load_class(None, path) for path in (
        "/Game/Warlords/DwarfInfantry/BP_DwarfUnit.BP_DwarfUnit_C", "/Game/Warlords/Skeleton2/BP_SkeletonUnit.BP_SkeletonUnit_C")]
    for i in range(ARMY):
        right = (i % 26 - 12.5) * 1.35
        unreal.RTSBenchmark.spawn_unit(player(), kinds[right > 0], spot(right, 8 - (i // 26) * 1.35, 130), 135)


def clock(label, start):
    if start:
        s["t"] = time.perf_counter()
    else:
        print(f"LOOK {label}: {(time.perf_counter() - s['t']) / 200 * 1000:.1f} ms per frame")


def zoom(width):
    pawn = player().get_controlled_pawn()
    pawn.get_component_by_class(unreal.CameraComponent).set_ortho_width(width)


PICTURES = {
    500: lambda: select(units()), 560: lambda: shot("all"),
    570: lambda: select(units()[:9]), 600: lambda: shot("nine"),
    610: lambda: (select(units()), zoom(1800)), 680: lambda: shot("near"),
    690: lambda: (zoom(4000), walk()), 780: lambda: shot("walking"),
    790: lambda: select([]), 820: lambda: shot("none"),
}
TIMES = {
    150: army, 700: lambda: clock("nothing selected", True), 900: lambda: clock("nothing selected", False),
    901: lambda: select(units()), 960: lambda: clock("all selected", True), 1160: lambda: clock("all selected", False),
}

if os.environ.get("LOOK_WALK"):  # only the walk
    PICTURES = {n - 340: do for n, do in PICTURES.items() if n >= 610}
    PICTURES[150] = lambda: [unreal.SystemLibrary.execute_console_command(player(), c)
                             for c in os.environ.get("LOOK_CVARS", "").split(",") if c]
if os.environ.get("LOOK_STILL"):
    PICTURES = {500: lambda: select(units())}
    PICTURES.update({560 + 3 * i: lambda i=i: shot(f"rings{i}") for i in range(8)})
    PICTURES[600] = lambda: select([])
    PICTURES.update({660 + 3 * i: lambda i=i: shot(f"bare{i}") for i in range(8)})
plan = TIMES if ARMY else PICTURES


def tick(_):
    s["n"] += 1
    try:
        if s["n"] in plan:
            plan[s["n"]]()
        elif s["n"] == max(plan) + 20:
            print("LOOK DONE")
            unreal.SystemLibrary.execute_console_command(None, "quit")
    except Exception as err:
        print("LOOK FAILED", repr(err))
        unreal.unregister_slate_post_tick_callback(handle)
        unreal.SystemLibrary.execute_console_command(None, "quit")


handle = unreal.register_slate_post_tick_callback(tick)
