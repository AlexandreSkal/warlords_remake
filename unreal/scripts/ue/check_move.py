"""In a window-less -game run: order units across the map and see them arrive
closer; no closed wood lets a unit in, and an order into one stops at its edge
(T178). Started like capture_look.py, with LOOK_CHECK=check_move.py."""
import json
import math
import os

import unreal

GOALS = {"swamp": (-52, -2), "desert": (44, -58), "snow": (46, 48), "dead": (30, -8)}
WOOD = (-38, 70)  # 18 m of closed wood on every side
s = {"n": 0, "units": {}}


def spot(right, up):
    a = math.radians(135)
    return unreal.Vector(100 * (up * math.cos(a) - right * math.sin(a)), 100 * (up * math.sin(a) + right * math.cos(a)), 0)


def flat(a, b):
    return math.hypot(a.x - b.x, a.y - b.y) / 100


def commander():
    return next(p for p in unreal.ObjectIterator(unreal.PlayerController) if p.get_world() and p.get_controlled_pawn())


def woods(unit):
    """How many trunks of closed woods still have walkable ground at them."""
    data = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "SourceArt/TerrainLook/scatter.json")
    trunks = json.load(open(data))["blocked"]
    nav, near = unreal.NavigationSystemV1, unreal.Vector(20, 20, 300)
    free = sum(nav.project_point_to_navigation(unit, unreal.Vector(*t), None, None, near) is not None for t in trunks)
    print(f"LOOK {'ok  ' if trunks and not free else 'FAIL'} {free} of {len(trunks)} trunks can be walked through")


def tick(_):
    s["n"] += 1
    try:
        if s["n"] == 190:  # the HUD picks them on its next frame
            commander().call_method("Do Select All Units On Screen Command")
        elif s["n"] == 200:
            units = [c for c in unreal.ObjectIterator(unreal.Character)
                     if c.get_world() and not c.get_name().startswith("Default__") and isinstance(c.get_controller(), unreal.AIController)]
            print(f"LOOK {len(units)} units with a controller")
            s["all"] = units
            woods(units[0])
            player = commander()
            s["walkers"] = [u for u in player.get_editor_property("Controlled Units") if u not in units[::5]]
            player.call_method("Do Move Units Command", (spot(*WOOD),))  # what a click does
        elif s["n"] == 230:  # after the group's order, which takes a few frames
            units = s["all"]
            for (name, at), u in zip(GOALS.items(), units[::5]):
                goal = unreal.NavigationSystemV1.project_point_to_navigation(
                    u, spot(*at), None, None, unreal.Vector(300, 300, 1000))
                result = u.get_controller().move_to_location(goal)
                s["units"][name] = (u, goal, flat(u.get_actor_location(), goal))
                print("LOOK order", name, result)
        elif s["n"] == 2900:  # 90 s of game time: the RuneLord walks at 1.5 m/s
            for name, (u, goal, was) in s["units"].items():
                now = flat(u.get_actor_location(), goal)
                print(f"LOOK {'ok  ' if now < was - 20 else 'FAIL'} {name}: {was:.0f} m away, now {now:.0f} m")
            left = [flat(u.get_actor_location(), spot(*WOOD)) for u in s["walkers"]]
            moving = sum(u.get_velocity().length() >= 1 for u in s["walkers"])
            print(f"LOOK {'ok  ' if not moving and left and all(8 < x < 60 for x in left) else 'FAIL'} wood: {len(left)} units sent to its middle "
                  f"stand {min(left, default=0):.0f} to {max(left, default=0):.0f} m from it, {moving} still walking")
            print("LOOK DONE")
            unreal.SystemLibrary.execute_console_command(None, "quit")
    except Exception as err:
        print("LOOK FAILED", repr(err))
        unreal.unregister_slate_post_tick_callback(handle)
        unreal.SystemLibrary.execute_console_command(None, "quit")


handle = unreal.register_slate_post_tick_callback(tick)
