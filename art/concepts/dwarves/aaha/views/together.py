"""Body and wings at one scale, only to see size and place (T526): together.py <folder with body/ and wing/> <out.png>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

root = Path(sys.argv[1])
S = .935                                          # page pixels per pixel of the drawing


def cut(path, scale):
    im = Image.open(path).convert("RGB")
    m = np.asarray(im).min(2) < 246
    r, c = np.flatnonzero(m.any(1)), np.flatnonzero(m.any(0))
    box = (int(c[0]), int(r[0]), int(c[-1]) + 1, int(r[-1]) + 1)
    im, m = im.crop(box), Image.fromarray((m * 255).astype("uint8")).crop(box)
    size = (round(im.width * scale), round(im.height * scale))
    return im.resize(size, Image.LANCZOS), m.resize(size, Image.LANCZOS)


page = Image.new("RGB", (2048, 2048), "white")
top = 1024 - round(620 * S)
wing, wm = cut(root / "wing/front.png", S / 2)    # 2 page pixels per drawing pixel, compose_front has 1.4486
body, bm = cut(root / "body/front.png", S / 1.4486)
x = 1024 - round((627 + 359) * S)
page.paste(wing, (x, top + round(50 * S)), wm)
flip = Image.FLIP_LEFT_RIGHT
page.paste(wing.transpose(flip), (2048 - x - wing.width, top + round(50 * S)), wm.transpose(flip))
page.paste(body, (1024 - body.width // 2, top), bm)
page.save(sys.argv[2], optimize=True)
