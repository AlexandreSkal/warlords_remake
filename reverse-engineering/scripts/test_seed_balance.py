"""Tests for seed_balance.py (WBC2 units -> content/balance/units/*.json).

Run from reverse-engineering/scripts: python3 -m unittest test_seed_balance
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
ROOT = SCRIPTS.parents[1]
sys.path.insert(0, str(SCRIPTS))
from seed_balance import CONVERTERS, RULES, build_sheets, write_sheets  # noqa: E402

ALL_RACES = ["Humans", "Dwarves", "Undead", "Barbarians", "Minotaurs", "Orcs", "High Elves",
             "Wood Elves", "Dark Elves", "Fey", "Dark Dwarves", "Daemons"]


def record(code, name, races, **overrides):
    row = {"code": code, "name": name, "combat": 11, "speed": 14, "hits": 150,
           "armor_piercing": 3, "armor_crushing": 3, "armor_slashing": 4, "armor_fire": 3, "armor_magic": 2,
           "damage": 30, "cost_gold": 150, "cost_metal": 150, "cost_crystal": 0, "cost_stone": 0,
           "setup_points": 4, "damage_type": "slashing", "missile_range": 0, "races": races,
           "manual_by_race": {}, "raw": "00"}
    row.update(overrides)
    return row


KNIGHT = record("AHDX", "Knight", ["Humans"], manual_by_race={"Humans": {
    "name": "Knight", "Type": "Cavalry", "Time(sec)": "110", "Army Pts": "2", "View": "Short", "special": ""}})
UNITS = [
    KNIGHT,
    record("AHJX", "Knight", [], hits=120, damage=25),
    record("AHBX", "Peasant", ["Humans"], hits=10, damage=5, damage_type="piercing", manual_by_race={"Humans": {
        "name": "Peasant", "Type": "Builder", "Time(sec)": "25", "Army Pts": "1/4", "View": "Average",
        "special": "Can be put into mines. Is only worth 1/4 army point."}}),
    record("AAAR", "Archon", ALL_RACES, manual_by_race={"Allies": {
        "name": "Archon", "View": "Very Long", "special": "Causes Awe."}}),
    record("ASCA", "Catapult", ["Humans", "Dwarves"], missile_range=14, manual_by_race={
        "Dwarves": {"name": "Catapult", "Type": "Siege Weapon", "View": "Long", "special": "Splash."},
        "Humans": {"name": "Catapult", "Type": "Siege Weapon", "View": "Long", "special": "Splash."}}),
    record("ATHX", "Titan (Human)", ["Humans"]),
    record("AADR", "Dragon", ALL_RACES, manual_by_race={"Fliers": {"name": "Dragon", "View": "Very Long"}}),
]


class SeedBalanceTests(unittest.TestCase):
    def setUp(self):
        self.sheets = {sheet["id"]: sheet for sheet in build_sheets(UNITS)}

    def test_knight_keeps_the_wbc2_game_values(self):
        knight = self.sheets["knight"]
        self.assertEqual(knight["format"], "warlords-balance-unit")
        self.assertEqual(knight["version"], 1)
        self.assertEqual((knight["stats"]["hits"], knight["stats"]["damage"]), (150, 30))
        self.assertEqual(knight["race"], "humans")
        self.assertEqual(knight["reference"], "AHDX")
        self.assertEqual(knight["stats"]["view"], "short")
        self.assertEqual(knight["stats"]["buildTime"], 110)
        self.assertEqual(knight["armor"], {"piercing": 3, "crushing": 3, "slashing": 4, "fire": 3, "magic": 2})
        self.assertEqual(knight["cost"], {"gold": 150, "metal": 150, "crystal": 0, "stone": 0})
        self.assertEqual(knight["tags"], ["cavalry"])

    def test_ids_are_unique_and_the_configured_unit_keeps_the_plain_name(self):
        self.assertEqual(self.sheets["knight-ahjx"]["reference"], "AHJX")
        self.assertEqual(self.sheets["knight-ahjx"]["race"], "neutral")
        self.assertIn("titan-human", self.sheets)
        self.assertEqual(len(self.sheets), len(UNITS))

    def test_races_tags_and_army_points_come_from_the_manual(self):
        self.assertEqual(self.sheets["peasant"]["stats"]["armyPoints"], 0.25)
        self.assertEqual(self.sheets["peasant"]["tags"], ["builder"])
        self.assertEqual(self.sheets["archon"]["race"], "common")
        self.assertNotIn("races", self.sheets["archon"])
        self.assertEqual(self.sheets["catapult"]["races"], ["humans", "dwarves"])
        self.assertEqual(self.sheets["catapult"]["stats"]["range"], 14)
        self.assertEqual(self.sheets["dragon"]["tags"], ["flier"])
        self.assertIn("Causes Awe.", self.sheets["archon"]["notes"])

    def test_humans_and_daemons_get_rules_from_the_manual(self):
        self.assertEqual([rule["mechanic"] for rule in self.sheets["peasant"]["rules"]], ["mine-worker"])
        self.assertNotIn("rules", self.sheets["knight-ahjx"])
        for code, rules in RULES.items():
            for rule in rules:
                self.assertRegex(rule["mechanic"], r"^[a-z0-9]+(-[a-z0-9]+)*$", code)
                self.assertTrue(rule.get("note"), code + " rule needs its manual source")

    def test_existing_sheets_are_kept_unless_forced(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)
            sheets = build_sheets(UNITS)
            self.assertEqual(write_sheets(sheets, out), len(UNITS))
            edited = out / "knight.json"
            edited.write_text(edited.read_text().replace('"hits": 150', '"hits": 140'))
            self.assertEqual(write_sheets(sheets, out), 0)
            self.assertIn('"hits": 140', edited.read_text())
            self.assertEqual(write_sheets(sheets, out, force=True), len(UNITS))
            self.assertIn('"hits": 150', edited.read_text())

    @unittest.skipUnless(shutil.which("node"), "node is unavailable")
    def test_output_validates_against_the_hub_formats_and_mechanic_catalog(self):
        with tempfile.TemporaryDirectory() as directory:
            content = Path(directory)
            shutil.copytree(ROOT / "content" / "mechanics", content / "mechanics")
            write_sheets(build_sheets(UNITS), content / "balance" / "units")
            files = sorted(str(path) for path in (content / "balance" / "units").glob("*.json"))
            result = subprocess.run(["node", str(ROOT / "hub" / "server" / "schema" / "cli.js"), *files],
                                    capture_output=True, text=True, cwd=content,
                                    env={"HUB_CONTENT_DIR": str(content), "PATH": "/usr/bin:/bin:/usr/local/bin"})
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(json.loads(result.stdout)["validatedFiles"], len(UNITS))

    def test_every_rule_names_a_mechanic_in_the_committed_catalog(self):
        catalog = {}
        for path in (ROOT / "content" / "mechanics").glob("*.json"):
            mechanic = json.loads(path.read_text())
            catalog[mechanic["id"]] = {parameter["id"] for parameter in mechanic.get("parameters", [])}
        for code, rules in RULES.items():
            for rule in rules:
                self.assertIn(rule["mechanic"], catalog, code)
                self.assertLessEqual(set(rule.get("params", {})), catalog[rule["mechanic"]], code)


GAME = ROOT / "reverse-engineering" / "extracted" / "xcr"


class ConverterTests(unittest.TestCase):
    """Who takes over buildings (T608)."""

    def test_a_converter_gets_the_rule_once_and_first(self):
        units = [record("ADGX", "Dwarf Lord", ["Dwarves"]), record("AHGR", "Red Mage", ["Humans"]), record("ADSX", "Dwarf Runner", ["Dwarves"])]
        rules = [[rule["mechanic"] for rule in sheet.get("rules", [])] for sheet in build_sheets(units)]
        self.assertEqual(rules, [["conversion"], ["conversion", "spellcaster"], []])

    def test_the_balance_has_the_rule_for_all_of_them_and_nobody_else(self):
        sheets = [json.loads(file.read_text(encoding="utf-8")) for file in (ROOT / "content/balance/units").glob("*.json")]
        have = {sheet.get("reference") for sheet in sheets if any(rule["mechanic"] == "conversion" for rule in sheet.get("rules", []))}
        self.assertEqual(have, {sheet.get("reference") for sheet in sheets} & set(CONVERTERS))

    @unittest.skipUnless(GAME.is_dir(), "the extracted game is unavailable")
    def test_the_game_has_a_sheet_and_a_voice_line_for_each(self):
        sheets = {file.stem[:4].upper() for file in (GAME / "GamePicts").iterdir()
                  if file.suffix.lower() == ".rle" and len(file.stem) == 5 and file.stem[4].lower() == "c"}
        voices = {file.name[:4].upper() for file in (GAME / "English/GameSpeech").iterdir() if "conversion" in file.name.lower()}
        self.assertEqual(sheets, set(CONVERTERS))
        self.assertEqual(voices, set(CONVERTERS))


APPENDIX = ROOT / "reverse-engineering" / "extracted" / "manuals-text" / "Battlecry_II_Appendix"


@unittest.skipUnless(APPENDIX.is_dir(), "extracted manual appendix is unavailable")
class MechanicTableTests(unittest.TestCase):
    """The committed mechanic tables match the WBC2 manual appendix."""

    def table(self, mechanic, table_id):
        document = json.loads((ROOT / "content" / "mechanics" / (mechanic + ".json")).read_text())
        return next(table for table in document["tables"] if table["id"] == table_id)

    def percents(self, page):
        return [int(n) for n in re.findall(r"(?<![\w.])[+-]?\d+(?= ?%)", (APPENDIX / page).read_text())]

    def test_armor_table(self):
        self.assertEqual([row[1] for row in self.table("armor", "damage-taken")["rows"]], self.percents("Armor.txt"))

    def test_missile_table(self):
        self.assertEqual([row[1] for row in self.table("missile-hit-table", "hit-chance")["rows"]],
                         self.percents("Missile_Combat.txt"))

    def test_melee_table(self):
        flat = [value for row in self.table("melee-hit-table", "hit-chance")["rows"] for value in row[1:]]
        self.assertEqual(flat, self.percents("Melee_Combat.txt"))

    def test_conversion_times(self):
        times = [int(n) for n in re.findall(r"^(\d+) sec$", (APPENDIX / "Conversion.txt").read_text(), re.M)]
        self.assertEqual([row[1] for row in self.table("conversion", "time-to-convert")["rows"]], times)


if __name__ == "__main__":
    unittest.main()
