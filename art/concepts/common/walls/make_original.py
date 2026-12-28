"""The WBC2 walls enlarged, for the prompts: make_original.py <checkout with reverse-engineering/extracted> <out.png>. Not in git."""
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "reverse-engineering/scripts"))
from rle_sprite import decode  # noqa: E402

out = Image.new("RGB", (1500, 1160), "white")
for i, name in enumerate(("Bwg0.rle", "Bwg1.rle", "Bwg2.rle", "Bwra.rle")):
    im = decode((ROOT / "reverse-engineering/extracted/xcr/GamePicts" / name).read_bytes())
    im.putalpha(im.getchannel("A").point(lambda v: 255 if v == 255 else 0))  # no shadow
    im = im.crop(im.getbbox())
    k = min(520 / im.height, 660 / im.width)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    out.paste(im, (40 + i % 2 * 740, 30 + i // 2 * 570), im)
out.save(sys.argv[2])
