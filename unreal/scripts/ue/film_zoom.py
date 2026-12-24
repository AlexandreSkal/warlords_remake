"""In a window-less -game run: zoom in and out like the mouse wheel does and
save every frame with the camera's place, for zoom_flicker.py (T163). Started
like capture_look.py, with LOOK_CHECK=film_zoom.py. LOOK_CVARS takes console
commands, comma separated; LOOK_STILL=1 films a camera at rest instead."""
import json
import math
import os

import unreal

OUT = os.environ["LOOK_OUT"]
START, FRAMES = 700, 110
s = {"n": 0, "rows": []}


def player():
    return next(p for p in unreal.ObjectIterator(unreal.PlayerController) if p.get_world() and p.get_controlled_pawn())


def camera():
    return player().get_controlled_pawn().get_component_by_class(unreal.CameraComponent)


def command(text):
    unreal.SystemLibrary.execute_console_command(player(), text)


def wheel(i):
    """One notch every fourth frame: out to the far end, a rest, then in."""
    if i % 4 == 0 and not os.environ.get("LOOK_STILL") and not 40 <= i < 52:
        now = player().get_editor_property("Camera Zoom")
        player().call_method("Do Camera Modify Zoom Command", ((0.15 if i < 40 else -0.15) * now,))


def tick(_):
    s["n"] += 1
    i = s["n"] - START
    try:
        if s["n"] == 200:
            for text in filter(None, os.environ.get("LOOK_CVARS", "").split(",")):
                command(text)
        elif 0 <= i < FRAMES:
            at, turn = camera().get_world_location(), camera().get_world_rotation()
            s["rows"].append({"at": [at.x, at.y, at.z], "pitch": turn.pitch, "yaw": turn.yaw, "fov": camera().get_editor_property("field_of_view"),
                              "ground": player().get_controlled_pawn().get_actor_location().z})
            wheel(i)
            command(f'shot filename="{OUT}/zoom_{i:03d}.png"')
        elif i == FRAMES + 10:
            json.dump(s["rows"], open(OUT + "/camera.json", "w"))
            print("LOOK DONE")
            command("quit")
    except Exception as err:
        print("LOOK FAILED", repr(err))
        unreal.unregister_slate_post_tick_callback(handle)
        unreal.SystemLibrary.execute_console_command(None, "quit")


handle = unreal.register_slate_post_tick_callback(tick)
