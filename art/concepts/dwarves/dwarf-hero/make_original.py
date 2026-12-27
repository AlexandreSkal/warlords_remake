"""The WBC2 Dwarf Hero (ADHX) enlarged, for wbc2-details.md and the prompts (T562).

    python3 make_original.py <checkout with reverse-engineering/extracted> <out_dir>

original.png: the portrait. original-front.png: front and both front corners.
original-back.png: back, back corner and side. original-weapon.png: four frames of the
attack, with the war hammer in the air. Not in git.
"""
import sys
from pathlib import Path

from PIL import Image

ROOT, OUT = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(ROOT / "reverse-engineering/scripts"))
from rle_sprite import decode  # noqa: E402

PICTS = ROOT / "reverse-engineering/extracted/xcr/GamePicts"


def solid(name):
    """The sprite without its half transparent shadow."""
    im = decode((PICTS / name).read_bytes())
    im.putalpha(im.getchannel("A").point(lambda v: 255 if v == 255 else 0))
    return im


def frame(sheet, width, column, row):
    h = sheet.height // 8
    im = sheet.crop((column * width, row * h, column * width + width, row * h + h))
    return im.crop(im.getbbox())


def join(frames, zoom, name, columns):
    big = [im.resize((im.width * zoom, im.height * zoom), Image.LANCZOS) for im in frames]
    w, h = max(b.width for b in big) + 60, max(b.height for b in big) + 60
    out = Image.new("RGB", (w * columns, h * (len(big) // columns)), "white")
    for i, b in enumerate(big):
        out.paste(b, (i % columns * w + (w - b.width) // 2, i // columns * h + (h - b.height) // 2), b)
    out.save(OUT / name)


stand, fight = solid("Adhx.rle"), solid("ADHXf.RLE")
join([frame(stand, 136, 0, r) for r in (4, 3, 6)], 9, "original-front.png", 3)
join([frame(stand, 136, 0, r) for r in (0, 7, 2)], 9, "original-back.png", 3)
join([frame(fight, 152, c, r) for c, r in ((4, 4), (6, 5), (7, 0), (3, 6))], 9, "original-weapon.png", 2)

face = decode((PICTS / "ADHXi.RLE").read_bytes()).crop((0, 0, 144, 143))
Image.alpha_composite(Image.new("RGBA", face.size, "white"), face).convert("RGB").resize((1152, 1144), Image.LANCZOS).save(OUT / "original.png")
