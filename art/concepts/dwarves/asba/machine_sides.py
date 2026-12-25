"""The whole Battering Ram from four sides: the drawn head put on the rendered machine (T337).

    python3 machine_sides.py <folder with all-*.png and head-*.png> <out.png>

It also proves that the head fits: collar round the log, beard over the beam, clear of the spikes.
Lengths are wheel diameters, places those of build_parts.py.
"""
import sys

import numpy as np
from PIL import Image, ImageDraw

SCALE = 200  # pixels for one wheel diameter in the result
ALL_WIDTH, ALL_MIDDLE = 6.2341, (0, -.307, 1.4339)  # printed by build_parts.py for all:front
LOG_Z, COLLAR_R, COLLAR_BACK = 1.42, .35, -2.73
# In head-*.png, as parts of the picture: collar centre, its radius, its rear edge in the left view.
CX, CY, R, REAR = .5, .4955, .189, .7805
folder, target = sys.argv[1:]
W, HIGH = round(7.4 * SCALE), round(3.4 * SCALE)
page = Image.new("RGB", (2 * W, 2 * HIGH), "white")


def paste(sheet, im, centre):
    sheet.alpha_composite(im, (round(centre[0] - im.width / 2), round(centre[1] - im.height / 2)))


for i, side in enumerate(("front", "left", "back", "right")):
    sheet = Image.new("RGBA", (W, W), "white")
    px = lambda across, z: (W / 2 + across * SCALE, W / 2 - (z - ALL_MIDDLE[2]) * SCALE)
    machine = Image.open(f"{folder}/all-{side}.png").convert("RGBA")
    machine = machine.resize((round(ALL_WIDTH * SCALE),) * 2, Image.LANCZOS)
    head = Image.open(f"{folder}/head-{side}.png").convert("RGB")
    mask = Image.fromarray(np.where(np.asarray(head).min(2) > 250, 255, 0).astype("uint8")).copy()
    ImageDraw.floodfill(mask, (0, 0), 128)
    head.putalpha(Image.fromarray(np.where(np.asarray(mask) == 128, 0, 255).astype("uint8")))
    wide = COLLAR_R / R  # width of the head picture
    head = head.resize((round(wide * SCALE),) * 2, Image.LANCZOS)
    turn = {"left": 1, "right": -1}.get(side, 0)  # y runs to the right in the left view
    at_machine = px(turn * (ALL_MIDDLE[1] + .45), ALL_MIDDLE[2])
    across = turn * (COLLAR_BACK + .45 - (REAR - .5) * wide)
    at_head = px(across, LOG_Z + (CY - .5) * wide)
    order = [(machine, at_machine), (head, at_head)]
    for im, at in order[::-1] if side == "back" else order:
        paste(sheet, im, at)
    top = (W - HIGH) // 2
    page.paste(sheet.convert("RGB").crop((0, top, W, top + HIGH)), (i % 2 * W, i // 2 * HIGH))
page.save(target, optimize=True)
