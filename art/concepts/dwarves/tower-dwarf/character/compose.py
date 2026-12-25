"""Join the views of tower.py into sheet.png and put the game view on the battlefield (T340).

    python3 compose.py <folder of the renders> <out_dir>

The battlefield, its light and its dwarves are those drawn for VB01, as in round 2.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "round-2"))
from montage import FIELD, erase  # noqa: E402

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)

views = [Image.open(SRC / f"{n}.png").convert("RGBA") for n in ("front", "high", "back")]
w, h = views[0].size
sheet = Image.new("RGBA", (3 * w, h), "white")
for i, view in enumerate(views):
    sheet.alpha_composite(view, (i * w, 0))
sheet.convert("RGB").save(OUT / "sheet.png")

field = erase(Image.open(FIELD).convert("RGB"))
# two leftovers of the old tower beside the new one: grass and mud from the right
for x0, y0, x1, y1, dx in ((932, 232, 978, 305, 70), (936, 414, 960, 470, 66)):
    size = (x1 - x0, y1 - y0)
    mask = Image.new("L", size)
    ImageDraw.Draw(mask).rectangle((5, 5, size[0] - 6, size[1] - 6), fill=255)
    field.paste(field.crop((x0 + dx, y0, x1 + dx, y1)), (x0, y0), mask.filter(ImageFilter.GaussianBlur(3)))
tower = Image.open(SRC / "game.png").convert("RGBA").resize(field.size, Image.LANCZOS)
clean = np.asarray(tower).astype(float)
# the drawn picture is softer and greyer than the render
rgb, alpha = clean[..., :3], clean[..., 3:] / 255
rgb = (rgb.mean(-1, keepdims=True) * 0.06 + rgb * 0.94)
soft = Image.fromarray(np.dstack([rgb, clean[..., 3]]).clip(0, 255).astype("uint8"), "RGBA")
field = field.convert("RGBA")
field.alpha_composite(soft)
field.convert("RGB").save(OUT / "in-game.png")
