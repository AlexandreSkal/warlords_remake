"""Build /Game/Warlords/Maps/L_Field (T279): 240 m of flat open ground with a nav
mesh, for big battles (WarBigBattle, play_battle.sh). Nothing on it but light.
  F=scripts/ue/build_field_map.py; scripts/headless.sh $F "$F --nav-build" "$F --save"
"""
import os
import sys

import unreal

sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
import build_terrain_look as look  # noqa: E402

look.LEVEL = "/Game/Warlords/Maps/L_Field"
SIDE = 240  # m


def nav_mesh():
    found = unreal.GameplayStatics.get_all_actors_of_class(look.editor_world(), unreal.RecastNavMesh)
    if not found:
        raise RuntimeError("no nav mesh yet")
    return found[0]


if "--nav-build" in sys.argv:
    unreal.SystemLibrary.execute_console_command(look.editor_world(), "RebuildNavigation")
elif "--save" in sys.argv:
    half = nav_mesh().get_actor_bounds(False)[1]
    if half.x < SIDE * 45:
        raise RuntimeError(f"nav mesh does not cover the field: {half}")
    look.save()
else:
    look.fresh_level()
    floor = look.spawn(unreal.StaticMeshActor, (0, 0, -50), label="Field")
    floor.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cube"))
    floor.set_actor_scale3d(unreal.Vector(SIDE, SIDE, 1))
    look.light()
    look.spawn(unreal.PlayerStart, (0, 0, 120), label="PlayerStart")
    look.editor_world().get_world_settings().set_editor_property("default_game_mode", unreal.load_class(None, "/Script/WarlordsSpike.WarGameMode"))
    look.spawn(unreal.NavMeshBoundsVolume, label="NavBounds").set_actor_scale3d(unreal.Vector(SIDE / 2, SIDE / 2, 5))
    look.save()
