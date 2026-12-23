"""Build the camera test scene on Dark Plains (T143).

Runs inside the editor after scripts/assets/fetch_test_buildings.sh and
scripts/blender/test_buildings.py:
- imports the stand-in buildings to /Game/Warlords/TestBuildings;
- adds URTSCameraComponent to the sample's BP_StrategyPawn;
- places a castle, a village and two armies of COLS x ROWS at the player
  start. Everything it places is labelled CamTest_*; running it again
  replaces them. The 5 + 5 units of T126/T134 are moved into the armies.
"""
import glob
import importlib
import math
import os
import sys

import unreal

sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
import matgraph  # noqa: E402
importlib.reload(matgraph)
from matgraph import Graph  # noqa: E402

SRC = os.path.join(matgraph.source_dir(), "TestBuildings", "ue")
ROOT = "/Game/Warlords/TestBuildings"
PAWN = "/Game/Variant_Strategy/Blueprints/BP_StrategyPawn"
LABEL = "CamTest_"
DEFAULT_WIDTH = 4000.0  # ground seen across the screen when Play starts
# Brighter than Dark Plains, so shapes can be judged; not the final grade.
EXPOSURE, VIGNETTE = 1.0, 0.2
# RTS buildings are smaller than life, or a hall fills the screen.
CASTLE_SCALE, HOUSE_SCALE = 0.5, 0.7
# Offsets are (right, up) on the screen from the player start, in cm, for
# the home camera (yaw 135); a yaw of 180 shows the castle's gate to it.
HOME = 135.0
BUILDINGS = [
    ("Castle", (100, 2150), 180, CASTLE_SCALE),
    ("House1", (-2150, 1150), 25, HOUSE_SCALE),
    ("House3", (2350, 1250), -35, HOUSE_SCALE),
    ("House2", (-1750, -650), 70, HOUSE_SCALE),
    ("House4", (1800, -750), -60, HOUSE_SCALE),
]
COLS, ROWS = 5, 4
# name, class, (right, up) of the block, facing from the screen's right, spacing
ARMIES = [
    ("Dwarf", "/Game/Warlords/DwarfInfantry/BP_DwarfUnit", (-650, -450), 0, 170),
    ("Skeleton", "/Game/Warlords/Skeleton2/BP_SkeletonUnit", (650, -450), 180, 170),
]

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def log(msg):
    print(f"[camera-test] {msg}")


def materials():
    files = {}
    for path in sorted(glob.glob(os.path.join(SRC, "textures", "T_*"))):
        name = os.path.splitext(os.path.basename(path))[0]
        files[name] = (path, "normal_gl" if name.endswith("_nor_gl") else "color")
    tex = matgraph.import_textures(files, f"{ROOT}/Textures")
    out = {}
    for name in files:
        if not name.endswith("_diff"):
            continue
        key = name[2:-5]
        m = matgraph.material(f"{ROOT}/Materials/M_{key}")
        m.set_editor_property("two_sided", True)  # some house walls are single planes
        g = Graph(m)
        g.out(g.op(unreal.MaterialExpressionMultiply, g.tex(tex[name]), g.vector("Tint", (0.6, 0.6, 0.6)),
                   a_out="RGB"), unreal.MaterialProperty.MP_BASE_COLOR)
        g.out(g.const(0.9), unreal.MaterialProperty.MP_ROUGHNESS)
        if f"T_{key}_nor_gl" in tex:
            g.out(g.tex(tex[f"T_{key}_nor_gl"]), unreal.MaterialProperty.MP_NORMAL, "RGB")
        matgraph.finish(m)
        out[key] = m
    return out


def meshes(mats):
    out = {}
    for fbx in sorted(glob.glob(os.path.join(SRC, "*.fbx"))):
        name = os.path.splitext(os.path.basename(fbx))[0]
        target = f"{ROOT}/SM_{name}"
        if not eal.does_asset_exist(target) or "--reimport" in sys.argv:
            t = unreal.AssetImportTask()
            for k, v in {"filename": fbx, "destination_path": f"{ROOT}/_Import", "automated": True,
                         "replace_existing": True, "save": False}.items():
                t.set_editor_property(k, v)
            matgraph.tools.import_asset_tasks([t])
            found = [p for p in t.get_editor_property("imported_object_paths")
                     if isinstance(eal.load_asset(p), unreal.StaticMesh)]
            if len(found) != 1:
                raise RuntimeError(f"{fbx}: expected one static mesh, got {found}")
            if eal.does_asset_exist(target):
                eal.delete_asset(target)
            eal.rename_asset(found[0].split(".")[0], target)
            eal.delete_directory(f"{ROOT}/_Import")
        mesh = eal.load_asset(target)
        for i, slot in enumerate(mesh.get_editor_property("static_materials")):
            key = str(slot.get_editor_property("material_slot_name"))
            if key not in mats:
                raise RuntimeError(f"{name}: no material for slot {key}")
            mesh.set_material(i, mats[key])
        # units walk around the real shape, and the cursor trace hits it
        body = mesh.get_editor_property("body_setup")
        body.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        eal.save_loaded_asset(mesh)
        size = mesh.get_bounds().box_extent * 2
        log(f"SM_{name}: {size.x / 100:.1f} x {size.y / 100:.1f} x {size.z / 100:.1f} m")
        out[name] = mesh
    return out


def camera_component():
    bp = unreal.load_asset(PAWN)
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    lib = unreal.SubobjectDataBlueprintFunctionLibrary
    handles = sds.k2_gather_subobject_data_for_blueprint(bp)
    parts = [lib.get_object(lib.get_data(h)) for h in handles]
    next(p for p in parts if isinstance(p, unreal.CameraComponent)).set_editor_property("ortho_width", DEFAULT_WIDTH)
    if any(isinstance(p, unreal.RTSCameraComponent) for p in parts):
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        eal.save_loaded_asset(bp)
        log("pawn already has the RTS camera")
        return
    handle, why = sds.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=handles[0], new_class=unreal.RTSCameraComponent, blueprint_context=bp))
    if not lib.is_handle_valid(handle):
        raise RuntimeError(f"could not add the camera component: {why}")
    sds.rename_subobject(handle, "RTSCamera")
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp)
    log("RTS camera added to the pawn")


def ground(world, x, y):
    hits = unreal.SystemLibrary.line_trace_multi(
        world, unreal.Vector(x, y, 20000), unreal.Vector(x, y, -20000),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True) or []
    for hit in hits:
        t = hit.to_tuple()
        if any(isinstance(v, unreal.LandscapeProxy) for v in t):
            return t[4].z
    raise RuntimeError(f"no landscape at ({x:.0f}, {y:.0f})")


def on_screen(right, up):
    """World offset of a (right, up) screen offset for the home camera."""
    a = math.radians(HOME)
    return (up * math.cos(a) - right * math.sin(a), up * math.sin(a) + right * math.cos(a))


def light():
    volume = next(a for a in eas.get_all_level_actors() if isinstance(a, unreal.PostProcessVolume))
    s = volume.get_editor_property("settings")
    for key, value in (("auto_exposure_bias", EXPOSURE), ("vignette_intensity", VIGNETTE)):
        log(f"{key}: {s.get_editor_property(key):.2f} -> {value}")
        s.set_editor_property("override_" + key, True)
        s.set_editor_property(key, value)
    volume.set_editor_property("settings", s)


def place(built):
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if world.get_name() != "L_DarkPlains":
        raise RuntimeError(f"open L_DarkPlains first, not {world.get_name()}")
    actors = eas.get_all_level_actors()
    for a in actors:
        if a.get_actor_label().startswith((LABEL, "Dwarf_Unit", "Skeleton_Unit")):
            eas.destroy_actor(a)
    start = next(a for a in eas.get_all_level_actors() if isinstance(a, unreal.PlayerStart)).get_actor_location()
    for name, spot, yaw, scale in BUILDINGS:
        dx, dy = on_screen(*spot)
        x, y = start.x + dx, start.y + dy
        a = eas.spawn_actor_from_object(built[name], unreal.Vector(x, y, ground(world, x, y)),
                                        unreal.Rotator(roll=0, pitch=0, yaw=HOME - 90 + yaw))
        a.set_actor_scale3d(unreal.Vector(scale, scale, scale))
        a.set_actor_label(LABEL + name)
    for name, path, (right, up), yaw, gap in ARMIES:
        cls = unreal.BlueprintEditorLibrary.generated_class(eal.load_asset(path))
        half = unreal.get_default_object(cls).get_editor_property("capsule_component").get_scaled_capsule_half_height()
        for i in range(COLS * ROWS):
            dx, dy = on_screen(right + (i % ROWS - (ROWS - 1) / 2) * gap, up + (i // ROWS - (COLS - 1) / 2) * gap)
            x, y = start.x + dx, start.y + dy
            a = eas.spawn_actor_from_class(cls, unreal.Vector(x, y, ground(world, x, y) + half + 2),
                                           unreal.Rotator(roll=0, pitch=0, yaw=HOME + 90 - yaw))
            a.set_actor_label(f"{LABEL}{name}_{i + 1:02d}")
    log(f"placed {len(BUILDINGS)} buildings and {len(ARMIES) * COLS * ROWS} units")
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)


camera_component()
light()
place(meshes(materials()))
