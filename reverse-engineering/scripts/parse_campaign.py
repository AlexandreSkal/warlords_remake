"""Extract the WBC2 campaign map of Etheria.

Usage: parse_campaign.py GAME_DIR EXTRACTED_DIR

Reads Data/Etheria.cmp (one 0x104C-byte record per province), Data/Etheria.prv
(800x600 province index, stored column by column), English/Etheria.cfg and
English/Game.txt, plus Army.cfg and Camp_BG_on.bmp from the extracted XCR
archives. Writes campaign.json, campaign/map.png and campaign/regions.png,
where the red channel of regions.png holds the province index (255: none).
Offsets come from FUN_00578000 and its helpers; see notes/campaign.md.
"""
import json
import re
import struct
import sys
from pathlib import Path

from PIL import Image

RECORD = 0x104C
WIDTH, HEIGHT = 800, 600
RACES = ["Humans", "Dwarves", "Undead", "Barbarians", "Minotaurs", "Orcs", "High Elves",
         "Wood Elves", "Dark Elves", "Fey", "Dark Dwarves", "Daemons"]
UNLOCK_UNIT = 11


def strings(path, pattern):
    if not path.exists():
        return {}
    found = {}
    for line in path.read_text(encoding="latin-1").splitlines():
        match = re.match(pattern, line)
        if match:
            found[match.group(1)] = match.group(2).strip()
    return found


def army_names(path):
    names = {}
    inside = False
    for line in path.read_text(encoding="latin-1").splitlines():
        if line.startswith("["):
            inside = line.strip() == "[ARMIES]"
            continue
        tokens = line.split()
        if inside and len(tokens) > 8 and tokens[0].isdigit():
            names[int(tokens[0])] = " ".join(tokens[8:])
    return names


def text(record, offset, size):
    return record[offset:offset + size].split(b"\0")[0].decode("latin-1").strip()


def bonus_text(texts, units, kind, value, capital, race):
    if kind == 0 and capital and 0 <= race < len(RACES):
        line = texts.get(f"{794 + race:04d}")
    else:
        line = texts.get(f"{683 + kind:04d}")
        if line and kind == UNLOCK_UNIT:
            line = line.replace("%s", units.get(value, f"unit {value}"))
        elif line:
            line = line.replace("%d", str(value))
    if not line:
        return f"Unknown bonus {kind} ({value})"
    return line.removeprefix("Bonus: ").strip()


def main(game, out):
    data = (game / "Data" / "Etheria.cmp").read_bytes()
    count = len(data) // RECORD
    config = game / "English" / "Etheria.cfg"
    names = strings(config, r"\[CAMP_PROVNAME_(\d{3})\]\s*(.*)")
    descriptions = strings(config, r"\[CAMP_PROVDESC_(\d{3})\]\s*(.*)")
    rules = strings(config, r"\[CAMP_SCENRUL(\d_\d{3})\]\s*(.*)")
    victory = strings(config, r"\[CAMP_SCENVIC(\d_\d{3})\]\s*(.*)")
    texts = strings(game / "English" / "Game.txt", r"\[(\d{4})\]\s*(.*)")
    units = army_names(out / "xcr" / "System" / "Army.cfg")

    provinces = []
    for index in range(count):
        record = data[index * RECORD:(index + 1) * RECORD]
        key = f"{index:03d}"
        x, y, owner, capital = struct.unpack_from("<hhhh", record, 0x140)
        race = struct.unpack_from("<h", record, 0x14A)[0]
        links = struct.unpack_from("<h", record, 0x168)[0]
        neighbours = list(struct.unpack_from(f"<{max(0, min(links, 8))}h", record, 0x158))
        tribute, kind, value = struct.unpack_from("<hhi", record, 0x1040)
        provinces.append({
            "id": index,
            "name": names.get(key) or text(record, 0, 0x40),
            "description": descriptions.get(key) or text(record, 0x40, 0x100),
            "x": x, "y": y,
            "capital": bool(capital),
            "race": RACES[race] if 0 <= race < len(RACES) else None,
            "owner": RACES[owner] if 0 <= owner < len(RACES) else None,
            "neighbours": sorted(set(n for n in neighbours if 0 <= n < count and n != index)),
            "tribute": tribute,
            "bonus_type": kind,
            "bonus_value": value,
            "bonus": bonus_text(texts, units, kind, value, capital, race),
            "rules": [rules[k] for k in sorted(rules) if k.endswith("_" + key)],
            "victory": list(dict.fromkeys(victory[k] for k in sorted(victory) if k.endswith("_" + key))),
        })

    (out / "campaign").mkdir(parents=True, exist_ok=True)
    regions = (game / "Data" / "Etheria.prv").read_bytes()
    mask = Image.frombytes("L", (HEIGHT, WIDTH), regions[:WIDTH * HEIGHT]).transpose(Image.Transpose.TRANSPOSE)
    zero = Image.new("L", mask.size, 0)
    Image.merge("RGB", (mask, zero, zero)).save(out / "campaign" / "regions.png")
    Image.open(out / "xcr" / "English" / "Text" / "Camp_BG_on.bmp").convert("RGB").save(out / "campaign" / "map.png")
    (out / "campaign.json").write_text(json.dumps(provinces, indent=2) + "\n", encoding="utf-8")
    print(f"campaign: {count} provinces")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
