import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent


class BuildingTests(unittest.TestCase):
    def test_upgrade_levels_inherit_races_from_base_building(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = root / "xcr" / "GameData"
            system = data.parent / "System"
            english = root / "English"
            for folder in (data, system, english):
                folder.mkdir(parents=True)

            config = SCRIPTS / "fixtures" / "Building.cfg"
            (system / config.name).write_bytes(config.read_bytes())
            (english / "Help.cfg").write_text("", encoding="utf-8")
            (root / "units-merged.json").write_text("[]", encoding="utf-8")
            for code, name in {
                "BKP0": "Palace", "BKP1": "Fortified Palace", "BKP2": "Grand Palace",
                "BKP3": "Palace", "BZZ2": "Palace",
            }.items():
                record = (code.encode() + b"\0" + name.encode()).ljust(200, b"\0")
                (data / f"{code}.bui").write_bytes(record)
            subprocess.run(
                [sys.executable, str(SCRIPTS / "parse_buildings.py"), str(root), str(root)],
                check=True, capture_output=True, text=True,
            )
            rows = json.loads((root / "buildings.json").read_text(encoding="utf-8"))

        buildings = {row["code"]: row for row in rows}
        self.assertEqual([buildings[code].get("level") for code in ("BKP0", "BKP1", "BKP2")],
                         [0, 1, 2])
        self.assertEqual(buildings["BKP2"]["races"], ["Humans", "Dwarves"])
        self.assertEqual(buildings["BZZ2"]["level"], 0)
        self.assertTrue(buildings["BKP0"]["upgrade_chain"])
        self.assertFalse(buildings["BKP3"]["upgrade_chain"])
        self.assertEqual(buildings["BKP3"]["level"], 0)
