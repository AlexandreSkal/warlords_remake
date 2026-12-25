"""The WBC2 Dwarf Foundry (BPFO) enlarged, for wbc2-details.md and the prompts (T415).

    python3 make_original.py <checkout with reverse-engineering/extracted> <out_dir>

original.png: the finished building without its shadow, 7 times, and below it the wheel, the barred
arch, the saw, the ring of the dome and the same ring in the neutral grey of the portrait. One file, because the image tool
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


game, portrait = solid("BPFO.RLE"), solid("BPFOi.RLE")
whole = big(game, None, 7)
x, y = game.getbbox()[:2]
parts = (((62, 40, 142, 150), 7), ((130, 68, 162, 120), 12), ((110, 0, 199, 106), 7), ((20, 16, 90, 66), 8))
crops = [big(game, (x + a, y + b, x + c, y + d), k) for (a, b, c, d), k in parts]
crops.append(big(portrait, (24, 27, 66, 60), 12))
row = Image.new("RGB", (sum(c.width + 40 for c in crops), max(c.height for c in crops)), "white")
at = 0
for c in crops:
    row.paste(c, (at, 0))
    at += c.width + 40
both = Image.new("RGB", (max(whole.width, row.width) + 80, whole.height + row.height + 120), "white")
both.paste(whole, ((both.width - whole.width) // 2, 40))
both.paste(row, ((both.width - row.width) // 2, whole.height + 80))
both.save(OUT / "original.png")
