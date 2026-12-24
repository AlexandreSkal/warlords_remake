"""In a window-less -game run: time an army standing and walking (T170).
Started like capture_look.py, with LOOK_CHECK=time_army.py. LOOK_ARMY is how
many units join the 40 on the map (260). LOOK_CVARS takes console commands,
comma separated. LOOK_TRACE=1 also records the walk to <dir>/walk.utrace, for
trace_timers.sh; the times are then a little higher."""
import math
import os
import time

import unreal

OUT = os.environ["LOOK_OUT"]
ARMY = int(os.environ.get("LOOK_ARMY", "260"))
TRACE = os.environ.get("LOOK_TRACE")
s = {"n": 0}


def spot(right, up, z=0):
    a = math.radians(135)
    return unreal.Vector(100 * (up * math.cos(a) - right * math.sin(a)), 100 * (up * math.sin(a) + right * math.cos(a)), z)


def units():
    return [c for c in unreal.ObjectIterator(unreal.Character)
            if c.get_world() and not c.get_name().startswith("Default__") and isinstance(c.get_controller(), unreal.AIController)]


def command(text):
    unreal.SystemLibrary.execute_console_command(unreal.GameplayStatics.get_player_controller(units()[0], 0), text)


def army():
    kinds = [unreal.load_class(None, path) for path in (
        "/Game/Warlords/DwarfInfantry/BP_DwarfUnit.BP_DwarfUnit_C", "/Game/Warlords/Skeleton2/BP_SkeletonUnit.BP_SkeletonUnit_C")]
    for i in range(ARMY):
        right = (i % 26 - 12.5) * 1.35
        unreal.RTSBenchmark.spawn_unit(units()[0], kinds[right > 0], spot(right, 8 - (i // 26) * 1.35, 130), 135)
    for c in unreal.ObjectIterator(unreal.Character):  # spawned units come without one
        if c.get_world() and c.get_class() in kinds and not c.get_name().startswith("Default__") and not c.get_controller():
            c.spawn_default_controller()


def walk(up):
    by = spot(0, up)
    for u in units():
        p = u.get_actor_location()
        u.get_controller().move_to_location(unreal.NavigationSystemV1.project_point_to_navigation(
            u, unreal.Vector(p.x + by.x, p.y + by.y, p.z), None, None, unreal.Vector(300, 300, 1000)))


def clock(label=None):
    if label is None:
        s["t"], s["from"] = time.perf_counter(), s["n"]
        return
    ms = (time.perf_counter() - s["t"]) / (s["n"] - s["from"]) * 1000
    moving = sum(u.get_velocity().length() > 50 for u in units())
    print(f"LOOK {label}: {ms:.1f} ms per frame, {moving} of {len(units())} moving")


def settings():
    for text in filter(None, os.environ.get("LOOK_CVARS", "").split(",")):
        command(text)


plan = {150: army, 200: settings, 400: clock, 520: lambda: clock("standing"), 521: lambda: walk(-14),
        540: clock, 600: lambda: clock("walking"), 1000: lambda: walk(14), 1020: clock, 1080: lambda: clock("walking back")}
if TRACE:
    plan[535] = lambda: command(f"Trace.File {OUT}/walk.utrace cpu,frame,region")
    plan[541] = lambda: unreal.TraceUtilLibrary.trace_mark_region_start("walk")
    plan[599] = lambda: unreal.TraceUtilLibrary.trace_mark_region_end("walk")
    plan[610] = lambda: command("Trace.Stop")


def tick(_):
    s["n"] += 1
    try:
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
