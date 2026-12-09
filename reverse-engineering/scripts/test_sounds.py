import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


SCRIPTS = Path(__file__).resolve().parent
FIXTURES = SCRIPTS / "fixtures" / "sounds"


class SoundsTest(unittest.TestCase):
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
                "unmatched": {"buildings": ["NONE"], "speech": []},
            })
            self.assertEqual((root / "sounds/speech/AAARSelect1.wav").read_bytes()[:4], b"RIFF")
            self.assertEqual((root / "sounds/sfx/BRCX.wav").read_bytes()[:4], b"RIFF")
            paths = [root / "sounds.json", *(root / "sounds").rglob("*")]
            before = {path: path.read_bytes() for path in paths if path.is_file()}
            subprocess.run(command, check=True)
            paths = [root / "sounds.json", *(root / "sounds").rglob("*")]
            self.assertEqual({path: path.read_bytes() for path in paths if path.is_file()}, before)
