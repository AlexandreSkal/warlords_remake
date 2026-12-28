"""Bring the sounds of a fight into the game, for UWarClash (T589).

  python3 scripts/make_attack_sounds.py
  UE_ARGS=-nullrhi scripts/headless.sh scripts/ue/import_attack_sounds.py

/Game/Warlords/Attack has those of WBC2: out of git and out of any release.
Once in each checkout; safe to run again."""
import glob
import os

import unreal

FROM = os.path.join(os.environ.get("WARLORDS_MEDIA", os.path.expanduser("~/Projects/warlords-media")), "sounds", "attack")
FOLDER = "/Game/Warlords/Attack"
eal = unreal.EditorAssetLibrary

files = sorted(glob.glob(os.path.join(FROM, "*.wav")))
if not files:
    raise RuntimeError(f"nothing in {FROM}; run scripts/make_attack_sounds.py")
for wav in files:
    name = os.path.splitext(os.path.basename(wav))[0]
    task = unreal.AssetImportTask()
    for key, value in {"filename": wav, "destination_path": FOLDER, "destination_name": name,
                       "replace_existing": True, "automated": True, "save": False}.items():
        task.set_editor_property(key, value)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    sound = eal.load_asset(f"{FOLDER}/{name}")
    if not isinstance(sound, unreal.SoundWave):
        raise RuntimeError(f"not imported: {wav}")
    sound.set_editor_property("loading_behavior", unreal.SoundWaveLoadingBehavior.RETAIN_ON_LOAD)  # a blow cannot wait for the disk
    eal.save_loaded_asset(sound)
print(f"attack sounds: {len(files)}")
