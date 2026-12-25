"""The views of the Eagle in one scale (T338): front and top are the approved pictures, the rest the solid.

    python3 finish_views.py <character/v001 folder> <folder of solid.py> <out folder>

Prints how well the solid covers the approved front and top (1 = same outline).
"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

src, solid, out = map(Path, sys.argv[1:4])
out.mkdir(parents=True, exist_ok=True)


def figure(im):
    return np.asarray(im.convert("RGB")).min(2) < 235


def box(im):
    m = figure(im)
    rows, cols = np.flatnonzero(m.sum(1) > 2), np.flatnonzero(m.sum(0) > 2)
    return cols[0], rows[0], cols[-1] + 1, rows[-1] + 1


def same_place(im, like):
    """The picture moved and scaled to the span and middle of the solid's view."""
    a, b = box(im), box(like)
    part = im.crop(a)
    part = part.resize((b[2] - b[0], round(part.height * (b[2] - b[0]) / part.width)), Image.LANCZOS)
    page = Image.new("RGB", like.size, "white")
    page.paste(part, (b[0], round((b[1] + b[3] - part.height) / 2)))
    return page


sheet = Image.open(src / "sheet.png").convert("RGB")
approved = {"front": Image.open(src / "character-front.png").convert("RGB"),
            "top": sheet.crop((0, 0, sheet.width, sheet.height // 2))}
for name, im in approved.items():
    like = Image.open(solid / f"{name}.png").convert("RGB")
    page = same_place(im, like)
    page.save(out / f"{name}.png", optimize=True)
    a, b = figure(page), figure(like)
    print(f"{name}: solid covers {(a & b).sum() / (a | b).sum():.3f} of the approved outline")
for name in ("left", "back", "right", "bottom", "left-large", "right-large"):
    shutil.copy(solid / f"{name}.png", out / f"{name}.png")
for name in ("front", "left", "back", "right", "top", "bottom"):
    print(name, [int(v) for v in box(Image.open(out / f"{name}.png"))])
