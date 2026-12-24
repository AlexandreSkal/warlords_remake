"""Build /Game/Warlords/Maps/L_Westeros (T269) beside L_TerrainLook, which it
does not touch: a match in the environments of War for Westeros, side 1 in the
north and side 2 in the south. Needs the C++ built. Runs in scripts/headless.sh after westeros_look.py:
  B=scripts/ue/build_westeros.py
  headless.sh "$B" "$B --scene" "$B --nav-build" "$B --save"
--light sets only the light again."""
import importlib
import json
import math
import os
import sys

import unreal

sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
import build_terrain_look as base  # noqa: E402

importlib.reload(base)
eal, eas, les, land = base.eal, base.eas, base.les, base.land
LEVEL = base.LEVEL = "/Game/Warlords/Maps/L_Westeros"
ROOT = "/Game/Warlords/Westeros"
DATA = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "SourceArt/Westeros/map")
PICTURE = {"Fir": "fir", "Bush": "small", "Thorn": "small", "Cypress": "narrow", "Crooked": "broad", "Heath": "needle", "Fern": "fern",
           "Quiver_A": "aloe", "Quiver_B": "quiver", "Agave": "agave"}
data = json.load(open(os.path.join(DATA, "scatter.json")))


def landscape():
    n, step = data["vertices"], data["step_cm"]
    ls = land.create_landscape(unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0), unreal.Vector(step, step, 100),
                               unreal.IntPoint((n - 1) // 63, (n - 1) // 63), 1, 63, eal.load_asset(f"{ROOT}/M_WestGround"))
    ls.set_actor_label("Landscape_Westeros")
    land.import_heightmap_from_file(ls, "Layer", os.path.join(DATA, "heightmap.png"))
    for name in data["layers"]:
        path = f"{ROOT}/{name}_LayerInfo"
        info = eal.load_asset(path) if eal.does_asset_exist(path) else land.create_target_layer_info(name, ROOT)
        eal.save_loaded_asset(info)
        ls.set_target_layer_info(name, info)
        land.import_weightmap_from_file(ls, "Layer", name, os.path.join(DATA, f"weight_{name}.png"))
    print("landscape", land.get_landscape_resolution(ls))


def scatter():
    holder = base.spawn(unreal.Actor, label="Scatter")
    for kind, items in data["instances"].items():
        name, _, look = kind.partition(":")
        path = next(p for p in (f"{ROOT}/Meshes/SM_{name}", f"/Game/Warlords/Nature/Meshes/SM_{name}") if eal.does_asset_exist(p))
        mesh = eal.load_asset(path)
        comp = base.instances(holder, mesh, [
            unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=a, pitch=b, yaw=yaw), unreal.Vector(s, s, s)) for x, y, z, yaw, s, a, b in items])
        plant = PICTURE.get(name) or PICTURE.get(name.split("_")[0])
        for i, slot in enumerate(mesh.get_editor_property("static_materials")):
            label = str(slot.get_editor_property("material_slot_name"))
            if plant and ("leaf" in label or "needle" in label):
                comp.set_material(i, eal.load_asset(f"{ROOT}/Materials/MI_{plant}_{look or 'plain'}"))
            elif not plant:
                stem = next(k for k in sorted(ROCKS, key=len, reverse=True) if name.startswith(k))
                comp.set_material(i, eal.load_asset(f"{ROOT}/Materials/MI_{stem}_{look}"))
        comp.set_editor_property("mobility", unreal.ComponentMobility.STATIC)
        comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        small = name.startswith(("Fern", "Heath", "rock_moss", "Agave"))
        if small:
            comp.set_editor_property("instance_end_cull_distance", 22000)
    print("scatter", sum(map(len, data["instances"].values())))


ROCKS = ["rock_moss_set_01", "rock_moss_set_02", "rock_face_01", "rock_face_02", "namaqualand_boulder_03", "namaqualand_boulder_04",
         "namaqualand_boulder_05", "namaqualand_cliff_01", "dead_tree_trunk_02", "tree_stump_01"]


def posts():
    """Unseen posts that only cut the nav mesh, as in closed_woods(), each with its own radius."""
    base.closed_woods({"blocked": [b[:3] for b in data["blocked"]]})
    actor = next(a for a in eas.get_all_level_actors() if a.get_actor_label() == "ClosedWoods")
    comp = actor.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
    comp.clear_instances()
    comp.add_instances([unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(0, 0, 0), unreal.Vector(r * 2, r * 2, 4)) for x, y, z, r in data["blocked"]], False, True)


def sea():
    half = (data["vertices"] - 1) * data["step_cm"] / 2
    a = base.spawn(unreal.StaticMeshActor, (0, -half - 9000, data["water_cm"]), label="Water_Sea")
    c = a.static_mesh_component
    c.set_static_mesh(eal.load_asset("/Engine/BasicShapes/Plane"))
    c.set_material(0, eal.load_asset(f"{ROOT}/M_WestSea"))
    a.set_actor_scale3d(unreal.Vector(600, 300, 1))
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    c.set_editor_property("cast_shadow", False)


def light():
    base.light()
    actors = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    sun = actors["Sun"].light_component
    actors["Sun"].set_actor_rotation(unreal.Rotator(roll=0, pitch=-36, yaw=base.HOME + 118), False)
    sun.set_intensity(6.6)
    actors["SkyLight"].light_component.set_intensity(5.6)
    actors["Fog"].component.set_editor_property("fog_density", 0.028)
    pp = actors["Grade"]
    s = pp.get_editor_property("settings")
    for name, value in {"color_saturation": unreal.Vector4(0.92, 0.92, 0.92, 1), "vignette_intensity": 0.45, "auto_exposure_bias": 0.75}.items():
        s.set_editor_property("override_" + name, True)
        s.set_editor_property(name, value)
    s.set_editor_property("weighted_blendables", unreal.WeightedBlendables([unreal.WeightedBlendable(1.0, eal.load_asset(f"{ROOT}/M_WestGrade"))]))
    pp.set_editor_property("settings", s)


def game_class(name):
    return unreal.load_class(None, f"/Script/WarlordsSpike.{name}")


def scene():
    """What the rules read, as in build_match_map.py."""
    def at(place, up=0):
        x, y = base.on_screen(*place)
        return x, y, base.ground(x, y) + up
    for number, place in enumerate(data["starts"], 1):
        base.spawn(game_class("WarStart"), at(place), label=f"Start {number}").set_editor_property("side", number)
    for kind, level, place in data["mines"]:
        spot = base.spawn(game_class("WarMineSpot"), at(place), label=f"Mine {kind.lower()} {level}")
        spot.set_editor_property("kind", getattr(unreal.WarResource, kind))
        spot.set_editor_property("level", level)
    base.spawn(unreal.PlayerStart, at(data["starts"][0], 120), label="PlayerStart")
    base.editor_world().get_world_settings().set_editor_property("default_game_mode", game_class("WarGameMode"))
    half = (data["vertices"] - 1) * data["step_cm"] / 200
    base.spawn(unreal.NavMeshBoundsVolume, label="NavBounds").set_actor_scale3d(unreal.Vector(half, half, 20))


if "--light" in sys.argv:
    les.load_level(LEVEL)
    for a in eas.get_all_level_actors():
        if a.get_actor_label() in ("Sun", "SkyAtmosphere", "SkyLight", "Fog", "Grade"):
            eas.destroy_actor(a)
    light()
    base.save()
elif "--scene" in sys.argv:
    scene()
    base.save()
elif "--nav-build" in sys.argv:
    # Buildings and mines come during the match: their tiles are built again then.
    nav = unreal.GameplayStatics.get_all_actors_of_class(base.editor_world(), unreal.RecastNavMesh)
    nav[0].set_editor_property("runtime_generation", unreal.RuntimeGenerationType.DYNAMIC)
    unreal.SystemLibrary.execute_console_command(base.editor_world(), "RebuildNavigation")
elif "--save" in sys.argv:
    nav = unreal.GameplayStatics.get_all_actors_of_class(base.editor_world(), unreal.RecastNavMesh)
    if not nav or nav[0].get_actor_bounds(False)[1].x < 10000:
        raise RuntimeError("nav mesh does not cover the map")
    base.save()
else:
    base.fresh_level()
    landscape()
    sea()
    scatter()
    posts()
    light()
    base.save()
