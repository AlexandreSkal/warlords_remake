"""Make an RTS unit from the files of blender/export_light_unit.py (T177).

  scripts/headless.sh "scripts/ue/import_light_unit.py units/dwarf-runner.json" scripts/ue/gpu_units.py

For units that followed the ten art steps. The unit brings its own clips, so
it needs no Manny, no retargeted clips and no Anim Blueprint: RTSUnitRenderer
plays its clips on the GPU. It has no physics asset either; its capsule is
what orders and selection find. Safe to run again, also with a new model."""
import json
import os
import sys

import unreal

HERE = os.path.dirname(os.path.abspath(sys.argv[0]))
UNREAL = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import matgraph  # noqa: E402

path = sys.argv[1]
SPEC = json.load(open(path if os.path.isabs(path) else os.path.join(UNREAL, path)))
NAME, ROOT = SPEC["name"], SPEC["folder"]
SRC = os.path.join(UNREAL, "WarlordsSpike", "SourceArt", NAME)
MASTER = "/Game/Warlords/Units/M_LightUnit"
PARENT = "/Game/Variant_Strategy/Blueprints/BP_StrategyUnit"
eal, mel = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
editor = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)


def master():
    """One material for all light units: colour, normal, and ORM."""
    if eal.does_asset_exist(MASTER):
        return eal.load_asset(MASTER)
    folder, name = MASTER.rsplit("/", 1)
    m = tools.create_asset(name, folder, unreal.Material, unreal.MaterialFactoryNew())
    P = unreal.MaterialProperty
    out = {}
    for i, kind in enumerate(("color", "normal", "orm")):
        e = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -500, 300 * i)
        e.set_editor_property("parameter_name", kind)
        e.set_editor_property("texture", eal.load_asset(f"{ROOT}/T_{NAME}_{kind}"))
        e.set_editor_property("sampler_type", matgraph.KINDS["mask" if kind == "orm" else kind][3])
        out[kind] = e
    for kind, pin, prop in (("color", "RGB", P.MP_BASE_COLOR), ("normal", "RGB", P.MP_NORMAL), ("orm", "R", P.MP_AMBIENT_OCCLUSION),
                            ("orm", "G", P.MP_ROUGHNESS), ("orm", "B", P.MP_METALLIC)):
        if not mel.connect_material_property(out[kind], pin, prop):
            raise RuntimeError(f"could not connect {kind}.{pin}")
    for usage in (unreal.MaterialUsage.MATUSAGE_SKELETAL_MESH, unreal.MaterialUsage.MATUSAGE_INSTANCED_SKINNED_MESH):
        mel.set_base_material_usage(m, usage)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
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


def import_mesh():
    task = unreal.AssetImportTask()
    ui = unreal.FbxImportUI()
    for key, value in dict(import_mesh=True, import_as_skeletal=True, mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH,
                           import_animations=True, import_materials=False, import_textures=False, create_physics_asset=False).items():
        ui.set_editor_property(key, value)
    for key, value in dict(filename=os.path.join(SRC, f"SK_{NAME}.fbx"), destination_path=ROOT, automated=True,
                           replace_existing=True, save=True, options=ui).items():
        task.set_editor_property(key, value)
    tools.import_asset_tasks([task])
    mesh = eal.load_asset(f"{ROOT}/SK_{NAME}")
    if not isinstance(mesh, unreal.SkeletalMesh):
        raise RuntimeError(f"no mesh; the folder has {eal.list_assets(ROOT)}")
    for p in eal.list_assets(ROOT):
        a = eal.load_asset(p)
        if isinstance(a, unreal.AnimSequence) and not a.get_name().startswith("A_"):
            new = f"{ROOT}/A_{NAME}_{a.get_name().rsplit('_', 1)[-1]}"
            if eal.does_asset_exist(new):
                eal.delete_asset(new)
            eal.rename_asset(a.get_path_name(), new)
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
    cdo.get_editor_property("character_movement").set_editor_property("max_walk_speed", SPEC["speed"])
    cdo.set_editor_property("Response Animation", clip(SPEC["attack"]))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp, only_if_is_dirty=False)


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
    yield from blueprint(mesh)
    print(f"{NAME} ready: {mesh.get_bounds().box_extent.z * 2:.0f} cm tall")


later = build()
