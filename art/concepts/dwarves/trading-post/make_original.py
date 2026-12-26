"""The WBC2 Trading Post (BPTP) enlarged, for wbc2-details.md and the prompts (T460).

    python3 make_original.py <checkout with reverse-engineering/extracted> <out_dir>

original.png: the finished building without its shadow, 6 times, and below it the inner corner with the
turret and the tusk door, the left yard, the banner, the wares at the right, a gable end and a chimney,
larger. Not in git.
"""
import sys
from pathlib import Path

from PIL import Image

ROOT, OUT = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(ROOT / "reverse-engineering/scripts"))
from rle_sprite import decode  # noqa: E402

im = decode((ROOT / "reverse-engineering/extracted/xcr/GamePicts/BPTP.RLE").read_bytes())
im.putalpha(im.getchannel("A").point(lambda v: 255 if v == 255 else 0))


def big(part, k):
    out = Image.new("RGB", (part.width * k, part.height * k), "white")
    large = part.resize(out.size, Image.LANCZOS)
    out.paste(large, (0, 0), large)
    return out


whole = big(im.crop(im.getbbox()), 6)
rows = [
    [whole],
    [big(im.crop(b), 8) for b in ((120, 45, 235, 140), (85, 95, 160, 190))],
    [big(im.crop(b), 8) for b in ((168, 125, 210, 185), (150, 148, 255, 223), (232, 50, 307, 175))],
    [big(im.crop(b), 8) for b in ((30, 35, 110, 160), (0, 0, 0, 0)) if b[2]],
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
