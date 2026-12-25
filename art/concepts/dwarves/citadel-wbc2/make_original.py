"""The WBC2 Dwarf Citadel (BKD0) enlarged, for wbc2-details.md and the prompts (T373).

    python3 make_original.py <checkout with reverse-engineering/extracted> <out_dir>

original.png: the finished level 1 without its shadow, 7 times, and below it a window, the door, an
iron ring with its banner and the path posts, larger still. levels.png: the five levels. Not in git.
"""
import sys
from pathlib import Path

from PIL import Image

ROOT, OUT = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(ROOT / "reverse-engineering/scripts"))
from rle_sprite import decode  # noqa: E402


def solid(name):
    im = decode((ROOT / "reverse-engineering/extracted/xcr/GamePicts" / name).read_bytes())
    im.putalpha(im.getchannel("A").point(lambda v: 255 if v == 255 else 0))
    return im.crop(im.getbbox())


def big(im, k):
    im = im.resize((im.width * k, im.height * k), Image.LANCZOS)
    out = Image.new("RGB", im.size, "white")
    out.paste(im, (0, 0), im)
    return out


def row(images, gap=40):
    out = Image.new("RGB", (sum(i.width + gap for i in images), max(i.height for i in images)), "white")
    at = 0
    for i in images:
        out.paste(i, (at, out.height - i.height))
        at += i.width + gap
    return out


game = solid("BKD0.RLE")
whole = big(game, 7)
parts = row([big(game.crop(b), 9) for b in ((60, 78, 82, 120), (92, 62, 130, 158), (0, 120, 56, 187), (84, 154, 138, 191))])
page = Image.new("RGB", (max(whole.width, parts.width), whole.height + parts.height + 40), "white")
page.paste(whole, ((page.width - whole.width) // 2, 0))
page.paste(parts, ((page.width - parts.width) // 2, whole.height + 40))
page.save(OUT / "original.png")
row([big(solid(f"BKD{i}.RLE"), 3) for i in range(5)]).save(OUT / "levels.png")
