"""The WBC2 Mortar (BWMO) enlarged, for wbc2-details.md and the prompts (T465).

    python3 make_original.py <checkout with reverse-engineering/extracted> <out_dir>

original.png: the building in the game without its shadow and the portrait; below them the frame without
the barrel and the bare barrel, from the construction stages. Not in git.
"""
import sys
from pathlib import Path

from PIL import Image

ROOT, OUT = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(ROOT / "reverse-engineering/scripts"))
from rle_sprite import decode  # noqa: E402


def big(name, k, box=None):
    im = decode((ROOT / f"reverse-engineering/extracted/xcr/GamePicts/{name}.RLE").read_bytes()).convert("RGBA")
    im.putalpha(im.getchannel("A").point(lambda v: 255 if v == 255 else 0))
    im = im.crop(box) if box else im
    im = im.crop(im.getbbox())
    out = Image.new("RGB", (im.width * k, im.height * k), "white")
    large = im.resize(out.size, Image.LANCZOS)
    out.paste(large, (0, 0), large)
    return out


rows = [[big("BWMO", 9), big("BWMOi", 8, (0, 0, 140, 130))], [big("BWMOz", 6, (0, 0, 118, 84)), big("BWMOz", 6, (118, 0, 238, 84))]]
page = Image.new("RGB", (max(sum(c.width + 40 for c in r) for r in rows) + 40, sum(max(c.height for c in r) + 40 for r in rows) + 40), "white")
y = 40
for r in rows:
    x = 40
    for c in r:
        page.paste(c, (x, y))
        x += c.width + 40
    y += max(c.height for c in r) + 40
page.save(OUT / "original.png")
