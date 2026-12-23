"""Tests for the .RLE shadow decoding and the concept reference sheets (T135)."""
import struct
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from build_reference_sheets import build, first_frames, portrait  # noqa: E402
from rle_sprite import decode  # noqa: E402


def sprite(magic: bytes, width: int, rows: list[bytes]) -> bytes:
    """A minimal .RLE file; palette index n decodes to an RGB565 grey-ish n."""
    height = len(rows)
    start, offsets = height * 8, []
    for row in rows:
        offsets.append(start)
        start += len(row)
    stream = struct.pack(f"<{height}I", *offsets) * 2 + b"".join(rows)
    palette = struct.pack("<256H", *range(256))
    return magic + struct.pack("<Ihh", len(stream), width, height) + palette * 8 + bytes(12) + stream


class DecodeTests(unittest.TestCase):
    def alphas(self, image):
        return [[image.getpixel((x, y))[3] for x in range(image.width)] for y in range(image.height)]

    def test_shadow_run_keeps_the_following_pixels_in_place(self):
        image = decode(sprite(b"RS", 6, [b"\xff\x01\xfa\x03\x05\x05"]))
        row = self.alphas(image)[0]
        self.assertEqual(row[0], 0)
        self.assertTrue(all(0 < a < 255 for a in row[1:4]), row)
        self.assertEqual(row[4:], [255, 255])

    def test_plain_sprites_use_0xfa_as_a_colour(self):
        self.assertEqual(self.alphas(decode(sprite(b"RL", 3, [b"\xfa\x03\x05"]))), [[255, 255, 255]])

    def test_gap_of_255_does_not_end_the_row(self):
        image = decode(sprite(b"RS", 257, [b"\xff\xff\x05\x05"]))
        self.assertEqual(self.alphas(image)[0][-3:], [0, 255, 255])

    def test_blank_row_does_not_read_the_next_row(self):
        image = decode(sprite(b"RS", 300, [b"\xff\xff", b"\x05" * 300]))
        self.assertEqual(set(self.alphas(image)[0]), {0})


class SheetTests(unittest.TestCase):
    def test_portrait_drops_buttons_that_touch_it(self):
        sheet = Image.new("RGBA", (144, 374))
        sheet.paste((255, 0, 0, 255), (20, 0, 100, 144))
        sheet.paste((0, 0, 0, 255), (0, 144, 90, 374))
        self.assertEqual(portrait(sheet).size, (80, 144))

    def test_portrait_ignores_stray_rows(self):
        sheet = Image.new("RGBA", (144, 374))
        sheet.putpixel((60, 0), (0, 0, 0, 255))
        sheet.paste((255, 0, 0, 255), (20, 10, 100, 120))
        self.assertEqual(portrait(sheet).size, (80, 110))

    def test_first_frames_splits_directions(self):
        sheet = Image.new("RGBA", (4 * 50, 8 * 40))
        for row in range(8):
            for col in range(4):
                sheet.paste((row * 10, col * 10, 0, 255), (col * 50 + 10, row * 40 + 5, col * 50 + 40, row * 40 + 35))
        frames = first_frames(sheet)
        self.assertEqual(len(frames), 8)
        self.assertEqual([f.getpixel((2, 2))[:2] for f in frames], [(r * 10, 0) for r in range(8)])
        self.assertEqual({f.size for f in frames}, {(30, 30)})

    def test_units_without_art_are_reported(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "xcr/GamePicts").mkdir(parents=True)
            units = [{"id": "ghost", "name": "Ghost", "race": "undead", "reference": "ZZZZ"}]  # optional fields absent
            index = build(units, {}, root / "xcr/GamePicts", root / "out")
            self.assertEqual(index[0]["portrait"], None)
            self.assertEqual(index[0]["missing"], ["portrait", "frames"])
            self.assertTrue((root / "out" / index[0]["sheet"]).is_file())


if __name__ == "__main__":
    unittest.main()
