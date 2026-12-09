import json
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent


class UnitTests(unittest.TestCase):
    def run_parser(self, records, extra_dependencies=""):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = root / "xcr" / "GameData"
            data.mkdir(parents=True)
            fixtures = SCRIPTS / "fixtures"
            (root / "units.json").write_bytes((fixtures / "unit-manual.json").read_bytes())
            system = data.parent / "System"
            system.mkdir()
            config = (fixtures / "Building.cfg").read_text(encoding="ascii")
            (system / "Building.cfg").write_text(config + extra_dependencies, encoding="ascii")
            for filename, code, name, hits, *raw_tail in records:
                record = bytearray(332)
                record[:4] = code.encode()
                record[6:6 + len(name)] = name.encode()
                struct.pack_into("<H", record, 0x24, hits)
                if raw_tail:
                    record[-1] = raw_tail[0]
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

    def test_duplicate_code_reports_raw_only_conflict(self):
        _, output = self.run_parser([
            ("first.arm", "ADHX", "Hero", 150, 1),
            ("second.arm", "ADHX", "Hero", 150, 2),
        ])
        self.assertIn("duplicate ADHX raw differs: first.arm, second.arm", output)

    def test_unknown_faction_in_dependencies_is_reported(self):
        rows, output = self.run_parser(
            [("knight.arm", "AHDX", "Knight", 150)],
            extra_dependencies="Z AHDX : BKP1 ---- ---- ---- 050\n",
        )
        self.assertIn("unknown faction letter Z for AHDX", output)
        self.assertEqual(rows[0]["races"], ["Humans"])

    def test_manual_rows_follow_race_and_normalized_name(self):
        rows, output = self.run_parser([
            ("siege.arm", "ASCA", "Catapult", 100),
            ("infantry.arm", "ADIX", "Dwarven Infantry", 60),
            ("elemental.arm", "AAEW", "Water Elemental", 50),
            ("engineer.arm", "AABX", "Engineer", 40),
            ("hunter.arm", "AEEX", "ElvenHunter", 50),
        ])
        units = {row["code"]: row for row in rows}
        self.assertEqual(units["ASCA"]["races"], ["Humans", "Dwarves"])
        self.assertEqual(units["ASCA"]["manual_by_race"]["Humans"]["manual_index"], 0)
        self.assertEqual(units["ASCA"]["manual_by_race"]["Dwarves"]["Hits"], "125")
        self.assertEqual(units["ADIX"]["manual_by_race"]["Dwarves"]["Hits"], "60")
        self.assertNotIn("Dark Dwarves", units["AAEW"]["races"])
        self.assertIn("Allies", units["AAEW"]["manual_by_race"])
        self.assertEqual(units["AABX"]["races"], ["Dark Dwarves"])
        self.assertIn("Dark Dwarves", units["AABX"]["manual_by_race"])
        self.assertIn("Unlockable", units["AEEX"]["manual_by_race"])
        self.assertIn("unmatched manual: Humans / Knight", output)

    def test_knight_manual_row_attaches_only_to_matching_hits(self):
        rows, output = self.run_parser([
            ("first.arm", "AHJX", "Knight", 120),
            ("second.arm", "AHDX", "Knight", 150),
        ], extra_dependencies="H AHJX : BKP1 ---- ---- ---- 050\n")
        self.assertEqual([row["code"] for row in rows if row["manual_by_race"]], ["AHDX"])
        self.assertIn("unique hits: 1", output)
        self.assertIn("unmatched unit: AHJX / Knight", output)

    def test_tied_knights_are_reported_without_a_match(self):
        rows, output = self.run_parser([
            ("first.arm", "AHJX", "Knight", 150),
            ("second.arm", "AHDX", "Knight", 150),
        ], extra_dependencies="H AHJX : BKP1 ---- ---- ---- 050\n")
        self.assertFalse(any(row["manual_by_race"] for row in rows))
        self.assertIn("ambiguous Humans / knight: units=['AHDX', 'AHJX'] rows=[1]", output)
