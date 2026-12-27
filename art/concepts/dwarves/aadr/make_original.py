"""The WBC2 Dragon (AADR) enlarged, for wbc2-details.md and the prompts (T491).

    python3 make_original.py <checkout with reverse-engineering/extracted> <out_dir>

original.png: the portrait. original-game.png: five directions gliding (front, front
corner, side, back, back corner) and the attack from the front. original-head.png: the
head in the portrait and from three sides of the game. Not in git.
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


def frame(sheet, column, row):
    h = sheet.height // 8
    im = sheet.crop((column * 288, row * h, column * 288 + 288, row * h + h))
    return im.crop(im.getbbox())


def board(images, columns, cell, zoom, name):
    out = Image.new("RGB", (cell[0] * columns, cell[1] * -(-len(images) // columns)), "white")
    for i, im in enumerate(images):
        k = min(zoom, (cell[0] - 40) / im.width, (cell[1] - 40) / im.height)
        big = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        x, y = i % columns * cell[0], i // columns * cell[1]
        out.paste(big, (x + (cell[0] - big.width) // 2, y + (cell[1] - big.height) // 2), big)
    out.save(OUT / name)


glide, fight = solid("Aadr.rle"), solid("AADRf.RLE")
views = {k: frame(glide, c, r) for k, c, r in (("front", 4, 4), ("corner", 4, 5), ("side", 4, 2), ("back", 4, 0), ("back corner", 4, 1))}
if __name__ == "__main__":
    for k, im in views.items():
        print(k, im.size)
    board([*views.values(), frame(fight, 7, 4)], 2, (1200, 720), 5, "original-game.png")

    portrait = decode((PICTS / "AADRi.RLE").read_bytes()).crop((0, 0, 144, 140))
    portrait = portrait.crop(portrait.getbbox())
    board([portrait], 1, (1500, 1600), 12, "original.png")

    def head(im, x, y, w=44, h=36):
        return im.crop((x, y, x + w, y + h))
    front, corner, side = views["front"], views["corner"], views["side"]
    board([portrait.crop((portrait.width - 50, 80, portrait.width, 116)),
           head(front, front.width // 2 - 22, front.height - 40, h=40),
           head(corner, 40, corner.height - 45),
           head(side, side.width - 44, side.height // 2 - 26)], 2, (900, 700), 18, "original-head.png")
