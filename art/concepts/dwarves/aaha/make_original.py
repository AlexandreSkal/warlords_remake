"""The WBC2 Harpy (AAHA) enlarged, for wbc2-details.md and the prompts (T519).

    python3 make_original.py <checkout with reverse-engineering/extracted> <out_dir>

original.png: the portrait. original-game.png: front, front corner, side, back corner and
back in flight, then wings up, wings down and two frames of the attack.
original-body.png: head, body, hands and feet, larger. Not in git.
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


stand, fly, fight = solid("Aaha.rle"), solid("AAHAw.RLE"), solid("AAHAf.RLE")
if __name__ == "__main__":
    views = [frame(stand, 116, 0, r) for r in (4, 5, 6, 7, 0)]
    print([im.size for im in views])
    board([*views, frame(fly, 120, 4, 4), frame(fly, 120, 11, 0), frame(fight, 120, 10, 4), frame(fight, 120, 9, 5)],
          3, (860, 640), 7, "original-game.png")

    portrait = decode((PICTS / "AAHAi.RLE").read_bytes()).crop((0, 0, 170, 126))
    portrait = portrait.crop(portrait.getbbox())
    print(portrait.size)
    board([portrait], 1, (1700, 1050), 10, "original.png")

    strike, back = frame(fight, 120, 10, 4), views[4]
    print(strike.size)
    board([portrait.crop((62, 0, 108, 36)), portrait.crop((62, 14, 122, 62)), portrait.crop((66, 52, 110, 98)),
           strike.crop((26, 0, 70, strike.height)), back.crop((28, 0, 70, back.height)), views[2]],
          3, (860, 860), 18, "original-body.png")
