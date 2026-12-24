"""In a window-less -game run of L_Westeros (T269): each
environment has a whole path from the start; woods and sea are shut; the dwarves
of the match (WarGameMode) are chosen with a box and sent off with true clicks.
  LOOK_MAP=/Game/Warlords/Maps/L_Westeros LOOK_CHECK=check_westeros.py scripts/capture_look.sh <dir>"""
import json
import math
import os

import unreal

GOALS = {"snow": (6, 64), "far snow": (5, 96), "wood trail": (-34, 34), "west": (-72, 8), "south": (42, -34), "sand": (90, -8)}
# frame: words of War.Hud, at 1920x1080
CLICKS = {240: ["press 200 60"], 244: ["move 900 500"], 248: ["move 1700 740"], 252: ["release 1700 740"], 258: ["shot match"], 262: ["click 1450 300 right"], 600: ["shot match-walk"]}
s = {"n": 0}


def spot(right, up):
    a = math.radians(135)
    return unreal.Vector(100 * (up * math.cos(a) - right * math.sin(a)), 100 * (up * math.sin(a) + right * math.cos(a)), 0)


def flat(a, b):
    return math.hypot(a.x - b.x, a.y - b.y) / 100


def tick(_):
    s["n"] += 1
    nav = unreal.NavigationSystemV1
    try:
        if s["n"] == 200:
            units = sorted((c for c in unreal.ObjectIterator(unreal.Character)
                            if c.get_world() and not c.get_name().startswith("Default__") and isinstance(c.get_controller(), unreal.AIController)), key=lambda c: c.get_name())
            print(f"LOOK {'ok  ' if len(units) == 6 else 'FAIL'} {len(units)} units:", [u.get_class().get_name() for u in units])
            for (name, at), u in zip(GOALS.items(), units):
                goal = nav.project_point_to_navigation(u, spot(*at), None, None, unreal.Vector(300, 300, 1500))
                path = nav.find_path_to_location_synchronously(u, u.get_actor_location(), goal, u) if goal else None
                whole = bool(path and path.is_valid() and not path.is_partial())
                print(f"LOOK {'ok  ' if whole else 'FAIL'} path to {name}", "" if whole else f"goal {goal}, partial {bool(path and path.is_partial())}, still building {nav.is_navigation_being_built(u)}")
            s["units"] = units
            data = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "SourceArt/Westeros/map/scatter.json")
            posts = json.load(open(data))["blocked"]
            free = []
            for p in posts:  # the flat top of a post is ground too, but nobody gets up there
                at = nav.project_point_to_navigation(units[0], unreal.Vector(*p[:3]), None, None, unreal.Vector(20, 20, 300))
                way = nav.find_path_to_location_synchronously(units[0], units[0].get_actor_location(), at, units[0]) if at else None
                if way and way.is_valid() and not way.is_partial():
                    free.append(p)
            print(f"LOOK {'ok  ' if not free else 'FAIL'} {len(free)} {free[:5]} of {len(posts)} trunks, rocks and sea posts can be walked through")
        elif s["n"] in CLICKS:
            for word in CLICKS[s["n"]]:
                if word.startswith("shot"):
                    word = f"shot {os.environ['LOOK_OUT']}/{word[5:]}.png"
                unreal.SystemLibrary.execute_console_command(s["units"][0], "War.Hud " + word)
            if s["n"] == 262:
                s["was"] = [u.get_actor_location() for u in s["units"]]
        elif s["n"] == 620:
            for u, was in zip(s["units"], s["was"]):
                print(f"LOOK {'ok  ' if flat(u.get_actor_location(), was) > 5 else 'FAIL'} {u.get_class().get_name()} walked {flat(u.get_actor_location(), was):.0f} m after the click")
            print("LOOK DONE")
            unreal.SystemLibrary.execute_console_command(None, "quit")
    except Exception as err:
        print("LOOK FAILED", repr(err))
        unreal.unregister_slate_post_tick_callback(handle)
        unreal.SystemLibrary.execute_console_command(None, "quit")


handle = unreal.register_slate_post_tick_callback(tick)
