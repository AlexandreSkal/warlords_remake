"""Checks the .xcr reader and cipher against real game files.

Run from the repo root: python3 -m pytest reverse-engineering/scripts -q
(or: python3 reverse-engineering/scripts/test_xcr.py)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from cipher import checksum, decode, encode  # noqa: E402
from xcr_tool import read_entries  # noqa: E402

GAME = Path(__file__).resolve().parents[2] / "game-files" / "wbc2"


def _entry(archive: str, name: str):
    data = (GAME / archive).read_bytes()
    entry = next(e for e in read_entries(data) if e["name"] == name)
    return entry, data[entry["offset"]:entry["offset"] + entry["size"]]


def test_round_trip():
    sample = bytes(range(256))
    assert decode(encode(sample)) == sample


def test_army_cfg_decodes_to_plaintext_copy():
    entry, blob = _entry("System.xcr", "Army.cfg")
    assert entry["encoded"]
    assert decode(blob) == (GAME / "English" / "Army.cfg").read_bytes()


def test_checksums_match_directory():
    data = (GAME / "GameData.xcr").read_bytes()
    entries = list(read_entries(data))
    for e in entries[:50]:
        blob = data[e["offset"]:e["offset"] + e["size"]]
        assert f"{checksum(blob):08x}" == e["checksum"] or \
            f"{checksum(decode(blob)):08x}" == e["checksum"], e["name"]


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
