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


def grass_variant(spec):
    """Change the grass in memory, before it grows, to price it:
    still = no wind at all, moving = wind on every tuft, noshadow, none."""
    if not spec:
        return
    root = "/Game/Warlords/TerrainLook/"
    still, blade = unreal.load_asset(root + "M_GrassStill"), unreal.load_asset(root + "M_GrassBlade")
    for name in ("GT_Meadow", "GT_Tall", "GT_Dry", "GT_Reeds"):
        gt = unreal.load_asset(root + name)
        rows = [] if spec == "none" else list(gt.get_editor_property("grass_varieties"))
        for v in rows:
            if "grass_" not in v.get_editor_property("grass_mesh").get_name():
                continue
            if spec == "noshadow":
                v.set_editor_property("cast_dynamic_shadow", False)
            else:
                v.set_editor_property("override_materials", [still if spec == "still" else blade])
        gt.set_editor_property("grass_varieties", rows)
    print("LOOK variant", spec)


def army(count):
    """Fill the view with more units, half Dwarves and half Skeletons."""
    world = rig().get_owner()
    a = math.radians(135)
    kinds = [unreal.load_class(None, path) for path in (
        "/Game/Warlords/DwarfInfantry/BP_DwarfUnit.BP_DwarfUnit_C", "/Game/Warlords/Skeleton2/BP_SkeletonUnit.BP_SkeletonUnit_C")]
    wide, made = 26, 0
    for i in range(count):
        right, up = (i % wide - (wide - 1) / 2) * 1.35, 8 - (i // wide) * 1.35
        at = unreal.Vector(100 * (up * math.cos(a) - right * math.sin(a)), 100 * (up * math.sin(a) + right * math.cos(a)), 130)
        made += unreal.RTSBenchmark.spawn_unit(world, kinds[right > 0], at, 135)
    print(f"LOOK army: {made} more units")


SERIES = [""] + [x for x in os.environ.get("LOOK_SERIES", "").split("|") if x]
FRAMES, SETTLE = 200, 100


def measure():
    """Mean frame time of the first view as it is, then after each console
    command of LOOK_SERIES (they add up). Returns True while busy."""
    if s["i"] != 0 or s["film"] or s["n"] < s["next"] or s.get("priced"):
        return False
    step, frame = divmod(s.setdefault("m", 0), FRAMES + SETTLE)
    if step >= len(SERIES):
        s["priced"] = True
        return False
    if frame == 0 and SERIES[step]:
        command(SERIES[step])
    elif frame == SETTLE:
        s["clock"] = time.perf_counter()
    elif frame == FRAMES + SETTLE - 1:
        ms = (time.perf_counter() - s["clock"]) / (FRAMES - 1) * 1000
        print(f"LOOK {shots[0][0]}: {ms:.1f} ms per frame at 1920x1080 {SERIES[step]}")
        if os.environ.get("LOOK_PROFILE") and step == 0:
            command("ProfileGPU")
    s["m"] += 1
    return True


def tick(_):
    s["n"] += 1
    if measure():
        return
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
        if os.environ.get("LOOK_ARMY"):
            army(int(os.environ["LOOK_ARMY"]))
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
    s["next"] = s["n"] + (900 if s["i"] == 0 else 200)  # grass grows in over some frames


def safe_tick(dt):
    try:
        tick(dt)
    except Exception as err:
        print("LOOK FAILED", repr(err))
        unreal.unregister_slate_post_tick_callback(handle)
        unreal.SystemLibrary.execute_console_command(None, "quit")


grass_variant(os.environ.get("LOOK_GRASS", ""))
handle = unreal.register_slate_post_tick_callback(safe_tick)
