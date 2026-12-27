import struct
import unittest

from PIL import Image

from build_upgrades import families, producers, read_table, rows_of

CFG = """[PRODUCTION]
BKD0 D 1:BKD1 -:---- 0:PMSG | ---- ---- ---- ---- 050
BKD1 D 2:BKD2 -:---- 0:PMSG 0:PMSR | ---- ---- ---- ---- 050
BAE0 H 3:BAE1 0:AAEG | BKP2 ---- ---- ---- 050
BAE0 D 3:BAE1 0:AAEG | BKD2 ---- ---- ---- 050
BPFO D 0:ADBX 0:PMIT | BKD0 ---- ---- ---- 050
[DEPENDENCIES]
D PMSG : ---- ---- ---- ---- 055
"""


def sheet(looks):
    """One 90x90 cell for each (colour, colour of the badge corner)."""
    image = Image.new("RGB", (90 * len(looks), 180))
    for index, (colour, badge) in enumerate(looks):
        image.paste(colour, (index * 90, 0, index * 90 + 90, 90))
        image.paste(badge, (index * 90 + 65, 65, index * 90 + 85, 85))
    return image


class UpgradeTests(unittest.TestCase):
    def test_table_of_the_program(self):
        data = b"xxxx" + b"BKD1PMSG" + struct.pack("<I", 2)
        self.assertEqual(read_table(data, lambda address: address - 100, 104, 112), ["BKD1", "PMSG"])

    def test_a_building_keeps_its_upgrades_at_every_level(self):
        self.assertEqual(producers(CFG, "D"), {"BKD1": "BKD0", "PMSG": "BKD0", "BKD2": "BKD0", "PMSR": "BKD0", "BAE1": "BAE0", "PMIT": "BPFO"})

    def test_pictures_that_differ_only_in_the_number_are_one_drawing(self):
        image = sheet([("red", "white"), ("red", "black"), ("blue", "blue"), ("red", "red")])
        self.assertEqual(families(image, ["BKD1", "BKD2", "PMIT", "PMSG"]), [["BKD1", "BKD2"], ["PMIT"], ["PMSG"]])

    def test_steps_of_one_upgrade_are_one_drawing_even_in_another_tone(self):
        image = sheet([("red", "white"), ("pink", "black"), ("blue", "blue")])
        self.assertEqual(families(image, ["PZE1", "PZE2", "PPA0"]), [["PZE1", "PZE2"], ["PPA0"]])

    def test_rows_have_building_number_and_drawing(self):
        rows = rows_of("dwarves", [["BKD1", "BKD2"], ["PMSG", "PMSR"], ["PMIT"]], producers(CFG, "D"), lambda code: "Name " + code)
        self.assertEqual([(r["code"], r["building"], r["number"], r["drawing"]) for r in rows], [
            ("BKD1", "BKD0", 2, "BKD1"), ("BKD2", "BKD0", 3, "BKD1"), ("PMSG", "BKD0", 1, "PMSG"), ("PMSR", "BKD0", 2, "PMSG"), ("PMIT", "BPFO", None, "PMIT")])
        self.assertEqual(rows[0]["icon"], "icons/upgrades/dwarves/BKD1.png")
        self.assertEqual(rows[4]["name"], "Name PMIT")


if __name__ == "__main__":
    unittest.main()
