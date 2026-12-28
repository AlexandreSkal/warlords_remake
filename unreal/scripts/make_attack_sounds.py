#!/usr/bin/env python3
"""The sounds of a fight (T589): those of WBC2, all equally loud.

  python3 unreal/scripts/make_attack_sounds.py

Reads which ones from content/effects/attack-sounds.json and writes them into
~/Projects/warlords-media/sounds/attack. Then bring them into the game:
ue/import_attack_sounds.py. They stay out of git and out of any release.

Loudness is that of the loudest 50 ms without what is below 180 Hz, which the
speakers of a television hardly give (T573): the files of WBC2 differ by 15 dB."""
import json
import os
import subprocess
import sys
import wave

import numpy as np

RATE = 44100
LOUD = -13.0  # dB
PEAK = -1.0
REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.path.join(os.environ.get("WARLORDS_MEDIA", os.path.expanduser("~/Projects/warlords-media")), "sounds", "attack")
WBC2 = next((p for p in (os.path.join(r, "reverse-engineering/extracted/sounds/sfx") for r in (REPO, os.path.expanduser("~/Projects/warlords"))) if os.path.isdir(p)), None)


def names():
    with open(os.path.join(REPO, "content/effects/attack-sounds.json")) as f:
        table = json.load(f)
    found = set()
    for each in list(table["weapons"].values()) + list(table["missiles"].values()):
        found |= {each} if isinstance(each, str) else set(each.values())
    return sorted(found)


def read(path, *filters):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, *filters, "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, "<f4").astype(np.float64)


def loudest(x):
    part = RATE // 20
    power = np.convolve(np.pad(x, (0, part)) ** 2, np.ones(part) / part, "valid")
    return 10 * np.log10(power.max() + 1e-12)


def main():
    if not WBC2:
        sys.exit("no extracted WBC2 here: reverse-engineering/scripts/build_sounds.py")
    os.makedirs(OUT, exist_ok=True)
    theirs = {f.lower(): f for f in os.listdir(WBC2)}
    for name in names():
        path = os.path.join(WBC2, theirs[name.lower() + ".wav"])
        x = read(path)
        gain = LOUD - loudest(read(path, "-af", "highpass=f=180,highpass=f=180"))
        gain = min(gain, PEAK - 20 * np.log10(np.abs(x).max()))
        x = x * 10 ** (gain / 20)
        end = min(len(x), RATE // 200)
        x[-end:] *= np.linspace(1, 0, end)  # some stop in the middle of a wave: a click
        with wave.open(os.path.join(OUT, name + ".wav"), "wb") as f:
            f.setnchannels(1)
            f.setsampwidth(2)
            f.setframerate(RATE)
            f.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
        print(f"{name:12} {len(x) / RATE:5.2f} s  {gain:+5.1f} dB  now {loudest(x):6.1f}")


main()
