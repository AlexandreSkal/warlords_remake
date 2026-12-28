"""In a window-less -game run of L_TerrainLook: play a scene of warlords.Effect
and save its frames (T280). Started by scripts/film_effects.sh."""
import math
import os

import unreal

OUT = os.environ["LOOK_OUT"]
SCENE, FRAMES = os.environ["FX_SCENE"], int(os.environ.get("FX_FRAMES", "150"))
WIDTH = float(os.environ.get("FX_WIDTH", "1500"))  # cm across the picture
X, Y = (float(v) for v in os.environ.get("FX_AT", "0 0").split())
AWAY_X, AWAY_Y = (float(v) for v in os.environ.get("FX_LOOK", "0 0").split())  # cm from the scene to where the camera looks
s = {"n": 0}


def player():
    return next((p for p in unreal.ObjectIterator(unreal.PlayerController) if p.get_world() and p.get_controlled_pawn()), None)


def command(text):
    unreal.SystemLibrary.execute_console_command(player(), text)


def aim():
    pawn = player().get_controlled_pawn()
    pawn.set_actor_location(unreal.Vector(X + AWAY_X, Y + AWAY_Y, pawn.get_actor_location().z), False, False)
    pawn.get_component_by_class(unreal.CameraComponent).set_ortho_width(WIDTH)


def clear():
    """The units that stand on the map would walk into the picture."""
    for c in [c for c in unreal.ObjectIterator(unreal.Character) if c.get_world() and not c.get_name().startswith("Default__")
              and isinstance(c.get_controller(), unreal.AIController)]:
        c.destroy_actor()


def tick(_):
    s["n"] += 1
    n = s["n"]
    try:
        if n == 90:
            clear()
            aim()
            for text in filter(None, os.environ.get("LOOK_CVARS", "").split(",")):
                command(text)
        elif n == 420:
            command(f"warlords.Effect {SCENE} {X} {Y}")
        elif 440 <= n < 440 + FRAMES:
            command(f'shot filename="{OUT}/{SCENE}_{n - 440:03d}.png"')
        elif n == 450 + FRAMES:
            print("LOOK DONE")
            command("quit")
    except Exception as err:
        print("LOOK FAILED", repr(err))
        unreal.unregister_slate_post_tick_callback(handle)
        unreal.SystemLibrary.execute_console_command(None, "quit")


handle = unreal.register_slate_post_tick_callback(tick)
