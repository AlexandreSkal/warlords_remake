"""The WBC2 Dwarf Armory (BAAR) enlarged, for wbc2-details.md and the prompts (T362).

    python3 make_original.py <checkout with reverse-engineering/extracted> <out_dir>

original.png: the finished building without its shadow, 7 times, and below it the door, the weapon
racks, an upper turret and the door of the portrait, larger still. One file, because the image tool
takes at most five references. Not in git.
"""
import sys
from pathlib import Path

from PIL import Image

ROOT, OUT = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(ROOT / "reverse-engineering/scripts"))
from rle_sprite import decode  # noqa: E402

PICTS = ROOT / "reverse-engineering/extracted/xcr/GamePicts"


def solid(name):
    im = decode((PICTS / name).read_bytes())
    im.putalpha(im.getchannel("A").point(lambda v: 255 if v == 255 else 0))
    return im


def big(im, box, k):
    im = im.crop(box or im.getbbox())
    im = im.resize((im.width * k, im.height * k), Image.LANCZOS)
    out = Image.new("RGB", im.size, "white")
    out.paste(im, (0, 0), im)
    return out


game, portrait = solid("BAAR.RLE"), solid("BAARi.RLE")
whole = big(game, None, 7)
page = Image.new("RGB", (whole.width + 80, whole.height + 80), "white")
page.paste(whole, (40, 40))

x, y = game.getbbox()[:2]
crops = [big(game, (x + 28, y + 120, x + 80, y + 200), 11), big(game, (x, y + 113, x + 20, y + 158), 20),
         big(game, (x + 74, y + 160, x + 93, y + 204), 20), big(game, (x + 50, y + 38, x + 92, y + 124), 11),
         big(portrait, (10, 70, 70, 138), 11)]
row = Image.new("RGB", (sum(c.width + 40 for c in crops), max(c.height for c in crops)), "white")
at = 0
for c in crops:
    row.paste(c, (at, 0))
    at += c.width + 40
both = Image.new("RGB", (max(page.width, row.width), page.height + row.height), "white")
both.paste(page, ((both.width - page.width) // 2, 0))
both.paste(row, ((both.width - row.width) // 2, page.height))
both.save(OUT / "original.png")
