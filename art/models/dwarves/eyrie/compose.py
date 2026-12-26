"""Join the pictures of look.py for the Hub (T451).

    python3 compose.py <pictures dir> <out dir>

<pictures dir> has high/, light/, stage-1/, stage-2/, level-N-high/, level-N-light/ of look.py. Sheets show the approved
picture on the left and the model on the right; it also prints how far their colours and outlines are apart.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
ROOT = next(p for p in Path(__file__).resolve().parents if (p / "content/art/building-standard.json").exists())
VIEWS = ROOT / "content/art/dwarves/eyrie/views"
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


def compared(a, b):
    """Colour of model / approved for straw and for rock, and the share of the outline they have in common."""
    a, b = (np.asarray(white(p)).astype(float) for p in (a, b))
    sa, sb = (q.min(-1) < 250 for q in (a, b))
    straw = lambda q: (q[..., 0] - q[..., 2] > 55) & (q[..., 0] > 120)  # noqa: E731
    rock = lambda q: q.max(-1) - q.min(-1) < 40  # noqa: E731
    ratio = lambda m: (b[m].mean(0) / a[m].mean(0)).round(2).tolist() if m.sum() > 500 else None  # noqa: E731
    inside = sa & sb
    return {"straw": ratio(straw(a) & inside), "rock": ratio(rock(a) & inside & (a.max(-1) < 170)), "outline": round(float(inside.sum() / (sa | sb).sum()), 4)}


for here in sorted(p for p in SRC.iterdir() if p.is_dir() and (p / "right.png").exists()):
    kind = here.name
    views = VIEWS / (kind if kind.startswith("stage") else kind.rsplit("-", 1)[0] if kind.startswith("level") else "body") / "v001"
    for v in ("front", "left", "back", "right"):
        print(kind, v, compared(views / f"{v}.png", here / f"{v}.png"))
    sheet(f"{kind}-beside-approved.png", [[p for v in pair for p in (views / f"{v}.png", here / f"{v}.png")] for pair in (("front", "left"), ("back", "right"))])
    sheet(f"{kind}-game-angle.png", [[here / "high.png", here / "rear.png"]])
    if (here / "nest.png").exists():
        sheet(f"{kind}-close-ups.png", [[here / "nest.png", here / "stripe.png"], [here / "foot.png", here / "rock.png"]])
    if (here / "game.png").exists():
        Image.open(here / "game.png").convert("RGB").save(OUT / f"{kind}-in-game.png")
