"""Run from reverse-engineering/scripts: python3 -m unittest test_capture_ui"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

SCRIPTS = Path(__file__).resolve().parent
FIXTURES = SCRIPTS / "fixtures" / "ui"
sys.path.insert(0, str(SCRIPTS))
import capture_ui  # noqa: E402


class HotkeyTests(unittest.TestCase):
    def test_manual_table_becomes_sections_of_action_and_key(self):
        html = (FIXTURES / "Hot_Keys.htm").read_text(encoding="latin-1")
        self.assertEqual(capture_ui.parse_hotkeys(html), [
            {"section": "General commands", "rows": [
                {"action": "Center on your starting location", "key": "Home"},
                {"action": "Display more information about a single selected unit or building",
                 "key": "Right-Click on interface picture"},
            ]},
            {"section": "Hero", "rows": [{"action": "Open hero's spellbook", "key": "S"}]},
        ])


class SequenceTests(unittest.TestCase):
    def test_every_sequence_is_valid_for_play_wbc2(self):
        import play_wbc2
        for name, words in capture_ui.SEQUENCES.items():
            with self.subTest(name):
                self.assertTrue(play_wbc2.parse(words))


class CollectTests(unittest.TestCase):
    def test_collect_copies_play_shots_crops_details_and_keys_sprites(self):
        with tempfile.TemporaryDirectory() as folder:
            extracted = Path(folder)
            shots = extracted / "play" / "shots"
            shots.mkdir(parents=True)
            hud = Image.new("RGB", (1024, 768), (10, 20, 30))
            hud.putpixel((140, 630), (200, 0, 0))
            hud.save(shots / "hud-hero.png")
            pict = extracted / "xcr" / "GlobalPict"
            pict.mkdir(parents=True)
            sprite = Image.new("RGB", (4, 2), (255, 0, 255))
            sprite.putpixel((1, 1), (1, 2, 3))
            sprite.save(pict / "SpellPopup.bmp")
            manual = extracted / "manuals" / "Battlecry_II_Appendix"
            manual.mkdir(parents=True)
            (manual / "Hot_Keys.htm").write_bytes((FIXTURES / "Hot_Keys.htm").read_bytes())

            result = subprocess.run([sys.executable, str(SCRIPTS / "capture_ui.py"), "collect", str(extracted)],
                                    check=True, capture_output=True, text=True)

            ui = extracted / "ui"
            with Image.open(ui / "hud-hero.png") as copied:
                self.assertEqual(copied.size, (1024, 768))
            minimap = Image.open(ui / "minimap.png")
            self.addCleanup(minimap.close)
            self.assertEqual(minimap.size, (128, 128))
            self.assertEqual(minimap.getpixel((8, 6)), (200, 0, 0))
            popup = Image.open(ui / "sprites" / "SpellPopup.png")
            self.addCleanup(popup.close)
            self.assertEqual(popup.getpixel((0, 0))[3], 0)
            self.assertEqual(popup.getpixel((1, 1)), (1, 2, 3, 255))
            hotkeys = json.loads((ui / "hotkeys.json").read_text(encoding="utf-8"))
            self.assertEqual(hotkeys[1]["section"], "Hero")
            self.assertIn("missing", result.stdout)


if __name__ == "__main__":
    unittest.main()
