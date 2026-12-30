"""Cut the shield and the spear of the Barbarian out of their pictures, with the proportions of the approved sheet.

    cut_gear.py <shield.jpg> <spear.jpg> <out folder>      writes <out>/{shield,spear}/{front,left,back,right}.png, 2048 px

Shield: front, back, side (face to the left). Spear: broad face above, edge below, points to the right; it is stood up.
Mirrored, because both pieces are alike on their two sides: the right of both, and the back of the spear.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageOps

SIZE, TALL = 2048, 1884                     # the piece fills 92 percent of the height
SHIELD, SPEAR = 4.37, 18.2                  # length / width in concept/option-a v001, measured on the front figure


def pieces(picture):
    """The pieces from left to right, each cut to its own edge, on pure white."""
    a = np.asarray(picture.convert("RGB")).astype(float)
    a = np.clip(a * 255 / 247, 0, 255)      # the paper is 250 to 254, with ghosts of the compression
    ink = a.min(2) < 230
    columns = np.flatnonzero(ink.any(0))
    out = []
    for run in np.split(columns, np.flatnonzero(np.diff(columns) > 40) + 1):
        if len(run) < 60:
            continue
        rows = np.flatnonzero(ink[:, run[0]:run[-1] + 1].any(1))
        m = 3
        out.append(Image.fromarray(a[max(rows[0] - m, 0):rows[-1] + m, max(run[0] - m, 0):run[-1] + m].astype("uint8")))
    return out


def stand(piece, width=None):
    """On the square, TALL high; width in pixels, or its own proportion when None."""
    w = round(width if width else piece.width * TALL / piece.height)
    page = Image.new("RGB", (SIZE, SIZE), "white")
    page.paste(piece.resize((w, TALL), Image.LANCZOS), ((SIZE - w) // 2, (SIZE - TALL) // 2))
    return page


def main(shield, spear, out):
    front, back, side = pieces(Image.open(shield))
    views = {"shield": {"front": stand(front, TALL / SHIELD), "back": stand(back, TALL / SHIELD), "left": stand(side)}}
    broad, edge = pieces(Image.open(spear).rotate(90, expand=True))
    thin = (TALL / SPEAR) / (broad.width * TALL / broad.height)     # the same factor for both keeps the shaft round
    views["spear"] = {"front": stand(broad, TALL / SPEAR), "left": stand(edge, edge.width * TALL / edge.height * thin)}
    views["spear"]["back"] = ImageOps.mirror(views["spear"]["front"])
    for name, v in views.items():
        v["right"] = ImageOps.mirror(v["left"])
        folder = Path(out) / name
        folder.mkdir(parents=True, exist_ok=True)
        for view, page in v.items():
            page.save(folder / f"{view}.png")
    print("spear made thinner by", round(thin, 3))


if __name__ == "__main__":
    main(*sys.argv[1:4])
