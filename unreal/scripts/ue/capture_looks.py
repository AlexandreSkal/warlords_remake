"""Take the same picture in every look of unreal/looks/looks.json, in one
-game run (T200):  LOOK_CHECK=capture_looks.py scripts/capture_look.sh <dir>
Half of the units turn to the right, as in the concept pictures. LOOK_VIEWS:
"name right up width;..." as in capture_look.py; LOOK_ONLY: "0 2" for some.
Prints the frame time of each look in the first view, and checks the key L
(made for a file of two looks)."""
import math
import os
import time

import unreal

OUT = os.environ["LOOK_OUT"]
VIEWS = [v.split() for v in os.environ.get("LOOK_VIEWS", "near 2 -3 1500;default 0 0 4000").split(";")]
ONLY = [int(x) for x in os.environ.get("LOOK_ONLY", "0 1 2").split()]
SETTLE, FRAMES = 45, 60


def rig():
    return next((c for c in unreal.ObjectIterator(unreal.RTSCameraComponent)
                 if c.get_owner() and c.get_world() and isinstance(c.get_owner(), unreal.Pawn) and c.get_owner().get_controller()), None)


def run():
    for _ in range(90):
        yield
    while rig() is None:
        yield
    pawn = rig().get_owner()

    def command(text):
        unreal.SystemLibrary.execute_console_command(pawn.get_world(), text)

    command("r.ScreenPercentage 100")
    units = [a for a in unreal.GameplayStatics.get_all_actors_of_class(pawn, unreal.Character) if a != pawn]
    for i, a in enumerate(units):
        if i % 4 < 2:
            a.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=225 if i % 2 else 260), True)
    for view, (name, right, up, width) in enumerate(VIEWS):
        a = math.radians(135)
        z = pawn.get_actor_location().z
        pawn.set_actor_location(unreal.Vector(100 * (float(up) * math.cos(a) - float(right) * math.sin(a)),
                                              100 * (float(up) * math.sin(a) + float(right) * math.cos(a)), z), False, False)
        pawn.get_component_by_class(unreal.CameraComponent).set_ortho_width(float(width))
        for _ in range(240 if view == 0 else 90):  # grass grows in over some frames
            yield
        for look in ONLY:
            command(f"warlords.Look {look}")
            for _ in range(SETTLE):
                yield
            if view == 0:
                start = time.perf_counter()
                for _ in range(FRAMES):
                    yield
                print(f"LOOK {look}: {(time.perf_counter() - start) / FRAMES * 1000:.1f} ms per frame")
            command(f'HighResShot 1920x1080 filename="{OUT}/{name}-{look}.png"')
            for _ in range(8):
                yield
    # The key goes through all looks and comes back to the level's own light.
    sun = unreal.GameplayStatics.get_actor_of_class(pawn, unreal.DirectionalLight)
    command("warlords.Look 0")
    yield
    home, seen = sun.get_actor_rotation().pitch, []
    for _ in range(3):
        unreal.RTSBenchmark.press_key(rig().get_owner().get_controller(), "L")
        for _ in range(5):
            yield
        seen.append(round(sun.get_actor_rotation().pitch, 1))
    ok = seen[0] != round(home, 1) and seen[1] != seen[0] and seen[2] == round(home, 1)
    print(f"LOOK {'ok' if ok else 'FAILED'}: key L, sun {home:.1f} -> {seen}")
    print("LOOK DONE" if ok else "LOOK STOPPED")
    command("quit")


steps = run()


def tick(_):
    try:
        next(steps)
    except StopIteration:
        unreal.unregister_slate_post_tick_callback(handle)
    except Exception as err:
        print("LOOK FAILED", repr(err))
        unreal.unregister_slate_post_tick_callback(handle)
        unreal.SystemLibrary.execute_console_command(None, "quit")


handle = unreal.register_slate_post_tick_callback(tick)
