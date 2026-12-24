"""Take units out of the project that are not inside the unit standard (T180).

  scripts/headless.sh "scripts/ue/retire_units.py DwarfInfantry Skeleton2 --dry"
  scripts/headless.sh "scripts/ue/retire_units.py DwarfInfantry Skeleton2"

Names are folders of /Game/Warlords. Removes their units from the maps and
deletes the folders. Stops before deleting when something outside still uses
them, and names it; --dry only looks. Keep a copy of the folders first."""
import sys

import unreal

DRY = "--dry" in sys.argv
FOLDERS = [f"/Game/Warlords/{name}" for name in sys.argv[1:] if not name.startswith("--")]
MAPS = ["/Game/Warlords/Maps/L_TerrainLook", "/Game/Warlords/Maps/L_DarkPlains"]
SAMPLE = "/Game/ThirdPerson/Blueprints/BP_ThirdPerson"
eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
registry = unreal.AssetRegistryHelpers.get_asset_registry()


def inside(path):
    return any(path.startswith(folder + "/") for folder in FOLDERS)


for level in MAPS:
    if not eal.does_asset_exist(level):
        continue
    les.load_level(level)
    gone = [a for a in eas.get_all_level_actors() if inside(a.get_class().get_path_name())]
    print(f"{level}: {len(gone)} units")
    if gone and not DRY:
        for a in gone:
            eas.destroy_actor(a)
        les.save_current_level()

# The third person sample may still start with a retired body.
mode = eal.load_asset(SAMPLE + "GameMode") if eal.does_asset_exist(SAMPLE + "GameMode") else None
if mode and not DRY:
    cdo = unreal.get_default_object(unreal.BlueprintEditorLibrary.generated_class(mode))
    pawn = cdo.get_editor_property("default_pawn_class")
    if pawn and inside(pawn.get_path_name()):
        cdo.set_editor_property("default_pawn_class", eal.load_blueprint_class(SAMPLE + "Character"))
        unreal.BlueprintEditorLibrary.compile_blueprint(mode)
        eal.save_loaded_asset(mode, only_if_is_dirty=False)
        print("the third person sample has its own body again")

les.new_level("/Temp/Retire")  # so that no open map holds the assets
registry.scan_paths_synchronous(["/Game"], True)
options = unreal.AssetRegistryDependencyOptions()
users = set()
for folder in FOLDERS:
    for asset in eal.list_assets(folder, recursive=True):
        users |= {str(r) for r in registry.get_referencers(asset.split(".")[0], options) or [] if not inside(str(r))}
print("used by:", sorted(users) or "nothing else")
if not DRY:
    if users:
        raise RuntimeError("still in use, nothing deleted")
    for folder in FOLDERS:
        if eal.does_directory_exist(folder) and not eal.delete_directory(folder):
            raise RuntimeError(f"could not delete {folder}")
        print("deleted", folder)
