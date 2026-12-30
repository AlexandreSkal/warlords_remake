"""Build /Game/Warlords/Maps/L_Terrains (T663), every ground of the game on one
map that can be played, from SourceArt/Terrains (terrain/make_terrains.py) with
the parts of build_terrain_look.py. Needs the C++ built. Runs after terrains_look.py:
  B=scripts/ue/build_terrains.py
  scripts/headless.sh "$B" "$B --scene" "$B --nav-build" "$B --save"
--air sets only fire, smoke and mist again."""
import importlib
import json
import os
import sys

import unreal

sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
import build_terrain_look as base  # noqa: E402

importlib.reload(base)
eal, eas, les, land = base.eal, base.eas, base.les, base.land
LEVEL = base.LEVEL = "/Game/Warlords/Maps/L_Terrains"
ROOT, WEST = "/Game/Warlords/Terrains", "/Game/Warlords/Westeros"
DATA = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "SourceArt/Terrains")
MESHES = [f"/Game/Warlords/{k}/SM_" for k in ("Trees", "Terrains/Meshes", "Westeros/Meshes", "Nature/Meshes")]
# plants of Westeros -> the picture of their leaves (westeros_look.py)
PICTURE = {"Fir": "fir", "Bush": "small", "Thorn": "small", "Heath": "needle", "Fern": "fern", "Quiver_A": "aloe", "Quiver_B": "quiver", "Agave": "agave"}
data = json.load(open(os.path.join(DATA, "scatter.json")))


def landscape():
    n, step = data["vertices"], data["step_cm"]
    parts = unreal.IntPoint((n - 1) // 63, (n - 1) // 63)
    ls = land.create_landscape(unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0), unreal.Vector(step, step, 100), parts, 1, 63, eal.load_asset(f"{ROOT}/M_TerrainsGround"))
    ls.set_actor_label("Landscape_Terrains")
    land.import_heightmap_from_file(ls, "Layer", os.path.join(DATA, "heightmap.png"))
    for name in data["layers"]:
        path = f"{ROOT}/{name}_LayerInfo"
        info = eal.load_asset(path) if eal.does_asset_exist(path) else land.create_target_layer_info(name, ROOT)
        eal.save_loaded_asset(info)
        ls.set_target_layer_info(name, info)
        land.import_weightmap_from_file(ls, "Layer", name, os.path.join(DATA, f"weight_{name}.png"))
    print("landscape", land.get_landscape_resolution(ls))


def material(folder, name):
    path = f"{folder}/Materials/{name}"
    if not eal.does_asset_exist(path):
        raise RuntimeError(f"no {path}")
    return eal.load_asset(path)


def dress(comp, mesh, name, look):
    """The materials of a mesh in the look its name asks for."""
    plant = PICTURE.get(name) or PICTURE.get(name.split("_")[0])
    for i, slot in enumerate(mesh.get_editor_property("static_materials")):
        label, now = str(slot.get_editor_property("material_slot_name")), slot.get_editor_property("material_interface")
        if name.startswith("Dead_"):
            comp.set_material(i, material(ROOT, f"MI_wood_{look}"))
        elif name.startswith("Leaf_"):
            if now.get_name() == f"MI_{name}":
                comp.set_material(i, material(ROOT, f"MI_{name}_{look}"))
        elif name.startswith("Beech_"):
            if now.get_name() == "M_BeechLeaf":
                comp.set_material(i, material(ROOT, f"MI_Beech_{look}"))
        elif plant:
            if "leaf" in label or "needle" in label:
                comp.set_material(i, material(ROOT if look == "mire" else WEST, f"MI_{plant}_{look}"))
        else:  # rock_moss_set_01_rock03 wears MI_rock_moss_set_01_<look>
            stem = name[:-7] if "_rock" in name[-7:] else name
            comp.set_material(i, material(ROOT if look == "burnt" else WEST, f"MI_{stem}_{look}"))


def scatter():
    holder = base.spawn(unreal.Actor, label="Scatter")
    for kind, items in data["instances"].items():
        name, _, look = kind.partition(":")
        mesh = eal.load_asset(next(p + name for p in MESHES if eal.does_asset_exist(p + name)))
        comp = base.instances(holder, mesh, [
            unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=a, pitch=b, yaw=yaw), unreal.Vector(s, s, s)) for x, y, z, yaw, s, a, b in items])
        if look:
            dress(comp, mesh, name, look)
        comp.set_editor_property("mobility", unreal.ComponentMobility.STATIC)
        comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        if name.startswith(("Fern", "Heath", "rock_moss", "Agave")):
            comp.set_editor_property("instance_end_cull_distance", 22000)
    print("scatter", sum(map(len, data["instances"].values())))


def air():
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == "Air":
            eas.destroy_actor(a)
    holder, card = base.spawn(unreal.Actor, label="Air"), eal.load_asset(f"{ROOT}/Meshes/SM_AirCard")
    for kind, items in data["air"].items():
        comp = base.instances(holder, card, [unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(0, 0, 0), unreal.Vector(s, s, s)) for x, y, z, s in items])
        comp.set_material(0, material(ROOT, f"MI_Air_{kind}"))
        comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        comp.set_editor_property("cast_shadow", False)


def posts():
    """Unseen posts that only cut the nav mesh, each with its own radius."""
    base.closed_woods({"blocked": [b[:3] for b in data["blocked"][:1]]})
    actor = next(a for a in eas.get_all_level_actors() if a.get_actor_label() == "ClosedWoods")
    comp = actor.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
    comp.clear_instances()
    comp.add_instances([unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(0, 0, 0), unreal.Vector(r * 2, r * 2, 4)) for x, y, z, r in data["blocked"]], False, True)


def water():
    """The pools of the swamp; no other land lies so low."""
    a = base.spawn(unreal.StaticMeshActor, (*base.on_screen(*data["lands"]["Swamp"]), data["water_cm"]), label="Water_Swamp")
    c = a.static_mesh_component
    c.set_static_mesh(eal.load_asset("/Engine/BasicShapes/Plane"))
    c.set_material(0, eal.load_asset(f"{ROOT}/M_TerrainsMire"))
    a.set_actor_scale3d(unreal.Vector(160, 160, 1))
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    c.set_editor_property("cast_shadow", False)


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


def nav_mesh():
    return unreal.GameplayStatics.get_all_actors_of_class(base.editor_world(), unreal.RecastNavMesh)[0]


if "--air" in sys.argv:
    les.load_level(LEVEL)
    air()
    base.save()
elif "--scene" in sys.argv:
    scene()
    base.save()
elif "--nav-build" in sys.argv:
    # Buildings and mines come during the match: their tiles are built again then.
    nav_mesh().set_editor_property("runtime_generation", unreal.RuntimeGenerationType.DYNAMIC)
    unreal.SystemLibrary.execute_console_command(base.editor_world(), "RebuildNavigation")
elif "--save" in sys.argv:
    half = nav_mesh().get_actor_bounds(False)[1]
    if half.x < 15000:
        raise RuntimeError(f"nav mesh does not cover the map: {half}")
    base.save()
else:
    base.fresh_level()
    landscape()
    water()
    scatter()
    air()
    posts()
    base.light()
    base.save()
