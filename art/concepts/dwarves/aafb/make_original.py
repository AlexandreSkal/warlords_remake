"""The WBC2 Firebat (AAFB) enlarged, for wbc2-details.md and the prompts (T516).

    python3 make_original.py <checkout with reverse-engineering/extracted> <out_dir>

original.png: the portrait. original-game.png: front, front corner, side, back corner and
back with the wings level, then wings up, wings down and two frames of the attack.
original-body.png: head and body, larger. Not in git.
"""
import sys
from pathlib import Path

from PIL import Image

ROOT, OUT = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(ROOT / "reverse-engineering/scripts"))
from rle_sprite import decode  # noqa: E402

PICTS = ROOT / "reverse-engineering/extracted/xcr/GamePicts"


def solid(name):
    """The sprite without its half transparent shadow."""
    im = decode((PICTS / name).read_bytes())
    im.putalpha(im.getchannel("A").point(lambda v: 255 if v == 255 else 0))
    return im


def frame(sheet, width, column, row):
    h = sheet.height // 8
    im = sheet.crop((column * width, row * h, column * width + width, row * h + h))
    return im.crop(im.getbbox())


def board(images, columns, cell, zoom, name):
    out = Image.new("RGB", (cell[0] * columns, cell[1] * -(-len(images) // columns)), "white")
    for i, im in enumerate(images):
        k = min(zoom, (cell[0] - 40) / im.width, (cell[1] - 40) / im.height)
        big = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        x, y = i % columns * cell[0], i // columns * cell[1]
        out.paste(big, (x + (cell[0] - big.width) // 2, y + (cell[1] - big.height) // 2), big)
    out.save(OUT / name)


fly, fight = solid("AAFB.RLE"), solid("AAFBf.RLE")
if __name__ == "__main__":
    views = [frame(fly, 144, 0, r) for r in (4, 3, 2, 1, 0)]
    print([im.size for im in views])
    board([*views, frame(fly, 144, 5, 4), frame(fly, 144, 11, 4), frame(fight, 136, 5, 2), frame(fight, 136, 5, 4)],
          3, (860, 640), 7, "original-game.png")

    portrait = decode((PICTS / "AAFBi.RLE").read_bytes()).crop((0, 0, 144, 120))
    portrait = portrait.crop(portrait.getbbox())
    print(portrait.size)
    board([portrait], 1, (1500, 1050), 10, "original.png")

    front, corner, side, _, back = views
    board([portrait.crop((45, 45, 105, 95)),
           front.crop((40, 0, 78, front.height)),
           side.crop((0, side.height // 2 - 14, side.width, side.height // 2 + 14)),
           back.crop((40, 0, 78, back.height)),
           corner.crop((20, 0, 72, 40))], 3, (800, 760), 18, "original-body.png")
