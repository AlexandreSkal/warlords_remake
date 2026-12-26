"""The WBC2 College (BPCL) enlarged, for wbc2-details.md and the prompts (T481).

    python3 make_original.py <checkout with reverse-engineering/extracted> <out_dir>

original.png: the finished tower, 6 times, its portrait beside it, and below them the turrets, the
flared collar, the stars with the door, and the foot, larger. Not in git.
"""
import sys
from pathlib import Path

from PIL import Image

ROOT, OUT = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(ROOT / "reverse-engineering/scripts"))
from rle_sprite import decode  # noqa: E402


def load(name):
    im = decode((ROOT / f"reverse-engineering/extracted/xcr/GamePicts/{name}.RLE").read_bytes())
    im.putalpha(im.getchannel("A").point(lambda v: 255 if v == 255 else 0))
    return im


def big(part, k):
    out = Image.new("RGB", (part.width * k, part.height * k), "white")
    large = part.resize(out.size, Image.LANCZOS)
    out.paste(large, (0, 0), large)
    return out


im = load("BPCL")
portrait = load("BPCLi").crop((0, 0, 105, 136))
rows = [
    [big(im.crop((104, 0, 216, 209)), 6), big(portrait, 8)],
    [big(im.crop((110, 30, 210, 125)), 9), big(im.crop((125, 110, 216, 209)), 9)],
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
