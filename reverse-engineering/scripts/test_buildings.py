import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent


class BuildingTests(unittest.TestCase):
    def run_parser(self, records, production=""):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = root / "xcr" / "GameData"
            system = data.parent / "System"
            english = root / "English"
            for folder in (data, system, english):
                folder.mkdir(parents=True)

            config = SCRIPTS / "fixtures" / "Building.cfg"
            (system / config.name).write_text(
                config.read_text(encoding="ascii").replace("[DEPENDENCIES]", production + "[DEPENDENCIES]"),
                encoding="ascii",
            )
            (english / "Help.cfg").write_text("", encoding="utf-8")
            (root / "units-merged.json").write_text("[]", encoding="utf-8")
            for code, name in records.items():
                record = (code.encode() + b"\0" + name.encode()).ljust(200, b"\0")
                (data / f"{code}.bui").write_bytes(record)
            result = subprocess.run(
                [sys.executable, str(SCRIPTS / "parse_buildings.py"), str(root), str(root)],
                check=True, capture_output=True, text=True,
            )
            rows = json.loads((root / "buildings.json").read_text(encoding="utf-8"))

        return {row["code"]: row for row in rows}, result.stdout

    def test_mine_levels_follow_the_known_suffix_without_production_edges(self):
        records = {f"{prefix}{level}": "Mine" for prefix in ("BRC", "BRG", "BRM", "BRS")
                   for level in range(3)}
        buildings, _ = self.run_parser({**records, "BRG3": "Mine"})
        self.assertEqual([buildings[code]["level"] for code in records], [0, 1, 2] * 4)
        self.assertEqual(buildings["BRG3"]["level"], 0)
        self.assertFalse(buildings["BRG3"]["upgrade_chain"])

    def test_upgrade_levels_inherit_races_from_base_building(self):
        buildings, _ = self.run_parser({
            "BKP0": "Palace", "BKP1": "Fortified Palace", "BKP2": "Grand Palace",
            "BKP3": "Palace", "BZZ2": "Palace",
        })
        self.assertEqual([buildings[code].get("level") for code in ("BKP0", "BKP1", "BKP2")],
                         [0, 1, 2])
        self.assertEqual(buildings["BKP2"]["races"], ["Humans", "Dwarves"])
        self.assertEqual(buildings["BZZ2"]["level"], 0)
        self.assertTrue(buildings["BKP0"]["upgrade_chain"])
        self.assertFalse(buildings["BKP3"]["upgrade_chain"])
        self.assertEqual(buildings["BKP3"]["level"], 0)

    def test_levels_disambiguate_repeated_names_within_each_chain(self):
        buildings, _ = self.run_parser({
            "BKP0": "Keep", "BKP1": "Fortress 3", "BKP2": "Keep", "BZZ2": "Keep",
            "BRG0": "Gold Mine", "BRG1": "Gold Mine", "BRG2": "Gold Mine",
        })
        self.assertEqual({code for code, row in buildings.items() if row.get("show_level")},
                         {"BKP0", "BKP2", "BRG0", "BRG1", "BRG2"})

    def test_second_upgrade_parent_is_reported_and_first_is_kept(self):
        buildings, output = self.run_parser(
            {"BKP0": "Keep", "BKP1": "Fort", "BKP2": "Citadel", "BZZ0": "Tower"},
            "BZZ0 D 0:BKP2 | ---- ---- ---- ----\n",
        )
        self.assertIn("[buildings] second upgrade parent for BKP2: BZZ0 (keeping BKP1)", output)
        self.assertEqual(buildings["BKP2"]["level"], 2)
