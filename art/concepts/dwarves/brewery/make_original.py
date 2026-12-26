"""The WBC2 Brewery (BPBR) enlarged, for wbc2-details.md and the prompts (T464).

    python3 make_original.py <checkout with reverse-engineering/extracted> <out_dir>

original.png: the finished building, 6 times, and below it the door, the tower with its turret, the
roof of the hall, and the windows, barrels and rail, larger. Not in git.
"""
import sys
from pathlib import Path

from PIL import Image

ROOT, OUT = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(ROOT / "reverse-engineering/scripts"))
from rle_sprite import decode  # noqa: E402

im = decode((ROOT / "reverse-engineering/extracted/xcr/GamePicts/BPBR.RLE").read_bytes())
im.putalpha(im.getchannel("A").point(lambda v: 255 if v == 255 else 0))


def big(part, k):
    out = Image.new("RGB", (part.width * k, part.height * k), "white")
    large = part.resize(out.size, Image.LANCZOS)
    out.paste(large, (0, 0), large)
    return out


whole = big(im.crop(im.getbbox()), 6)
rows = [
    [whole],
    [big(im.crop(b), 10) for b in ((16, 120, 74, 185), (146, 0, 218, 120))],
    [big(im.crop(b), 9) for b in ((38, 25, 184, 138),)],
    [big(im.crop(b), 9) for b in ((70, 108, 210, 197),)],
]
page = Image.new("RGB", (max(sum(c.width + 30 for c in r) for r in rows), sum(max(c.height for c in r) + 40 for r in rows)), "white")
y = 20
for r in rows:
    x = (page.width - sum(c.width + 30 for c in r)) // 2
    for c in r:
        page.paste(c, (x, y))
        x += c.width + 30
    y += max(c.height for c in r) + 40
page.save(OUT / "original.png")
