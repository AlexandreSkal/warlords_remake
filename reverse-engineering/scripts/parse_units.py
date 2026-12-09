#!/usr/bin/env python3
"""Parse decoded WBC2 unit records (.arm, 332 bytes) and merge manual stats.

Usage: parse_units.py <extracted_dir>
Reads  <extracted_dir>/xcr/GameData/*.arm, xcr/System/Building.cfg and units.json
Writes <extracted_dir>/units-merged.json and prints manual/binary mismatches.

Field offsets were matched against the CHM manual tables (match rate in
parentheses, over 97 units found in both sources). Unlisted bytes are kept as
hex in "raw" for later mapping.
"""
import json
import re
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

from parse_buildings import cfg_section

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


def race_key(race):
    name = " ".join(race.casefold().split())
    if name.endswith("ves"):
        return name[:-3] + "f"
    return name.removesuffix("s")


def unit_key(race, name):
    plural = " ".join(race.casefold().split())
    race = race_key(race)
    name = " ".join(name.casefold().split())
    prefixes = [plural, race]
    if race.endswith("dwarf"):
        prefixes.append(race.removesuffix("dwarf") + "dwarven")
    for prefix in prefixes:
        if name.startswith(prefix + " "):
            name = name.removeprefix(prefix + " ")
            break
    name = name.replace(" ", "")
    return race, {"sorceror": "sorcerer"}.get(name, name)


SPECIAL_GROUPS = {"allies", "fliers", "unlockable"}


def read_unit_races(text):
    race_names = {}
    memberships = defaultdict(dict)
    shrine_units = set()
    race = None
    for line in cfg_section(text, "PRODUCTION"):
        if line.startswith("// ") and line[3:].strip():
            race = line[3:].strip()
            continue
        match = re.fullmatch(r"(B[A-Z0-9]{3})\s+([A-Z])\s+(.*?)\|.*", line)
        if not match:
            continue
        building, letter, slots = match.groups()
        if race:
            race_names[letter] = race
        for code in re.findall(r":(A[A-Z0-9]{3})\b", slots):
            if building == "BTEL":  # Elemental shrines are available to every faction.
                shrine_units.add(code)
            else:
                memberships[code][letter] = None

    for line in cfg_section(text, "DEPENDENCIES"):
        match = re.match(r"([A-Z]) (A[A-Z0-9]{3})\s*:", line)
        if match and match[2] not in shrine_units:
            memberships[match[2]][match[1]] = None
    for code, letters in memberships.items():
        for letter in letters:
            if letter not in race_names:
                print(f"warning: unknown faction letter {letter} for {code}")
    return {code: [race_names[letter] for letter in letters if letter in race_names]
            for code, letters in memberships.items()}


def attach_manual(merged, manual_rows):
    manual = defaultdict(list)
    for index, (race, row) in enumerate(manual_rows):
        manual[unit_key(race, row["name"])].append(index)

    reasons = Counter()
    matched = {}
    for key, indexes in manual.items():
        race, _ = manual_rows[indexes[0]]
        same_name = [unit for unit in merged if unit_key(race, unit["name"]) == key]
        candidates = [unit for unit in same_name
                      if any(race_key(member) == key[0] for member in unit["races"])]
        reason = "race and name"
        if race.casefold() in SPECIAL_GROUPS:
            candidates, reason = same_name, "manual group and name"
        if not candidates:
            reasons["no eligible race" if same_name else "no name candidate"] += len(indexes)
            continue
        pairs = list(match_rows(candidates, indexes, manual_rows))
        if pairs:
            reasons[reason if len(candidates) == len(indexes) == 1 else "unique hits"] += len(pairs)
        unresolved = sorted(set(indexes) - {index for _, index in pairs})
        if unresolved:
            reasons["unresolved collision"] += len(unresolved)
            codes = sorted(unit["code"] for unit in candidates)
            print(f"ambiguous {race} / {key[1]}: units={codes} rows={unresolved}")
        for unit, index in pairs:
            group, row = manual_rows[index]
            unit["manual_by_race"][group] = {**row, "manual_index": index}
            matched[index] = unit
    return matched, reasons


def match_rows(units, indexes, manual_rows):
    if len(units) == len(indexes) == 1:
        yield units[0], indexes[0]
        return
    units_by_hits, rows_by_hits = defaultdict(list), defaultdict(list)
    for unit in units:
        units_by_hits[unit["hits"]].append(unit)
    for index in indexes:
        hits = leading_int(manual_rows[index][1].get("Hits"))
        rows_by_hits[hits].append(index)
    for hits, candidates in units_by_hits.items():
        rows = rows_by_hits.get(hits, [])
        if hits is not None and len(candidates) == len(rows) == 1:
            yield candidates[0], rows[0]


def main() -> None:
    root = Path(sys.argv[1])
    cfg = (root / "xcr" / "System" / "Building.cfg").read_text(encoding="latin-1")
    races = read_unit_races(cfg)
    groups = json.loads((root / "units.json").read_text(encoding="utf-8"))
    manual_rows = [(group["race"], row) for group in groups for row in group["units"]]
    by_code, mismatches = {}, []
    for path in sorted((root / "xcr" / "GameData").iterdir(), key=lambda path: path.name):
        if path.suffix.lower() != ".arm":
            continue
        unit = parse_record(path.read_bytes())
        code = unit["code"]
        if code in by_code:
            kept = by_code[code]
            for field, value in unit.items():
                if field != "raw" and value != kept[field]:
                    print(f"  duplicate {code} {field}: "
                          f"{kept['file']}={kept[field]}, {path.name}={value}")
            if unit["raw"] != kept["raw"]:
                print(f"warning: duplicate {code} raw differs: {kept['file']}, {path.name}")
            kept["files"].append(path.name)
            continue
        unit["file"] = path.name
        unit["files"] = [path.name]
        by_code[code] = unit
    merged = list(by_code.values())
    for unit in merged:
        unit["races"] = races.get(unit["code"], [])
        unit["manual_by_race"] = {}
    matched, reasons = attach_manual(merged, manual_rows)
    for index, unit in matched.items():
        _, ref = manual_rows[index]
        checks = {f: leading_int(ref.get(key)) for f, (_, key) in FIELDS.items() if key}
        armor = ref.get("armor", {})
        for kind in ("piercing", "crushing", "slashing", "fire", "magic"):
            checks[f"armor_{kind}"] = leading_int(armor.get(kind))
        for res, letter in (("gold", "G"), ("metal", "M"), ("crystal", "C"), ("stone", "S")):
            checks[f"cost_{res}"] = ref.get("cost_parsed", {}).get(letter, 0)
        for field, expected in checks.items():
            if expected is not None and unit[field] != expected:
                mismatches.append((unit["code"], field, expected, unit[field]))
    (root / "units-merged.json").write_text(json.dumps(merged, indent=1), encoding="utf-8")
    print(f"{len(merged)} records, {len(matched)}/{len(manual_rows)} manual rows matched")
    for reason, count in sorted(reasons.items()):
        print(f"  {reason}: {count}")
    for code, field, expected, actual in mismatches:
        print(f"  mismatch {code}: {field} manual={expected} game={actual}")
    for index, (race, row) in enumerate(manual_rows):
        if index not in matched:
            print(f"  unmatched manual: {race} / {row['name']}")
    for unit in merged:
        if not unit["manual_by_race"]:
            print(f"  unmatched unit: {unit['code']} / {unit['name']}")


if __name__ == "__main__":
    main()
