"""In a window-less -game run: order units across the map and see them arrive
closer. Started like capture_look.py, with LOOK_CHECK=check_move.py."""
import math

import unreal

GOALS = {"swamp": (-52, -2), "desert": (44, -58), "snow": (46, 48), "dead": (30, -8)}
s = {"n": 0, "units": {}}


def spot(right, up):
    a = math.radians(135)
    return unreal.Vector(100 * (up * math.cos(a) - right * math.sin(a)), 100 * (up * math.sin(a) + right * math.cos(a)), 0)


def flat(a, b):
    return math.hypot(a.x - b.x, a.y - b.y) / 100


def tick(_):
    s["n"] += 1
    try:
        if s["n"] == 200:
            units = [c for c in unreal.ObjectIterator(unreal.Character)
                     if c.get_world() and not c.get_name().startswith("Default__") and isinstance(c.get_controller(), unreal.AIController)]
            print(f"LOOK {len(units)} units with a controller")
            for (name, at), u in zip(GOALS.items(), units[::9]):
                goal = unreal.NavigationSystemV1.project_point_to_navigation(
                    u, spot(*at), None, None, unreal.Vector(300, 300, 1000))
                result = u.get_controller().move_to_location(goal)
                s["units"][name] = (u, goal, flat(u.get_actor_location(), goal))
                print("LOOK order", name, result)
        elif s["n"] == 1100:  # 30 s of game time
            for name, (u, goal, was) in s["units"].items():
                now = flat(u.get_actor_location(), goal)
                print(f"LOOK {'ok  ' if now < was - 20 else 'FAIL'} {name}: {was:.0f} m away, now {now:.0f} m")
            print("LOOK DONE")
            unreal.SystemLibrary.execute_console_command(None, "quit")
    except Exception as err:
        print("LOOK FAILED", repr(err))
        unreal.unregister_slate_post_tick_callback(handle)
        unreal.SystemLibrary.execute_console_command(None, "quit")


handle = unreal.register_slate_post_tick_callback(tick)
