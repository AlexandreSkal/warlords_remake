"""Paste the high front view of a sheet into the battlefield of VB01 (T339).

    python3 montage.py <sheet.png> <out.png>

Codex reached its image limit after the three sheets, so in-game.png of round 2 is this
montage: the drawn tower at the size of the scale guide, on the ground and among the
dwarves drawn for option-b v001. It shows size and reading, not light on the ground.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parents[5]
FIELD = ROOT / "content/art/dwarves/tower-dwarf/concept/option-b/v001/in-game.png"
CROWN, MIDDLE, GROUND = 252, 831, 648  # lower crown width, axis and foot of the old tower, pixels
# outline of the old tower, a little outside it: (y, left, right)
OLD = [(70, 780, 885), (100, 745, 915), (160, 732, 928), (235, 705, 930), (290, 702, 960), (345, 715, 948),
       (400, 720, 942), (440, 698, 946), (456, 694, 970), (500, 700, 965), (560, 716, 952), (610, 718, 952), (660, 760, 905)]


def erase(field):
    mask = Image.new("L", field.size)
    ImageDraw.Draw(mask).polygon([(l, y) for y, l, _ in OLD] + [(r, y) for y, _, r in reversed(OLD)], fill=255)
    a = np.asarray(field).copy()
    fill = a.copy()
    fill[:, MIDDLE - 140:MIDDLE] = a[:, MIDDLE - 280:MIDDLE - 140]
    fill[:, MIDDLE:MIDDLE + 150] = a[:, MIDDLE + 150:MIDDLE + 300]
    # the foot: bare mud from the right, clear of the dwarves
    fill[560:665, MIDDLE - 140:MIDDLE] = a[500:605, MIDDLE + 135:MIDDLE + 275]
    fill[560:665, MIDDLE:MIDDLE + 140] = a[500:605, MIDDLE + 135:MIDDLE + 275]
    return Image.composite(Image.fromarray(fill), field, mask.filter(ImageFilter.GaussianBlur(2)))


def cut(sheet):
    w, h = sheet.size
    view = sheet.crop((w // 3 + 8, 0, 2 * w // 3 + 8, h)).convert("RGB")
    ImageDraw.floodfill(view, (2, 2), (255, 0, 255), thresh=60)
    a = np.asarray(view)
    mask = Image.fromarray(np.where((a == (255, 0, 255)).all(-1), 0, 255).astype("uint8"))
    mask = mask.filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MinFilter(3))
    box = mask.getbbox()
    clean = sheet.crop((w // 3 + 8, 0, 2 * w // 3 + 8, h)).convert("RGB")
    return clean.crop(box), mask.crop(box)


if __name__ == "__main__":
    field = erase(Image.open(FIELD).convert("RGB"))
    tower, mask = cut(Image.open(sys.argv[1]))
    k = CROWN / tower.width
    size = (CROWN, round(tower.height * k))
    tower = ImageEnhance.Brightness(ImageEnhance.Color(tower.resize(size, Image.LANCZOS)).enhance(0.88)).enhance(0.84)
    mask = mask.resize(size, Image.LANCZOS)
    x, y = MIDDLE - CROWN // 2, GROUND - size[1]
    shade = Image.new("L", field.size)
    ImageDraw.Draw(shade).ellipse((MIDDLE - 128, GROUND - 135, MIDDLE + 136, GROUND + 12), fill=170)
    field = Image.composite(Image.new("RGB", field.size, (18, 16, 12)), field, shade.filter(ImageFilter.GaussianBlur(9)))
    field.paste(tower, (x, y), mask)
    field.save(sys.argv[2])
