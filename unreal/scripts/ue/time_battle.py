"""In a window-less -game run: time a battle of the real match (T260).
Started by time_battle.sh. LOOK_SIDE is how many units each of the two sides
gets from warlords.Battle (hero, Runelord, catapult, then rows of Infantry and
Crossbows). The engine's CSV profiler records every frame; the frame numbers
printed here say which rows are the empty map, the meeting and the fight, and a last
part in which the engine ticks no unit any more (see still()). With LOOK_MARCH
"dx dy" the armies do not fight: both walk that far from the place, side by
side, and the part is called march."""
import os
import time

import unreal

SIDE = int(os.environ.get("LOOK_SIDE", "100"))
PLACE = os.environ.get("LOOK_PLACE", "990 -7210")
WIDTH = float(os.environ.get("LOOK_WIDTH", "6000"))
MARCH = os.environ.get("LOOK_MARCH", "")
s = {"n": 0, "csv": 0}


def world():
    """Any actor of the running game: the calls below only need its world."""
    for pawn in unreal.ObjectIterator(unreal.Pawn):
        if pawn.get_world() and not pawn.get_name().startswith("Default__"):
            return pawn
    return None


def command(text):
    unreal.SystemLibrary.execute_console_command(unreal.GameplayStatics.get_player_controller(world(), 0), text)


def units():
    return [c for c in unreal.ObjectIterator(unreal.Character)
            if c.get_world() and not c.get_name().startswith("Default__") and isinstance(c.get_controller(), unreal.AIController)]


def settings():
    for text in filter(None, os.environ.get("LOOK_CVARS", "").split(",")):
        command(text)


def battle():
    s["before"] = len(units())
    command(f"warlords.Battle {SIDE} {PLACE} {os.environ.get('LOOK_SHOOTER', '')}".strip())


def march():
    x, y = (float(a) + float(b) for a, b in zip(PLACE.split(), MARCH.split()))
    command(f"warlords.March {x} {y}")


def look():
    command("War.Hud look dwarf-hero")
    pawn = unreal.GameplayStatics.get_player_controller(world(), 0).get_controlled_pawn()
    pawn.get_component_by_class(unreal.CameraComponent).set_ortho_width(WIDTH)


def mark(label):
    """Frames since the CSV began, so the rows of a part can be found."""
    alive = len(units()) - s.get("before", len(units()))
    moving = sum(u.get_velocity().length() > 30 for u in units())
    print(f"LOOK mark {label} row {s['n'] - s['csv']} units {alive} moving {moving} wall {time.perf_counter():.3f}")


def still():
    """What is left when the engine no longer visits each unit: no unit, movement
    component or controller ticks. Units stand; the rules and the drawing go on."""
    for unit in units():
        for actor in (unit, unit.get_controller()):
            actor.set_actor_tick_enabled(False)
            for part in actor.get_components_by_class(unreal.ActorComponent):
                part.set_component_tick_enabled(False)


def start():
    s["csv"] = s["n"]
    command("CsvProfile Start")


plan = {
    150: settings,
    200: start,
    201: lambda: mark("empty"),
    320: lambda: mark("empty-end"),
    321: battle,
    325: look,
    340: lambda: mark("meet"),
    520: lambda: mark("meet-end"),
    521: lambda: mark("fight"),
    820: lambda: mark("fight-end"),
    821: still,
    830: lambda: mark("still"),
    950: lambda: mark("still-end"),
    951: lambda: command("CsvProfile Stop"),
}


if MARCH:
    plan.update({322: march, 340: lambda: mark("march"), 520: lambda: None, 521: lambda: None, 820: lambda: mark("march-end")})


def tick(_):
    s["n"] += 1
    try:
        if s["n"] in plan:
            plan[s["n"]]()
        elif s["n"] == max(plan) + 40:
            print("LOOK DONE")
            command("quit")
    except Exception as err:
        print("LOOK FAILED", repr(err))
        unreal.unregister_slate_post_tick_callback(handle)
        unreal.SystemLibrary.execute_console_command(None, "quit")


handle = unreal.register_slate_post_tick_callback(tick)
