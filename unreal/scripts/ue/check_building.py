"""In a window-less -game run: the Citadel in the game camera (T199).
Started like capture_look.py, with LOOK_CHECK=check_building.py.
  LOOK_PART=walk    a unit in front is sent behind it and must go round
  LOOK_PART=stages  one picture for each number of BUILD_AT (share of the work)
  LOOK_PART=film    LOOK_FILM frames, 15 per second, of the whole work"""
import math
import os

import unreal

OUT, PART = os.environ["LOOK_OUT"], os.environ.get("LOOK_PART", "walk")
FILM = int(os.environ.get("LOOK_FILM", "0") or 0)
AT = [float(x) for x in os.environ.get("BUILD_AT", "0.15 0.35 0.6 0.85 1").split()]
RIGHT, UP, WIDTH = (float(x) for x in os.environ.get("BUILD_VIEW", "1 18 4300").split())
s = {"n": 0, "i": 0, "near": 1e9, "off": 0.0}


def spot(right, up):
    a = math.radians(135)
    return unreal.Vector(100 * (up * math.cos(a) - right * math.sin(a)), 100 * (up * math.sin(a) + right * math.cos(a)), 0)


def flat(a, b):
    return math.hypot(a.x - b.x, a.y - b.y) / 100


def in_play(kind):
    return [c for c in unreal.ObjectIterator(kind) if c.get_world() and not c.get_name().startswith("Default__")]


def command(text):
    unreal.SystemLibrary.execute_console_command(s["house"], text)


def picture(name, size="1920x1080"):
    command(f'HighResShot {size} filename="{OUT}/{name}.png"')


def start():
    s["house"] = next(h for h in in_play(unreal.RTSBuilding) if h.get_editor_property("smoke_puffs"))
    rig = next(c for c in in_play(unreal.RTSCameraComponent) if c.get_owner().get_controller())
    pawn, to = rig.get_owner(), spot(RIGHT, UP)
    to.z = pawn.get_actor_location().z
    pawn.set_actor_location(to, False, False)
    pawn.get_component_by_class(unreal.CameraComponent).set_ortho_width(WIDTH)
    command("r.ScreenPercentage 100")
    if PART != "walk":  # the units come to the door, into the picture
        for i, u in enumerate(armies()):
            u.get_controller().move_to_location(spot(RIGHT + (i % 10 - 4.5) * 1.5, 11 - i // 10 * 1.5), 30)


def armies():
    return [u for u in in_play(unreal.Character) if isinstance(u.get_controller(), unreal.AIController)]


def walk(n):
    here = s["house"].get_actor_location()
    if n == 0:
        s["unit"] = u = min(armies(), key=lambda x: flat(x.get_actor_location(), here))
        s["goal"] = unreal.NavigationSystemV1.project_point_to_navigation(u, spot(1, 36), None, None, unreal.Vector(300, 300, 1000))
        print("LOOK order", u.get_controller().move_to_location(s["goal"], 50), f"{flat(u.get_actor_location(), s['goal']):.0f} m")
    at = s["unit"].get_actor_location()
    s["near"], s["off"] = min(s["near"], flat(at, here)), max(s["off"], abs((at.x - here.x) + (at.y - here.y)) / 141)
    if n < 1100:
        return False
    left = flat(at, s["goal"])
    good = left < 2 and s["near"] > 4
    print(f"LOOK {'ok  ' if good else 'FAIL'} unit ends {left:.1f} m from the goal; nearest to the middle of the Citadel {s['near']:.1f} m, {s['off']:.1f} m to the side")
    return True


def stages(n):
    if n % 60 == 0:
        if n // 60 == len(AT):
            return True
        s["house"].set_progress(AT[n // 60])
    elif n % 60 == 45:
        picture(f"stage-{round(AT[n // 60] * 100):03d}")
    return False


def film(n):
    if n == 0:
        s["house"].set_editor_property("build_seconds", max(1, (FILM - 45) / 15) if FILM > 45 else 1)  # 3 s of the finished house
        s["house"].set_progress(1)
        s["house"].toggle_building()  # what key 3 does
    if n % 2 == 0:
        if n // 2 >= FILM:
            done = s["house"].get_editor_property("progress")
            print(f"LOOK {'ok  ' if done >= 1 else 'FAIL'} the work ends at {done:.2f}")
            return True
        picture(f"film_{n // 2:04d}", "1280x720")
    return False


def tick(_):
    s["n"] += 1
    try:
        if s["n"] == 200:
            start()
        first = 220 if PART == "walk" else 700  # grass takes its time to grow
        if s["n"] < first or not {"walk": walk, "stages": stages, "film": film}[PART](s["n"] - first):
            return
        print("LOOK DONE")
    except Exception as err:
        print("LOOK FAILED", repr(err))
    unreal.unregister_slate_post_tick_callback(handle)
    unreal.SystemLibrary.execute_console_command(None, "quit")


handle = unreal.register_slate_post_tick_callback(tick)
