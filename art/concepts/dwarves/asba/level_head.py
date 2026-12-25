"""Put the drawn side of the beast head level with its front (T337), and make 2048 px pictures.

    python3 level_head.py <front.png> <left.png> <back.png> <out_dir>

The drawing tool set the collar 75 px, the crown, eye and great horn about 40 px lower
than in the front view. A smooth warp moves them up; the tips of the thin horns, the
nostril and the beard, which match, stay. The head is symmetrical: right = left mirrored.
"""
import sys

import numpy as np
from PIL import Image, ImageDraw

SIZE, FILL = 2048, .94
# (x, y in left.png, pixels to move up); 1254 px pictures
MOVES = [(x, y, 75) for x in (890, 940, 1000) for y in (440, 600, 780, 950)] + [
    (1040, 50, 0), (900, 60, 0), (760, 160, 10), (620, 460, 34), (750, 400, 38), (700, 385, 36), (700, 705, 55), (600, 610, 45), (800, 560, 52),
    (480, 680, 40), (370, 650, 34), (520, 590, 40), (800, 940, 45), (660, 1015, 25), (500, 1030, 8),
    (210, 945, 0), (160, 940, 0), (200, 1020, 0), (270, 1195, 2), (300, 1170, 0), (430, 1085, 0), (350, 990, 2),
    (0, 0, 0), (600, 0, 0), (1253, 0, 0), (0, 600, 0), (0, 1253, 0), (600, 1253, 0), (1253, 1253, 40), (1253, 600, 75)]


def white(im):
    """The nearly white grain round the head becomes white."""
    px = np.asarray(im).astype(int)
    pale = (px.min(2) > 225) & (np.ptp(px, axis=2) < 14)
    mask = Image.fromarray(np.where(pale, 255, 0).astype("uint8")).copy()
    ImageDraw.floodfill(mask, (0, 0), 128)
    return Image.fromarray(np.where((np.asarray(mask) == 128)[..., None], 255, px).astype("uint8"))


front, left, back = (Image.open(p).convert("RGB") for p in sys.argv[1:4])
left = white(left).resize((SIZE, SIZE), Image.LANCZOS)
k = SIZE / 1254
pts = np.array(MOVES, float) * k
pts[:, 1] -= pts[:, 2]  # ask at the place where each point ends


def bend(d2):
    return d2 * np.log(d2 + 1e-9) / 2


# Thin plate spline through the moves, solved on a coarse grid and read in between.
d2 = ((pts[:, None, :2] - pts[None, :, :2]) ** 2).sum(-1) / SIZE ** 2
one = np.c_[np.ones(len(pts)), pts[:, :2] / SIZE]
system = np.block([[bend(d2) + 1e-4 * np.eye(len(pts)), one], [one.T, np.zeros((3, 3))]])
weight = np.linalg.solve(system, np.r_[pts[:, 2], 0, 0, 0])
steps = np.arange(0, SIZE + 16, 16.0)
gx, gy = (g.ravel() for g in np.meshgrid(steps, steps))
d2 = ((gx[:, None] - pts[:, 0]) ** 2 + (gy[:, None] - pts[:, 1]) ** 2) / SIZE ** 2
up = (bend(d2) @ weight[:-3] + np.c_[np.ones(len(gx)), gx / SIZE, gy / SIZE] @ weight[-3:]).reshape(len(steps), -1)
up = np.asarray(Image.fromarray(up.astype("f")).transform((SIZE, SIZE), Image.AFFINE, (1 / 16, 0, 0, 0, 1 / 16, 0), Image.BILINEAR))
px, (y, x) = np.asarray(left).astype(float), np.mgrid[:SIZE, :SIZE]
at = (y + up).clip(0, SIZE - 1.001)
low, part = at.astype(int), (at % 1)[..., None]
left = Image.fromarray((px[low, x] * (1 - part) + px[low + 1, x] * part).round().astype("uint8"))
for name, im in (("front", front), ("left", left), ("back", back), ("right", left.transpose(Image.FLIP_LEFT_RIGHT))):
    small = white(im).resize((round(SIZE * FILL),) * 2, Image.LANCZOS)  # room at every edge
    im = Image.new("RGB", (SIZE, SIZE), "white")
    im.paste(small, ((SIZE - small.width) // 2,) * 2)
    im.save(f"{sys.argv[4]}/head-{name}.png", optimize=True)
