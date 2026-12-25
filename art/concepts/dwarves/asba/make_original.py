"""The WBC2 Battering Ram (ASBA) enlarged, for wbc2-details.md and the prompts (T322).

    python3 make_original.py <checkout with reverse-engineering/extracted> <out_dir>

original.png: the portrait. original-game.png: six directions of Asba.rle. Not in git.
"""
import sys
from pathlib import Path

from PIL import Image

ROOT, OUT = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(ROOT / "reverse-engineering/scripts"))
from rle_sprite import decode  # noqa: E402

EXTRACTED = ROOT / "reverse-engineering/extracted"
im = Image.open(EXTRACTED / "reference-sheets/dwarves/battering-ram-portrait.png").convert("RGBA")
im = im.crop(im.getbbox())
k = max(1, 1600 // im.width)
big = im.resize((im.width * k, im.height * k), Image.LANCZOS)
out = Image.new("RGB", big.size, "white")
out.paste(big, (0, 0), big)
out.save(OUT / "original.png")

sheet = decode((EXTRACTED / "xcr/GamePicts/Asba.rle").read_bytes())
h = sheet.height // 8
w = sheet.width // 2
out = Image.new("RGB", (2400, 1400), "white")
for i, r in enumerate((4, 5, 6, 0, 1, 2)):
    im = sheet.crop((0, r * h, w, r * h + h))
    im.putalpha(im.getchannel("A").point(lambda v: 255 if v == 255 else 0))  # no shadow
    im = im.crop(im.getbbox())
    big = im.resize((im.width * 4, im.height * 4), Image.LANCZOS)
    out.paste(big, (i % 3 * 800 + (800 - big.width) // 2, i // 3 * 700 + (700 - big.height) // 2), big)
out.save(OUT / "original-game.png")
