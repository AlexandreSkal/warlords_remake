"""Bring the music into the game, for UWarMusic (T556).

  UE_ARGS=-nullrhi scripts/headless.sh scripts/ue/import_music.py

/Game/Warlords/Music/ours has the pieces of art/pipeline/music/make_music.py, and
.../wbc2 those of WBC2 to compare, as loud as ours: they stay out of git and out of
any release. Once in each checkout, and again when a piece changes;
only what changed is imported."""
import hashlib
import json
import os
import sys

import unreal

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), "..", "..", ".."))
MEDIA = os.environ.get("WARLORDS_MEDIA", os.path.expanduser("~/Projects/warlords-media"))
MUSIC = os.path.join(MEDIA, "sounds", "music")
TAG = "WarlordsSource"  # what the asset was made from, to skip it the next time
eal = unreal.EditorAssetLibrary


def bring(wav, folder, name, digest):
    task = unreal.AssetImportTask()
    for key, value in {"filename": wav, "destination_path": folder, "destination_name": name,
                       "replace_existing": True, "automated": True, "save": False}.items():
        task.set_editor_property(key, value)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    sound = eal.load_asset(f"{folder}/{name}")
    if not isinstance(sound, unreal.SoundWave):
        raise RuntimeError(f"not imported: {wav}")
    sound.set_editor_property("looping", False)
    sound.set_editor_property("loading_behavior", unreal.SoundWaveLoadingBehavior.LOAD_ON_DEMAND)  # minutes long: from the disk, piece by piece
    eal.set_metadata_tag(sound, TAG, digest)
    eal.save_loaded_asset(sound)
    print(f"MUSIC {folder.split('/')[-1]} {name}: {sound.get_editor_property('duration'):.0f} s")


missing = []
for each in json.load(open(os.path.join(REPO, "content/music/pieces.json")))["pieces"]:
    for whose, source in (("ours", f"{MUSIC}/{each}.wav"), ("wbc2", f"{MUSIC}/{each}-wbc2.wav")):
        if not os.path.exists(source):
            missing.append(source)
            continue
        digest = hashlib.sha256(open(source, "rb").read()).hexdigest()
        asset = f"/Game/Warlords/Music/{whose}/{each}"
        if eal.does_asset_exist(asset) and eal.get_metadata_tag(eal.load_asset(asset), TAG) == digest:
            print(f"MUSIC {whose} {each}: unchanged")
        else:
            bring(source, f"/Game/Warlords/Music/{whose}", each, digest)
if missing:
    raise RuntimeError("missing, run art/pipeline/music/make_music.py: " + ", ".join(missing))
