#!/usr/bin/env python3
"""Build the WBC2 sound catalog after parse_buildings.py.

Usage: build_sounds.py <game_dir> <extracted_dir>
"""
import argparse
import json
from pathlib import Path
import re

from cipher import decode
from xcr_tool import read_entries


KINDS = ("select", "order", "ready", "deathblow", "other")
WAV_NAME = re.compile(r"[a-z0-9_-]+\.wav", re.IGNORECASE | re.ASCII)
SPEECH_NAME = re.compile(r"([A-Z0-9]{4})([A-Za-z]+)([0-9]*)\.wav", re.IGNORECASE | re.ASCII)


def write_if_changed(path, data):
    if not path.is_file() or path.read_bytes() != data:
        path.write_bytes(data)


def extract_wavs(archive, destination):
    data = archive.read_bytes()
    destination.mkdir(parents=True, exist_ok=True)
    names = []
    rejected = []
    for entry in read_entries(data):
        name = entry["name"]
        if not WAV_NAME.fullmatch(name):
            rejected.append(name)
            print(f"[sounds] skipped {name}")
            continue
        start = entry["offset"]
        clip = data[start:start + entry["size"]]
        write_if_changed(destination / name, decode(clip) if entry["encoded"] else clip)
        names.append(name)
    return names, rejected


def catalog_speech(names):
    units = {}
    unmatched = []
    for name in sorted(names, key=str.casefold):
        if name.lower().startswith("system"):
            continue
        match = SPEECH_NAME.fullmatch(name)
        if not match:
            unmatched.append(name)
            continue
        code, kind, _ = match.groups()
        kind = kind.lower()
        groups = units.setdefault(code.upper(), {key: [] for key in KINDS})
        groups[kind if kind in KINDS else "other"].append(name)
    for groups in units.values():
        for names in groups.values():
            names.sort(key=lambda name: (
                SPEECH_NAME.fullmatch(name)[2].lower(), int(SPEECH_NAME.fullmatch(name)[3] or 0)
            ))
    return units, unmatched


def build_catalog(game, root):
    records = json.loads((root / "buildings.json").read_text(encoding="utf-8"))
    speech, rejected_speech = extract_wavs(game / "English" / "GameSpeech.xcr", root / "sounds" / "speech")
    sfx, rejected_sfx = extract_wavs(game / "SoundFX.xcr", root / "sounds" / "sfx")
    units, unmatched_speech = catalog_speech(speech)
    by_stem = {Path(name).stem.upper(): name for name in sfx}
    buildings = {}
    unmatched_buildings = []
    for code in sorted({record["code"] for record in records}):
        upper = code.upper()
        candidates = (upper, re.sub(r"[0-9]$", "X", upper), upper[:4])
        filename = next((by_stem[key] for key in candidates if key in by_stem), None)
        if filename:
            buildings[code] = filename
        else:
            unmatched_buildings.append(code)
    manifest = {
        "units": units,
        "buildings": buildings,
        "unmatched": {
            "buildings": unmatched_buildings,
            "speech": unmatched_speech,
            "rejected": rejected_speech + rejected_sfx,
        },
    }
    write_if_changed(root / "sounds.json", (json.dumps(manifest, indent=2) + "\n").encode("utf-8"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game_dir", type=Path)
    parser.add_argument("extracted_dir", type=Path)
    args = parser.parse_args()
    build_catalog(args.game_dir, args.extracted_dir)
