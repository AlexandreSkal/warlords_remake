"""Join the pictures of look.py for the Hub (T479).

    python3 compose.py <pictures dir> <out dir>

<pictures dir> has high/, light/, stage-1/, stage-2/ of look.py. Sheets show the approved picture on the left and the
model on the right; it also prints how far their colours are apart.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
ROOT = next(p for p in Path(__file__).resolve().parents if (p / "content/art/building-standard.json").exists())
ART = ROOT / "content/art/dwarves/mortar"
OUT.mkdir(parents=True, exist_ok=True)


def white(path, size=1024):
    im = Image.open(path).convert("RGBA")
    base = Image.new("RGBA", im.size, "white")
    base.alpha_composite(im)
    base = base.convert("RGB")
    return base.resize((size, size * base.height // base.width), Image.LANCZOS)


def sheet(name, rows):
    rows = [[white(p) for p in row] for row in rows]
    out, y = Image.new("RGB", (max(sum(i.width for i in r) for r in rows), sum(r[0].height for r in rows)), "white"), 0
    for r in rows:
        x = 0
        for i in r:
            out.paste(i, (x, y))
            x += i.width
        y += r[0].height
    out.save(OUT / name)


def colours(a, b):
    """Mean colour of model / approved at some spots of the front, and the share of the outline they have in common."""
    a, b = (np.asarray(white(p)).astype(float) for p in (a, b))
    sa, sb = (q.min(-1) < 250 for q in (a, b))
    both = sa & sb
    return (b[both].mean(0) / a[both].mean(0)).round(2), round(float(both.sum() / (sa | sb).sum()), 4)


for kind, stage in (("high", 3), ("light", 3), ("stage-1", 1), ("stage-2", 2)):
    here = SRC / kind
    if not (here / "left.png").exists():
        continue
    views = ART / ("views/body" if stage == 3 else f"views/stage-{stage}") / "v001"
    sheet(f"{kind}-beside-approved.png", [[views / f"{v}.png", here / f"{v}.png"] for v in ("front", "left")])
    print(kind, {v: colours(views / f"{v}.png", here / f"{v}.png") for v in ("front", "left")})
    if stage == 3:  # each material alone, metres on the front: x and z
        a, b = (np.asarray(white(q)).astype(float) for q in (views / "front.png", here / "front.png"))
        px = 1024 / 8.8
        spot = lambda q, x0, x1, z0, z1: q[round(512 - (z1 - 2.65) * px):round(512 - (z0 - 2.65) * px), round(512 + x0 * px):round(512 + x1 * px)].mean((0, 1))  # noqa: E731
        for name, *at in (("egg", -1.2, 0, 2, 2.8), ("bowl", -1.2, -.4, 1.1, 1.45), ("brass", -1, .3, 4.1, 4.8), ("blue", -.4, 0, 3.75, 3.95), ("lip", -.3, .1, 5, 5.2),
                          ("trunnion", .9, 1.4, 2.1, 2.6), ("bracket", .7, 1.2, 1.2, 1.5), ("beam", 1.7, 2.9, .3, .9), ("beam end", -.8, -.4, .2, .8), ("hose", 1.5, 2.2, 1.3, 2), ("axle", .75, 1.1, .3, .7)):
            print("  ", name, (spot(b, *at) / spot(a, *at)).round(2))
    sheet(f"{kind}-game-angle.png", [[here / "high.png", here / "rear.png"]])
    if stage == 3:
        sheet(f"{kind}-close-ups.png", [[here / "crown.png", here / "side.png"], [here / "furnace.png", here / "foot.png"]])
    if (here / "game.png").exists():
        Image.open(here / "game.png").convert("RGB").save(OUT / f"{kind}-in-game.png")
