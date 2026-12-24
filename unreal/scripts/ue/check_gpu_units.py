"""In a window-less -game run: compare units animated on the GPU and on the
CPU (T151). Started like capture_look.py, with LOOK_CHECK=check_gpu_units.py.
Pictures: both ways standing, then the attack and the change back to idle.
LOOK_ARMY=260 instead times that army standing and walking, both ways.
LOOK_UNITS="DwarfRunner/BP_DwarfRunnerUnit" chooses the army's units; the ones
of the map then leave, so only those are timed."""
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


def command(text):
    unreal.SystemLibrary.execute_console_command(unreal.GameplayStatics.get_player_controller(units()[0], 0), text)


def shot(name):
    command(f'HighResShot 1920x1080 filename="{OUT}/{name}.png"')


def zoom(width):
    pawn = unreal.GameplayStatics.get_player_controller(units()[0], 0).get_controlled_pawn()
    pawn.get_component_by_class(unreal.CameraComponent).set_ortho_width(width)


def walk(up):
    for u in units():
        p, by = u.get_actor_location(), spot(0, up)
        u.get_controller().move_to_location(unreal.NavigationSystemV1.project_point_to_navigation(
            u, unreal.Vector(p.x + by.x, p.y + by.y, p.z), None, None, unreal.Vector(300, 300, 1000)))


def attack():
    for u in units():
        u.call_method("Interaction Behavior")


def click():
    """The trace BP_StrategyPlayerController makes for a click on the ground."""
    found, player = 0, unreal.GameplayStatics.get_player_controller(units()[0], 0)
    for u in units():
        at = u.get_actor_location() - unreal.Vector(0, 0, 80)
        hit = unreal.SystemLibrary.sphere_trace_single_for_objects(
            player, at, at + unreal.Vector(0, 0, 350), 50, [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY3], True, [],
            unreal.DrawDebugTrace.NONE, True)
        found += hit is not None and hit.to_tuple()[9] == u
    print(f"LOOK {'ok  ' if found == len(units()) else 'FAIL'} a click finds {found} of {len(units())} units")


def army():
    names = os.environ.get("LOOK_UNITS", "DwarfInfantry/BP_DwarfUnit Skeleton2/BP_SkeletonUnit").split()
    kinds = [unreal.load_class(None, f"/Game/Warlords/{n}.{n.split('/')[1]}_C") for n in names]
    before = units() if os.environ.get("LOOK_UNITS") else []
    for i in range(ARMY):
        right = (i % 26 - 12.5) * 1.35
        unreal.RTSBenchmark.spawn_unit(units()[0], kinds[int(right > 0) % len(kinds)], spot(right, 8 - (i // 26) * 1.35, 130), 135)
    for c in unreal.ObjectIterator(unreal.Character):  # spawned units come without one
        if c.get_world() and c.get_class() in kinds and not c.get_name().startswith("Default__") and not c.get_controller():
            c.spawn_default_controller()
    for u in before:
        u.destroy_actor()


def clock(label=None):
    if label is None:
        s["t"], s["from"] = time.perf_counter(), s["n"]
        return
    moving = sum(u.get_velocity().length() > 50 for u in units())
    print(f"LOOK {label}: {(time.perf_counter() - s['t']) / (s['n'] - s['from']) * 1000:.1f} ms per frame, {moving} of {len(units())} moving")


if ARMY:
    plan = {150: army}
    at = 700
    for way in (1, 0):
        name = "GPU" if way else "CPU"
        plan.update({
            at: lambda way=way: command(f"warlords.GpuUnits {way}"),
            at + 60: clock, at + 180: lambda name=name: clock(f"{name} standing"),
            at + 181: lambda way=way: walk(-14 if way else 14),
            at + 200: clock, at + 260: lambda name=name: clock(f"{name} walking")})
        at += 700
else:
    plan = {490: click, 500: lambda: zoom(1400), 600: lambda: shot("gpu"), 610: lambda: command("warlords.GpuUnits 0"),
            640: click, 650: lambda: shot("cpu"), 660: lambda: command("warlords.GpuUnits 1"), 690: attack}
    for i in (3, 9, 15, 24, 36, 42, 60):  # 30 frames a second; the attack lasts 35
        plan[690 + i] = lambda i=i: shot(f"attack_{i:02d}")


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
