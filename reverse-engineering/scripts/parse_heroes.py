#!/usr/bin/env python3
"""Build WBC2 hero reference data.

Usage: parse_heroes.py <game_dir> <extracted_dir>
Reads  reverse-engineering/transcribed/heroes-card.json (hand transcription of the
       scanned reference card), <game_dir>/English/Skills.cfg (all hero texts),
       <extracted_dir>/xcr/System/Item.cfg (treasure items).
Writes <extracted_dir>/hero-classes.json, hero-races.json, hero-abilities.json,
       hero-skills.json, items.json  (JSON arrays, one record per row)
"""
import json
import re
import sys
from pathlib import Path

CARD = Path(__file__).resolve().parents[1] / "transcribed" / "heroes-card.json"
# Order of CLASS_TEXT_000..019 in English/Skills.cfg.
CLASS_ORDER = ["Archmage", "Necromancer", "Illusionist", "Pyromancer", "Alchemist", "Summoner",
               "Paladin", "Druid", "Fighter", "Barbarian", "Ranger", "Thief", "Assassin", "Bard",
               "Runemaster", "Healer", "Shaman", "Merchant", "Ice Mage", "Deathknight"]
ITEM_TYPES = ["Sword", "Staff", "Armor", "Necklace", "Shield", "Ring", "Crown", "Helm", "Banner", "Boots"]
ITEM_POWERS = {1: "Combat", 2: "Health", 3: "Training", 4: "Conversion", 5: "Speed", 6: "Resistance",
               7: "Morale", 8: "Magery", 10: "Command", 11: "Merchant"}


def load_cfg_text(path: Path) -> dict:
    return dict(re.findall(r"^\[(\w+)\]\t(.*)$", path.read_text(encoding="latin-1"), re.M))


def indexed(kv: dict, prefix: str) -> list:
    keys = sorted((int(k[len(prefix):]), v.strip()) for k, v in kv.items() if k.startswith(prefix))
    return [v for _, v in keys]


def main() -> None:
    game, out = Path(sys.argv[1]), Path(sys.argv[2])
    card = json.loads(CARD.read_text(encoding="utf-8"))
    kv = load_cfg_text(game / "English" / "Skills.cfg")
    ability_text = dict(zip(indexed(kv, "SPECL_HEAD_"), indexed(kv, "SPECL_TEXT_")))
    class_text = indexed(kv, "CLASS_TEXT_")

    abilities, missing = [], []
    for owner, rows in card["abilities"].items():
        if owner.startswith("_"):
            continue
        kind, name = owner.split(":")
        for ability, aps in rows:
            desc = ability_text.get(ability)
            if desc is None:
                missing.append(ability)
            abilities.append({"name": ability, "owner_type": kind, "owner": name,
                              "ap_cost": aps, "description": desc or ""})

    classes = []
    for name, info in card["classes"].items():
        caps = card["stat_caps"][name]
        blurb = class_text[CLASS_ORDER.index(name)] if name in CLASS_ORDER else ""
        classes.append({
            "name": name, **info,
            "races": info["races"] if isinstance(info["races"], str) else ", ".join(info["races"]),
            "description": blurb,
            **{f"cap_{s}": v[0] for s, v in caps.items()},
            "primary_stats": ", ".join(s.upper() for s, v in caps.items() if v[1] == "P"),
            "secondary_stats": ", ".join(s.upper() for s, v in caps.items() if v[1] == "S"),
            "abilities": ", ".join(a for a, _ in card["abilities"].get(f"class:{name}", [])),
        })

    race_key = {"Daemon": "Daemon", "Barbarian": "Barbarian"}
    races = [{"race": race, **{f"{k}_stars": v for k, v in stars.items()},
              "abilities": ", ".join(a for a, _ in card["abilities"].get(f"race:{race_key.get(race, race)}", []))}
             for race, stars in card["race_stat_stars"].items()]

    skill_names = indexed(kv, "SKILL_HEAD_")
    skill_desc = indexed(kv, "SKILL_TEXT_")
    abbrev = {"ST": "STR", "DX": "DEX", "IQ": "INT", "CH": "CHA"}

    def terms(formula):
        return sorted(abbrev.get(t, t) for t in (formula or "").split("+"))

    skills = [{"skill": n, "formula_card": card["skill_formulas_card"].get(n),
               "formula_pdf_manual": card["skill_formulas_pdf_manual"].get(n),
               "formulas_agree": terms(card["skill_formulas_card"].get(n)) ==
               terms(card["skill_formulas_pdf_manual"].get(n)),
               "description": d} for n, d in zip(skill_names, skill_desc)]

    items = []
    cfg = (out / "xcr" / "System" / "Item.cfg").read_text(encoding="latin-1")
    for m in re.finditer(r"^(\d{3}) (\d) (\d) (\d\d) (\d+) (.+?)\s*$", cfg, re.M):
        items.append({"id": int(m.group(1)), "name": m.group(6),
                      "type": ITEM_TYPES[int(m.group(2))], "power": ITEM_POWERS.get(int(m.group(4)), m.group(4)),
                      "value": int(m.group(5))})

    for name, rows in (("hero-classes", classes), ("hero-races", races), ("hero-abilities", abilities),
                       ("hero-skills", skills), ("items", items)):
        (out / f"{name}.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    print(f"{len(classes)} classes, {len(races)} races, {len(abilities)} abilities, "
          f"{len(skills)} skills, {len(items)} items")
    if missing:
        print("abilities without Skills.cfg text:", missing)


if __name__ == "__main__":
    main()
