#!/usr/bin/env python3
"""Extract WBC2 combat tables from the executable and model the combat rules.

Usage: extract_combat.py <game_dir> <extracted_dir>
Writes <extracted_dir>/combat.json

Rules were read from the decompiled code (see notes/combat.md):
  FUN_00429180  melee resolution (skill caps, hit roll, unit-specific bonuses)
  FUN_00429aa0  damage from hit quality and armor
  FUN_0051a670  missile hit chance for units
"""
import json
import struct
import sys
from pathlib import Path

IMAGE_BASE = 0x400000
MELEE_TABLE = 0x61A6E0    # 41 rows (diff -20..+20) x 4 cumulative bytes
ARMOR_TABLE = 0x61A784    # 10 x u16, percent of damage taken for armor 0..9
MISSILE_TABLE = 0x620D18  # 26 x u16, hit percent for combat 0..25
QUALITIES = ["death_blow", "critical", "good", "marginal", "miss"]
DAMAGE_TYPES = ["piercing", "crushing", "slashing", "fire", "magic"]


def read_tables(exe: bytes) -> dict:
    # .rdata/.data map 1:1 (file offset = VA - image base) in this executable.
    melee = exe[MELEE_TABLE - IMAGE_BASE:][:41 * 4]
    return {
        "melee_cumulative": {d - 20: list(melee[d * 4:d * 4 + 4]) for d in range(41)},
        "armor_percent": list(struct.unpack_from("<10H", exe, ARMOR_TABLE - IMAGE_BASE)),
        "missile_percent": list(struct.unpack_from("<26H", exe, MISSILE_TABLE - IMAGE_BASE)),
    }


def soft_cap(skill: int) -> int:
    if skill > 30:
        skill = (skill - 30) // 2 + 30
    if skill > 40:
        skill = (skill - 40) // 2 + 40
    return skill


def melee_odds(tables: dict, attacker: int, defender: int) -> dict:
    """Probability (percent) of each hit quality on a 1..100 roll."""
    diff = max(-20, min(20, soft_cap(attacker) - soft_cap(defender)))
    cut = tables["melee_cumulative"][diff] + [100]
    odds, previous = {}, 0
    for name, threshold in zip(QUALITIES, cut):
        odds[name] = threshold - previous
        previous = threshold
    return odds


def damage(tables: dict, base: int, quality: str, armor: int) -> int:
    """FUN_00429aa0 for damage types 0-4 (one armor value applies)."""
    value = {"death_blow": base * 4, "critical": base * 2, "good": base,
             "marginal": base // 2, "miss": 1}[quality]
    if armor > 8:
        return 0
    value = tables["armor_percent"][armor] * value // 100
    return max(value, 1)


def main() -> None:
    game, out = Path(sys.argv[1]), Path(sys.argv[2])
    tables = read_tables((game / "Battlecry II.exe").read_bytes())
    example = {q: damage(tables, 30, q, 3) for q in QUALITIES}
    result = {
        "source": "Battlecry II.exe (decompiled FUN_00429180, FUN_00429aa0, FUN_0051a670)",
        "damage_types": DAMAGE_TYPES,
        "hit_quality_multiplier": {"death_blow": 4, "critical": 2, "good": 1,
                                   "marginal": 0.5, "miss": "always 1 damage"},
        "tables": tables,
        "rules": [
            "Melee: each side's effective Combat is soft-capped (above 30 counts half; above 40 half again).",
            "Melee: diff = attacker - defender, clamped to -20..+20; roll 1..100 against melee_cumulative[diff].",
            "Melee: roll <= t0 death blow, <= t1 critical, <= t2 good, <= t3 marginal, else miss.",
            "Melee: unit-specific bonuses multiply base damage (e.g. Pikeman x3 vs cavalry) before armor.",
            "Damage: base x hit-quality multiplier, then x armor_percent[armor of the damage type] / 100.",
            "Damage: armor above 8 makes the target immune (0); otherwise minimum damage is 1.",
            "Missile: attacker Combat, halved when the target is adjacent, minus 1/6 of a target value "
            "(not yet identified), clamped 0..25, looked up in missile_percent.",
            "Missile: +10% per elevation level above the target; -20% for each of three conditions "
            "(flags at unit+0xa6, likely weather/visibility); final chance clamped 1..99.",
        ],
        "examples": {
            "melee_odds_combat_11_vs_7": melee_odds(tables, 11, 7),
            "damage_30_vs_armor_3": example,
        },
    }
    (out / "combat.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    print(json.dumps(result["examples"]))


if __name__ == "__main__":
    main()
