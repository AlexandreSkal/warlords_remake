"""Join the pictures of look.py for the Hub (T401).

    python3 compose.py <pictures dir> <out dir> [level]

<pictures dir> has high-N/, light-N/, stage-1/, stage-2/ of look.py. Sheets show the approved picture on the left and
the model on the right; it also prints how far their colours are apart. From level 2 on, below-N.png shows the
light model of the level below and this one from the same camera.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SRC, OUT, LEVEL = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 1
ROOT = next(p for p in Path(__file__).resolve().parents if (p / "content/art/building-standard.json").exists())
ART = ROOT / "content/art/dwarves/citadel-wbc2"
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


STAGES = (("stage-1", 1), ("stage-2", 2)) if LEVEL == 1 else ()
for kind, stage in ((f"high-{LEVEL}", 3), (f"light-{LEVEL}", 3), *STAGES):
    here = SRC / kind
    if not (here / "left.png").exists():
        continue
    views = ART / (f"views/stage-{stage}" if stage < 3 else "views/body" if LEVEL == 1 else f"views/level-{LEVEL}") / "v001"
    sheet(f"{kind}-beside-approved.png", [[views / f"{v}.png", here / f"{v}.png"] for v in ("front", "left")])
    print(kind, {v: colours(views / f"{v}.png", here / f"{v}.png") for v in ("front", "left")})
    sheet(f"{kind}-game-angle.png", [[here / "high.png", here / "rear.png"]])
    if stage == 3:
        sheet(f"{kind}-close-ups.png", [[here / "crown.png", here / "gate.png"], [here / "windows.png", here / "foot.png"]])
    if (here / "game.png").exists():
        Image.open(here / "game.png").convert("RGB").save(OUT / f"{kind}-in-game.png")
if LEVEL > 1 and (SRC / f"light-{LEVEL - 1}/high.png").exists() and (SRC / f"light-{LEVEL}/high.png").exists():
    two = [Image.open(SRC / f"light-{n}/high.png").convert("RGBA") for n in (LEVEL - 1, LEVEL)]
    tall = max(i.height for i in two)
    out = Image.new("RGB", (sum(i.width for i in two), tall), "white")
    for n, i in enumerate(two):  # both stand on the same line: level 5 is taller, seen 2 m higher
        up = round(2 * np.cos(np.radians(38)) * 1280 / 17.6) if i.height > 1280 else 0
        down = round(2 * np.cos(np.radians(38)) * 1280 / 17.6) - 100 if tall > 1280 and not up else 0
        out.paste(i, (n * i.width, down), i)
    out.save(OUT / f"below-{LEVEL}.png")
