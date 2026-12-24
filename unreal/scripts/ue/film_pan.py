"""In a window-less -game run: move the camera over the map like the W key
does and save every frame with the camera's place, for zoom_flicker.py
(T178). Started like capture_look.py, with LOOK_CHECK=film_pan.py.
LOOK_PAN="right up width metres" is where the film starts, how much ground is
in view (cm) and how far up the screen it goes (negative is down).
LOOK_CVARS takes console commands, comma separated."""
import json
import math
import os

import unreal

OUT = os.environ["LOOK_OUT"]
RIGHT, UP, WIDTH, FAR = (float(x) for x in os.environ.get("LOOK_PAN", "-52 30 4500 40").split())
START, FRAMES, REST = 500, 60, 60  # the camera rests at the end, to compare with
s = {"n": 0, "rows": []}


def player():
    return next(p for p in unreal.ObjectIterator(unreal.PlayerController) if p.get_world() and p.get_controlled_pawn())


def camera():
    return player().get_controlled_pawn().get_component_by_class(unreal.CameraComponent)


def command(text):
    unreal.SystemLibrary.execute_console_command(player(), text)


def place(up):
    a, pawn = math.radians(135), player().get_controlled_pawn()
    pawn.set_actor_location(unreal.Vector(100 * (up * math.cos(a) - RIGHT * math.sin(a)), 100 * (up * math.sin(a) + RIGHT * math.cos(a)),
                                          pawn.get_actor_location().z), False, False)


def tick(_):
    s["n"] += 1
    i = s["n"] - START
    try:
        if s["n"] == 150:
            for text in filter(None, os.environ.get("LOOK_CVARS", "").split(",")):
                command(text)
            place(UP)
            camera().set_ortho_width(WIDTH)
        elif 0 <= i < FRAMES + REST:
            at, turn = camera().get_world_location(), camera().get_world_rotation()
            s["rows"].append({"at": [at.x, at.y, at.z], "pitch": turn.pitch, "yaw": turn.yaw, "fov": camera().get_editor_property("field_of_view"),
                              "ground": player().get_controlled_pawn().get_actor_location().z})
            place(UP + FAR * min(i / FRAMES, 1))
            command(f'shot filename="{OUT}/zoom_{i:03d}.png"')
        elif i == FRAMES + REST + 10:
            json.dump(s["rows"], open(OUT + "/camera.json", "w"))
            print("LOOK DONE")
            command("quit")
    except Exception as err:
        print("LOOK FAILED", repr(err))
        unreal.unregister_slate_post_tick_callback(handle)
        unreal.SystemLibrary.execute_console_command(None, "quit")


handle = unreal.register_slate_post_tick_callback(tick)
