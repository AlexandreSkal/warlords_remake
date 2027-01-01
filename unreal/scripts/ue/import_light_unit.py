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
Its `forward` (cm) moves the model in it, for one that is longer in front than behind.

`gear` (T616) lists what a hero holds as a piece of its own (`name`, `bone`, `textures`): each becomes a
mesh on the skeleton of the body, in a component of its own, so that it can be changed; RTSUnitRenderer
plays the same clip on it. `balance` names the unit whose speed it has, for another body of a hero."""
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
STANDARD = json.load(open(os.path.join(UNREAL, "..", "content", "art", "unit-standard.json")))
LIMITS = STANDARD["limits"]
GEAR = SPEC.get("gear", [])
NAME, ROOT = SPEC["name"], SPEC["folder"]
SRC = os.path.join(UNREAL, "WarlordsSpike", "SourceArt", NAME)
MASTER = "/Game/Warlords/Units/M_LightUnit"
TEAM = (0.027, 0.058, 0.115)  # linear; a steel blue; the first cloth of WarSide.cpp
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
                    "Facing": (g.node(unreal.MaterialExpressionVertexNormalWS), ""),
                    "Eye": (g.node(unreal.MaterialExpressionCameraVectorWS), "")}, {"return": 3, "Rim": 3})
    g.out(cloth, P.MP_BASE_COLOR, "return")
    g.out(cloth, P.MP_EMISSIVE_COLOR, "Rim")
    g.out(normal, P.MP_NORMAL, "RGB")
    for pin, prop in (("R", P.MP_AMBIENT_OCCLUSION), ("G", P.MP_ROUGHNESS), ("B", P.MP_METALLIC)):
        g.out(orm, prop, pin)
    for usage in (unreal.MaterialUsage.MATUSAGE_SKELETAL_MESH, unreal.MaterialUsage.MATUSAGE_INSTANCED_SKINNED_MESH):
        mel.set_base_material_usage(m, usage)
    matgraph.finish(m)
    return m


def material(name, kinds):
    textures = matgraph.import_textures({f"T_{name}_{k}": (os.path.join(SRC, f"T_{name}_{k}.png"),
                                         {"color": "color", "normal": "normal_gl", "orm": "mask"}[k]) for k in kinds}, ROOT)
    for kind, size in kinds.items():
        t = textures[f"T_{name}_{kind}"]
        t.set_editor_property("max_texture_size", size)
        t.set_editor_property("lod_group", {"normal": unreal.TextureGroup.TEXTUREGROUP_CHARACTER_NORMAL_MAP,
                                            "orm": unreal.TextureGroup.TEXTUREGROUP_CHARACTER_SPECULAR}.get(kind, unreal.TextureGroup.TEXTUREGROUP_CHARACTER))
        eal.save_loaded_asset(t)
    base, where = master(), f"{ROOT}/MI_{name}"
    mi = eal.load_asset(where) if eal.does_asset_exist(where) else tools.create_asset(
        f"MI_{name}", ROOT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, base)
    for kind in kinds:
        mel.set_material_instance_texture_parameter_value(mi, kind, textures[f"T_{name}_{kind}"])
    eal.save_loaded_asset(mi)
    return mi


def read_fbx(name, folder, file=None, **settings):
    task = unreal.AssetImportTask()
    ui = unreal.FbxImportUI()
    for key, value in dict(import_materials=False, import_textures=False, create_physics_asset=False, **settings).items():
        ui.set_editor_property(key, value)
    file = file or f"SK_{name}"
    for key, value in dict(filename=os.path.join(SRC, f"{file}.fbx"), destination_path=folder,
                           destination_name="" if file == f"SK_{name}" else f"SK_{name}", automated=True,
                           replace_existing=True, save=True, options=ui).items():
        task.set_editor_property(key, value)
    tools.import_asset_tasks([task])


def import_mesh(name, file=None, **settings):
    read_fbx(name, ROOT, file, import_mesh=True, import_as_skeletal=True,
             mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH, import_animations=False, **settings)
    mesh = eal.load_asset(f"{ROOT}/SK_{name}")
    print(f"SK_{name} stands {2 * mesh.get_imported_bounds().box_extent.z:.0f} cm tall in its bind pose" if mesh else "no mesh")
    if not isinstance(mesh, unreal.SkeletalMesh):
        raise RuntimeError(f"no mesh SK_{name}; the folder has {eal.list_assets(ROOT)}")
    physics = mesh.get_editor_property("physics_asset")
    if physics:
        mesh.set_editor_property("physics_asset", None)
        eal.delete_asset(physics.get_path_name())
    return mesh


def import_gear(piece, body):
    skeleton = body.get_editor_property("skeleton")
    mesh = import_mesh(piece["name"], skeleton=skeleton)
    if mesh.get_editor_property("skeleton") != skeleton:
        raise RuntimeError(f"SK_{piece['name']} is not on the skeleton of the body")
    return mesh


def import_clips(mesh):
    kind = unreal.FBXImportType
    # Apart from the mesh: a second import of a mesh leaves its clips as they were.
    new = f"{ROOT}/NewClips"
    read_fbx(NAME, new, import_mesh=False, import_as_skeletal=True, mesh_type_to_import=kind.FBXIT_ANIMATION, import_animations=True,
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


def clip(name):
    a = eal.load_asset(f"{ROOT}/A_{NAME}_{name}")
    if not isinstance(a, unreal.AnimSequence):
        raise RuntimeError(f"clip {name} did not import")
    return a


def hold(bp, piece, mesh):
    """Puts a piece of gear in a component of its own, under the body's."""
    sds, lib = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem), unreal.SubobjectDataBlueprintFunctionLibrary
    parts = [(h, lib.get_associated_object(lib.get_data(h))) for h in sds.k2_gather_subobject_data_for_blueprint(bp)]
    parts = [(h, o) for h, o in parts if isinstance(o, unreal.SkeletalMeshComponent)]
    own = next((o for _, o in parts if o.get_name().startswith(piece["name"])), None)
    if own is None:
        body = next(h for h, o in parts if o.get_name().startswith("CharacterMesh"))
        handle, why = sds.add_new_subobject(unreal.AddNewSubobjectParams(
            parent_handle=body, new_class=unreal.SkeletalMeshComponent, blueprint_context=bp))
        if not lib.is_handle_valid(handle):
            raise RuntimeError(f"could not add {piece['name']}: {why}")
        sds.rename_subobject(handle, unreal.Text(piece["name"]))
        own = lib.get_associated_object(lib.get_data(handle))
    own.set_skeletal_mesh_asset(mesh)
    own.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    print("holds", own.get_name())


def blueprint(mesh, gear):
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
    for piece, its_mesh in gear:
        hold(bp, piece, its_mesh)
    # A unit's file has its name in the balance, unless it says another; its art may have another.
    speed = pace.of_unit(SPEC.get("balance", os.path.splitext(os.path.basename(path))[0]))
    cdo.get_editor_property("character_movement").set_editor_property("max_walk_speed", speed)
    cdo.set_editor_property("Response Animation", clip(SPEC["attack"]))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp, only_if_is_dirty=False)


def inside_standard(mesh, gear):
    lods = editor.list_lo_ds(mesh)
    pieces = [(m, editor.list_lo_ds(m)) for m in (mesh, *(m for _, m in gear))]
    has = {"triangles": sum(l[0].num_triangles for _, l in pieces), "bones": len(unreal.AnimPoseExtensions.get_bone_names(
               unreal.AnimPoseExtensions.get_anim_pose_at_time(clip(SPEC["idle"]), 0, unreal.AnimPoseEvaluationOptions()))),
           "farVertices": sum(editor.get_num_verts(m, l[-1].index) for m, l in pieces)}
    over = [f"{key} {n}, the limit is {LIMITS[key]}" for key, n in has.items() if n > LIMITS[key]]
    if len(lods) < LIMITS["versions"]:
        over.append(f"{len(lods)} versions, it needs {LIMITS['versions']}")
    most = STANDARD["heroLimits"]["meshes"]  # the Hub knows which units are heroes
    if len(pieces) > most:
        over.append(f"{len(pieces)} meshes, the limit is {most}")
    over += [f"{kind} texture {size}, the limit is {limit}" for part in (SPEC, *GEAR) for kind, size in part["textures"].items()
             if size > (limit := LIMITS["colorTexture" if kind == "color" else "otherTexture"])]
    if over:
        raise RuntimeError(f"{NAME} stays out of the game: {'; '.join(over)}")
    print(f"inside the standard: {has}")


def reach(mesh):
    """Box where the engine may draw a mesh, with its extensions: lowest and highest corner."""
    b = mesh.get_imported_bounds()
    return (b.origin - b.box_extent - mesh.get_editor_property("negative_bounds_extension"),
            b.origin + b.box_extent + mesh.get_editor_property("positive_bounds_extension"))


def finish(mesh, name, kinds):
    """Its material, bounds and versions."""
    mi = material(name, kinds)
    slot = editor.list_material_slots(mesh)
    if len(slot) != 1:
        raise RuntimeError(f"{len(slot)} materials, a light unit has one")
    slots = mesh.get_editor_property("materials")
    only = slots[0].copy()
    only.set_editor_property("material_interface", mi)
    slots[0] = only
    mesh.set_editor_property("materials", slots)
    if name != NAME:  # gear goes where the arms take it: as far as the body, and an arm around it
        low, high = reach(eal.load_asset(f"{ROOT}/SK_{NAME}"))
        own, arm = mesh.get_imported_bounds(), unreal.Vector(80, 80, 0)
        least, most = own.origin - own.box_extent, own.origin + own.box_extent
        more = lambda v: unreal.Vector(max(v.x, 0), max(v.y, 0), max(v.z, 0))
        mesh.set_editor_property("negative_bounds_extension", more(least - low + arm))
        mesh.set_editor_property("positive_bounds_extension", more(high - most + arm))
    elif "capsule" in SPEC:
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
        print(f"{name} LOD{lod.index}: screen {lod.screen_size:.2f}, {lod.num_triangles} triangles, {editor.get_num_verts(mesh, lod.index)} vertices")


def build():
    mesh = import_mesh(NAME, f"SK_{NAME}_Rest" if SPEC.get("rest") else None)  # see export_light_unit.py
    import_clips(mesh)
    yield from finish(mesh, NAME, SPEC["textures"])
    gear = []
    for piece in GEAR:
        gear.append((piece, import_gear(piece, mesh)))
        yield from finish(gear[-1][1], piece["name"], piece["textures"])
    for name in SPEC["clips"]:
        print(f"clip {name}: {clip(name).get_play_length():.3f} s")
    inside_standard(mesh, gear)
    yield from blueprint(mesh, gear)
    print(f"{NAME} ready: {mesh.get_bounds().box_extent.z * 2:.0f} cm tall")


if "--look" in sys.argv:  # only the shared material, with the unit already in
    master()
else:
    later = build()
