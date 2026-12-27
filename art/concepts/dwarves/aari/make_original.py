"""The WBC2 Griffon (AARI) enlarged, for wbc2-details.md and the prompts (T492).

    python3 make_original.py <checkout with reverse-engineering/extracted> <out_dir>

original.png: the portrait. original-game.png: front, front corner, side, back corner and
back in flight, and four frames of the attack. Not in git.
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


fly, fight = solid("Aari.rle"), solid("AARIf.RLE")
frames = [frame(fly, 212, 0, r) for r in (4, 5, 6, 7, 0)]
frames += [frame(fight, 232, c, r) for c, r in ((3, 5), (5, 6), (9, 3), (4, 2))]
if __name__ == "__main__":
    print([im.size for im in frames])
    out = Image.new("RGB", (2700, 2160), "white")
    for i, im in enumerate(frames):
        big = im.resize((im.width * 5, im.height * 5), Image.LANCZOS)
        out.paste(big, (i % 3 * 900 + (900 - big.width) // 2, i // 3 * 720 + (720 - big.height) // 2), big)
    out.save(OUT / "original-game.png")

    im = decode((PICTS / "AARIi.RLE").read_bytes()).crop((0, 20, 170, 130))
    im = im.crop(im.getbbox())
    big = im.resize((im.width * 9, im.height * 9), Image.LANCZOS)
    out = Image.new("RGB", (big.width + 160, big.height + 160), "white")
    out.paste(big, (80, 80), big)
    out.save(OUT / "original.png")
