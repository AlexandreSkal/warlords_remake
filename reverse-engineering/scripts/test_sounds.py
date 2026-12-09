import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest


SCRIPTS = Path(__file__).resolve().parent
FIXTURES = SCRIPTS / "fixtures" / "sounds"


class SoundsTest(unittest.TestCase):
    def test_archive_entries_with_path_separators_are_skipped(self):
        names = (b"../evil.wav", b"sub/x.wav", b"a\\b.wav", b"AAARReady.wav")
        payload = b"RIFF"
        header_size, entry_size = 0x1C, 0x214
        payload_offset = header_size + entry_size * len(names)
        archive = bytearray(payload_offset)
        archive[:13] = b"xcr File 1.00"
        struct.pack_into("<II", archive, 0x14, len(names), payload_offset + len(payload))
        for index, name in enumerate(names):
            entry = header_size + entry_size * index
            archive[entry:entry + len(name)] = name
            struct.pack_into("<II", archive, entry + 0x200, payload_offset, len(payload))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            game = root / "game"
            (game / "English").mkdir(parents=True)
            (game / "English/GameSpeech.xcr").write_bytes(archive + payload)
            shutil.copyfile(FIXTURES / "SoundFX.xcr", game / "SoundFX.xcr")
            (root / "buildings.json").write_text("[]", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPTS / "build_sounds.py"), str(game), str(root)],
                check=True, capture_output=True, text=True,
            )
            manifest = json.loads((root / "sounds.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["units"]["AAAR"]["ready"], ["AAARReady.wav"])
            self.assertEqual(manifest["unmatched"]["speech"], [])
            rejected = [name.decode("ascii") for name in names[:-1]]
            self.assertEqual(manifest["unmatched"]["rejected"], rejected)
            self.assertEqual(result.stdout.splitlines(), [f"[sounds] skipped {name}" for name in rejected])
            speech = root / "sounds/speech"
            self.assertEqual([path.name for path in speech.iterdir()], ["AAARReady.wav"])
            self.assertFalse((speech.parent / "evil.wav").exists())

    def test_build_catalog_from_archives_and_repeat(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            game = root / "game"
            (game / "English").mkdir(parents=True)
            shutil.copyfile(FIXTURES / "GameSpeech.xcr", game / "English" / "GameSpeech.xcr")
            shutil.copyfile(FIXTURES / "SoundFX.xcr", game / "SoundFX.xcr")
            (root / "buildings.json").write_text(
                json.dumps([{"code": code} for code in ["BRC0", "BRC1", "BPHG-extra", "NONE"]]),
                encoding="utf-8",
            )
            command = [sys.executable, str(SCRIPTS / "build_sounds.py"), str(game), str(root)]
            subprocess.run(command, check=True)
            self.assertEqual(json.loads((root / "sounds.json").read_text(encoding="utf-8")), {
                "units": {"AAAR": {
                    "select": ["AAARSelect1.wav", "AAARSelect10.wav"],
                    "order": ["AAAROrder2.wav"],
                    "ready": ["AAARReady.wav"],
                    "deathblow": ["AAARDeathblow.wav"],
                    "other": ["AAARSpell.wav"],
                }},
                "buildings": {"BRC0": "BRC0.wav", "BRC1": "BRCX.wav", "BPHG-extra": "BPHG.wav"},
                "unmatched": {"buildings": ["NONE"], "speech": [], "rejected": []},
            })
            self.assertEqual((root / "sounds/speech/AAARSelect1.wav").read_bytes()[:4], b"RIFF")
            self.assertEqual((root / "sounds/sfx/BRCX.wav").read_bytes()[:4], b"RIFF")
            paths = [root / "sounds.json", *(root / "sounds").rglob("*")]
            before = {path: path.read_bytes() for path in paths if path.is_file()}
            subprocess.run(command, check=True)
            paths = [root / "sounds.json", *(root / "sounds").rglob("*")]
            self.assertEqual({path: path.read_bytes() for path in paths if path.is_file()}, before)
