"""In a window-less -game run: press the test keys and look (T180). Started like
capture_look.py, with LOOK_CHECK=check_test_keys.py. 1 for three selected
units, a move order, then 2 for everybody; checks who acts, when they get up
and that they can walk again. Pictures of each moment."""
import math
import os

import unreal

OUT = os.environ["LOOK_OUT"]
NAME = os.environ.get("LOOK_UNITS", "DwarfRunner/BP_DwarfRunnerUnit")
CLASS = unreal.load_class(None, f"/Game/Warlords/{NAME}.{NAME.split('/')[1]}_C")
s = {"n": 0, "seen": set()}


def units():
    found = [c for c in unreal.ObjectIterator(unreal.Character)
             if c.get_world() and c.get_class() == CLASS and not c.get_name().startswith("Default__")]
    return sorted(found, key=lambda u: u.get_name())


def player():
    return unreal.GameplayStatics.get_player_controller(units()[0], 0)


def command(text):
    unreal.SystemLibrary.execute_console_command(player(), text)


def check(ok, text):
    print(f"LOOK {'ok  ' if ok else 'FAIL'} {text}")


def playing(unit):
    clip = unit.get_component_by_class(unreal.RTSUnitClips).get_editor_property("action")
    return clip.get_name().rsplit("_", 1)[-1] if clip else None


def expect(text, wanted, some=None):
    has = [playing(u) for u in some or units()]
    check(all(h == wanted for h in has), f"{text}: {has.count(wanted)} of {len(has)} play {wanted}")


def select(some):
    player().call_method("Drag Select Result", (some,))


def press(name):
    unreal.RTSBenchmark.press_key(player(), name)


def look(width=900):
    all_ = [u.get_actor_location() for u in units()]
    pawn = player().get_controlled_pawn()
    pawn.set_actor_location(unreal.Vector(sum(p.x for p in all_) / len(all_), sum(p.y for p in all_) / len(all_),
                                          pawn.get_actor_location().z), False, False)
    pawn.get_component_by_class(unreal.CameraComponent).set_ortho_width(width)


def shot(name):
    command(f'HighResShot 1280x720 filename="{OUT}/{name}.png"')


def go(some, metres):
    s["from"] = {u: u.get_actor_location() for u in some}
    for u in some:
        p = u.get_actor_location()
        u.get_controller().move_to_location(unreal.NavigationSystemV1.project_point_to_navigation(
            u, unreal.Vector(p.x + metres * 100, p.y, p.z), None, None, unreal.Vector(300, 300, 1000)))


def went(text, some):
    far = [math.hypot(u.get_actor_location().x - p.x, u.get_actor_location().y - p.y) for u, p in s["from"].items() if u in some]
    check(min(far) > min(200, some[0].get_editor_property("character_movement").get_editor_property("max_walk_speed")), f"{text}: at least {min(far):.0f} cm")


# 30 frames a second. Death 1.1 s, 2 s on the ground, GetUp 1.7 s, and up to 0.4 s until each starts.
plan = {
    100: look,
    130: lambda: (shot("0_idle"), select(units()[:3])),
    140: lambda: press("One"),
    160: lambda: (expect("selected attack", "Attack", units()[:3]), expect("the others stand", None, units()[3:]), shot("1_attack")),
    200: lambda: expect("still attacking", "Attack", units()[:3]),
    202: lambda: go(units()[:3], 5),
    240: lambda: (expect("a move ends the attack", None), went("they walked", units()[:3]), shot("2_moved")),
    270: lambda: (select([]), press("One")),
    290: lambda: (expect("none selected: all attack", "Attack"), press("Two")),
    303: lambda: shot("3_dying"),
    340: lambda: (expect("all dead", "Death"), shot("4_dead"), press("One"), go(units(), 5)),
    375: lambda: (expect("dead, whatever is pressed", "Death"), check(
        max(math.hypot(u.get_actor_location().x - p.x, u.get_actor_location().y - p.y) for u, p in s["from"].items()) < 1, "nobody moved")),
    400: lambda: (expect("two seconds later", "GetUp" if units()[0].get_component_by_class(unreal.RTSUnitClips).get_editor_property("get_up") else None), shot("5_getting_up")),
    411: lambda: shot("6_getting_up"),
    460: lambda: (expect("stand again", None), shot("7_idle")),
    469: lambda: check(max(math.hypot(u.get_actor_location().x - p.x, u.get_actor_location().y - p.y) for u, p in s["from"].items()) < 30,
                       "an order given to the dead is lost"),
    470: lambda: go(units(), -5),
    520: lambda: (went("they walk again", units()), look(), shot("8_run")),
    525: lambda: press("Nine"),
    545: lambda: (check(rig().get_preset() == 0, "9 picks camera 32"), press("Zero")),
    565: lambda: check(rig().get_preset() == 1, "0 picks camera 38"),
}


def rig():
    return player().get_controlled_pawn().get_component_by_class(unreal.RTSCameraComponent)


def tick(_):
    global plan
    s["n"] += 1
    try:
        if s["n"] == 90:  # the times above are the Runner's; longer clips move what comes after them
            clips = units()[0].get_component_by_class(unreal.RTSUnitClips)
            late = {c: max(round(30 * (clips.get_editor_property(c).get_play_length() - was)), 0)
                    for c, was in (("death", 1.1), ("get_up", 1.7)) if clips.get_editor_property(c)}
            die, rise = late["death"], late.get("get_up", 0)
            plan = {n + (die if n >= 400 else 0) + (rise if n >= 411 else 0): do for n, do in plan.items()}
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
