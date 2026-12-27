"""The WBC2 Titan of the Dwarves (ATDX) enlarged, for wbc2-details.md and the prompts (T512).

    python3 make_original.py <checkout with reverse-engineering/extracted> <out_dir>

original.png: the portrait of the king. original-front.png: front and front corner.
original-back.png: back and side. original-king.png: the king close, four frames of the
attack. Not in git.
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


def frame(sheet, width, column, row, box=None):
    h = sheet.height // 8
    im = sheet.crop((column * width, row * h, column * width + width, row * h + h))
    return im.crop(box or im.getbbox())


def join(frames, zoom, name, columns=2):
    big = [im.resize((im.width * zoom, im.height * zoom), Image.LANCZOS) for im in frames]
    w, h = max(b.width for b in big) + 60, max(b.height for b in big) + 60
    out = Image.new("RGB", (w * columns, h * (len(big) // columns)), "white")
    for i, b in enumerate(big):
        out.paste(b, (i % columns * w + (w - b.width) // 2, i // columns * h + (h - b.height) // 2), b)
    out.save(OUT / name)


stand, fight = solid("ATDX.RLE"), solid("ATDXf.RLE")
join([frame(stand, 216, 0, 4), frame(stand, 216, 1, 3)], 8, "original-front.png")
join([frame(stand, 216, 0, 0), frame(stand, 216, 0, 2)], 8, "original-back.png")
join([frame(fight, 208, c, r, (75, 85, 175, 185)) for c, r in ((5, 4), (6, 3), (6, 5), (5, 2))], 8, "original-king.png")

face = decode((PICTS / "ATDXi.RLE").read_bytes()).crop((0, 0, 144, 137))
Image.alpha_composite(Image.new("RGBA", face.size, "white"), face).convert("RGB").resize((1152, 1096), Image.LANCZOS).save(OUT / "original.png")
