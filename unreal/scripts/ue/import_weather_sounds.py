"""Bring the sounds of rain and thunder into the game, for UWarWeather (T547, T573).

  python3 scripts/make_weather_sounds.py
  UE_ARGS=-nullrhi scripts/headless.sh scripts/ue/import_weather_sounds.py

/Game/Warlords/Weather/ours has the free recordings, and .../wbc2 those of WBC2 to
compare, equally loud, when they were extracted on this computer: they stay out of
git and out of any release. Once in each checkout; safe to run again."""
import os

import unreal

MEDIA = os.environ.get("WARLORDS_MEDIA", os.path.expanduser("~/Projects/warlords-media"))
OURS = os.path.join(MEDIA, "sounds", "weather")
NAMES = ["light", "storm"] + [f"{far}-{n}" for far in ("near", "far") for n in (1, 2, 3, 4)]
eal = unreal.EditorAssetLibrary


def bring(wav, folder, name):
    if not os.path.exists(wav):
        raise RuntimeError(f"missing: {wav}; run scripts/make_weather_sounds.py")
    task = unreal.AssetImportTask()
    for key, value in {"filename": wav, "destination_path": folder, "destination_name": name,
                       "replace_existing": True, "automated": True, "save": False}.items():
        task.set_editor_property(key, value)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    sound = eal.load_asset(f"{folder}/{name}")
    if not isinstance(sound, unreal.SoundWave):
        raise RuntimeError(f"not imported: {wav}")
    sound.set_editor_property("looping", name in ("light", "storm"))
    sound.set_editor_property("volume", 1.0)  # an older import had put another one here
    if name not in ("light", "storm"):  # its first moment is there before it is played
        sound.set_editor_property("loading_behavior", unreal.SoundWaveLoadingBehavior.RETAIN_ON_LOAD)
    eal.save_loaded_asset(sound)


wbc2 = os.path.isdir(os.path.join(OURS, "wbc2"))
for each in NAMES:
    bring(os.path.join(OURS, each + ".wav"), "/Game/Warlords/Weather/ours", each)
    if wbc2:
        bring(os.path.join(OURS, "wbc2", each + ".wav"), "/Game/Warlords/Weather/wbc2", each)
print("weather sounds: ours" + (" and wbc2" if wbc2 else "; no extracted WBC2 here"))
