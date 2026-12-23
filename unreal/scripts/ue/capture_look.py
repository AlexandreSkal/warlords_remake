"""Take the terrain look pictures inside a window-less -game run (T146).
Started by scripts/capture_look.sh. LOOK_SHOTS: "name right up zoom turn;..."
(metres on the home screen, ground width in cm); LOOK_FILM=1 also writes
frames of the first view for a wind video."""
import math
import os
import time

import unreal

OUT = os.environ["LOOK_OUT"]
FILM = int(os.environ.get("LOOK_FILM", "0"))
shots = [s.split() for s in os.environ["LOOK_SHOTS"].split(";") if s.strip()]
s = {"n": 0, "i": -1, "film": 0, "next": 90}


def rig():
    return next((c for c in unreal.ObjectIterator(unreal.RTSCameraComponent)
                 if c.get_owner() and c.get_world() and isinstance(c.get_owner(), unreal.Pawn)
                 and c.get_owner().get_controller()), None)


def command(text):
    unreal.SystemLibrary.execute_console_command(rig().get_world(), text)


def aim(right, up, width, turn):
    r = rig()
    pawn = r.get_owner()
    a = math.radians(135)
    at = pawn.get_actor_location()
    pawn.set_actor_location(unreal.Vector(100 * (up * math.cos(a) - right * math.sin(a)),
                                          100 * (up * math.sin(a) + right * math.cos(a)), at.z), False, False)
    pawn.get_component_by_class(unreal.CameraComponent).set_ortho_width(width)
    r.reset_turn()
    for _ in range(turn):
        r.turn(1)


def measure():
    """Mean frame time over 120 frames of the first view, no pictures taken."""
    if s["i"] != 0 or s["film"]:
        return
    left = s["next"] - s["n"]
    if left == 130:
        s["clock"] = time.perf_counter()
    elif left == 10:
        ms = (time.perf_counter() - s["clock"]) / 120 * 1000
        print(f"LOOK {shots[0][0]}: {ms:.1f} ms per frame at 1920x1080")


def tick(_):
    s["n"] += 1
    measure()
    if s["n"] < s["next"]:
        return
    if rig() is None:
        s["next"] = s["n"] + 60
        if s["n"] > 6000:
            print("LOOK FAILED no pawn")
            unreal.SystemLibrary.quit_game(None, None, unreal.QuitPreference.QUIT, True)
        return
    if s["i"] == -1:
        command("r.ScreenPercentage 100")
        for extra in filter(None, os.environ.get("LOOK_CVARS", "").split(",")):
            command(extra)
    elif not s.get("shot"):
        name = shots[s["i"]][0]
        command(f'HighResShot 1920x1080 filename="{OUT}/{name}.png"')
        s["shot"], s["next"] = True, s["n"] + 8
        return
    if s["i"] == 0 and s["film"] < FILM:
        command(f'HighResShot 1280x720 filename="{OUT}/film_{s["film"]:04d}.png"')
        s["film"] += 1
        s["next"] = s["n"] + 2
        return
    s["i"] += 1
    s["shot"] = False
    if s["i"] >= len(shots):
        print("LOOK DONE")
        unreal.unregister_slate_post_tick_callback(handle)
        command("quit")
        return
    _, right, up, width, turn = shots[s["i"]]
    aim(float(right), float(up), float(width), int(turn))
    s["next"] = s["n"] + (300 if s["i"] == 0 else 150)  # grass grows in over some frames


handle = unreal.register_slate_post_tick_callback(tick)
