#!/usr/bin/env python3
"""The picture of every upgrade of WBC2: researches and the next level of a building (T553).

Usage: build_upgrades.py <game_dir> <extracted_dir>
Reads  <game_dir>/Battlecry II.exe        the order of the pictures, one table of codes for each race
       <game_dir>/English/Help.cfg        names
       <extracted_dir>/xcr/System/Building.cfg, xcr/GlobalPict/Powerups<Race>.bmp
Writes <extracted_dir>/icons/upgrades/<race>/<CODE>.png and <extracted_dir>/upgrades.json, a list of
       { race, code, name, building (code of its level 1), number (on the picture, or null),
         drawing (code of the first upgrade with the same picture), icon }

FUN_004333c0 looks a code up in the table of its race; its place is the cell of the sheet
(FUN_004cf420 loads the sheets).
"""
import json
import re
import struct
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

sys.path.insert(0, str(Path(__file__).parent))
from build_icons import keyed  # noqa: E402
from parse_buildings import cfg_section, load_help  # noqa: E402

CELL = 90
BADGE = (55, 55)  # the circle with the number stands right of and below this
SAME = 6  # mean difference of two pictures that differ only in noise
# race: (sheet, address of its codes, address of how many)
RACES = {
    "humans": ("Human", 0x61ABA0, 0x61AC18), "dwarves": ("Dwarf", 0x61AC20, 0x61AC88), "undead": ("Undead", 0x61AC90, 0x61ACFC),
    "barbarians": ("Barbarian", 0x61AD00, 0x61AD98), "minotaurs": ("Minotaur", 0x61ADA0, 0x61AE14), "orcs": ("Orc", 0x61AE18, 0x61AE70),
    "high-elves": ("HighElf", 0x61AE78, 0x61AEFC), "wood-elves": ("WoodElf", 0x61AF00, 0x61AF84), "dark-elves": ("DarkElf", 0x61AF88, 0x61B008),
    "fey": ("Fey", 0x61B100, 0x61B194), "dark-dwarves": ("DarkDwarf", 0x61B010, 0x61B084), "daemons": ("Daemon", 0x61B088, 0x61B0FC),
}


def offsets(program: bytes):
    """Address in memory -> place in the file, from the sections of the program."""
    pe = struct.unpack_from("<I", program, 0x3C)[0]
    count, optional = struct.unpack_from("<H", program, pe + 6)[0], struct.unpack_from("<H", program, pe + 20)[0]
    base = struct.unpack_from("<I", program, pe + 52)[0]
    sections = [struct.unpack_from("<4I", program, pe + 24 + optional + 40 * index + 8) for index in range(count)]

    def place(address):
        for _, start, size, raw in sections:
            if start <= address - base < start + size:
                return address - base - start + raw
        raise ValueError(f"no section holds {address:#x}")
    return place


def read_table(program: bytes, place, codes: int, count: int) -> list:
    total = struct.unpack_from("<I", program, place(count))[0]
    start = place(codes)
    return [program[start + 4 * index:start + 4 * index + 4].decode("ascii") for index in range(total)]


def producers(cfg: str, letter: str) -> dict:
    """Upgrade -> level 1 of the building that offers it, for the race with this letter."""
    found, below = {}, {}
    for line in cfg_section(cfg, "PRODUCTION"):
        m = re.match(r"([A-Z0-9]{4}) ([A-Z]) (.*?)\|", line)
        if not m or m.group(2) != letter:
            continue
        code = below.get(m.group(1), m.group(1))
        for offer in (slot.split(":")[1] for slot in m.group(3).split()):
            if offer == "----" or offer[0] == "A":
                continue
            found.setdefault(offer, code)
            if offer[0] == "B":
                below[offer] = code
    return found


def cell(sheet: Image.Image, index: int) -> Image.Image:
    return sheet.crop((index * CELL, 0, (index + 1) * CELL, CELL))


def families(sheet: Image.Image, codes: list) -> list:
    """Neighbours with the same picture, whatever the number on it, or that are steps of one upgrade (PZE2 of the Fey is a little darker)."""
    def same(a, b):
        # The picture without the corner of the badge: its left part and its upper part.
        return all(max(ImageStat.Stat(ImageChops.difference(cell(sheet, a).convert("RGB").crop(box), cell(sheet, b).convert("RGB").crop(box))).mean) < SAME
                   for box in ((0, 0, BADGE[0], CELL), (0, 0, CELL, BADGE[1])))
    groups = []
    for index, code in enumerate(codes):
        before = codes[index - 1]
        if index and ((code[:3] == before[:3] and before[3:].isdigit() and code[3:] == str(int(before[3:]) + 1)) or same(index - 1, index)):
            groups[-1].append(code)
        else:
            groups.append([code])
    return groups


def rows_of(race: str, groups: list, made_by: dict, name) -> list:
    rows = []
    for group in groups:
        for index, code in enumerate(group):
            first = 2 if code[0] == "B" else 1  # a building starts at level 1
            rows.append({"race": race, "code": code, "name": name(code), "building": made_by.get(code),
                         "number": index + first if len(group) > 1 else None, "drawing": group[0],
                         "icon": f"icons/upgrades/{race}/{code}.png"})
    return rows


def main() -> None:
    game, root = Path(sys.argv[1]), Path(sys.argv[2])
    program = (game / "Battlecry II.exe").read_bytes()
    place = offsets(program)
    cfg = (root / "xcr/System/Building.cfg").read_text(encoding="latin-1")
    names = load_help(game / "English/Help.cfg")
    rows = []
    for race, (sheet_name, codes_at, count_at) in RACES.items():
        codes = read_table(program, place, codes_at, count_at)
        sheet = Image.open(root / f"xcr/GlobalPict/Powerups{sheet_name}.bmp").convert("RGB")
        if sheet.width != CELL * len(codes):
            raise ValueError(f"{race}: {len(codes)} codes for a sheet of {sheet.width / CELL} pictures")
        letter = re.search(rf"^{codes[0][:3]}0 ([A-Z]) ", cfg, re.M).group(1)
        mine = rows_of(race, families(sheet, codes), producers(cfg, letter), lambda code: names.get(code, {}).get("name") or code)
        folder = root / "icons/upgrades" / race
        folder.mkdir(parents=True, exist_ok=True)
        for index, row in enumerate(mine):
            keyed(cell(sheet, index)).save(folder / f"{row['code']}.png")
        rows += mine
        lost = [row["code"] for row in mine if not row["building"]]
        print(f"{race}: {len(mine)} upgrades, {len({row['drawing'] for row in mine})} drawings" + (f", no building offers {' '.join(lost)}" if lost else ""))
    (root / "upgrades.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
