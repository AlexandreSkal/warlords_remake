"""In a window-less -game run of a match map (T257): both sides stand on their
starts, a way leads from one to the other, a building that comes during the
match closes the ground under it, and pictures. Started by play_match.sh --check."""
import json
import math
import os
import time

import unreal

OUT = os.environ["MATCH_OUT"]
MAP = json.load(open(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "SourceArt", os.environ["MATCH_DATA"], "scatter.json")))
STARTS = MAP["starts"]
WEST = "cliffs" not in MAP  # L_Westeros has other places
LANDS = MAP.get("lands")  # L_Terrains: a picture of each
BLOCK = tuple(MAP["open"]) if LANDS else (-50, -8) if WEST else (-50, -30)  # open ground in the first base
# name, place (right, up), metres across the view
SHOTS = [("start-1", STARTS[0], 60), ("start-2", STARTS[1], 60), *([(name.lower(), place, 60) for name, place in LANDS.items()] if LANDS else [("middle", (0, 0), 60), ("snow", (0, 76), 60), ("south", (30, -42), 60)] if WEST else [("hill", (0, 0), 60), ("hollow", (-4, 57), 60)]), ("whole", (0, 0), 330 if LANDS else 230)]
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
    trunks = MAP["blocked"]
    free = sum(way_onto(unreal.Vector(*t[:3])) for t in trunks)
    say(not free, f"{free} of {len(trunks)} trunks can be walked through")
    fair()
    if not WEST:
        cliffs()
    straight, way = flat(spot(*STARTS[0]), spot(*STARTS[1])), length(spot(*STARTS[0]), spot(*STARTS[1]))
    say(straight <= way < 1.5 * straight, f"{way:.0f} m from one start to the other, {straight:.0f} m as the crow flies")


def way_onto(place):
    """The flat top of a post that shuts a wood is nav mesh too, but nobody gets up there."""
    at = unreal.NavigationSystemV1.project_point_to_navigation(player(), place, None, None, unreal.Vector(20, 20, 300))
    return at is not None and length(spot(*STARTS[0]), at) > 0


def fair():
    """Each mine is as far from its start as its twin from the other."""
    half, worst = len(MAP["mines"]) // 2, 1
    for (kind, level, one), (_, _, two) in zip(MAP["mines"][:half], MAP["mines"][half:]):
        ways = [to_mine(place) for place in (one, two)]
        worst = max(worst, max(ways) / min(ways))
        if max(ways) > 999 or max(ways) / min(ways) > 1.25:
            say(False, f"the {kind.lower()} mine {level} at {one} and its twin are {ways[0]:.0f} and {ways[1]:.0f} m away")
    say(worst <= 1.25, f"the {half} pairs of mines are as far for both sides, at worst {worst:.2f} times")


def to_mine(place):
    """Metres of the shortest way from a start to the open ground round a mine."""
    r, u = place
    round_it = [spot(r + 6.5 * math.cos(k * math.pi / 4), u + 6.5 * math.sin(k * math.pi / 4)) for k in range(8)]
    # the ground lies at different heights
    round_it = [at for p in round_it if (at := unreal.NavigationSystemV1.project_point_to_navigation(player(), p, None, None, unreal.Vector(100, 100, 1500)))]
    return min([way for start in STARTS for at in round_it if (way := length(spot(*start), at))] or [9999])


def cliffs():
    # Straight over a cliff would be 8 m; by a ramp it is far more. 0: one end is in a wood.
    ways = [w for w in (length(spot(*foot), spot(*top)) for foot, top in MAP["cliffs"]) if w]
    say(len(ways) > 6 and min(ways) > 16, f"{len(ways)} ways from one side of a cliff to the other, the shortest {min(ways):.0f} m")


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
    if s["shot"] == len(SHOTS) * 2 and n % 150 == 20:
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
