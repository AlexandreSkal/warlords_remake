"""Build the Dark Plains RTS test level (T126 spike).

Runs inside the editor (scripts/run_py.sh) after
scripts/terrain/make_dark_plains.py wrote SourceArt/Terrain and
ue/make_dark_materials.py built the ground and water materials. Recreates
/Game/Warlords/Maps/L_DarkPlains from scratch:
- 504 m landscape (heightmap and Land/Shore/Mountain/Forest weights);
- one water plane at the water level that fills the lake basins;
- forests, dead wood and rocks as one instanced (Nanite) component per
  Poly Haven mesh (ue/import_nature.py);
- dark, low-saturation lighting: low cold sun with long shadows, dim sky,
  fog, overcast clouds and a desaturating post-process volume;
- nav mesh bounds, a player start at the south base and the Strategy
  sample's game mode, so its camera, selection and move orders work.
"""
import json
import os

import unreal

PROJECT_DIR = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
DATA = os.path.join(PROJECT_DIR, "SourceArt/Terrain")
LEVEL = "/Game/Warlords/Maps/L_DarkPlains"
LAYERS_DIR = "/Game/Warlords/Maps/DarkPlains_Layers"
LANDSCAPE_MAT = "/Game/Warlords/Terrain/M_DarkPlains_Landscape"  # make_dark_materials.py
WATER_MAT = "/Game/Warlords/Terrain/M_DarkWater"
MESH_DIR = "/Game/Warlords/Nature/Meshes"  # import_nature.py
GAME_MODE = "/Game/Variant_Strategy/Blueprints/BP_StrategyGameMode"

eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
land_sub = unreal.get_editor_subsystem(unreal.LandscapeEditorSubsystem)
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)


def log(msg):
    print(f"[dark-plains] {msg}")


def current_world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def fresh_level():
    """Open LEVEL empty. Never build into another level: new_level can
    create the asset without loading it, so check the open world."""
    if not eal.does_asset_exist(LEVEL):
        les.new_level(LEVEL)
    if not current_world().get_path_name().startswith(LEVEL + "."):
        les.load_level(LEVEL)
    if not current_world().get_path_name().startswith(LEVEL + "."):
        raise RuntimeError(f"could not open {LEVEL}; open world is {current_world().get_path_name()}")
    for a in eas.get_all_level_actors():
        if not isinstance(a, unreal.WorldSettings):
            eas.destroy_actor(a)
    log(f"level {LEVEL} open and empty")


def spawn(cls, loc=(0, 0, 0), rot=(0, 0, 0), label=None):
    a = eas.spawn_actor_from_class(cls, unreal.Vector(*loc), unreal.Rotator(*rot))
    if label:
        a.set_actor_label(label)
    return a


def landscape(data):
    mat = eal.load_asset(LANDSCAPE_MAT)
    comps = (data["vertices"] - 1) // 63
    ls = land_sub.create_landscape(unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0),
                                   unreal.Vector(100, 100, 100), unreal.IntPoint(comps, comps), 1, 63, mat)
    ls.set_actor_label("Landscape_DarkPlains")
    land_sub.import_heightmap_from_file(ls, "Layer", os.path.join(DATA, "heightmap.png"))
    for name in ("Land", "Shore", "Mountain", "Forest"):
        path = f"{LAYERS_DIR}/{name}_LayerInfo"
        info = eal.load_asset(path) if eal.does_asset_exist(path) else land_sub.create_target_layer_info(name, LAYERS_DIR)
        eal.save_loaded_asset(info)
        ls.set_target_layer_info(name, info)  # the material already declares the layer
        land_sub.import_weightmap_from_file(ls, "Layer", name, os.path.join(DATA, f"weight_{name}.png"))
    log(f"landscape {land_sub.get_landscape_resolution(ls)} vertices")
    return ls


def water(data):
    size_m = data["size_m"]
    a = spawn(unreal.StaticMeshActor, (0, 0, data["water_level_cm"]), label="Water_Lakes")
    c = a.static_mesh_component
    c.set_static_mesh(eal.load_asset("/Engine/BasicShapes/Plane"))
    c.set_material(0, eal.load_asset(WATER_MAT))
    a.set_actor_scale3d(unreal.Vector(size_m, size_m, 1))
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    c.set_editor_property("cast_shadow", False)
    log("water plane")


def forests(data):
    holder = spawn(unreal.Actor, label="Forests")
    root_handles = sds.k2_gather_subobject_data_for_instance(holder)
    total = 0
    for mesh_name, items in data["instances"].items():
        if not items:
            continue
        params = unreal.AddNewSubobjectParams(parent_handle=root_handles[0],
                                              new_class=unreal.HierarchicalInstancedStaticMeshComponent)
        handle, fail = sds.add_new_subobject(params)
        if fail and str(fail):
            raise RuntimeError(f"add component failed: {fail}")
        sds.rename_subobject(handle, unreal.Text(mesh_name))
        comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(
            unreal.SubobjectDataBlueprintFunctionLibrary.get_data(handle))
        comp.set_static_mesh(eal.load_asset(f"{MESH_DIR}/SM_{mesh_name}"))
        # Walk-through for now: the scanned meshes have no simple collision
        # and their complex collision would carve the nav mesh unevenly.
        comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        xs = [unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(0, 0, yaw), unreal.Vector(s, s, s))
              for x, y, z, yaw, s in items]
        comp.add_instances(xs, False, True)
        total += len(items)
        log(f"  {mesh_name}: {len(items)}")
    log(f"forests: {total} instances")


def atmosphere():
    sun = spawn(unreal.DirectionalLight, (0, 0, 5000), (0, -32, 145), "Sun_Cold")
    lc = sun.light_component
    lc.set_intensity(10.0)
    lc.set_light_color(unreal.LinearColor(0.78, 0.82, 0.92, 1))
    lc.set_editor_property("atmosphere_sun_light", True)
    lc.set_editor_property("contact_shadow_length", 0.04)
    lc.set_editor_property("cast_cloud_shadows", True)
    lc.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)

    spawn(unreal.SkyAtmosphere, label="SkyAtmosphere")
    sky = spawn(unreal.SkyLight, (0, 0, 1000), label="SkyLight_Dim")
    sc = sky.light_component
    sc.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    sc.set_editor_property("real_time_capture", True)
    sc.set_intensity(0.6)

    fog = spawn(unreal.ExponentialHeightFog, (0, 0, -500), label="Fog")
    fc = fog.component
    fc.set_editor_property("fog_density", 0.035)
    fc.set_editor_property("fog_height_falloff", 0.15)
    fc.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(0.05, 0.055, 0.065, 1))
    fc.set_editor_property("start_distance", 2500.0)
    fc.set_volumetric_fog(True)
    fc.set_editor_property("volumetric_fog_scattering_distribution", 0.7)
    fc.set_editor_property("volumetric_fog_extinction_scale", 1.5)

    spawn(unreal.VolumetricCloud, label="Clouds_Overcast")

    pp = spawn(unreal.PostProcessVolume, label="PostProcess_DarkFantasy")
    pp.set_editor_property("unbound", True)
    s = pp.get_editor_property("settings")
    def ov(name, value):
        s.set_editor_property(f"override_{name}", True)
        s.set_editor_property(name, value)
    ov("color_saturation", unreal.Vector4(0.42, 0.42, 0.45, 1.0))
    ov("color_contrast", unreal.Vector4(1.18, 1.18, 1.18, 1.0))
    ov("color_gain_shadows", unreal.Vector4(0.88, 0.94, 1.05, 1.0))
    ov("color_gamma_highlights", unreal.Vector4(1.0, 0.98, 0.95, 1.0))
    ov("vignette_intensity", 0.55)
    ov("bloom_intensity", 0.25)
    ov("film_grain_intensity", 0.12)
    # Fixed exposure (EV100 0): the mood comes from the dim sun and the
    # grade, not from auto exposure brightening the night.
    ov("auto_exposure_min_brightness", 0.0)
    ov("auto_exposure_max_brightness", 0.0)
    ov("auto_exposure_bias", 0.0)
    pp.set_editor_property("settings", s)
    log("atmosphere and post-process")


def gameplay(data):
    half = data["size_m"] * 50.0
    nav = spawn(unreal.NavMeshBoundsVolume, (0, 0, 0), label="NavBounds")
    nav.set_actor_scale3d(unreal.Vector(half / 100.0, half / 100.0, 40.0))
    bx, by, bz = data["bases_cm"]["south"]
    hit = unreal.SystemLibrary.line_trace_single(
        les.get_world() if hasattr(les, "get_world") else unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(),
        unreal.Vector(bx, by, 10000), unreal.Vector(bx, by, -10000),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
    z = hit.to_tuple()[4].z if hit and hit.to_tuple()[0] else bz
    spawn(unreal.PlayerStart, (bx, by, z + 120), (0, 0, 90), "PlayerStart")
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ws = world.get_world_settings()
    ws.set_editor_property("default_game_mode", eal.load_blueprint_class(GAME_MODE))
    log(f"player start at ({bx:.0f}, {by:.0f}, {z + 120:.0f}); game mode set")


def main():
    data = json.load(open(os.path.join(DATA, "scatter.json")))
    fresh_level()
    landscape(data)
    water(data)
    forests(data)
    atmosphere()
    gameplay(data)
    # Next: ue/rebuild_nav.py (the nav mesh must be rebuilt from a later call).
    les.save_current_level()
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log("saved")


main()
