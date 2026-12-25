"""Join the pictures of site.py into the sheets, sides and game pictures of the Hub (T354).

    python3 compose.py <folder with stage-1, stage-2, stage-3> <out_dir>

The battlefield is the one of VA03 (drawn for VB01) without its soldiers: on a building
site only the Dwarven Smiths stand, each with a job.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "round-2"))
from montage import FIELD, erase  # noqa: E402

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
# soldier in the drawn field: (x0, y0, x1, y1) and where similar ground lies (dx, dy)
SOLDIERS = [((452, 480, 528, 568), (92, 40)), ((548, 600, 622, 684), (-90, -20)), ((624, 668, 696, 758), (-85, 60)),
            ((750, 694, 824, 784), (0, 88)), ((884, 664, 956, 752), (74, 60)), ((1020, 616, 1092, 704), (100, 70)),
            ((1106, 530, 1180, 618), (10, -100)), ((934, 376, 1006, 464), (84, 30))]

# where the two halves that cover the old tower meet, and what is left of its shadow
SEAM = [((800, 90, 864, 250), (-190, 10)), ((798, 220, 866, 400), (-150, -10)), ((800, 380, 866, 500), (-120, 60)), ((930, 400, 1010, 540), (60, 70))]


def white(path):
    im = Image.open(path).convert("RGBA")
    base = Image.new("RGBA", im.size, "white")
    base.alpha_composite(im)
    return base.convert("RGB")


def empty_field():
    field = Image.open(FIELD).convert("RGB")
    for (x0, y0, x1, y1), (dx, dy) in SOLDIERS + SEAM:
        if (x0, y0) == SEAM[0][0][:2]:
            field = erase(field)  # the old tower
        size = (x1 - x0, y1 - y0)
        mask = Image.new("L", size)
        ImageDraw.Draw(mask).ellipse((3, 3, size[0] - 4, size[1] - 4), fill=255)
        ImageDraw.Draw(mask).rounded_rectangle((8, 8, size[0] - 9, size[1] - 9), 18, fill=255)
        field.paste(field.crop((x0 + dx, y0 + dy, x1 + dx, y1 + dy)), (x0, y0), mask.filter(ImageFilter.GaussianBlur(4)))
    return field


for stage in "123":
    views = OUT / ("views-body" if stage == "3" else f"views-stage-{stage}")
    views.mkdir(parents=True, exist_ok=True)
    for side in ("front", "left", "back", "right"):
        if (SRC / f"stage-{stage}/{side}.png").exists():
            white(SRC / f"stage-{stage}/{side}.png").save(views / f"{side}.png")
field = empty_field()
for stage in "12":
    here, out = SRC / f"stage-{stage}", OUT / f"concept-stage-{stage}"
    out.mkdir(parents=True, exist_ok=True)
    if (here / "high.png").exists():
        pair = [white(here / f"{n}.png") for n in ("high", "rear")]
        sheet = Image.new("RGB", (pair[0].width * 2, pair[0].height), "white")
        for i, im in enumerate(pair):
            sheet.paste(im, (i * im.width, 0))
        sheet.save(out / "sheet.png")
    site = np.asarray(Image.open(here / "game.png").convert("RGBA").resize(field.size, Image.LANCZOS)).astype(float)
    rgb = site[..., :3]
    rgb = rgb.mean(-1, keepdims=True) * 0.06 + rgb * 0.94  # as in character/compose.py
    layer = Image.fromarray(np.dstack([rgb, site[..., 3]]).clip(0, 255).astype("uint8"), "RGBA")
    game = field.convert("RGBA")
    game.alpha_composite(layer)
    game.convert("RGB").save(out / "in-game.png")
