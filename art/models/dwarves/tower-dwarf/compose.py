"""Join the pictures of look.py for the Hub (T361).

    python3 compose.py <pictures dir> <out dir>

<pictures dir> has high/, 3/, 1/, 2/ of look.py. Sheets show the approved picture on the left and the model on the
right; in-game pictures use the battlefield of the approved concepts.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
ROOT = next(p for p in Path(__file__).resolve().parents if (p / "content/art/building-standard.json").exists())
ART = ROOT / "content/art/dwarves/tower-dwarf"
OUT.mkdir(parents=True, exist_ok=True)


def white(path, size=1024):
    im = Image.open(path).convert("RGBA")
    base = Image.new("RGBA", im.size, "white")
    base.alpha_composite(im)
    base = base.convert("RGB")
    return base.resize((size, size * base.height // base.width), Image.LANCZOS)


def sheet(name, rows):
    rows = [[white(p) for p in row] for row in rows]
    w = max(sum(i.width for i in r) for r in rows)
    out, y = Image.new("RGB", (w, sum(r[0].height for r in rows)), "white"), 0
    for r in rows:
        x = 0
        for i in r:
            out.paste(i, (x, y))
            x += i.width
        y += r[0].height
    out.save(OUT / name)


for kind, stage in (("high", 3), ("light", 3), ("stage-1", 1), ("stage-2", 2)):
    here = SRC / kind
    views = ART / ("views/body" if stage == 3 else f"views/stage-{stage}") / "v001"
    sheet(f"{kind}-beside-approved.png", [[views / "front.png", here / "front.png"], [views / "left.png", here / "left.png"]])
    sheet(f"{kind}-game-angle.png", [[here / "high.png", here / "rear.png"]])
    if stage == 3:
        sheet(f"{kind}-close-ups.png", [[here / "crown.png", here / "window.png"], [here / "foot.png", here / "top.png"]])


def field(stage):
    """The approved picture itself without its site is not kept: draw it again as the concept did."""
    sys.argv = ["compose.py", str(SRC / "none"), str(SRC / "none-out")]
    code = (ROOT / "art/concepts/dwarves/tower-dwarf/stages/compose.py").read_text().split('for stage in "123":')[0]
    names = {"__name__": "field", "__file__": str(ROOT / "art/concepts/dwarves/tower-dwarf/stages/compose.py")}
    exec(compile(code, "compose.py", "exec"), names)
    return names["empty_field"]()


ground = field(1)
for kind in ("light", "stage-1", "stage-2"):
    site = np.asarray(Image.open(SRC / kind / "game.png").convert("RGBA").resize(ground.size, Image.LANCZOS)).astype(float)
    rgb = site[..., :3]
    rgb = rgb.mean(-1, keepdims=True) * .06 + rgb * .94  # as the approved pictures
    game = ground.convert("RGBA")
    game.alpha_composite(Image.fromarray(np.dstack([rgb, site[..., 3]]).clip(0, 255).astype("uint8"), "RGBA"))
    game.convert("RGB").save(OUT / f"{kind}-in-game.png")
