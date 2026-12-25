"""Finish the drawn views of the Battering Ram (T322): pure white background everywhere.

    python3 finish_character.py front <drawn.png> <out.png>   2048 px square, 90 % of the height
    python3 finish_character.py sheet <drawn.png> <out.png>   same size; turns the shields of the rear view

The rear view was drawn with the shield halves the wrong way round: blue belongs towards
the beast head. Half a turn of each face round its own centre puts them right.
"""
import sys

import numpy as np
from PIL import Image, ImageDraw

SIZE, FILL = 2048, 0.90
SHIELDS = [(1470.2, 349.1), (1328.7, 479.0), (1169.7, 624.7)]  # centres of the faces in the rear view, 1672 x 941

mode, source, target = sys.argv[1:]
px = np.asarray(Image.open(source).convert("RGB")).astype(int)


def clean(px):
    """The nearly white grain, also in the gaps of the frame, becomes white. Small pale spots are the machine."""
    pale = (px.min(2) > 236) & (px.max(2) - px.min(2) < 12)
    work = Image.fromarray(np.where(pale, 255, 0).astype("uint8")).copy()
    back = np.zeros(pale.shape, bool)
    for y in range(0, work.height, 6):
        for x in range(0, work.width, 6):
            if work.getpixel((x, y)) == 255:
                ImageDraw.floodfill(work, (x, y), 128)
                area = np.asarray(work) == 128
                if area.sum() > 150:
                    back |= area
                work = Image.fromarray(np.where(area, 0, np.asarray(work)).astype("uint8")).copy()
    return np.where(back[..., None], 255, px), ~back


if mode == "sheet":
    r, b = px[..., 0], px[..., 2]
    painted = (b - r > 45) | ((px.min(2) > 150) & (px.max(2) - px.min(2) < 40))
    y, x = np.mgrid[: px.shape[0], : px.shape[1]]
    done = px.copy()
    for cx, cy in SHIELDS:
        near = painted & (np.hypot(x - cx, y - cy) < 44)
        work = Image.fromarray(np.where(near, 255, 0).astype("uint8")).copy()
        for dx in (-12, 12):  # one seed in each half; the dark ring round the face stops the fill
            ImageDraw.floodfill(work, (round(cx + dx), round(cy)), 128)
        face = np.asarray(work) == 128
        for row in np.flatnonzero(face.any(1)):  # the seam too, and the soft pixel at each edge
            c = np.flatnonzero(face[row])
            face[row, c[0] - 1: c[-1] + 2] = True
        ys, xs = np.nonzero(face)
        # 0.90: the edge takes its colour from a little further in, never from the ring
        done[ys, xs] = px[np.rint(cy - .90 * (ys - cy)).astype(int), np.rint(cx - .90 * (xs - cx)).astype(int)]
        print("shield", (cx, cy), len(ys), "px, x", xs.min(), xs.max(), "y", ys.min(), ys.max())
    px = done
px, machine = clean(px)
out = Image.fromarray(px.astype("uint8"))
if mode == "front":
    rows, cols = np.where(machine.sum(1) > 4)[0], np.where(machine.sum(0) > 4)[0]
    box = (int(cols[0]), int(rows[0]), int(cols[-1]) + 1, int(rows[-1]) + 1)
    out = out.crop(box)
    k = SIZE * FILL / out.height
    out = out.resize((round(out.width * k), round(out.height * k)), Image.LANCZOS)
    print("machine", box, "scale %.2f" % k)
    page = Image.new("RGB", (SIZE, SIZE), "white")
    page.paste(out, ((SIZE - out.width) // 2, (SIZE - out.height) // 2))
    out = page
out.save(target, optimize=True)
