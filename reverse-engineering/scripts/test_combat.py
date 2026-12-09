"""Checks that combat tables read from the executable match the CHM manual.

Run from the repo root: python3 reverse-engineering/scripts/test_combat.py
"""
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from extract_combat import damage, melee_odds, read_tables  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
EXE = ROOT / "game-files" / "wbc2" / "Battlecry II.exe"
MANUAL = ROOT / "reverse-engineering" / "extracted" / "manuals-text" / "Battlecry_II_Appendix"



def numbers(page: str) -> list:
    return [int(n) for n in re.findall(r"(?<![\w.])[+-]?\d+(?= ?%)", (MANUAL / page).read_text())]


@unittest.skipUnless(EXE.is_file(), "WBC2 executable is unavailable")
class CombatTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables = read_tables(EXE.read_bytes())

    @unittest.skipUnless((MANUAL / "Armor.txt").is_file(), "extracted armor manual is unavailable")
    def test_armor_table_matches_manual(self):
        self.assertEqual(self.tables["armor_percent"], numbers("Armor.txt"))

    @unittest.skipUnless((MANUAL / "Missile_Combat.txt").is_file(), "extracted missile manual is unavailable")
    def test_missile_table_matches_manual(self):
        self.assertEqual(self.tables["missile_percent"][1:], numbers("Missile_Combat.txt"))

    @unittest.skipUnless((MANUAL / "Melee_Combat.txt").is_file(), "extracted melee manual is unavailable")
    def test_melee_table_matches_manual(self):
        flat = [v for d in range(-20, 21) for v in self.tables["melee_cumulative"][d]]
        self.assertEqual(flat, numbers("Melee_Combat.txt"))

    def test_melee_odds_sum_to_100(self):
        for att in range(0, 60, 3):
            self.assertEqual(sum(melee_odds(self.tables, att, 10).values()), 100)

    def test_damage_rules(self):
        self.assertEqual(damage(self.tables, 30, "good", 2), 30)
        self.assertEqual(damage(self.tables, 30, "death_blow", 0), 180)
        self.assertEqual(damage(self.tables, 30, "miss", 0), 1)
        self.assertEqual(damage(self.tables, 30, "good", 9), 0)


if __name__ == "__main__":
    unittest.main()
