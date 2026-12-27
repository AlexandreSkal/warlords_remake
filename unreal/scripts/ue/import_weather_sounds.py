"""Bring the sounds of rain and thunder into the game, for UWarWeather (T547, T558).

  python3 scripts/make_weather_sounds.py
  UE_ARGS=-nullrhi scripts/headless.sh scripts/ue/import_weather_sounds.py

/Game/Warlords/Weather/ours has those of make_weather_sounds.py, free recordings, and .../wbc2
those of WBC2 to compare, when they were extracted on this computer: they stay out
of git and out of any release. Theirs are made as loud as ours, or the louder one
would seem the better one. Once in each checkout; safe to run again."""
import array
import os
import sys
import wave

import unreal

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), "..", "..", ".."))
MEDIA = os.environ.get("WARLORDS_MEDIA", os.path.expanduser("~/Projects/warlords-media"))
OURS = os.path.join(MEDIA, "sounds", "weather")
WBC2 = next((p for p in (os.path.join(r, "reverse-engineering/extracted/sounds/sfx") for r in (REPO, os.path.expanduser("~/Projects/warlords"))) if os.path.isdir(p)), None)
NAMES = ["light", "storm"] + [f"{far}-{n}" for far in ("near", "far") for n in (1, 2, 3, 4)]
THEIRS = dict(zip(NAMES, ["Rain", "Rain", "LightningH1", "LightningH2", "LightningM1", "LightningH2", "LightningL1", "LightningL2", "LightningM2", "LightningL2"]))
eal = unreal.EditorAssetLibrary


def loudness(path):
    """Its mean and its peak, of 1."""
    with wave.open(path) as f:
        raw = f.readframes(f.getnframes())
        part = [v / 32768 for v in array.array("h", raw)[::7]] if f.getsampwidth() == 2 else [v / 128 - 1 for v in raw[::7]]  # some of WBC2 have 8 bits
    return (sum(v * v for v in part) / len(part)) ** 0.5, max(map(abs, part))


def bring(wav, folder, name, volume=1.0):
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
    sound.set_editor_property("volume", volume)
    eal.save_loaded_asset(sound)


for each in NAMES:
    bring(os.path.join(OURS, each + ".wav"), "/Game/Warlords/Weather/ours", each)
    if WBC2:
        ours, theirs = os.path.join(OURS, each + ".wav"), os.path.join(WBC2, THEIRS[each] + ".wav")
        (mean, _), (their_mean, their_peak) = loudness(ours), loudness(theirs)
        volume = min(mean / their_mean, 1.5 / their_peak)  # played at 0.6 at most: the peak stays below 1
        if each in ("light", "storm"):
            volume *= 2  # one channel comes out 6 dB lower than our two, measured in a recording of the game; thunder came out even
        bring(theirs, "/Game/Warlords/Weather/wbc2", each, volume)
        print(f"wbc2 {each}: x {volume:.2f}")
print("weather sounds: ours" + (" and wbc2" if WBC2 else "; no extracted WBC2 here"))
