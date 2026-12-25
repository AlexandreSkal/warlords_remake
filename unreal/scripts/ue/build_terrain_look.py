"""Build /Game/Warlords/Maps/L_TerrainLook (T146): the T143 camera scene
(Dwarf Citadel and a group of each unit) on the new ground. Runs inside the editor after
terrain_look_materials.py; recreates the level from scratch.
"""
import json
import math
import os

import unreal

DATA = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "SourceArt/TerrainLook")
LEVEL = "/Game/Warlords/Maps/L_TerrainLook"
ROOT = "/Game/Warlords/TerrainLook"
NATURE = "/Game/Warlords/Nature/Meshes"
TREES = "/Game/Warlords/Trees"
BLOCK_RADIUS = 1.7  # metres around a trunk of a closed wood; joins up with its neighbours
HOME = 135.0
CITADEL = "/Game/Warlords/Citadel/BP_Citadel", (1, 21.5)  # made by import_building.py (T199)
# Only units inside content/art/unit-standard.json (owner, 2026-12-23).
# One group of 20 for each, middle of the group (right, up) and heading.
ARMIES = [(f"/Game/Warlords/{name}/BP_{name}Unit", spot, 90) for name, spot in (
    ("DwarfRunner", (-9, -1)), ("DwarfInfantry", (0, -1)), ("DwarfCrossbow", (9, -1)),
    ("DwarvenSmith", (-9, -11)), ("RuneLord", (0, -11)), ("DwarfLord", (9, -11)))]

eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
land = unreal.get_editor_subsystem(unreal.LandscapeEditorSubsystem)
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)


def editor_world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def fresh_level():
    if not eal.does_asset_exist(LEVEL):
        les.new_level(LEVEL)
    if not editor_world().get_path_name().startswith(LEVEL + "."):
        les.load_level(LEVEL)
    if not editor_world().get_path_name().startswith(LEVEL + "."):
        raise RuntimeError(f"could not open {LEVEL}")
    for a in eas.get_all_level_actors():
        if not isinstance(a, unreal.WorldSettings):
            eas.destroy_actor(a)


def spawn(cls, loc=(0, 0, 0), pitch=0.0, yaw=0.0, label=None):
    a = eas.spawn_actor_from_class(cls, unreal.Vector(*loc), unreal.Rotator(roll=0, pitch=pitch, yaw=yaw))
    if label:
        a.set_actor_label(label)
    return a


def on_screen(right, up):
    a = math.radians(HOME)
    return 100 * (up * math.cos(a) - right * math.sin(a)), 100 * (up * math.sin(a) + right * math.cos(a))


def landscape(data):
    n, step = data["vertices"], data["step_cm"]
    comps = (n - 1) // 63
    ls = land.create_landscape(unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0), unreal.Vector(step, step, 100),
                               unreal.IntPoint(comps, comps), 1, 63, eal.load_asset(f"{ROOT}/M_TerrainLook"))
    ls.set_actor_label("Landscape_TerrainLook")
    land.import_heightmap_from_file(ls, "Layer", os.path.join(DATA, "heightmap.png"))
    for name in data["layers"]:
        path = f"{ROOT}/{name}_LayerInfo"
        info = eal.load_asset(path) if eal.does_asset_exist(path) else land.create_target_layer_info(name, ROOT)
        eal.save_loaded_asset(info)
        ls.set_target_layer_info(name, info)
        land.import_weightmap_from_file(ls, "Layer", name, os.path.join(DATA, f"weight_{name}.png"))
    o, e = ls.get_actor_bounds(False)
    print(f"landscape {land.get_landscape_resolution(ls)}, centre {o}, half size {e}")


def water(data):
    """One sheet per wet zone, all at the level the heights were made for."""
    for name in ("Lake", "Swamp"):
        (right, up), radius = data["zones"][name]
        a = spawn(unreal.StaticMeshActor, (*on_screen(right, up), data["water_cm"]), label="Water_" + name)
        c = a.static_mesh_component
        c.set_static_mesh(eal.load_asset("/Engine/BasicShapes/Plane"))
        c.set_material(0, eal.load_asset(f"{ROOT}/M_LookWater"))
        a.set_actor_scale3d(unreal.Vector(radius * 3.2, radius * 3.2, 1))
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        c.set_editor_property("cast_shadow", False)


def instances(holder, mesh, items):
    root = sds.k2_gather_subobject_data_for_instance(holder)[0]
    lib = unreal.SubobjectDataBlueprintFunctionLibrary
    handle, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.HierarchicalInstancedStaticMeshComponent))
    if fail and str(fail):
        raise RuntimeError(str(fail))
    comp = lib.get_object(lib.get_data(handle))
    comp.set_static_mesh(mesh)
    comp.add_instances(items, False, True)
    return comp


def scatter(data):
    holder = spawn(unreal.Actor, label="Scatter")
    for name, items in data["instances"].items():
        path = next(p for p in (f"{TREES}/SM_{name}", f"{NATURE}/SM_{name}") if eal.does_asset_exist(p))
        comp = instances(holder, eal.load_asset(path), [
            unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(0, 0, yaw), unreal.Vector(s, s, s))
            for x, y, z, yaw, s in items])
        comp.set_editor_property("mobility", unreal.ComponentMobility.STATIC)
        comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)


def closed_woods(data):
    """No unit walks into a closed wood: an unseen post on each trunk cuts the
    nav mesh and nothing else."""
    path = f"{TREES}/SM_WoodBlock"
    mesh = eal.load_asset(path) if eal.does_asset_exist(path) else eal.duplicate_asset("/Engine/BasicShapes/Cylinder", path)
    nav = mesh.get_editor_property("nav_collision")
    nav.set_editor_property("is_dynamic_obstacle", True)
    nav.set_editor_property("AreaClass", unreal.NavArea_Null)  # no Python name for this one
    eal.save_loaded_asset(mesh, False)
    size = unreal.Vector(BLOCK_RADIUS * 2, BLOCK_RADIUS * 2, 4)
    comp = instances(spawn(unreal.Actor, label="ClosedWoods"), mesh, [
        unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(0, 0, 0), size) for x, y, z in data["blocked"]])
    comp.set_editor_property("hidden_in_game", True)
    comp.set_visibility(False)
    comp.set_editor_property("cast_shadow", False)
    comp.set_collision_enabled(unreal.CollisionEnabled.QUERY_ONLY)
    comp.set_collision_response_to_all_channels(unreal.CollisionResponseType.ECR_IGNORE)
    # A click looks for things by type, so the posts are of one it does not ask for.
    comp.set_collision_object_type(unreal.CollisionChannel.ECC_VEHICLE)
    # The nav mesh leaves out what blocks neither pawns nor vehicles; nothing here is a vehicle.
    comp.set_collision_response_to_channel(unreal.CollisionChannel.ECC_VEHICLE, unreal.CollisionResponseType.ECR_BLOCK)
    comp.set_editor_property("can_ever_affect_navigation", True)


def light():
    # Low sun from the left, a little behind the castle: units keep a lit
    # side, shadows fall across the screen and wet mud still glints. A strong
    # cool sky fills the shadows, which stay soft and never turn black (T230).
    sun = spawn(unreal.DirectionalLight, (0, 0, 5000), -40, HOME + 112, "Sun").light_component
    sun.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    sun.set_intensity(6.0)
    sun.set_light_color(unreal.LinearColor(1.0, 0.93, 0.83, 1))
    sun.set_editor_property("atmosphere_sun_light", True)
    sun.set_editor_property("light_source_angle", 2.2)
    # Shadow maps in four rings, for a camera 10 to 80 m away (T235).
    sun.set_editor_property("dynamic_shadow_distance_movable_light", 18000.0)
    sun.set_editor_property("dynamic_shadow_cascades", 4)
    sun.set_editor_property("cascade_distribution_exponent", 2.0)
    sun.set_editor_property("shadow_sharpen", 0.35)
    spawn(unreal.SkyAtmosphere, label="SkyAtmosphere")
    sky = spawn(unreal.SkyLight, (0, 0, 1000), label="SkyLight").light_component
    sky.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    sky.set_editor_property("real_time_capture", True)
    sky.set_intensity(3.6)
    fog = spawn(unreal.ExponentialHeightFog, (0, 0, -300), label="Fog").component
    fog.set_editor_property("fog_density", 0.02)
    fog.set_editor_property("fog_height_falloff", 0.2)
    fog.set_editor_property("start_distance", 3500.0)
    pp = spawn(unreal.PostProcessVolume, label="Grade")
    pp.set_editor_property("unbound", True)
    s = pp.get_editor_property("settings")
    for name, value in {
            "color_saturation": unreal.Vector4(0.80, 0.80, 0.80, 1), "color_contrast": unreal.Vector4(1.0, 1.0, 1.0, 1),
            "color_gain_shadows": unreal.Vector4(0.97, 0.99, 1.05, 1), "vignette_intensity": 0.4,
            "bloom_intensity": 0.3, "auto_exposure_min_brightness": 0.0, "auto_exposure_max_brightness": 0.0,
            "auto_exposure_bias": 0.5}.items():
        s.set_editor_property("override_" + name, True)
        s.set_editor_property(name, value)
    pp.set_editor_property("settings", s)


def ground(x, y):
    hits = unreal.SystemLibrary.line_trace_multi(
        editor_world(), unreal.Vector(x, y, 20000), unreal.Vector(x, y, -20000),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True) or []
    for hit in hits:
        t = hit.to_tuple()
        if any(isinstance(v, unreal.LandscapeProxy) for v in t):
            return t[4].z
    raise RuntimeError(f"no landscape at ({x:.0f}, {y:.0f})")


def armies():
    """Puts back the units that are there already. A unit not imported yet is left out."""
    for path, (right, up), yaw in ARMIES:
        if not eal.does_asset_exist(path):
            print(f"no {path}, left out")
            continue
        cls = unreal.BlueprintEditorLibrary.generated_class(eal.load_asset(path))
        half = unreal.get_default_object(cls).get_editor_property("capsule_component").get_scaled_capsule_half_height()
        for a in unreal.GameplayStatics.get_all_actors_of_class(editor_world(), cls):
            eas.destroy_actor(a)
        for i in range(20):
            x, y = on_screen(right + (i % 4 - 1.5) * 1.7, up + (i // 4 - 2) * 1.7)
            spawn(cls, (x, y, ground(x, y) + half + 2), 0, HOME + 90 - yaw)


def citadel():
    """The Dwarf Citadel in the place of the stand-in castle, its door to the camera."""
    path, spot = CITADEL
    for a in eas.get_all_level_actors():
        if a.get_actor_label() in ("SM_Castle", "Castle", "Citadel"):
            eas.destroy_actor(a)
    if not eal.does_asset_exist(path):
        print(f"no {path}, left out")
        return
    x, y = on_screen(*spot)
    low = min(ground(x + 600 * i, y + 600 * j) for i in (-1, 0, 1) for j in (-1, 0, 1))
    print(f"citadel on ground {ground(x, y):.0f}, lowest near it {low:.0f}")
    spawn(unreal.BlueprintEditorLibrary.generated_class(eal.load_asset(path)), (x, y, low), 0, HOME + 180, "Citadel")


def citadel_again():
    """On the finished level; rebuild the nav mesh afterwards."""
    les.load_level(LEVEL)
    for _ in range(60):
        yield
    citadel()
    save()


def armies_again():
    """On the finished level; its ground can be found some frames after loading."""
    les.load_level(LEVEL)
    for _ in range(60):
        yield
    armies()
    save()


def scene():
    """Second step: needs the landscape's collision, ready a few frames later."""
    citadel()
    armies()
    spawn(unreal.PlayerStart, (0, 0, ground(0, 0) + 120), 0, 90, "PlayerStart")
    editor_world().get_world_settings().set_editor_property(
        "default_game_mode", eal.load_blueprint_class("/Game/Variant_Strategy/Blueprints/BP_StrategyGameMode"))


def navigation(data):
    """Units walk everywhere but the lake and the closed woods. The build itself ("--nav-build")
    must come some frames later, or the mesh stays empty; headless_steps.py
    waits for it and "--save" stores it."""
    for a in eas.get_all_level_actors():
        if isinstance(a, (unreal.NavMeshBoundsVolume, unreal.NavModifierVolume)):
            eas.destroy_actor(a)
    half = (data["vertices"] - 1) * data["step_cm"] / 2
    spawn(unreal.NavMeshBoundsVolume, label="NavBounds").set_actor_scale3d(unreal.Vector(half / 100, half / 100, 20))
    (right, up), radius = data["zones"]["Lake"]
    lake = spawn(unreal.NavModifierVolume, (*on_screen(right, up), -200), label="NavLake")
    lake.set_actor_scale3d(unreal.Vector(radius * 0.62, radius * 0.62, 4))
    lake.set_editor_property("area_class", unreal.NavArea_Null)


def save():
    les.save_current_level()
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    print("saved")


if __name__ == "__main__":  # build_match_map.py uses the parts above
    if "--light" in __import__("sys").argv:
        les.load_level(LEVEL)
        for a in eas.get_all_level_actors():
            if a.get_actor_label() in ("Sun", "SkyAtmosphere", "SkyLight", "Fog", "Grade"):
                eas.destroy_actor(a)
        light()
        save()
    elif "--nav-build" in __import__("sys").argv:
        unreal.SystemLibrary.execute_console_command(editor_world(), "RebuildNavigation")
    elif "--nav" in __import__("sys").argv:
        les.load_level(LEVEL)
        navigation(json.load(open(os.path.join(DATA, "scatter.json"))))
    elif "--save" in __import__("sys").argv:
        nav = unreal.GameplayStatics.get_all_actors_of_class(editor_world(), unreal.RecastNavMesh)
        half = nav[0].get_actor_bounds(False)[1] if nav else unreal.Vector()
        if half.x < 10000:
            raise RuntimeError(f"nav mesh does not cover the map: {half}")
        save()
    elif "--citadel" in __import__("sys").argv:
        later = citadel_again()
    elif "--armies" in __import__("sys").argv:
        later = armies_again()
    elif "--scene" in __import__("sys").argv:
        scene()
        save()
    else:
        data = json.load(open(os.path.join(DATA, "scatter.json")))
        fresh_level()
        landscape(data)
        water(data)
        scatter(data)
        closed_woods(data)
        light()
        save()
