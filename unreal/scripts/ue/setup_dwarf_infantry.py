"""Import the Dwarf Infantry and make BP_DwarfUnit, an RTS unit (T134).

Runs inside the editor (scripts/run_py.sh). Needs the files written by
scripts/blender/export_dwarf_infantry.py in SourceArt/DwarfInfantry/.
Steps, each skipped when its result already exists:
1. import SK_DwarfInfantry.fbx (body, skeleton, Idle/Walk/Attack) to ROOT
   and each SK_DwarfInfantry_<gear>.fbx to ROOT/Gear/<gear>, on the dwarf
   skeleton when the importer accepts it (leader pose maps bones by name,
   so a separate but identical skeleton also works);
2. auto-generate IK Rigs and an IK Retargeter from Manny and retarget
   ABP_Unarmed (idle, walk, jog) onto the dwarf, as for the Skeleton;
3. create BP_DwarfUnit (child of the Strategy sample's BP_StrategyUnit)
   with the dwarf mesh, the retargeted Anim Blueprint, gear components
   Helmet, Weapon and Shield at tier 1 attached to Mesh, and the dwarf
   Attack as Response Animation (played when it reaches another unit).
The construction script (mesh and leader pose) is ue/dsl/BP_DwarfUnit.dsl,
written through Unreal MCP; Python cannot edit Blueprint graphs.
"""
import json
import os
import unreal

PROJECT_DIR = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
SRC = os.path.join(PROJECT_DIR, "SourceArt/DwarfInfantry")
ROOT = "/Game/Warlords/DwarfInfantry"
ANIMS = ROOT + "/Anims"
MANNY = "/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple"
ABP_UNARMED = "/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed"
UNIT_PARENT = "/Game/Variant_Strategy/Blueprints/BP_StrategyUnit"
# Tier 1 gear per component; ids match gear-tiers.json.
GEAR = {"Helmet": "helmet_t1", "Weapon": "axe_t1", "Shield": "shield_t1"}
ALL_GEAR = ("helmet_t1", "helmet_t2", "axe_t1", "axe_t2", "shield_t1")
# The sample runs units at 600 cm/s (Manny's jog). A dwarf walks: at this
# speed the retargeted blend space plays the walk, not the jog.
WALK_SPEED = 200.0

eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.SubobjectDataBlueprintFunctionLibrary


def log(msg):
    print(f"[dwarf] {msg}")


def first(folder, cls):
    if not eal.does_directory_exist(folder):
        return None
    for path in eal.list_assets(folder, recursive=False):
        asset = eal.load_asset(path)
        if isinstance(asset, cls):
            return asset
    return None


def import_fbx(filename, folder, skeleton=None, animations=True):
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", os.path.join(SRC, filename))
    task.set_editor_property("destination_path", folder)
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("save", True)
    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_mesh", True)
    ui.set_editor_property("import_as_skeletal", True)
    ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_SKELETAL_MESH)
    ui.set_editor_property("import_animations", animations)
    ui.set_editor_property("import_materials", True)
    ui.set_editor_property("import_textures", True)
    if skeleton:
        ui.set_editor_property("skeleton", skeleton)
    task.set_editor_property("options", ui)
    tools.import_asset_tasks([task])
    log(f"imported {filename}: {list(task.get_editor_property('imported_object_paths'))}")


def import_all():
    body = first(ROOT, unreal.SkeletalMesh)
    if body:
        log(f"body already imported: {body.get_path_name()}")
    else:
        import_fbx("SK_DwarfInfantry.fbx", ROOT)
        body = first(ROOT, unreal.SkeletalMesh)
        if not body:
            raise RuntimeError("no skeletal mesh after the body import")
    # A physics asset gives the body its animated bounds. Without one the
    # virtual shadow map cache is not cleared where the dwarf walked and
    # leaves black blocks behind it (T134).
    if not body.get_editor_property("physics_asset"):
        pa = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem).create_physics_asset(body, True, 0)
        eal.save_loaded_asset(pa)
        eal.save_loaded_asset(body)
        log(f"physics asset {pa.get_path_name()}")
    skeleton = body.get_editor_property("skeleton")
    gear = {}
    for gid in ALL_GEAR:
        folder = f"{ROOT}/Gear/{gid}"
        mesh = first(folder, unreal.SkeletalMesh)
        if not mesh:
            import_fbx(f"SK_DwarfInfantry_{gid}.fbx", folder, skeleton, animations=False)
            mesh = first(folder, unreal.SkeletalMesh)
        if not mesh:
            raise RuntimeError(f"no skeletal mesh after the {gid} import")
        same = mesh.get_editor_property("skeleton") == skeleton
        log(f"gear {gid}: {mesh.get_path_name()} ({'dwarf skeleton' if same else 'own skeleton, same bones'})")
        gear[gid] = mesh
    anims = {}
    for path in eal.list_assets(ROOT, recursive=False):
        a = eal.load_asset(path)
        if isinstance(a, unreal.AnimSequence):
            for name in ("Idle", "Walk", "Attack"):
                if a.get_name().endswith(name):
                    anims[name] = a
    log(f"animations: { {k: v.get_path_name() for k, v in anims.items()} }")
    return body, gear, anims


def make_asset(name, folder, cls, factory):
    path = f"{folder}/{name}"
    if eal.does_asset_exist(path):
        return eal.load_asset(path), False
    return tools.create_asset(name, folder, cls, factory), True


def retarget(manny, body):
    src_rig, n1 = make_asset("IK_Manny_Source", ROOT, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
    dst_rig, n2 = make_asset("IK_DwarfInfantry", ROOT, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
    rtg, n3 = make_asset("RTG_Manny_To_DwarfInfantry", ROOT, unreal.IKRetargeter, unreal.IKRetargetFactory())
    if n1 and n2 and n3:
        res = unreal.IKRetargetBatchOperation.auto_generate_retarget_assets(manny, body, src_rig, dst_rig, rtg)
        log(f"templates: source={res.get_editor_property('source_template_name')} "
            f"target={res.get_editor_property('target_template_name')}")
        for a in (src_rig, dst_rig, rtg):
            eal.save_loaded_asset(a)
    existing = eal.list_assets(ANIMS, recursive=True) if eal.does_directory_exist(ANIMS) else []
    if not any("ABP_Unarmed" in p for p in existing):
        inputs = unreal.IKRetargetBatchOperationInputs()
        inputs.set_editor_property("assets_to_retarget", [eal.find_asset_data(ABP_UNARMED)])
        inputs.set_editor_property("source_mesh", manny)
        inputs.set_editor_property("target_mesh", body)
        inputs.set_editor_property("ik_retarget_asset", rtg)
        inputs.set_editor_property("include_referenced_assets", True)
        inputs.set_editor_property("target_path", ANIMS)
        inputs.set_editor_property("suffix", "_Dwarf")
        for r in unreal.IKRetargetBatchOperation.run_batch_retarget_with_results(inputs):
            log(f"retarget {r.get_editor_property('source_asset').asset_name} -> {r.get_editor_property('status')}")
        eal.save_directory(ANIMS)
    for p in eal.list_assets(ANIMS, recursive=True):
        a = eal.load_asset(p)
        if isinstance(a, unreal.AnimBlueprint):
            return a
    raise RuntimeError("no retargeted Anim Blueprint")


def handles_by_name(bp):
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    out = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        data = lib.get_data(h)
        out[str(lib.get_variable_name(data))] = h
    return sds, out


def unit_blueprint(body, abp, gear, anims):
    path = f"{ROOT}/BP_DwarfUnit"
    if eal.does_asset_exist(path):
        bp = eal.load_asset(path)
    else:
        factory = unreal.BlueprintFactory()
        factory.set_editor_property("parent_class", eal.load_blueprint_class(UNIT_PARENT))
        bp = tools.create_asset("BP_DwarfUnit", ROOT, unreal.Blueprint, factory)
    sds, handles = handles_by_name(bp)
    parent = handles.get("Mesh") or handles.get("CharacterMesh0")
    if parent is None:
        raise RuntimeError(f"no Mesh component in BP_DwarfUnit ({sorted(handles)})")
    for comp, gid in GEAR.items():
        if comp not in handles:
            params = unreal.AddNewSubobjectParams(parent_handle=parent, new_class=unreal.SkeletalMeshComponent,
                                                  blueprint_context=bp)
            handle, fail = sds.add_new_subobject(params)
            if not lib.is_handle_valid(handle):
                raise RuntimeError(f"could not add {comp}: {fail}")
            sds.rename_subobject(handle, unreal.Text(comp))
            handles[comp] = handle
        obj = lib.get_object(lib.get_data(handles[comp]))
        obj.set_skeletal_mesh_asset(gear[gid])
        obj.set_collision_profile_name("NoCollision")
        log(f"component {comp} -> {gid}")
    cls = unreal.BlueprintEditorLibrary.generated_class(bp)
    cdo = unreal.get_default_object(cls)
    mesh = cdo.get_editor_property("mesh")
    mesh.set_skeletal_mesh_asset(body)
    mesh.set_editor_property("anim_class", unreal.BlueprintEditorLibrary.generated_class(abp))
    cdo.get_editor_property("character_movement").set_editor_property("max_walk_speed", WALK_SPEED)
    log(f"max walk speed {WALK_SPEED} cm/s")
    if "Attack" in anims:
        for prop in ("Response Animation", "ResponseAnimation", "response_animation"):
            try:
                cdo.set_editor_property(prop, anims["Attack"])
                log(f"Response Animation = {anims['Attack'].get_path_name()}")
                break
            except Exception:  # noqa: BLE001 - Blueprint variable names vary
                continue
        else:
            log("could not set Response Animation; set it in the Blueprint defaults")
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp, only_if_is_dirty=False)
    log(f"blueprint {path}")


def main():
    if not os.path.exists(os.path.join(SRC, "SK_DwarfInfantry.fbx")):
        raise RuntimeError(f"export first: blender ... export_dwarf_infantry.py -- {SRC}")
    manny = eal.load_asset(MANNY)
    body, gear, anims = import_all()
    box = body.get_bounds().box_extent
    log(f"body height {box.z * 2:.1f} cm (expected 135 + helmet)")
    abp = retarget(manny, body)
    unit_blueprint(body, abp, gear, anims)
    log(json.dumps({"next": "write dsl/BP_DwarfUnit.dsl via Unreal MCP, then run add_dwarf_units.py"}))
    log("done")


main()
