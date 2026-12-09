#!/usr/bin/env python3
"""Build reference icons for units, buildings, spells and heroes.

Usage: build_icons.py <extracted_dir>
Reads  <extracted_dir>/xcr/GamePicts/<CODE>i.RLE  (interface sheet; top block = portrait)
       <extracted_dir>/xcr/GlobalPict/SSPSpellSpheres.bmp (one icon per hero class)
       <extracted_dir>/xcr/HeroFaces/<Name>.bmp
Writes <extracted_dir>/icons/{units,buildings,spells,heroes}/*.png and adds an
"icon" field (path relative to <extracted_dir>) to units-merged.json,
buildings.json, spells.json, hero-classes.json and hero-races.json.
"""
import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from rle_sprite import decode  # noqa: E402

# Column of SSPSpellSpheres.bmp (second row) for each spell school, taken from
# the hero class that owns the school (same order as CLASS_TEXT_* in Skills.cfg).
SCHOOL_COLUMN = {"Common": 0, "Necromancy": 1, "Illusion": 2, "Pyromancy": 3, "Alchemy": 4,
                 "Summoning": 5, "Nature": 7, "Rune": 14, "Healing": 15, "Chaos": 16, "Ice": 18}
SPHERE_CELL = (46, 31)
FACE_NAMES = {"Fighter": "Warrior", "Paladin": "Priest", "Ice Mage": "IceMage", "Deathknight": "DeathKnight", "Dark Elf": "DarkElf",
              "High Elf": "HighElf", "Wood Elf": "WoodElf", "Dark Dwarf": "DarkDwarf", "Fey": "Faery"}
MAGENTA = (255, 0, 255)


def portrait(sheet: Image.Image) -> Image.Image:
    """Top block of an interface sheet: rows down to the first empty row, trimmed."""
    alpha = sheet.getchannel("A")
    width, height = sheet.size
    top = next((y for y in range(height) if alpha.crop((0, y, width, y + 1)).getbbox()), None)
    if top is None:
        return None
    bottom = next((y for y in range(top, height) if not alpha.crop((0, y, width, y + 1)).getbbox()), height)
    block = sheet.crop((0, top, width, bottom))
    return block.crop(block.getbbox())


def keyed(image: Image.Image) -> Image.Image:
    """Make magenta pixels transparent (the game's colour key for BMPs)."""
    rgba = image.convert("RGBA")
    rgba.putdata([(0, 0, 0, 0) if p[:3] == MAGENTA else p for p in rgba.get_flattened_data()])
    return rgba


def update(path: Path, key, icon_for) -> int:
    rows = json.loads(path.read_text(encoding="utf-8"))
    count = 0
    for row in rows:
        icon = icon_for(row.get(key))
        row["icon"] = icon
        count += icon is not None
    path.write_text(json.dumps(rows, indent=1), encoding="utf-8")
    return count


def main() -> None:
    root = Path(sys.argv[1])
    picts, icons = root / "xcr" / "GamePicts", root / "icons"
    sheets = {p.stem[:-1].upper(): p for p in picts.iterdir()
              if p.suffix.lower() == ".rle" and p.stem.lower().endswith("i") and len(p.stem) == 5}

    def sprite_icon(kind):
        def icon_for(code):
            source = sheets.get((code or "").upper())
            if source is None:
                return None
            target = icons / kind / f"{code.upper()}.png"
            if not target.exists():
                image = portrait(decode(source.read_bytes()))
                if image is None:
                    return None
                target.parent.mkdir(parents=True, exist_ok=True)
                image.save(target)
            return target.relative_to(root).as_posix()
        return icon_for

    spheres = Image.open(root / "xcr" / "GlobalPict" / "SSPSpellSpheres.bmp").convert("RGBA")
    (icons / "spells").mkdir(parents=True, exist_ok=True)

    def school_icon(school):
        if school not in SCHOOL_COLUMN:
            return None
        target = icons / "spells" / f"{school}.png"
        if not target.exists():
            w, h = SPHERE_CELL
            x = SCHOOL_COLUMN[school] * w
            spheres.crop((x, h, x + w, 2 * h)).save(target)
        return target.relative_to(root).as_posix()

    faces = root / "xcr" / "HeroFaces"
    (icons / "heroes").mkdir(parents=True, exist_ok=True)

    def face_icon(name):
        file_name = FACE_NAMES.get(name, (name or "").replace(" ", ""))
        source = faces / f"{file_name}.bmp"
        if not source.exists():
            return None
        target = icons / "heroes" / f"{file_name}.png"
        if not target.exists():
            keyed(Image.open(source)).save(target)
        return target.relative_to(root).as_posix()

    report = {
        "units": update(root / "units-merged.json", "code", sprite_icon("units")),
        "buildings": update(root / "buildings.json", "code", sprite_icon("buildings")),
        "spells": update(root / "spells.json", "school", school_icon),
        "hero classes": update(root / "hero-classes.json", "name", face_icon),
        "hero races": update(root / "hero-races.json", "race", face_icon),
    }
    print(", ".join(f"{k}: {v}" for k, v in report.items()))


if __name__ == "__main__":
    main()
