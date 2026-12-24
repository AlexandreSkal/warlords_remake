"""In a window-less -game run of L_Match (T257): both sides stand on their
starts, one unit walks to the other start, a building that comes during the
match closes the ground under it, and pictures. Started by play_match.sh --check."""
import json
import math
import os
import time

import unreal

OUT = os.environ["MATCH_OUT"]
MAP = json.load(open(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "SourceArt/Match/scatter.json")))
STARTS = MAP["starts"]
BLOCK = (-50, -30)  # open ground in the first base
# name, place (right, up), metres across the view
SHOTS = [("start-1", STARTS[0], 60), ("start-2", STARTS[1], 60), ("hill", (0, 0), 60), ("hollow", (-4, 57), 60), ("whole", (0, 0), 230)]
s = {"n": 0, "shot": 0, "frames": []}


def spot(right, up, z=0):
    a = math.radians(135)
    return unreal.Vector(100 * (up * math.cos(a) - right * math.sin(a)), 100 * (up * math.sin(a) + right * math.cos(a)), z)


def flat(a, b):
    return math.hypot(a.x - b.x, a.y - b.y) / 100


def say(good, text):
    print("MATCH", "ok  " if good else "FAIL", text)


def units():
    return [c for c in unreal.ObjectIterator(unreal.Character)
            if c.get_world() and not c.get_name().startswith("Default__") and isinstance(c.get_controller(), unreal.AIController)]


def player():
    return next(p for p in unreal.ObjectIterator(unreal.PlayerController) if p.get_world() and p.get_controlled_pawn())


def command(text):
    unreal.SystemLibrary.execute_console_command(player(), text)


def walkable(place):
    return unreal.NavigationSystemV1.project_point_to_navigation(player(), place, None, None, unreal.Vector(20, 20, 300)) is not None


def look_at(place, width):
    pawn = player().get_controlled_pawn()
    pawn.set_actor_location(spot(*place), False, False)
    pawn.get_component_by_class(unreal.CameraComponent).set_ortho_width(width * 100)


def begin():
    found = units()
    for number, start in enumerate(STARTS, 1):
        near = [u for u in found if flat(u.get_actor_location(), spot(*start)) < 6]
        say(len(near) == 2, f"side {number} begins with {len(near)} units on its start")
        if number == 1:
            s["walker"] = min(near, key=lambda u: flat(u.get_actor_location(), spot(*start)))
    trunks = MAP["blocked"]
    free = sum(walkable(unreal.Vector(*t)) for t in trunks)
    say(not free, f"{free} of {len(trunks)} trunks can be walked through")
    # Straight over a cliff would be 8 m; by a ramp it is far more. 0: one end is in a wood.
    ways = [w for w in (length(spot(*foot), spot(*top)) for foot, top in MAP["cliffs"]) if w]
    say(len(ways) > 6 and min(ways) > 16, f"{len(ways)} ways from one side of a cliff to the other, the shortest {min(ways):.0f} m")
    goal = unreal.NavigationSystemV1.project_point_to_navigation(player(), spot(*STARTS[1]), None, None, unreal.Vector(300, 300, 1000))
    s["began"] = s["n"]
    s["walker"].get_controller().move_to_location(goal)
    print("MATCH way", f"{flat(s['walker'].get_actor_location(), goal):.0f} m as the crow flies")


def length(start, end):
    """Metres of the shortest way."""
    path = unreal.NavigationSystemV1.find_path_to_location_synchronously(player(), start, end)
    return path.get_path_length() / 100 if path and path.is_valid() and not path.is_partial() else 0


def way_past():
    """Metres from one side of the new building to the other."""
    r, u = BLOCK
    return length(spot(r - 12, u), spot(r + 12, u))


def block():
    """The Citadel goes up in the first base."""
    say(abs(way_past() - 24) < 1, f"{way_past():.0f} m across the open ground of the base")
    kind = unreal.load_class(None, "/Game/Warlords/Citadel/BP_Citadel.BP_Citadel_C")
    before = set(unreal.ObjectIterator(kind))
    look_at(BLOCK, 60)
    command("EnableCheats")
    command("summon /Game/Warlords/Citadel/BP_Citadel.BP_Citadel_C")  # comes just before the camera's pawn
    s["block"] = next(iter(set(unreal.ObjectIterator(kind)) - before), None)
    s["since"] = s["n"]

def frame_times():
    now = time.perf_counter()
    if "clock" in s:
        s["frames"].append((now - s["clock"]) * 1000)
    s["clock"] = now


def tick(_):
    s["n"] += 1
    n = s["n"]
    frame_times()
    if n == 150:
        begin()
    elif n == 400:
        s["before"] = sorted(s["frames"][-120:])
        block()
    elif "since" in s and "closed" not in s:
        if way_past() > 26 or n > s["since"] + 300:
            s["closed"] = n
            worst = max(s["frames"][-(n - s["since"] + 1):])
            say(way_past() > 26, f"{way_past():.0f} m around a new Citadel, {n - s['since']} frames after it came; "
                f"worst frame {worst:.0f} ms, before it {s['before'][60]:.0f} middle and {s['before'][-1]:.0f} worst")
            s["block"].destroy_actor()
    elif "closed" in s and s["shot"] < len(SHOTS) * 2 and n % 150 == 0:
        name, place, width = SHOTS[s["shot"] // 2]
        if s["shot"] % 2 == 0:
            look_at(place, width)
        else:
            command(f'HighResShot 1920x1080 filename="{OUT}/{name}.png"')
        s["shot"] += 1
    if "began" in s and "there" not in s:
        away = flat(s["walker"].get_actor_location(), spot(*STARTS[1]))
        if away < 5 or n > s["began"] + 20 * 150:
            s["there"] = n
            say(away < 5, f"a unit of side 1 is {away:.0f} m from the other start after {(n - s['began']) / 20:.0f} s")
    if "there" in s and s["shot"] == len(SHOTS) * 2 and n % 150 == 20:
        print("MATCH DONE")
        unreal.unregister_slate_post_tick_callback(handle)
        command("quit")


def safe_tick(dt):
    try:
        tick(dt)
    except Exception as err:
        print("MATCH FAIL", repr(err))
        unreal.unregister_slate_post_tick_callback(handle)
        unreal.SystemLibrary.execute_console_command(None, "quit")


handle = unreal.register_slate_post_tick_callback(safe_tick)
