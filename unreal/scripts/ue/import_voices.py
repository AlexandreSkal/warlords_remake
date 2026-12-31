"""Import the unit voices of the Hub (slot voice/lines) for UWarVoices (T282).

  UE_ARGS=-nullrhi scripts/headless.sh scripts/ue/import_voices.py

The approved version of each unit, else its newest, becomes
/Game/Warlords/Voices/<unit>/<line>, where <unit> is its id in content/balance:
art filed under a code of WBC2, as dwarves/aaha, is the Harpy there (T709). Safe to run
again: only what changed is imported, and a line that is gone from the Hub leaves the game."""
import glob
import hashlib
import json
import os
import sys

import unreal

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), "..", "..", ".."))
MEDIA = os.environ.get("WARLORDS_MEDIA", os.path.expanduser("~/Projects/warlords-media"))
ROOT = "/Game/Warlords/Voices"
TAG = "WarlordsSource"  # what the asset was made from, to skip it the next time
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()

def ids():
    """The unit of the balance by its code in WBC2."""
    sheets = (json.load(open(path)) for path in glob.glob(os.path.join(REPO, "content", "balance", "units", "*.json")))
    return {sheet["reference"].lower(): sheet["id"] for sheet in sheets if sheet.get("reference")}


KNOWN = ids()
new, same, gone, missing = 0, 0, 0, []
for path in sorted(glob.glob(os.path.join(REPO, "content", "art", "*", "*", "art.json"))):
    race, unit = path.split(os.sep)[-3:-1]
    slot = json.load(open(path)).get("slots", {}).get("voice/lines")
    if not slot or not slot["versions"]:
        continue
    version = next((v for v in slot["versions"] if v["id"] == slot.get("approved")), slot["versions"][-1])
    folder, wanted = f"{ROOT}/{KNOWN.get(unit, unit)}", set()
    if unit in KNOWN:  # as it was until T709: nobody looked there
        for old in eal.list_assets(f"{ROOT}/{unit}", recursive=False):
            eal.delete_asset(old)
            gone += 1
        left = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir()), "Warlords", "Voices", unit)
        for file in glob.glob(os.path.join(left, "*.uasset")):  # the engine leaves the file of the last one
            os.remove(file)
    for item in version["files"]:
        line, kind = os.path.splitext(item["name"])
        if kind != ".wav" or line.endswith("-original"):
            continue
        wanted.add(line)
        asset = f"{folder}/{line}"
        wav = os.path.join(MEDIA, "art", race, unit, "voice", "lines", version["id"], item["name"])
        if not os.path.exists(wav):
            missing.append(wav)
            continue
        digest = hashlib.sha256(open(wav, "rb").read()).hexdigest()
        if eal.does_asset_exist(asset) and eal.get_metadata_tag(eal.load_asset(asset), TAG) == digest:
            same += 1
            continue
        task = unreal.AssetImportTask()
        for key, value in {"filename": wav, "destination_path": folder, "destination_name": line,
                           "replace_existing": True, "automated": True, "save": False}.items():
            task.set_editor_property(key, value)
        tools.import_asset_tasks([task])
        sound = eal.load_asset(asset)
        if not isinstance(sound, unreal.SoundWave):
            raise RuntimeError(f"not imported: {wav}")
        eal.set_metadata_tag(sound, TAG, digest)
        eal.save_loaded_asset(sound)
        new += 1
    if eal.does_directory_exist(folder):
        for old in eal.list_assets(folder, recursive=False):
            if old.split("/")[-1].split(".")[0] not in wanted:
                eal.delete_asset(old)
                gone += 1
    print(f"VOICES {KNOWN.get(unit, unit)}: {version['id']}, {len(wanted)} lines")
print(f"VOICES {new} imported, {same} unchanged, {gone} removed")
if missing:
    raise RuntimeError("missing in warlords-media: " + ", ".join(missing))
