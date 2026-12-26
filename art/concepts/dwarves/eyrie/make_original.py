"""The WBC2 Eyrie (BAE0) enlarged, for wbc2-details.md and the prompts (T427).

    python3 make_original.py <checkout with reverse-engineering/extracted> <out_dir>

original.png: the finished level 1 without its shadow, 8 times, and below it the nest with the eggs, the
crag with its roots, the foot and the four stones, larger. levels.png: the three levels side by side,
for the list only, never for the image tool. Not in git.
"""
import sys
from pathlib import Path

from PIL import Image

ROOT, OUT = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(ROOT / "reverse-engineering/scripts"))
from rle_sprite import decode  # noqa: E402


def sprite(name):
    im = decode((ROOT / f"reverse-engineering/extracted/xcr/GamePicts/{name}.rle").read_bytes())
    im.putalpha(im.getchannel("A").point(lambda v: 255 if v == 255 else 0))
    return im.crop(im.getbbox())


def big(im, k):
    out = Image.new("RGB", (im.width * k, im.height * k), "white")
    part = im.resize(out.size, Image.LANCZOS)
    out.paste(part, (0, 0), part)
    return out


levels = [sprite(f"Bae{i}") for i in range(3)]
row = Image.new("RGB", (sum(big(s, 4).width + 40 for s in levels), 4 * max(s.height for s in levels)), "white")
at = 0
for s in levels:
    b = big(s, 4)
    row.paste(b, (at, row.height - b.height))
    at += b.width + 40
row.save(OUT / "levels.png")

one = levels[0]
whole = big(one, 8)
crops = [big(one.crop(box), 9) for box in ((32, 0, 111, 62), (30, 52, 120, 104), (28, 96, 116, 140))]
stones = [big(one.crop(box), 12) for box in ((0, 99, 19, 123), (39, 126, 61, 154), (100, 126, 119, 151), (127, 92, 143, 118))]
rows = [[whole], crops, stones]
page = Image.new("RGB", (max(sum(c.width + 30 for c in r) for r in rows), sum(max(c.height for c in r) + 40 for r in rows)), "white")
y = 20
for r in rows:
    x = (page.width - sum(c.width + 30 for c in r)) // 2
    for c in r:
        page.paste(c, (x, y))
        x += c.width + 30
    y += max(c.height for c in r) + 40
page.save(OUT / "original.png")
