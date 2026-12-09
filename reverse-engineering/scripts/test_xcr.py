"""Checks the .xcr reader and cipher against real game files.

Run from the repo root: python3 -m pytest reverse-engineering/scripts -q
(or: python3 reverse-engineering/scripts/test_xcr.py)
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from cipher import checksum, decode, encode  # noqa: E402
from xcr_tool import read_entries  # noqa: E402

GAME = Path(__file__).resolve().parents[2] / "game-files" / "wbc2"


def _entry(archive: str, name: str):
    data = (GAME / archive).read_bytes()
    entry = next(e for e in read_entries(data) if e["name"] == name)
    return entry, data[entry["offset"]:entry["offset"] + entry["size"]]


class XcrTests(unittest.TestCase):
    def test_round_trip(self):
        sample = bytes(range(256))
        self.assertEqual(decode(encode(sample)), sample)

    @unittest.skipUnless((GAME / "System.xcr").is_file() and (GAME / "English" / "Army.cfg").is_file(),
                         "WBC2 system archive or plaintext Army.cfg is unavailable")
    def test_army_cfg_decodes_to_plaintext_copy(self):
        entry, blob = _entry("System.xcr", "Army.cfg")
        self.assertTrue(entry["encoded"])
        self.assertEqual(decode(blob), (GAME / "English" / "Army.cfg").read_bytes())

    @unittest.skipUnless((GAME / "GameData.xcr").is_file(), "WBC2 game data archive is unavailable")
    def test_checksums_match_directory(self):
        data = (GAME / "GameData.xcr").read_bytes()
        entries = list(read_entries(data))
        for entry in entries[:50]:
            blob = data[entry["offset"]:entry["offset"] + entry["size"]]
            if f"{checksum(blob):08x}" != entry["checksum"]:
                self.assertEqual(f"{checksum(decode(blob)):08x}", entry["checksum"], entry["name"])


if __name__ == "__main__":
    unittest.main()
