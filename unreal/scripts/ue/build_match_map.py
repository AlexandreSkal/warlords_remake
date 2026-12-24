"""Build /Game/Warlords/Maps/L_Match (T257), the field of the first match, from
SourceArt/Match (terrain/make_match_map.py) with the parts of
build_terrain_look.py. Runs inside the editor and starts from scratch:
  B=scripts/ue/build_match_map.py
  scripts/headless.sh $B "$B --scene" "$B --nav-build" "$B --save"
With --arena in each step: L_Arena from SourceArt/Arena (terrain/make_arena_map.py, T277).
"""
import json
import os
import sys

import unreal

sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
import build_terrain_look as look  # noqa: E402

ARENA = "--arena" in sys.argv
look.LEVEL = "/Game/Warlords/Maps/" + ("L_Arena" if ARENA else "L_Match")
look.DATA = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "SourceArt/Arena" if ARENA else "SourceArt/Match")
data = json.load(open(os.path.join(look.DATA, "scatter.json")))


def game_class(name):
    return unreal.load_class(None, f"/Script/WarlordsSpike.{name}")


def scene():
    """What the rules read, and the nav mesh. Needs the landscape's collision,
    ready some frames after the ground."""
    for number, place in enumerate(data["starts"], 1):
        x, y = look.on_screen(*place)
        look.spawn(game_class("WarStart"), (x, y, look.ground(x, y)), label=f"Start {number}").set_editor_property("side", number)
    for kind, level, place in data["mines"]:
        x, y = look.on_screen(*place)
        spot = look.spawn(game_class("WarMineSpot"), (x, y, look.ground(x, y)), label=f"Mine {kind.lower()} {level}")
        spot.set_editor_property("kind", getattr(unreal.WarResource, kind))
        spot.set_editor_property("level", level)
    x, y = look.on_screen(*(data["starts"] or [(0, 0)])[0])
    look.spawn(unreal.PlayerStart, (x, y, look.ground(x, y) + 120), label="PlayerStart")
    look.editor_world().get_world_settings().set_editor_property("default_game_mode", game_class("WarArenaMode" if ARENA else "WarGameMode"))
    half = (data["vertices"] - 1) * data["step_cm"] / 2
    look.spawn(unreal.NavMeshBoundsVolume, label="NavBounds").set_actor_scale3d(unreal.Vector(half / 100, half / 100, 20))


def nav_mesh():
    found = unreal.GameplayStatics.get_all_actors_of_class(look.editor_world(), unreal.RecastNavMesh)
    if not found:
        raise RuntimeError("no nav mesh yet")
    return found[0]


if "--scene" in sys.argv:
    scene()
elif "--nav-build" in sys.argv:
    # Buildings and mines come during the match: their tiles are built again then.
    nav_mesh().set_editor_property("runtime_generation", unreal.RuntimeGenerationType.DYNAMIC)
    unreal.SystemLibrary.execute_console_command(look.editor_world(), "RebuildNavigation")
elif "--save" in sys.argv:
    half = nav_mesh().get_actor_bounds(False)[1]
    if half.x < 10000:
        raise RuntimeError(f"nav mesh does not cover the map: {half}")
    print("nav mesh", nav_mesh().get_editor_property("runtime_generation"))
    look.save()
else:
    look.fresh_level()
    look.landscape(data)
    look.scatter(data)
    look.closed_woods(data)
    look.light()
    look.save()
