"""The WBC2 Eagle (AAEG) enlarged, for wbc2-details.md and the prompts (T319).

    python3 make_original.py <checkout with reverse-engineering/extracted> <out_dir>

original.png: the portrait. original-game.png: six directions gliding, one with the
wings raised, and the attack from the front, the corner and behind. Not in git.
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
    im = sheet.crop((column * 136, row * h, column * 136 + 136, row * h + h))
    return im.crop(im.getbbox())


glide, fight = solid("Aaeg.rle"), solid("AAEGf.RLE")
frames = [frame(glide, 0, r) for r in (4, 5, 0, 2, 7)] + [frame(glide, 3, 5)]
frames += [frame(fight, 7, 4), frame(fight, 9, 5), frame(fight, 7, 0)]
out = Image.new("RGB", (2400, 2040), "white")
for i, im in enumerate(frames):
    big = im.resize((im.width * 6, im.height * 6), Image.LANCZOS)
    out.paste(big, (i % 3 * 800 + (800 - big.width) // 2, i // 3 * 680 + (680 - big.height) // 2), big)
out.save(OUT / "original-game.png")

im = decode((PICTS / "AAEGi.RLE").read_bytes()).crop((0, 15, 170, 135))
im = im.crop(im.getbbox())
big = im.resize((im.width * 9, im.height * 9), Image.LANCZOS)
out = Image.new("RGB", (big.width + 160, big.height + 160), "white")
out.paste(big, (80, 80), big)
out.save(OUT / "original.png")
