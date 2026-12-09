import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
EXTRACTED = SCRIPTS.parent / "extracted"


class UnitTests(unittest.TestCase):
    def run_parser(self, records, extra_dependencies="", manual="unit-manual.json", *, omit_hits=False):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = root / "xcr" / "GameData"
            data.mkdir(parents=True)
            fixtures = SCRIPTS / "fixtures"
            (root / "units.json").write_bytes((fixtures / manual).read_bytes())
            if omit_hits:
                groups = json.loads((root / "units.json").read_text(encoding="utf-8"))
                del groups[0]["units"][0]["Hits"]
                (root / "units.json").write_text(json.dumps(groups), encoding="utf-8")
            system = data.parent / "System"
            system.mkdir()
            config = (fixtures / "Building.cfg").read_text(encoding="ascii")
            (system / "Building.cfg").write_text(config + extra_dependencies, encoding="ascii")
            for filename, code, name, hits, *extras in records:
                record = bytearray(332)
                record[:4] = code.encode()
                record[6:6 + len(name)] = name.encode()
                struct.pack_into("<H", record, 0x24, hits)
                if extras:
                    record[-1] = extras[0]
                if len(extras) > 1:
                    struct.pack_into("<H", record, 0x1E, extras[1])
                (data / filename).write_bytes(record)
            result = subprocess.run(
                [sys.executable, str(SCRIPTS / "parse_units.py"), str(root)],
                check=True, capture_output=True, text=True,
            )
            rows = json.loads((root / "units-merged.json").read_text(encoding="utf-8"))
            return rows, result.stdout

    def test_titans_match_by_faction_and_stats_when_names_differ(self):
        rows, output = self.run_parser([
            ("athx.arm", "ATHX", "Titan (Human)", 900, 0, 40),
            ("atdx.arm", "ATDX", "Titan (Dwarf)", 900),
            ("atvx.arm", "ATVX", "Titan (Daemon)", 900),
            ("atfx.arm", "ATFX", "Titan (Fey)", 900, 0, 35),
        ], extra_dependencies="H ATHX :\nD ATDX :\nH ATFX :\n",
            manual="titan-manual.json")
        self.assertEqual({row["code"]: list(row["manual_by_race"]) for row in rows},
                         {"ATHX": ["Humans"], "ATDX": ["Dwarves"], "ATVX": [], "ATFX": []})
        self.assertIn("2/3 manual rows matched", output)

    def test_titan_without_hits_gets_its_own_diagnostic(self):
        _, output = self.run_parser([
            ("athx.arm", "ATHX", "Titan (Human)", 900, 0, 40),
            ("atdx.arm", "ATDX", "Titan (Dwarf)", 900),
        ], extra_dependencies="H ATHX :\nD ATDX :\n",
            manual="titan-manual.json", omit_hits=True)
        self.assertIn("no hits Humans / Golden Guardian", output)
        self.assertNotIn("ambiguous Humans", output)
        self.assertIn("1/3 manual rows matched", output)

    @unittest.skipUnless(
        (EXTRACTED / "units.json").is_file()
        and (EXTRACTED / "xcr/System/Building.cfg").is_file()
        and (EXTRACTED / "xcr/GameData").is_dir(),
        "WBC2 extracted unit data is unavailable",
    )
    def test_real_manual_match_count(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "xcr/System").mkdir(parents=True)
            (root / "xcr/GameData").mkdir()
            shutil.copyfile(EXTRACTED / "units.json", root / "units.json")
            shutil.copyfile(EXTRACTED / "xcr/System/Building.cfg", root / "xcr/System/Building.cfg")
            for record in (EXTRACTED / "xcr/GameData").iterdir():
                if record.suffix.lower() == ".arm":
                    shutil.copyfile(record, root / "xcr/GameData" / record.name)
            result = subprocess.run(
                [sys.executable, str(SCRIPTS / "parse_units.py"), str(root)],
                check=True, capture_output=True, text=True, encoding="utf-8",
                env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            )
            self.assertIn("140/144 manual rows matched", result.stdout)

    def test_duplicate_code_prefers_its_own_filename_and_keeps_alternate_bytes(self):
        for code in ("AHHX", "AUHX", "AWHX"):
            with self.subTest(code=code):
                canonical = code.lower() + ".arm"
                rows, output = self.run_parser([
                    ("AAHX.ARM", code, "Hero", 150, 1),
                    (canonical, code, "Hero", 120, 2),
                    ("zz.arm", code, "Hero", 120, 2),
                ])
                self.assertEqual(len(rows), 1)
                row = rows[0]
                self.assertEqual(row["file"], canonical)
                self.assertEqual(row["hits"], 120)
                self.assertEqual(row["files"], ["AAHX.ARM", canonical, "zz.arm"])
                self.assertTrue(row["raw"].endswith("02"))
                self.assertEqual(set(row["raw_by_file"]), {"AAHX.ARM", "zz.arm"})
                self.assertTrue(row["raw_by_file"]["AAHX.ARM"].endswith("01"))
                self.assertEqual(row["raw_by_file"]["zz.arm"], row["raw"])
                self.assertIn(f"hits: {canonical}=120, AAHX.ARM=150", output)

    def test_duplicate_code_reports_raw_only_conflict(self):
        _, output = self.run_parser([
            ("first.arm", "ADHX", "Hero", 150, 1),
            ("second.arm", "ADHX", "Hero", 150, 2),
        ])
        self.assertIn("[units] duplicate ADHX raw differs: first.arm, second.arm", output)

    def test_unknown_faction_in_dependencies_is_reported(self):
        rows, output = self.run_parser(
            [("knight.arm", "AHDX", "Knight", 150)],
            extra_dependencies="Z AHDX : BKP1 ---- ---- ---- 050\n",
        )
        self.assertIn("[units] unknown faction letter Z for AHDX", output)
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
