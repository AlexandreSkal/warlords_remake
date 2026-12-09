#!/usr/bin/env python3
"""Parse decoded WBC2 unit records (.arm, 332 bytes) and merge manual stats.

Usage: parse_units.py <extracted_dir>
Reads  <extracted_dir>/xcr/GameData/*.arm and <extracted_dir>/units.json
Writes <extracted_dir>/units-merged.json and prints manual/binary mismatches.

Field offsets were matched against the CHM manual tables (match rate in
parentheses, over 97 units found in both sources). Unlisted bytes are kept as
hex in "raw" for later mapping.
"""
import json
import re
import struct
import sys
from pathlib import Path

RECORD_SIZE = 332
FIELDS = {  # name: (offset, manual key or None)   all u16 little-endian
    "combat": (0x1E, "Combat"),       # 99%
    "speed": (0x20, "Speed"),         # 98%
    "hits": (0x24, "Hits"),           # 97%
    "armor_piercing": (0x28, None),   # 100%
    "armor_crushing": (0x2A, None),   # 99%
    "armor_slashing": (0x2C, None),   # 99%
    "armor_fire": (0x2E, None),       # 100%
    "armor_magic": (0x30, None),      # 99%
    "damage": (0x32, "Damage"),       # 99%
    "cost_gold": (0x5E, None),        # 98%
    "cost_metal": (0x60, None),       # 95%
    "cost_crystal": (0x62, None),     # 98%
    "cost_stone": (0x64, None),       # 100%
    "setup_points": (0xCA, "Setup Pts"),  # 100%
}
DAMAGE_TYPES = ["piercing", "crushing", "slashing", "fire", "magic"]


def leading_int(value):
    match = re.match(r"\d+", value or "")
    return int(match.group()) if match else None


def parse_record(data: bytes) -> dict:
    if len(data) != RECORD_SIZE:
        raise ValueError(f"unexpected record size {len(data)}")
    unit = {
        "code": data[0:4].decode("latin-1"),
        "name": data[6:30].split(b"\0")[0].decode("latin-1"),
    }
    for field, (offset, _) in FIELDS.items():
        unit[field] = struct.unpack_from("<H", data, offset)[0]
    damage_type = data[0x34]  # 99% match with manual P/C/S/F/M letters
    unit["damage_type"] = DAMAGE_TYPES[damage_type] if damage_type < 5 else None
    unit["missile_range"] = struct.unpack_from("<H", data, 0x36)[0]  # 96% match, 0 = melee
    unit["raw"] = data.hex()
    return unit


def main() -> None:
    root = Path(sys.argv[1])
    manual = {}
    for race in json.loads((root / "units.json").read_text(encoding="utf-8")):
        for u in race["units"]:
            manual.setdefault(u["name"].lower(), {**u, "race": race["race"]})
    merged, mismatches = [], []
    for path in sorted((root / "xcr" / "GameData").iterdir()):
        if path.suffix.lower() != ".arm":
            continue
        unit = parse_record(path.read_bytes())
        unit["file"] = path.name
        ref = manual.get(unit["name"].lower())
        if ref:
            unit["race"] = ref["race"]
            unit["manual"] = {k: v for k, v in ref.items() if k not in ("name", "race")}
            checks = {f: leading_int(ref.get(key)) for f, (_, key) in FIELDS.items() if key}
            armor = ref.get("armor", {})
            for kind in ("piercing", "crushing", "slashing", "fire", "magic"):
                checks[f"armor_{kind}"] = leading_int(armor.get(kind))
            for res, letter in (("gold", "G"), ("metal", "M"), ("crystal", "C"), ("stone", "S")):
                checks[f"cost_{res}"] = ref.get("cost_parsed", {}).get(letter, 0)
            for field, expected in checks.items():
                if expected is not None and unit[field] != expected:
                    mismatches.append((unit["name"], field, expected, unit[field]))
        merged.append(unit)
    (root / "units-merged.json").write_text(json.dumps(merged, indent=1), encoding="utf-8")
    print(f"{len(merged)} records, {sum('manual' in u for u in merged)} matched to manual")
    for name, field, expected, actual in mismatches:
        print(f"  mismatch {name}: {field} manual={expected} game={actual}")


if __name__ == "__main__":
    main()
