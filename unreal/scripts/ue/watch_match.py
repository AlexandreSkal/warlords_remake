"""In a window-less -game run of L_Match?Watch (T257): the computer plays both
sides. Pictures of both bases and of the whole map on the way. The rules log
what happens; started by play_match.sh --watch."""
import json
import math
import os

import unreal

OUT = os.environ["MATCH_OUT"]
FRAMES = 20  # in one second of play, see play_match.sh
END = int(os.environ.get("MATCH_SECONDS", "900"))
STARTS = json.load(open(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "SourceArt/Match/scatter.json")))["starts"]
VIEWS = [("side-1", STARTS[0], 75), ("side-2", STARTS[1], 75), ("whole", (0, 0), 230)]
AT = [60, 180, 420, END - 20]  # seconds of play
s = {"n": 0, "since": 0}


def player():
    return next((p for p in unreal.ObjectIterator(unreal.PlayerController) if p.get_world() and p.get_controlled_pawn()), None)


def command(text):
    unreal.SystemLibrary.execute_console_command(player(), text)


def look_at(place, width):
    (right, up), a = place, math.radians(135)
    pawn = player().get_controlled_pawn()
    pawn.set_actor_location(unreal.Vector(100 * (up * math.cos(a) - right * math.sin(a)), 100 * (up * math.sin(a) + right * math.cos(a)), 0), False, False)
    pawn.get_component_by_class(unreal.CameraComponent).set_ortho_width(width * 100)


def tick(_):
    s["n"] += 1
    try:
        for at in AT:
            for i, (name, place, width) in enumerate(VIEWS):
                step = s["n"] - at * FRAMES - i * 80
                if step == 0:
                    look_at(place, width)
                elif step == 70:
                    command(f'HighResShot 1920x1080 filename="{OUT}/{at:04d}-{name}.png"')
        if s["n"] > END * FRAMES:
            print("MATCH DONE")
            unreal.unregister_slate_post_tick_callback(handle)
            command("quit")
    except Exception as err:
        print("MATCH FAIL", repr(err))
        unreal.unregister_slate_post_tick_callback(handle)
        unreal.SystemLibrary.execute_console_command(None, "quit")


handle = unreal.register_slate_post_tick_callback(tick)
