"""In a window-less -game run: stand trees in a row on the open field and take
a picture near and far (T178). LOOK_CHECK=look_trees.py scripts/capture_look.sh
<dir>; LOOK_TREES="Name:scale ..." names meshes of /Game/Warlords/Trees."""
import math
import os

import unreal

OUT = os.environ["LOOK_OUT"]
ROW = [t.split(":") for t in os.environ["LOOK_TREES"].split()]
s = {"n": 0}


def spot(right, up, z=0):
    a = math.radians(135)
    return unreal.Vector(100 * (up * math.cos(a) - right * math.sin(a)), 100 * (up * math.sin(a) + right * math.cos(a)), z)


def tick(_):
    s["n"] += 1
    try:
        player = next((p for p in unreal.ObjectIterator(unreal.PlayerController) if p.get_world() and p.get_controlled_pawn()), None)
        run = unreal.SystemLibrary.execute_console_command
        if s["n"] == 120:
            pawn = player.get_controlled_pawn()
            # The game cannot spawn from Python, so borrow the level's own instances.
            spare = [c for c in unreal.ObjectIterator(unreal.HierarchicalInstancedStaticMeshComponent)
                     if c.get_world() == player.get_world() and c.get_owner() and c.static_mesh and "SM_rock" in c.static_mesh.get_name()]
            for i, (name, scale) in enumerate(ROW):
                c = spare[i]
                c.set_mobility(unreal.ComponentMobility.MOVABLE)
                c.clear_instances()
                c.set_static_mesh(unreal.load_asset(f"/Game/Warlords/Trees/SM_{name}"))
                c.add_instance(unreal.Transform(spot((i - (len(ROW) - 1) / 2) * 7, 3), unreal.Rotator(0, 0, 40 * i),
                                                unreal.Vector(*[float(scale)] * 3)), True)
            pawn.set_actor_location(spot(0, 5, pawn.get_actor_location().z), False, False)
            pawn.get_component_by_class(unreal.CameraComponent).set_ortho_width(7 * len(ROW) * 70)
        elif s["n"] == 420:
            run(player, f'shot filename="{OUT}/trees_near.png"')
        elif s["n"] == 430:
            player.get_controlled_pawn().get_component_by_class(unreal.CameraComponent).set_ortho_width(9000)
        elif s["n"] == 640:
            run(player, f'shot filename="{OUT}/trees_far.png"')
        elif s["n"] == 660:
            print("LOOK DONE")
            run(player, "quit")
    except Exception as err:
        print("LOOK FAILED", repr(err))
        unreal.unregister_slate_post_tick_callback(handle)
        unreal.SystemLibrary.execute_console_command(None, "quit")


handle = unreal.register_slate_post_tick_callback(tick)
