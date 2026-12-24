"""In a window-less -game run: what 200 dead on the ground cost (T290).
  LOOK_CHECK=time_bodies.py scripts/capture_look.sh <out-dir>
The same place empty, with the dead of warlords.Effect field, and empty again
when they have gone. Prints the middle frame of each part in milliseconds, from
the clock of the machine; the three share one run, so that what else the
machine does is about the same for all."""
import os
import statistics
import time

import unreal

PLACE = os.environ.get("FX_AT", "-900 -500")
parts = {"empty": (4, 14), "dead": (22, 40), "gone": (54, 64)}  # seconds of the game
seen = {name: [] for name in parts}
s = {"n": 0, "last": 0.0, "begun": None, "bodies": {}}


def player():
    return next((p for p in unreal.ObjectIterator(unreal.PlayerController) if p.get_world() and p.get_controlled_pawn()), None)


def command(text):
    unreal.SystemLibrary.execute_console_command(player(), text)


def count():
    return sum(1 for c in unreal.ObjectIterator(unreal.Character) if unreal.SystemLibrary.is_valid(c) and c.get_world() and not c.get_name().startswith("Default__"))


def tick(_):
    s["n"] += 1
    try:
        if s["n"] < 200:
            return
        now, game = time.perf_counter(), unreal.GameplayStatics.get_time_seconds(player())
        if s["begun"] is None:
            s["begun"] = game
            pawn = player().get_controlled_pawn()
            x, y = (float(v) for v in PLACE.split())
            pawn.set_actor_location(unreal.Vector(x, y, pawn.get_actor_location().z), False, False)
            pawn.get_component_by_class(unreal.CameraComponent).set_ortho_width(4000)
        at = game - s["begun"]
        if at > 15 and "field" not in s:
            s["field"] = True
            command(f"warlords.Effect field {PLACE}")
        for name, (first, last) in parts.items():
            if first < at < last:
                seen[name].append((now - s["last"]) * 1000)
                if name not in s["bodies"]:
                    s["bodies"][name] = count()
        s["last"] = now
        if at > 65:
            for name, frames in seen.items():
                print(f"LOOK {name}: {statistics.median(frames):.2f} ms a frame, {len(frames)} frames, {s['bodies'][name]} figures")
            print("LOOK DONE")
            command("quit")
            unreal.unregister_slate_post_tick_callback(handle)
    except Exception as err:
        print("LOOK FAILED", repr(err))
        unreal.unregister_slate_post_tick_callback(handle)
        unreal.SystemLibrary.execute_console_command(None, "quit")


handle = unreal.register_slate_post_tick_callback(tick)
