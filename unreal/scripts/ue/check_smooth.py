"""In a window-less -game run: walk a group and measure, every frame, how far
the unit itself and its body (pelvis, as drawn) move along the way. A smooth
walk moves forward by about the same step each frame and never back.
Started like capture_look.py, with LOOK_CHECK=check_smooth.py; LOOK_CVARS
takes console commands, comma separated. The third argument 1 also saves
24 frames in a row, to look for flicker."""
import math
import os

import unreal

BONES = ("pelvis", "spine_03", "head")
s = {"n": 0, "units": []}


def spot(right, up):
    a = math.radians(135)
    return unreal.Vector(100 * (up * math.cos(a) - right * math.sin(a)), 100 * (up * math.sin(a) + right * math.cos(a)), 0)


def report():
    for u, mesh, rows in s["units"]:
        steps = {}
        for a, b in zip(rows, rows[1:]):
            # Along the unit's own way, per second of game time.
            dx, dy = b["unit"].x - a["unit"].x, b["unit"].y - a["unit"].y
            size = math.hypot(b["v"].x, b["v"].y)
            if size < 100 or b["dt"] <= 0:
                continue
            for k in ("unit",) + BONES:
                step = ((b[k].x - a[k].x) * b["v"].x + (b[k].y - a[k].y) * b["v"].y) / size / b["dt"]
                steps.setdefault(k, []).append(step)
        line = []
        for k, v in steps.items():
            mean = sum(v) / len(v)
            dev = math.sqrt(sum((x - mean) ** 2 for x in v) / len(v))
            back = 100 * sum(x < 0 for x in v) / len(v)
            line.append(f"{k} {mean:.0f}±{dev:.0f} cm/s min {min(v):.0f} back {back:.0f}%")
        print(f"LOOK {u.get_class().get_name()} {len(steps.get('unit', []))} frames: " + "; ".join(line))


def tick(dt):
    s["n"] += 1
    try:
        if s["n"] == 150:
            units = [c for c in unreal.ObjectIterator(unreal.Character)
                     if c.get_world() and not c.get_name().startswith("Default__") and isinstance(c.get_controller(), unreal.AIController)]
            for command in filter(None, os.environ.get("LOOK_CVARS", "").split(",")):
                unreal.SystemLibrary.execute_console_command(units[0], command)
            for i, u in enumerate(units):
                p = u.get_actor_location()
                move = spot(20, -4)
                goal = unreal.NavigationSystemV1.project_point_to_navigation(
                    u, unreal.Vector(p.x + move.x, p.y + move.y, p.z), None, None, unreal.Vector(300, 300, 1000))
                u.get_controller().move_to_location(goal)
                if i % 8 == 0:
                    s["units"].append((u, u.get_editor_property("mesh"), []))
        elif 200 < s["n"] <= 420:
            for u, mesh, rows in s["units"]:
                rows.append({"unit": u.get_actor_location(), "v": u.get_velocity(),
                             "dt": unreal.GameplayStatics.get_world_delta_seconds(u),
                             **{b: mesh.get_socket_location(b) for b in BONES}})
            if os.environ.get("LOOK_FILM") == "1" and 240 <= s["n"] < 264:
                unreal.SystemLibrary.execute_console_command(
                    s["units"][0][0], f'HighResShot 1920x1080 filename="{os.environ["LOOK_OUT"]}/walk_{s["n"]}.png"')
        elif s["n"] == 421:
            report()
            print("LOOK DONE")
            unreal.SystemLibrary.execute_console_command(None, "quit")
    except Exception as err:
        print("LOOK FAILED", repr(err))
        unreal.unregister_slate_post_tick_callback(handle)
        unreal.SystemLibrary.execute_console_command(None, "quit")


handle = unreal.register_slate_post_tick_callback(tick)
