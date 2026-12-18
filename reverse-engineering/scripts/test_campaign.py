import json
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

SCRIPTS = Path(__file__).resolve().parent
RECORD = 0x104C


def province(name, x, y, owner=-1, capital=0, race=0, neighbours=(), tribute=0, bonus=0, value=0):
    record = bytearray(RECORD)
    record[0:len(name)] = name.encode("latin-1")
    struct.pack_into("<hhhh", record, 0x140, x, y, owner, capital)
    struct.pack_into("<h", record, 0x14A, race)
    struct.pack_into(f"<{len(neighbours)}h", record, 0x158, *neighbours)
    struct.pack_into("<h", record, 0x168, len(neighbours))
    struct.pack_into("<hhi", record, 0x1040, tribute, bonus, value)
    return bytes(record)


class CampaignTests(unittest.TestCase):
    def run_parser(self):
        with tempfile.TemporaryDirectory() as directory:
            game = Path(directory) / "game"
            out = Path(directory) / "out"
            (game / "Data").mkdir(parents=True)
            (game / "English").mkdir()
            system = out / "xcr" / "System"
            text = out / "xcr" / "English" / "Text"
            system.mkdir(parents=True)
            text.mkdir(parents=True)
            (game / "Data" / "Etheria.cmp").write_bytes(
                province("North", 10, 20, owner=2, capital=1, race=2, neighbours=(1,), tribute=2, bonus=0, value=2)
                + province("South", 30, 40, race=7, neighbours=(0,), tribute=1, bonus=11, value=1)
                + province("Coast", 50, 60, race=0, bonus=13, value=2))
            regions = bytearray([255]) * (800 * 600)
            for x in range(4):  # column-major: index = x * 600 + y
                regions[x * 600 + 0] = 0
                regions[x * 600 + 1] = 1
            (game / "Data" / "Etheria.prv").write_bytes(bytes(regions))
            (game / "English" / "Etheria.cfg").write_text(
                "[CAMP_PROVNAME_000]\tNorth\n[CAMP_PROVDESC_000]\tCold hills.\n"
                "[CAMP_SCENRUL0_001]\tNo towers\n[CAMP_SCENVIC1_001]\tRaze all buildings\n",
                encoding="latin-1")
            (game / "English" / "Game.txt").write_text(
                "[0683]\tBonus: None\n[0684]\tBonus: Improves Damage for all units (+%d)\n"
                "[0694]\tBonus: Unlocks a new unit (%s)\n[0696]\tBonus: Improves all View Ranges (+%d)\n"
                "[0796]\tBonus: Allows you to lead the Undead\n", encoding="latin-1")
            (system / "Army.cfg").write_text(
                "[ARMIES]\n000 AHPX MGH-LI-- ------------ -:---- --:---- - ---:--- Peasant\n"
                "001 AHJX MGH-LIA- ------------ -:---- --:---- - ---:--- Halberdier\n", encoding="ascii")
            Image.new("RGB", (800, 600), (1, 2, 3)).save(text / "Camp_BG_on.bmp")
            subprocess.run([sys.executable, str(SCRIPTS / "parse_campaign.py"), str(game), str(out)],
                           check=True, capture_output=True, text=True)
            data = json.loads((out / "campaign.json").read_text(encoding="utf-8"))
            mask = Image.open(out / "campaign" / "regions.png")
            art = Image.open(out / "campaign" / "map.png")
            return data, mask.convert("RGB"), art

    def test_provinces_carry_owner_race_bonus_and_neighbours(self):
        data, _, _ = self.run_parser()
        north, south, coast = data
        self.assertEqual(north["name"], "North")
        self.assertEqual(north["description"], "Cold hills.")
        self.assertEqual((north["x"], north["y"]), (10, 20))
        self.assertTrue(north["capital"])
        self.assertEqual(north["race"], "Undead")
        self.assertEqual(north["bonus"], "Allows you to lead the Undead")
        self.assertEqual(north["tribute"], 2)
        self.assertEqual(north["neighbours"], [1])
        self.assertEqual(south["race"], "Wood Elves")
        self.assertEqual(south["bonus"], "Unlocks a new unit (Halberdier)")
        self.assertEqual(south["rules"], ["No towers"])
        self.assertEqual(south["victory"], ["Raze all buildings"])
        self.assertEqual(coast["bonus"], "Improves all View Ranges (+2)")
        self.assertFalse(coast["capital"])

    def test_region_mask_is_transposed_and_encodes_the_index_in_red(self):
        _, mask, art = self.run_parser()
        self.assertEqual(mask.size, (800, 600))
        self.assertEqual(mask.getpixel((3, 0))[0], 0)
        self.assertEqual(mask.getpixel((3, 1))[0], 1)
        self.assertEqual(mask.getpixel((5, 0))[0], 255)
        self.assertEqual(art.size, (800, 600))


if __name__ == "__main__":
    unittest.main()
