"""In a window-less -game run: time every kind of place as the player sees it,
still and with the camera moving (T235). Started like capture_look.py, with
LOOK_CHECK=time_views.py. LOOK_RES=3840x2160 is the owner's screen; the engine
draws fewer pixels and enlarges them, as in the editor, unless LOOK_CVARS says
r.ScreenPercentage. LOOK_VIEWS="forest,base" times only those. Times are worthless while another Unreal is open."""
import math
import os
import time

import unreal

# name: right, up (metres on the home screen), ground in view (cm)
ONLY = os.environ.get("LOOK_VIEWS")
VIEWS = {"base": (0, 0, 4000), "wide": (0, 0, 7000), "close": (0, 0, 1500), "forest": (-50, 54, 5000), "forest wide": (-45, 45, 7000),
         "right wood": (17, 42, 5000), "lake": (-46, -60, 6000), "desert": (54, -62, 5000), "snow": (54, 54, 5000)}
if ONLY:  # "forest,base"
    VIEWS = {name: VIEWS[name] for name in ONLY.split(",")}
SETTLE, STILL, MOVING = 60, 120, 120
s = {"n": 0, "times": [], "last": 0}


def player():
    return next(p for p in unreal.ObjectIterator(unreal.PlayerController) if p.get_world() and p.get_controlled_pawn())


def command(text):
    unreal.SystemLibrary.execute_console_command(player(), text)


def place(right, up, width):
    a, pawn = math.radians(135), player().get_controlled_pawn()
    pawn.set_actor_location(unreal.Vector(100 * (up * math.cos(a) - right * math.sin(a)), 100 * (up * math.sin(a) + right * math.cos(a)),
                                          pawn.get_actor_location().z), False, False)
    pawn.get_component_by_class(unreal.CameraComponent).set_ortho_width(width)


def report(times):
    times = sorted(times)
    return f"{sum(times) / len(times):5.1f} ms (95% under {times[int(0.95 * len(times))]:5.1f}, worst {times[-1]:5.1f})"


def tick(_):
    now, s["n"] = time.perf_counter(), s["n"] + 1
    took, s["last"] = (now - s["last"]) * 1000, now
    try:
        if s["n"] == 200:
            for text in filter(None, os.environ.get("LOOK_CVARS", "").split(",")):
                command(text)
        if s["n"] < 260:
            return
        view, frame = divmod(s["n"] - 260, SETTLE + STILL + MOVING)
        if view == len(VIEWS):
            print("LOOK DONE")
            command("quit")
        if view >= len(VIEWS):
            return
        name = list(VIEWS)[view]
        right, up, width = VIEWS[name]
        if frame == 0:
            place(right, up, width)
        if frame > SETTLE:
            s["times"].append(took)
        if frame == SETTLE + STILL:
            s["still"], s["times"] = report(s["times"]), []
        if frame >= SETTLE + STILL:  # 20 m down the screen
            place(right, up - 20 * (frame - SETTLE - STILL) / MOVING, width)
        if frame == SETTLE + STILL + MOVING - 1:
            print(f"LOOK {name:12s} still {s['still']}   moving {report(s['times'])}")
            s["times"] = []
    except Exception as err:
        print("LOOK FAILED", repr(err))
        unreal.unregister_slate_post_tick_callback(handle)
        unreal.SystemLibrary.execute_console_command(None, "quit")


handle = unreal.register_slate_post_tick_callback(tick)
