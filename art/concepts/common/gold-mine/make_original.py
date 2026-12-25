"""The WBC2 Gold Mine enlarged, for wbc2-details.md and the prompts (T328).

    python3 make_original.py <checkout with reverse-engineering/extracted> <out_dir>

original.png: the portrait of level 1. original-game.png: level 1 in the game.
original-hidden.png: level 1 damaged and level 3, which show parts hidden in level 1.
level-2.png, level-3.png: their portraits. level-2-game.png, level-3-game.png: in the game.
levels-game.png: the three levels in the game at one scale (T375).
Not in git.
"""
import sys
from pathlib import Path

from PIL import Image

ROOT, OUT = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(ROOT / "reverse-engineering/scripts"))
from rle_sprite import decode  # noqa: E402

PICTS = ROOT / "reverse-engineering/extracted/xcr/GamePicts"
OUT.mkdir(parents=True, exist_ok=True)


def enlarge(name, box=None, k=10):
    im = decode((PICTS / name).read_bytes()).convert("RGBA")
    if box:
        im = im.crop(box)
    im.putalpha(im.getchannel("A").point(lambda v: 255 if v == 255 else 0))  # no shadow
    im = im.crop(im.getbbox())
    big = im.resize((im.width * k, im.height * k), Image.LANCZOS)
    out = Image.new("RGB", (big.width + 60, big.height + 60), "white")
    out.paste(big, (30, 30), big)
    return out


enlarge("BRG0i.RLE", (0, 0, 140, 144), 12).save(OUT / "original.png")
enlarge("BRG0.RLE").save(OUT / "original-game.png")
a, b = enlarge("BRG0d.RLE", k=8), enlarge("BRG2.RLE", k=6)
both = Image.new("RGB", (a.width + b.width, max(a.height, b.height)), "white")
both.paste(a, (0, 0))
both.paste(b, (a.width, 0))
both.save(OUT / "original-hidden.png")
for n in (2, 3):
    enlarge(f"BRG{n - 1}i.RLE", (0, 0, 140, 144), 12).save(OUT / f"level-{n}.png")
    enlarge(f"BRG{n - 1}.RLE", k=8).save(OUT / f"level-{n}-game.png")
three = [enlarge(f"BRG{n}.RLE", k=5) for n in range(3)]
row = Image.new("RGB", (sum(i.width for i in three), max(i.height for i in three)), "white")
x = 0
for i in three:
    row.paste(i, (x, row.height - i.height))
    x += i.width
row.save(OUT / "levels-game.png")
