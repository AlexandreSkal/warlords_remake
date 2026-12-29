"""Seed Hub balance sheets from WBC2 unit data.

Reads extracted/units-merged.json (game records plus matched manual rows) and
writes one content/balance/units/<id>.json per unit in the Hub format
`warlords-balance-unit` v1. Game records supply the stats (see
notes/units.md); the manual supplies view range, build time, army points,
unit type and special abilities. Rules for Humans and Daemons units (and the
shared units they can field) come from the RULES table below, written from
the manual's Special Abilities text. Every rule names a mechanic id from
content/mechanics/.

Existing sheets are kept, so owner edits survive a re-run; pass --force to
overwrite them.

Usage, from the repository root:
    python3 reverse-engineering/scripts/seed_balance.py \
        reverse-engineering/extracted content/balance/units [--force]
"""
import argparse
import json
import os
import re
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

RACES = ["Humans", "Dwarves", "Undead", "Barbarians", "Minotaurs", "Orcs", "High Elves",
         "Wood Elves", "Dark Elves", "Fey", "Dark Dwarves", "Daemons"]
DAMAGE_TYPES = ["piercing", "crushing", "slashing", "fire", "magic"]
VIEWS = {"Very Short": "very-short", "Short": "short", "Average": "average", "Long": "long",
         "Very Long": "very-long", "Extreme": "extreme"}
TYPE_TAGS = {"Builder": ["builder"], "Infantry": ["infantry"], "Archer": ["archer"], "Cavalry": ["cavalry"],
             "Missile": ["missile"], "General": ["general"], "Spellcaster": ["spellcaster"],
             "General & Spellcaster": ["general", "spellcaster"], "Titan": ["titan"],
             "Siege Weapon": ["siege"], "Creature": ["creature"], "Flier": ["flier"]}


def rule(mechanic, note, **params):
    entry = {"mechanic": mechanic}
    if params:
        entry["params"] = {key.replace("_", "-"): value for key, value in params.items()}
    entry["note"] = note
    return entry


# Rules by WBC2 code. Notes quote the manual (Battlecry_II_Units, Special
# Abilities). Parameters left out use the mechanic defaults.
TITAN = [
    rule("fear-effect", "Manual: Causes Terror.", effect="terror"),
    rule("splash-damage", "Manual: Causes splash damage."),
    rule("ignore-armor", "Manual: Ignores enemy armor."),
    rule("death-explosion", "Manual: Explodes on death."),
]
RULES = {
    "AAAR": [rule("fear-effect", "Manual: Causes Awe.", effect="awe"),
             rule("damage-multiplier", "Manual: Does double damage to evil units.", vs_tag="evil", multiplier=2)],
    "AADE": [rule("fear-effect", "Manual: Causes Chaos.", effect="chaos"),
             rule("damage-multiplier", "Manual: Does double damage to all good units.", vs_tag="good", multiplier=2),
             rule("summon", "Manual: Summons Imps.", unit="imp"),
             rule("devour-souls", "Manual: Can devour Souls to gain mana.")],
    "AADR": [rule("fear-effect", "Manual: Causes Terror.", effect="terror"),
             rule("splash-damage", "Manual: Does splash damage.")],
    "AAHA": [rule("allowed-targets", "Manual: Cannot attack fliers.", ground=True, air=False, buildings=True),
             rule("poison", "Manual: Causes Poison."),
             rule("spellcaster", "Manual: Casts Drain Mana spell.", spells="drain-mana")],
    "AHBX": [rule("mine-worker", "Manual: Can be put into mines. Is only worth 1/4 army point.")],
    "AHEX": [rule("morale-aura", "Manual: Each Knight Lord adds +1 to the hero's Morale skill.",
                  stat="morale", bonus=1, target="hero")],
    "AHIX": [rule("damage-multiplier", "Manual: Does triple damage to cavalry.", vs_tag="cavalry", multiplier=3)],
    "AHGB": [rule("conversion", "Manual: Converts buildings."),
             rule("spellcaster", "Manual: Casts Hand of Ice and Drain Mana spells.", spells="hand-of-ice, drain-mana"),
             rule("mana-on-kill", "Manual: Gains 5 mana for each enemy unit killed.", mana=5)],
    "AHGR": [rule("conversion", "Manual: Converts buildings."),
             rule("spellcaster", "Manual: Casts Ring of Fire and Resist Fire spells.", spells="ring-of-fire, resist-fire")],
    "AHGW": [rule("conversion", "Manual: Converts buildings."),
             rule("spellcaster", "Manual: Casts Cure and Heal Group spells.", spells="cure, heal-group")],
    "ASCA": [rule("splash-damage", "Manual: Causes splash damage. Can pick up and throw cows (not modelled).")],
    "ATHX": TITAN,
    "ATVX": TITAN,
    "AVBX": [rule("mine-worker", "Manual: Can be put into mines."),
             rule("poison", "Manual: Poisons.")],
    "AVGX": [rule("conversion", "Manual: Converts buildings."),
             rule("spellcaster", "Manual: Casts Banish and Daemongate spells.", spells="banish, daemongate"),
             rule("devour-souls", "Manual: Can devour Souls to gain mana.")],
}

# Who takes over buildings (T608): the codes with a sheet `c` in GamePicts.xcr, the same as those with a voice line
# "Conversion" (test_seed_balance.py). 14 generals and the Phoenix, as in the manual, then the 12 heroes.
CONVERTERS = ("AAGX", "ABGX", "ADGX", "AEGX", "AFGX", "AHGB", "AHGR", "AHGW", "AKGX", "AMGX", "AOGX", "AUGX", "AVGX", "AWGX", "AAPH",
              "AAHX", "ABHX", "ADHX", "AEHX", "AFHX", "AHHX", "AKHX", "AMHX", "AOHX", "AUHX", "AVHX", "AWHX")

# Units without a matched manual row whose identity is only a candidate.
CANDIDATES = {
    "AVDX": "Unverified candidate for the manual's Salamander (notes/units.md).",
    "AVIX": "Unverified candidate for the manual's Succubus (notes/units.md).",
}


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def number(text):
    try:
        value = Fraction(str(text).strip())
    except (ValueError, ZeroDivisionError):
        return None
    return int(value) if value.denominator == 1 else float(value)


def manual_row(unit):
    rows = unit.get("manual_by_race") or {}
    for race in unit.get("races") or []:
        if race in rows:
            return rows[race]
    return next(iter(rows.values()), None)


def owner(races):
    if not races:
        return "neutral", None
    if set(RACES) <= set(races):
        return "common", None
    slugs = [slug(race) for race in races]
    return slugs[0], (slugs if len(slugs) > 1 else None)


def tags(unit, manual):
    found = []
    if manual:
        found += TYPE_TAGS.get(manual.get("Type"), [])
    if "Fliers" in (unit.get("manual_by_race") or {}):
        found.append("flier")
    if unit["name"].endswith(" Hero"):
        found.append("hero")
    if re.fullmatch(r"AS[FW].", unit["code"]):
        found.append("ship")
    return list(dict.fromkeys(found))


def ids(units):
    """Plain name slugs; a repeated name keeps the plain id for the unit in a race."""
    result = {}
    taken = set()
    for unit in sorted(units, key=lambda unit: (not unit.get("races"), unit["code"])):
        base = slug(unit["name"])
        result[unit["code"]] = base if base not in taken else base + "-" + unit["code"].lower()
        taken.add(result[unit["code"]])
    return result


def sheet(unit, unit_id):
    manual = manual_row(unit)
    race, races = owner(unit.get("races"))
    stats = {key: unit[key] for key in ("hits", "combat", "damage", "speed")}
    stats["range"] = unit["missile_range"]
    if manual and manual.get("View") in VIEWS:
        stats["view"] = VIEWS[manual["View"]]
    stats["setupPoints"] = unit["setup_points"]
    for key, field in (("buildTime", "Time(sec)"), ("armyPoints", "Army Pts")):
        value = number(manual.get(field)) if manual else None
        if value is not None:
            stats[key] = value
    document = {"format": "warlords-balance-unit", "version": 1, "id": unit_id, "name": unit["name"],
                "race": race}
    if races:
        document["races"] = races
    document["reference"] = unit["code"]
    unit_tags = tags(unit, manual)
    if unit_tags:
        document["tags"] = unit_tags
    document["stats"] = stats
    document["damageType"] = unit["damage_type"]
    document["armor"] = {kind: unit["armor_" + kind] for kind in DAMAGE_TYPES}
    document["cost"] = {kind: unit["cost_" + kind] for kind in ("gold", "metal", "crystal", "stone")}
    rules = RULES.get(unit["code"], [])
    if unit["code"] in CONVERTERS and not any(entry["mechanic"] == "conversion" for entry in rules):
        rules = [rule("conversion", "Manual: Converts buildings." if manual else "WBC2: has the converting animation (sheet c) and voice line."), *rules]
    if rules:
        document["rules"] = rules
    notes = ["WBC2 baseline from " + unit["code"] + " (game record; manual for view, build time and army points)."]
    special = (manual or {}).get("special", "").strip()
    if special and special != "-":
        notes.append("Manual: " + special)
    if not manual:
        notes.append("No WBC2 manual row.")
    if unit["code"] in CANDIDATES:
        notes.append(CANDIDATES[unit["code"]])
    document["notes"] = " ".join(notes)
    return document


def build_sheets(units):
    names = ids(units)
    return [sheet(unit, names[unit["code"]]) for unit in units]


def write_sheets(sheets, directory, force=False):
    """Writes each sheet atomically; returns how many files were written."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    written = 0
    for document in sheets:
        target = directory / (document["id"] + ".json")
        if target.exists() and not force:
            continue
        handle, temp = tempfile.mkstemp(dir=directory, prefix=".", suffix=".tmp")
        with os.fdopen(handle, "w", encoding="utf-8") as stream:
            stream.write(json.dumps(document, indent=2, ensure_ascii=False) + "\n")
        os.replace(temp, target)
        written += 1
    return written


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("extracted", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--force", action="store_true", help="overwrite existing sheets")
    args = parser.parse_args(argv)
    units = json.loads((args.extracted / "units-merged.json").read_text(encoding="utf-8"))
    sheets = build_sheets(units)
    written = write_sheets(sheets, args.output, args.force)
    print(f"{len(sheets)} units, {written} sheets written to {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
