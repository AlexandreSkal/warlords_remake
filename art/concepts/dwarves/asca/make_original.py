"""The WBC2 Catapult (ASCA) enlarged, for wbc2-details.md and the prompts (T484).

    python3 make_original.py <checkout with reverse-engineering/extracted> <out_dir>

original.png: the portrait. original-game.png: six directions of Asca.rle. Not in git.
"""
import sys
from pathlib import Path

from PIL import Image

ROOT, OUT = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(ROOT / "reverse-engineering/scripts"))
from rle_sprite import decode  # noqa: E402

EXTRACTED = ROOT / "reverse-engineering/extracted"
im = Image.open(EXTRACTED / "reference-sheets/humans/catapult-portrait.png").convert("RGBA")
im = im.crop(im.getbbox())
k = max(1, 1600 // im.width)
big = im.resize((im.width * k, im.height * k), Image.LANCZOS)
out = Image.new("RGB", big.size, "white")
out.paste(big, (0, 0), big)
out.save(OUT / "original.png")

sheet = decode((EXTRACTED / "xcr/GamePicts/Asca.rle").read_bytes())
h, w = sheet.height // 8, sheet.width // 2
out = Image.new("RGB", (2700, 1800), "white")
for i, r in enumerate((4, 5, 6, 0, 7, 2)):  # front, front corner, side; rear, rear corner, other side
    im = sheet.crop((0, r * h, w, r * h + h)).convert("RGBA")
    im.putalpha(im.getchannel("A").point(lambda v: 255 if v == 255 else 0))  # no shadow
    im = im.crop(im.getbbox())
    big = im.resize((im.width * 8, im.height * 8), Image.LANCZOS)
    out.paste(big, (i % 3 * 900 + (900 - big.width) // 2, i // 3 * 900 + (900 - big.height) // 2), big)
out.save(OUT / "original-game.png")
