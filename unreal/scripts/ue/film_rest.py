"""In a window-less -game run: go and stop over the map, as the owner does with
WASD, and save every frame of the rests, for rest_blinks.py (T235). Started
like capture_look.py, with LOOK_CHECK=film_rest.py.
LOOK_RESTS="right up width;..." are the places; before each rest the camera
comes 12 m from below. LOOK_REST is how many frames it rests (150).
LOOK_CVARS takes console commands, comma separated; LOOK_SUN="property:value,..."
changes the sun."""
import math
import os

import unreal

OUT = os.environ["LOOK_OUT"]
PLACES = [tuple(float(x) for x in p.split()) for p in os.environ.get(
    "LOOK_RESTS", "-45 40 5000;-46 -40 5000;-20 20 4000;54 -42 5000").split(";")]
GO, REST = 40, int(os.environ.get("LOOK_REST", "150"))
s = {"n": 0}


def player():
    return next(p for p in unreal.ObjectIterator(unreal.PlayerController) if p.get_world() and p.get_controlled_pawn())


def command(text):
    unreal.SystemLibrary.execute_console_command(player(), text)


def place(right, up, width):
    a, pawn = math.radians(135), player().get_controlled_pawn()
    pawn.set_actor_location(unreal.Vector(100 * (up * math.cos(a) - right * math.sin(a)), 100 * (up * math.sin(a) + right * math.cos(a)),
                                          pawn.get_actor_location().z), False, False)
    pawn.get_component_by_class(unreal.CameraComponent).set_ortho_width(width)


def tick(_):
    s["n"] += 1
    try:
        if s["n"] == 150:
            for text in filter(None, os.environ.get("LOOK_CVARS", "").split(",")):
                command(text)
            sun = next(c for c in unreal.ObjectIterator(unreal.DirectionalLightComponent) if c.get_world() and c.get_world() == player().get_world())
            for pair in filter(None, os.environ.get("LOOK_SUN", "").split(",")):
                name, value = pair.split(":")
                sun.set_editor_property(name, type(sun.get_editor_property(name))(float(value)))
            print("LOOK sun", {n: sun.get_editor_property(n) for n in (
                "dynamic_shadow_distance_movable_light", "dynamic_shadow_cascades", "cascade_distribution_exponent",
                "cascade_transition_fraction", "shadow_sharpen", "shadow_bias", "shadow_slope_bias")})
        if s["n"] < 400:
            if s["n"] == 200:
                place(PLACES[0][0], PLACES[0][1] - 12, PLACES[0][2])
            return
        at, frame = divmod(s["n"] - 400, GO + REST)
        if at == len(PLACES):
            print("LOOK DONE")
            command("quit")
        if at >= len(PLACES):
            return
        right, up, width = PLACES[at]
        if frame == GO:
            eye = player().player_camera_manager.get_camera_location()
            print(f"LOOK place {at}: camera {(eye - player().get_controlled_pawn().get_actor_location()).length() / 100:.0f} m away")
        if frame <= GO:
            place(right, up - 12 * (1 - frame / GO), width)
        else:
            command(f'shot filename="{OUT}/p{at}_{frame - GO:03d}_.png"')
    except Exception as err:
        print("LOOK FAILED", repr(err))
        unreal.unregister_slate_post_tick_callback(handle)
        unreal.SystemLibrary.execute_console_command(None, "quit")


handle = unreal.register_slate_post_tick_callback(tick)
