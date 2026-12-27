"""Bring the music into the game, for UWarMusic (T556): the recordings of WBC2 (T557).

  UE_ARGS=-nullrhi scripts/headless.sh scripts/ue/import_music.py

They come from game-files/wbc2/Music and stay out of git and out of any release.
Once in each checkout; only what changed is imported."""
import hashlib
import os
import subprocess
import sys
import tempfile

import unreal

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), "..", "..", ".."))
MUSIC = next((p for p in (os.path.join(REPO, "game-files/wbc2/Music"), os.path.expanduser("~/Projects/warlords/game-files/wbc2/Music"))
              if os.path.isdir(p)), None)  # a worktree has no copy of the game
PIECES = {"intro": "Intro", "ambient-1": "Ambient1", "ambient-2": "Ambient2", "ambient-3": "Ambient3", "ambient-4": "Ambient4"}
QUIETER = "volume=-1.5dB"  # all alike: the peaks of two of them would be cut in 16 bits
FOLDER = "/Game/Warlords/Music"
TAG = "WarlordsSource"  # what the asset was made from, to skip it the next time
eal = unreal.EditorAssetLibrary


def bring(wav, name, digest):
    task = unreal.AssetImportTask()
    for key, value in {"filename": wav, "destination_path": FOLDER, "destination_name": name,
                       "replace_existing": True, "automated": True, "save": False}.items():
        task.set_editor_property(key, value)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    sound = eal.load_asset(f"{FOLDER}/{name}")
    if not isinstance(sound, unreal.SoundWave):
        raise RuntimeError(f"not imported: {wav}")
    sound.set_editor_property("looping", False)
    sound.set_editor_property("loading_behavior", unreal.SoundWaveLoadingBehavior.LOAD_ON_DEMAND)  # minutes long: from the disk, piece by piece
    eal.set_metadata_tag(sound, TAG, digest)
    eal.save_loaded_asset(sound)
    print(f"MUSIC {name}: {sound.get_editor_property('duration'):.0f} s")


if not MUSIC:
    raise RuntimeError("no game-files/wbc2/Music: the copy of WBC2 is missing")
with tempfile.TemporaryDirectory() as folder:
    for name, file in PIECES.items():
        source = f"{MUSIC}/{file}.mp3"
        digest = hashlib.sha256(open(source, "rb").read() + QUIETER.encode()).hexdigest()
        if eal.does_asset_exist(f"{FOLDER}/{name}") and eal.get_metadata_tag(eal.load_asset(f"{FOLDER}/{name}"), TAG) == digest:
            print(f"MUSIC {name}: unchanged")
            continue
        wav = f"{folder}/{name}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", source, "-af", QUIETER, "-c:a", "pcm_s16le", wav], check=True)
        bring(wav, name, digest)
