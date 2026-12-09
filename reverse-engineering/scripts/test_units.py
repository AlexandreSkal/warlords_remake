import json
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent


class UnitTests(unittest.TestCase):
    def run_parser(self, records):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = root / "xcr" / "GameData"
            data.mkdir(parents=True)
            fixtures = SCRIPTS / "fixtures"
            (root / "units.json").write_bytes((fixtures / "unit-manual.json").read_bytes())
            system = data.parent / "System"
            system.mkdir()
            (system / "Building.cfg").write_bytes((fixtures / "Building.cfg").read_bytes())
            for filename, code, name, hits in records:
                record = bytearray(332)
                record[:4] = code.encode()
                record[6:6 + len(name)] = name.encode()
                struct.pack_into("<H", record, 0x24, hits)
                (data / filename).write_bytes(record)
            result = subprocess.run(
                [sys.executable, str(SCRIPTS / "parse_units.py"), str(root)],
                check=True, capture_output=True, text=True,
            )
            rows = json.loads((root / "units-merged.json").read_text(encoding="utf-8"))
            return rows, result.stdout

    def test_duplicate_code_keeps_sources_and_reports_stat_conflict(self):
        rows, output = self.run_parser([
            ("AAHX.ARM", "ADHX", "Hero", 150),
            ("Adhx.arm", "ADHX", "Hero", 120),
        ])
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["files"], ["AAHX.ARM", "Adhx.arm"])
        self.assertIn("hits: AAHX.ARM=150, Adhx.arm=120", output)

    def test_manual_rows_follow_race_and_normalized_name(self):
        rows, output = self.run_parser([
            ("human.arm", "AHCX", "Catapult", 100),
            ("dwarf.arm", "ADCX", "Catapult", 125),
            ("infantry.arm", "ADIX", "Dwarf Infantry", 60),
        ])
        units = {row["code"]: row for row in rows}
        self.assertEqual(units["AHCX"]["manual"]["Hits"], "100")
        self.assertEqual(units["ADCX"]["manual"]["Hits"], "125")
        self.assertEqual(units["ADIX"]["manual"]["Hits"], "60")
        self.assertIn("unmatched manual: Humans / Knight", output)

    def test_knight_manual_row_attaches_only_to_matching_hits(self):
        rows, output = self.run_parser([
            ("first.arm", "AHJX", "Knight", 120),
            ("second.arm", "AHDX", "Knight", 150),
        ])
        self.assertEqual([row["code"] for row in rows if "manual" in row], ["AHDX"])
        self.assertIn("unmatched unit: AHJX / Knight", output)
