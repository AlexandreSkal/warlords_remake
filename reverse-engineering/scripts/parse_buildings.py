#!/usr/bin/env python3
"""Parse WBC2 buildings (.bui records + Building.cfg tech tree + Help.cfg text).

Usage: parse_buildings.py <game_dir> <extracted_dir>
Reads  <extracted_dir>/xcr/GameData/*.bui, <extracted_dir>/xcr/System/Building.cfg,
       <extracted_dir>/units-merged.json, <game_dir>/English/Help.cfg
Writes <extracted_dir>/buildings.json, <extracted_dir>/tech-tree.json

The .bui record (200 bytes) uses the unit (.arm) layout shifted by +6 bytes.
Offsets were inferred by comparing buildings with known relationships
(upgrade chains, race resources, walls/towers) and the unit layout; they are
not confirmed in code yet. All u16 little-endian.

Nine buildings have an older 1700-byte record. The loader (FUN_00417270) copies
the fields read here from the same offsets. Only the three that spells summon and
the Pyramid are taken; see notes/buildings.md for the others.
"""
import json
import re
import struct
import sys
from collections import Counter
from pathlib import Path

RECORD_SIZE = 200
OLD_RECORD_SIZE = 1700
OLD_RECORDS = {"BMBP", "BMCP", "BWBR", "BZPY"}  # Black Portal, Circle of Power, Wall of Thorns, Pyramid
FIELDS = {
    "build_time": 0x1A,
    "cost_gold": 0x1C, "cost_metal": 0x1E, "cost_crystal": 0x20, "cost_stone": 0x22,
    "combat": 0x24, "speed": 0x26, "unknown_0x28": 0x28, "hits": 0x2A, "unknown_0x2c": 0x2C,
    "armor_piercing": 0x2E, "armor_crushing": 0x30, "armor_slashing": 0x32,
    "armor_fire": 0x34, "armor_magic": 0x36,
    "damage": 0x38, "damage_type": 0x3A, "missile_range": 0x3C,
}
DAMAGE_TYPES = ["piercing", "crushing", "slashing", "fire", "magic"]


def load_help(path: Path) -> dict:
    """Help.cfg lines look like: [CODE_Name]<TAB>text."""
    entries = {}
    for line in path.read_text(encoding="latin-1").splitlines():
        m = re.match(r"\[([A-Z0-9]{4})_(\w+)\]\t?(.*)", line)
        if m:
            entries.setdefault(m.group(1), {})[m.group(2).lower()] = m.group(3).strip()
    return entries


def cfg_section(text: str, name: str) -> list:
    m = re.search(rf"\[{name}\](.*?)(?=^\[[A-Z]+\]|\Z)", text, re.S | re.M)
    return m.group(1).splitlines() if m else []


def parse_record(data: bytes) -> dict:
    rec = {"code": data[0:4].decode("latin-1"),
           "name": data[5:26].split(b"\0")[0].decode("latin-1")}
    for field, off in FIELDS.items():
        rec[field] = struct.unpack_from("<H", data, off)[0]
    dt = rec["damage_type"]
    rec["damage_type"] = DAMAGE_TYPES[dt] if rec["damage"] and dt < 5 else None
    rec["footprint"] = f"{data[0x3E]}x{data[0x3F]}"
    rec["raw"] = data.hex()
    return rec


def main() -> None:
    game, root = Path(sys.argv[1]), Path(sys.argv[2])
    help_text = load_help(game / "English" / "Help.cfg")
    cfg = (root / "xcr" / "System" / "Building.cfg").read_text(encoding="latin-1")
    unit_names = {u["code"]: u["name"] for u in
                  json.loads((root / "units-merged.json").read_text(encoding="utf-8"))}

    def label(code):
        return unit_names.get(code) or help_text.get(code, {}).get("name") or code

    buildings = {}
    for path in sorted((root / "xcr" / "GameData").iterdir()):
        if path.suffix.lower() != ".bui":
            continue
        size = path.stat().st_size
        if size == RECORD_SIZE or (size == OLD_RECORD_SIZE and path.stem.upper() in OLD_RECORDS):
            rec = parse_record(path.read_bytes()[:RECORD_SIZE])
            rec["description"] = help_text.get(rec["code"], {}).get("desc", "")
            buildings[rec["code"]] = rec

    races, current = {}, None
    for line in cfg_section(cfg, "CONSTRUCTION"):
        if line.startswith("// "):
            current = line[3:].strip()
            continue
        m = re.match(r"([A-Z])([01])\s+(.*)", line)
        if not (m and current):
            continue
        for slot in m.group(3).split():
            tier, code = slot.split(":")
            if code == "----":
                continue
            races.setdefault(current, []).append(
                {"code": code, "name": label(code), "tier": tier})
            b = buildings.get(code)
            if b is not None:
                b.setdefault("races", [])
                if current not in b["races"]:
                    b["races"].append(current)

    upgrade_parents = {}
    for line in cfg_section(cfg, "PRODUCTION"):
        m = re.match(r"([A-Z0-9]{4}) ([A-Z]) (.*?)\|(.*)", line)
        if not m or m.group(1) not in buildings:
            continue
        b = buildings[m.group(1)]
        # Code prefix tells the kind: A = unit, B = building (upgrade), P = improvement.
        codes = [s.split(":")[1] for s in m.group(3).split() if not s.endswith("----")]
        b["produces"] = [label(c) for c in codes if c.startswith("A")]
        upgrades = [c for c in codes if c.startswith("B")]
        b["upgrades_to"] = [label(c) for c in upgrades]
        for target in upgrades:
            if target in buildings:
                first = upgrade_parents.setdefault(target, b["code"])
                if first != b["code"]:
                    print(f"[buildings] second upgrade parent for {target}: {b['code']} (keeping {first})")
        b["improvements"] = [label(c) for c in codes if c.startswith("P")]
        b["requires"] = [label(c) for c in m.group(4).split()[:4] if c != "----"]

    chain_members = set(upgrade_parents) | set(upgrade_parents.values())
    labels = {}
    for code, building in buildings.items():
        lineage = [code]
        parent = upgrade_parents.get(code)
        while parent is not None:
            if parent in lineage:
                raise ValueError(f"cyclic building upgrade chain: {lineage}")
            lineage.append(parent)
            parent = upgrade_parents.get(parent)
        mine = re.fullmatch(r"BR[CGMS][012]", code)
        building["level"] = int(code[-1]) if mine else len(lineage) - 1
        building["upgrade_chain"] = code in chain_members
        labels[code] = (code[:3] if mine else lineage[-1], building["name"].strip().casefold())
        inherited = dict.fromkeys(race for step in reversed(lineage)
                                  for race in buildings[step].get("races", []))
        if inherited:
            building["races"] = list(inherited)

    label_counts = Counter(labels.values())
    for code, building in buildings.items():
        building["show_level"] = label_counts[labels[code]] > 1

    out = sorted(buildings.values(), key=lambda b: (b.get("races", ["~"])[0], b["code"]))
    (root / "buildings.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    (root / "tech-tree.json").write_text(json.dumps(
        [{"race": r, "buildings": items} for r, items in races.items()], indent=1), encoding="utf-8")
    print(f"{len(out)} buildings, {len(races)} races in tech tree")


if __name__ == "__main__":
    main()
