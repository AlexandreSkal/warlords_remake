"""Picture and short film of a unit in the game, through the RTS camera (T150).

Runs inside a window-less `-game` start of the Unreal project (`unreal/`, not
on main yet) and gives the `in-game.*` files of an assembled model. Every unit
of SHOT_UNIT plays its own clips, so hands and gear sit as in the Blender model.

    SHOT_OUT=<dir> UnrealEditor WarlordsSpike.uproject /Game/Warlords/Maps/L_TerrainLook \\
      -game -vulkan -RenderOffscreen -unattended -nosplash -nosound -ResX=1920 -ResY=1080 \\
      -ForceRes -benchmark -fps=30 -ExecCmds="py ue_in_game_shot.py"

SHOT_VIEW is "right up width": metres from the start, ground width in cm.
"""
import math
import os

import unreal

OUT = os.environ["SHOT_OUT"]
RIGHT, UP, WIDTH = (float(value) for value in os.environ.get("SHOT_VIEW", "-7.5 -3.5 1300").split())
FRAMES = int(os.environ.get("SHOT_FRAMES", "90"))
UNIT = os.environ.get("SHOT_UNIT", "BP_DwarfUnit")
CLIPS = os.environ.get("SHOT_CLIPS", "/Game/Warlords/DwarfInfantry/SK_DwarfInfantryDwarfRig_")
state = {"tick": 0, "film": 0, "ready": 0}


def rig():
    return next((c for c in unreal.ObjectIterator(unreal.RTSCameraComponent)
                 if c.get_owner() and isinstance(c.get_owner(), unreal.Pawn) and c.get_owner().get_controller()), None)


def command(text):
    unreal.SystemLibrary.execute_console_command(rig().get_world(), text)


def setup():
    camera = rig()
    pawn = camera.get_owner()
    turn, at = math.radians(135), pawn.get_actor_location()
    pawn.set_actor_location(unreal.Vector(100 * (UP * math.cos(turn) - RIGHT * math.sin(turn)),
                                          100 * (UP * math.sin(turn) + RIGHT * math.cos(turn)), at.z), False, False)
    lens = pawn.get_component_by_class(unreal.CameraComponent)
    lens.set_ortho_width(WIDTH)
    units = [a for a in unreal.GameplayStatics.get_all_actors_of_class(camera.get_world(), unreal.Character)
             if a.get_class().get_name().startswith(UNIT)]
    clips = [unreal.load_asset(CLIPS + name) for name in ("Idle", "Attack")]
    for index, unit in enumerate(units):
        clip = clips[index % 3 == 1]
        unit.mesh.play_animation(clip, True)
        unit.mesh.set_position((index * 0.37) % clip.get_play_length(), False)
    print(f"SHOT {len(units)} units, clips {[c.get_play_length() for c in clips]}, pitch {lens.get_world_rotation().pitch:.1f}")


def tick(_):
    state["tick"] += 1
    if not state["ready"]:
        if state["tick"] > 90 and rig():
            setup()
            state["ready"] = state["tick"]
        return
    since = state["tick"] - state["ready"]
    if since < 700:  # the grass grows in over some frames
        return
    if since == 700:
        command(f'HighResShot 1920x1080 filename="{OUT}/in-game.png"')
    elif since > 720 and since % 2 == 0:
        if state["film"] >= FRAMES:
            print("SHOT DONE")
            unreal.unregister_slate_post_tick_callback(handle)
            command("quit")
            return
        command(f'HighResShot 1280x720 filename="{OUT}/film_{state["film"]:04d}.png"')
        state["film"] += 1


handle = unreal.register_slate_post_tick_callback(tick)
