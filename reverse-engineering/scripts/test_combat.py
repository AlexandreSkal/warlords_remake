"""Checks that combat tables read from the executable match the CHM manual.

Run from the repo root: python3 reverse-engineering/scripts/test_combat.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from extract_combat import damage, melee_odds, read_tables  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
EXE = ROOT / "game-files" / "wbc2" / "Battlecry II.exe"
MANUAL = ROOT / "reverse-engineering" / "extracted" / "manuals-text" / "Battlecry_II_Appendix"
TABLES = read_tables(EXE.read_bytes())


def numbers(page: str) -> list:
    return [int(n) for n in re.findall(r"(?<![\w.])[+-]?\d+(?= ?%)", (MANUAL / page).read_text())]


def test_armor_table_matches_manual():
    assert TABLES["armor_percent"] == numbers("Armor.txt")


def test_missile_table_matches_manual():
    assert TABLES["missile_percent"][1:] == numbers("Missile_Combat.txt")


def test_melee_table_matches_manual():
    flat = [v for d in range(-20, 21) for v in TABLES["melee_cumulative"][d]]
    assert flat == numbers("Melee_Combat.txt")


def test_melee_odds_sum_to_100():
    for att in range(0, 60, 3):
        assert sum(melee_odds(TABLES, att, 10).values()) == 100


def test_damage_rules():
    assert damage(TABLES, 30, "good", 2) == 30          # armor 2 = 100%
    assert damage(TABLES, 30, "death_blow", 0) == 180   # x4, armor 0 = 150%
    assert damage(TABLES, 30, "miss", 0) == 1
    assert damage(TABLES, 30, "good", 9) == 0           # immune


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
