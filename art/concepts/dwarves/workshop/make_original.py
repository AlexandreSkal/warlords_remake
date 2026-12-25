"""The WBC2 Dwarf Workshop (BPWS) enlarged, for wbc2-details.md and the prompts (T416).

    python3 make_original.py <checkout with reverse-engineering/extracted> <out_dir>

original.png: the finished building without its shadow, 8 times, and below it the slit, both chimney
heads, the window, the door with the ramp and the racks, larger. One file, because the image tool
takes at most five references. Not in git.
"""
import sys
from pathlib import Path

from PIL import Image

ROOT, OUT = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(ROOT / "reverse-engineering/scripts"))
from rle_sprite import decode  # noqa: E402

im = decode((ROOT / "reverse-engineering/extracted/xcr/GamePicts/BPWS.RLE").read_bytes())
im.putalpha(im.getchannel("A").point(lambda v: 255 if v == 255 else 0))


def big(box, k):
    part = im.crop(box)
    part = part.resize((part.width * k, part.height * k), Image.LANCZOS)
    out = Image.new("RGB", part.size, "white")
    out.paste(part, (0, 0), part)
    return out


x, y, right, low = im.getbbox()
whole = big((x, y, right, low), 8)
crops = [big((x + a, b, x + c, d), 9) for a, b, c, d in
         ((20, 25, 80, 75), (-2, 0, 28, 45), (79, 8, 110, 60), (0, 95, 48, 140), (58, 95, 116, 172), (38, 130, 80, 172))]
page = Image.new("RGB", (sum(c.width + 30 for c in crops), whole.height + 60 + max(c.height for c in crops)), "white")
page.paste(whole, ((page.width - whole.width) // 2, 20))
at = 0
for c in crops:
    page.paste(c, (at, whole.height + 60))
    at += c.width + 30
page.save(OUT / "original.png")
