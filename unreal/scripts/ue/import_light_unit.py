"""Make an RTS unit from the files of blender/export_light_unit.py (T177).

  scripts/headless.sh "scripts/ue/import_light_unit.py units/dwarf-runner.json" scripts/ue/gpu_units.py

For units that followed the ten art steps. The unit brings its own clips, so
it needs no Manny, no retargeted clips and no Anim Blueprint: RTSUnitRenderer
plays its clips on the GPU. It has no physics asset either; its capsule is
what orders and selection find. Safe to run again, also with a new model.

A unit over the limits of content/art/unit-standard.json gets no Blueprint, so
it cannot be placed in the game (owner, 2026-12-23). It walks at its balance
speed, as the match does (art/pipeline/tools/pace.py). `--look` after the file
only remakes the material all units share.

`capsule` in the unit's file (radius, half_height, cm) is for bodies that a man's
capsule does not cover, such as machines; without it the unit keeps the sample's.
Its `forward` (cm) moves the model in it, for one that is longer in front than behind."""
import json
import os
import sys

import unreal

HERE = os.path.dirname(os.path.abspath(sys.argv[0]))
UNREAL = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [HERE, os.path.join(UNREAL, "..", "art", "pipeline", "tools")]
import matgraph  # noqa: E402
import pace  # noqa: E402

path = sys.argv[1]
SPEC = json.load(open(path if os.path.isabs(path) else os.path.join(UNREAL, path)))
LIMITS = json.load(open(os.path.join(UNREAL, "..", "content", "art", "unit-standard.json")))["limits"]
NAME, ROOT = SPEC["name"], SPEC["folder"]
SRC = os.path.join(UNREAL, "WarlordsSpike", "SourceArt", NAME)
MASTER = "/Game/Warlords/Units/M_LightUnit"
TEAM = (0.017, 0.030, 0.054)  # linear; a dark steel blue, about #243142; the first cloth of WarSide.cpp
PARENT = "/Game/Variant_Strategy/Blueprints/BP_StrategyUnit"
eal, mel = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
editor = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)


def master():
    """One material for all light units: colour, normal, and ORM. The blue cloth
    of the pictures takes the colour of the side (T278): from the instance on
    the GPU, from the mesh's primitive data when a unit draws itself, else TEAM."""
    if eal.does_asset_exist(MASTER) and "--look" not in sys.argv:
        return eal.load_asset(MASTER)
    m = matgraph.material(MASTER)
    g, P = matgraph.Graph(m), unreal.MaterialProperty
    color, normal, orm = (g.tex(eal.load_asset(f"{ROOT}/T_{NAME}_{k}"), param=k) for k in ("color", "normal", "orm"))
    team = g.node(unreal.MaterialExpressionPerInstanceCustomData3Vector, data_index=0)
    own = g.vector("TeamColor", TEAM)
    own.set_editor_property("use_custom_primitive_data", True)
    own.set_editor_property("primitive_data_index", 0)
    g.link(own, "", team, "DefaultValue")
    cloth = g.hlsl(open(os.path.join(HERE, "light_unit_color.ush")).read(),
                   {"Paint": (color, "RGB"), "Team": (team, ""), "Bump": (normal, "RGB"),
                    "Facing": (g.node(unreal.MaterialExpressionVertexNormalWS), "")}, {"return": 3})
    g.out(cloth, P.MP_BASE_COLOR)
    g.out(normal, P.MP_NORMAL, "RGB")
    for pin, prop in (("R", P.MP_AMBIENT_OCCLUSION), ("G", P.MP_ROUGHNESS), ("B", P.MP_METALLIC)):
        g.out(orm, prop, pin)
    for usage in (unreal.MaterialUsage.MATUSAGE_SKELETAL_MESH, unreal.MaterialUsage.MATUSAGE_INSTANCED_SKINNED_MESH):
        mel.set_base_material_usage(m, usage)
    matgraph.finish(m)
    return m


def material():
    textures = matgraph.import_textures({f"T_{NAME}_{k}": (os.path.join(SRC, f"T_{NAME}_{k}.png"),
                                         {"color": "color", "normal": "normal_gl", "orm": "mask"}[k]) for k in SPEC["textures"]}, ROOT)
    for kind, size in SPEC["textures"].items():
        t = textures[f"T_{NAME}_{kind}"]
        t.set_editor_property("max_texture_size", size)
        t.set_editor_property("lod_group", {"normal": unreal.TextureGroup.TEXTUREGROUP_CHARACTER_NORMAL_MAP,
                                            "orm": unreal.TextureGroup.TEXTUREGROUP_CHARACTER_SPECULAR}.get(kind, unreal.TextureGroup.TEXTUREGROUP_CHARACTER))
        eal.save_loaded_asset(t)
    base, where = master(), f"{ROOT}/MI_{NAME}"
    mi = eal.load_asset(where) if eal.does_asset_exist(where) else tools.create_asset(
        f"MI_{NAME}", ROOT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, base)
    for kind in SPEC["textures"]:
        mel.set_material_instance_texture_parameter_value(mi, kind, textures[f"T_{NAME}_{kind}"])
    eal.save_loaded_asset(mi)
    return mi


def read_fbx(folder, file=f"SK_{NAME}", **settings):
    task = unreal.AssetImportTask()
    ui = unreal.FbxImportUI()
    for key, value in dict(import_materials=False, import_textures=False, create_physics_asset=False, **settings).items():
        ui.set_editor_property(key, value)
    for key, value in dict(filename=os.path.join(SRC, f"{file}.fbx"), destination_path=folder,
                           destination_name="" if file == f"SK_{NAME}" else f"SK_{NAME}", automated=True,
                           replace_existing=True, save=True, options=ui).items():
        task.set_editor_property(key, value)
    tools.import_asset_tasks([task])


def import_mesh():
    kind = unreal.FBXImportType
    body = f"SK_{NAME}_Rest" if SPEC.get("rest") else f"SK_{NAME}"  # see export_light_unit.py
    read_fbx(ROOT, body, import_mesh=True, import_as_skeletal=True, mesh_type_to_import=kind.FBXIT_SKELETAL_MESH, import_animations=False)
    mesh = eal.load_asset(f"{ROOT}/SK_{NAME}")
    print(f"SK_{NAME} stands {2 * mesh.get_imported_bounds().box_extent.z:.0f} cm tall in its bind pose" if mesh else "no mesh")
    if not isinstance(mesh, unreal.SkeletalMesh):
        raise RuntimeError(f"no mesh; the folder has {eal.list_assets(ROOT)}")
    # Apart from the mesh: a second import of a mesh leaves its clips as they were.
    new = f"{ROOT}/NewClips"
    read_fbx(new, import_mesh=False, import_as_skeletal=True, mesh_type_to_import=kind.FBXIT_ANIMATION, import_animations=True,
             skeleton=mesh.get_editor_property("skeleton"))
    for p in eal.list_assets(new):
        a = eal.load_asset(p)
        if isinstance(a, unreal.AnimSequence):
            to = f"{ROOT}/A_{NAME}_{a.get_name().rsplit('_', 1)[-1]}"
            if eal.does_asset_exist(to):
                eal.delete_asset(to)
            if not eal.rename_asset(a.get_path_name(), to):
                raise RuntimeError(f"could not store {to}")
            print("read", to)
    eal.delete_directory(new)
    physics = mesh.get_editor_property("physics_asset")
    if physics:
        mesh.set_editor_property("physics_asset", None)
        eal.delete_asset(physics.get_path_name())
    return mesh


def clip(name):
    a = eal.load_asset(f"{ROOT}/A_{NAME}_{name}")
    if not isinstance(a, unreal.AnimSequence):
        raise RuntimeError(f"clip {name} did not import")
    return a


def blueprint(mesh):
    where = f"{ROOT}/BP_{NAME}Unit"
    if eal.does_asset_exist(where):
        bp = eal.load_asset(where)
    else:
        factory = unreal.BlueprintFactory()
        factory.set_editor_property("parent_class", eal.load_blueprint_class(PARENT))
        bp = tools.create_asset(f"BP_{NAME}Unit", ROOT, unreal.Blueprint, factory)
    # The sample's construction script would put Manny back.
    dsl = f'(fn `UserConstructionScript`\n  (set `SkeletalMeshComponent.SkeletalMeshAsset` (`self.Mesh`) "{ROOT}/SK_{NAME}.SK_{NAME}"))'
    call = unreal.ToolsetRegistry.execute_tool("BlueprintToolsets.BlueprintDslToolset", "Write",
                                               json.dumps({"assetPath": f"{where}.BP_{NAME}Unit", "dsl": dsl}))
    while not call.is_complete:
        yield
    if call.error:
        raise RuntimeError(f"construction script: {call.error}")
    print("construction script:", str(call.value)[:200])
    cdo = unreal.get_default_object(unreal.BlueprintEditorLibrary.generated_class(bp))
    body = cdo.get_editor_property("mesh")
    body.set_skeletal_mesh_asset(mesh)
    body.set_editor_property("anim_class", None)
    if "capsule" in SPEC:  # of a unit that is not as tall as a man, or flies: from the ground to over its back
        room, half = cdo.get_editor_property("capsule_component"), SPEC["capsule"]["half_height"]
        room.set_editor_property("capsule_radius", SPEC["capsule"]["radius"])
        room.set_editor_property("capsule_half_height", half)
        at = body.get_editor_property("relative_location")
        body.set_editor_property("relative_location", unreal.Vector(SPEC["capsule"].get("forward", at.x), at.y, -half))
    # A unit's file has its name in the balance; its art may have another.
    speed = pace.of_unit(os.path.splitext(os.path.basename(path))[0])
    cdo.get_editor_property("character_movement").set_editor_property("max_walk_speed", speed)
    cdo.set_editor_property("Response Animation", clip(SPEC["attack"]))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp, only_if_is_dirty=False)


def inside_standard(mesh):
    lods = editor.list_lo_ds(mesh)
    has = {"triangles": lods[0].num_triangles, "bones": len(unreal.AnimPoseExtensions.get_bone_names(
               unreal.AnimPoseExtensions.get_anim_pose_at_time(clip(SPEC["idle"]), 0, unreal.AnimPoseEvaluationOptions()))),
           "farVertices": editor.get_num_verts(mesh, lods[-1].index)}
    over = [f"{key} {n}, the limit is {LIMITS[key]}" for key, n in has.items() if n > LIMITS[key]]
    if len(lods) < LIMITS["versions"]:
        over.append(f"{len(lods)} versions, it needs {LIMITS['versions']}")
    over += [f"{kind} texture {size}, the limit is {limit}" for kind, size in SPEC["textures"].items()
             if size > (limit := LIMITS["colorTexture" if kind == "color" else "otherTexture"])]
    if over:
        raise RuntimeError(f"{NAME} stays out of the game: {'; '.join(over)}")
    print(f"inside the standard: {has}")


def build():
    mi = material()
    mesh = import_mesh()
    slot = editor.list_material_slots(mesh)
    if len(slot) != 1:
        raise RuntimeError(f"{len(slot)} materials, a light unit has one")
    slots = mesh.get_editor_property("materials")
    only = slots[0].copy()
    only.set_editor_property("material_interface", mi)
    slots[0] = only
    mesh.set_editor_property("materials", slots)
    if "capsule" in SPEC:
        # The engine draws it, and its shadow, only where its bounds are: those of the
        # still model, while the clips of a flier lift it up to the top of its capsule,
        # or higher when it beats its wings over its head: `top`, cm over the ground.
        bounds = mesh.get_imported_bounds()
        up = SPEC.get("top", 2 * SPEC["capsule"]["half_height"] + 40) - (bounds.origin.z + bounds.box_extent.z)
        mesh.set_editor_property("positive_bounds_extension", unreal.Vector(0, 0, max(up, 0)))
    lods = SPEC["lods"]
    for _ in range(2):  # the second time with our own settings
        job = editor.generate_lo_ds(mesh, len(lods))
        while not job.is_complete:
            yield
        if job.error:
            raise RuntimeError(job.error)
        for i, (screen, part) in enumerate(lods):
            p = editor.get_lod_properties(mesh, i)
            p["ScreenSize"] = f"(Default={screen:.6f})"
            if i:
                p["ReductionSettings"] = f"(NumOfTrianglesPercentage={part:.6f},NumOfVertPercentage=1.000000,MaxDeviationPercentage=0.000000)"
            editor.set_lod_properties(mesh, i, p)
    eal.save_loaded_asset(mesh, only_if_is_dirty=False)
    for lod in editor.list_lo_ds(mesh):
        print(f"LOD{lod.index}: screen {lod.screen_size:.2f}, {lod.num_triangles} triangles, {editor.get_num_verts(mesh, lod.index)} vertices")
    for name in SPEC["clips"]:
        print(f"clip {name}: {clip(name).get_play_length():.3f} s")
    inside_standard(mesh)
    yield from blueprint(mesh)
    print(f"{NAME} ready: {mesh.get_bounds().box_extent.z * 2:.0f} cm tall")


if "--look" in sys.argv:  # only the shared material, with the unit already in
    master()
else:
    later = build()
