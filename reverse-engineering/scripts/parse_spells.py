#!/usr/bin/env python3
"""Parse WBC2 spells from English/Spells.txt and the Spells CHM manual.

Usage: parse_spells.py <game_dir> <extracted_dir>
Reads  <game_dir>/English/Spells.txt, <extracted_dir>/manuals/Battlecry_II_Spells/*.htm
Writes <extracted_dir>/spells.json

Spells.txt gives the in-game index, name and short description. Each school
page of the manual gives a level grid (level 1-4 columns) and a detail table
with mana, modifier and the Normal / Mastery / Grand Mastery effects.
"""
import html
import json
import re
import sys
from pathlib import Path

ABILITIES = {"Normal": "normal", "Mastery": "mastery", "Grand Mastery": "grand_mastery"}


def clean(fragment: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", fragment))).strip()


def rows(raw: str):
    for row in re.findall(r"(?is)<tr.*?</tr>", raw):
        yield [clean(c) for c in re.findall(r"(?is)<t[dh][^>]*>(.*?)</t[dh]>", row)]


def parse_school(raw: str) -> dict:
    spells, levels, current, in_details = {}, {}, None, False
    for cells in rows(raw):
        if cells[:2] == ["Spell", "Mana"]:
            in_details = True
            continue
        if not in_details:
            # Level grid: column index = level - 1. Rows may be partial.
            if cells and not cells[0].startswith("Level"):
                for col, name in enumerate(cells):
                    if name:
                        levels[name] = col + 1
            continue
        if len(cells) < 5:
            continue
        name, mana, mod, ability, desc = cells[:5]
        if name:
            current = spells.setdefault(name, {"name": name, "mana": mana, "modifier": mod})
        if current and ability in ABILITIES:
            current[ABILITIES[ability]] = desc
    for name, spell in spells.items():
        spell["level"] = levels.get(name)
    return spells


def main() -> None:
    game, root = Path(sys.argv[1]), Path(sys.argv[2])
    text = (game / "English" / "Spells.txt").read_text(encoding="latin-1")
    kv = dict(re.findall(r"^\[(\w+)\]\t(.*)$", text, re.M))
    index = {}
    for key, name in kv.items():
        m = re.match(r"SPELL_NAME_(\d+)$", key)
        if m:
            index[name.strip().lower()] = {"id": int(m.group(1)),
                                   "summary": kv.get(f"SPELL_DESC_{m.group(1)}", "").strip()}

    spells = []
    for page in sorted((root / "manuals" / "Battlecry_II_Spells").glob("*_Spells.htm")):
        school = page.stem.replace("_Spells", "")
        for spell in parse_school(page.read_text(encoding="latin-1")).values():
            spell["school"] = school
            spell.update(index.get(spell["name"].lower(), {"id": None, "summary": ""}))
            spells.append(spell)
    found = {s["name"].lower() for s in spells}
    for key, info in index.items():
        if key not in found:
            name = kv[f"SPELL_NAME_{info['id']:02d}"] if f"SPELL_NAME_{info['id']:02d}" in kv \
                else kv[f"SPELL_NAME_{info['id']}"]
            spells.append({"name": name.strip(), "school": None, **info})
    spells.sort(key=lambda s: (s["id"] is None, s["id"] or 0, s["name"]))
    (root / "spells.json").write_text(json.dumps(spells, indent=1), encoding="utf-8")
    print(f"{len(spells)} spells; {sum(s.get('school') is not None for s in spells)} with manual "
          f"details; {sum(s['id'] is None for s in spells)} manual-only")


if __name__ == "__main__":
    main()
