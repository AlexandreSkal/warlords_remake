"""Two pictures joined from pictures that already exist, when no image tool had quota (T335).

    python3 montage.py <A sheet> <B sheet> <B in-game> <C sheet> <out_dir>

a-in-game.png: the corner view of A set in the battle of B, in the light of B.
b-sheet.png: B with the cart of C's front view on its track, missing in B's own.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

A, B, GAME, C = (Image.open(p).convert("RGB") for p in sys.argv[1:5])
OUT = Path(sys.argv[5])


def cut(im, box):
    """The part of a white sheet inside box, white made clear, trimmed."""
    im = im.crop(box)
    low = np.asarray(im).min(axis=2).astype(float)
    alpha = Image.fromarray((np.clip((238 - low) / 14, 0, 1) * 255).astype("uint8"))
    alpha = alpha.filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.6))
    im.putalpha(alpha)
    return im.crop(alpha.point(lambda v: 255 * (v > 128)).getbbox())


def stats(im, mask):
    p = np.asarray(im.convert("RGB")).astype(float)[mask]
    return p.mean(axis=0), p.std(axis=0)


A.paste("white", (1432, 500, 1450, 724))  # a rock of the next view

# A in the battle of B. The mine of B stands in BOX of its battle.
BOX = (528, 101, 1246, 708)
a, b = cut(A, (690, 0, 1450, 724)), cut(B, (640, 0, 1415, 724))
size = (BOX[2] - BOX[0], BOX[3] - BOX[1])
a, b = a.resize(size, Image.LANCZOS), b.resize(size, Image.LANCZOS)
ma, mb = (np.asarray(i.getchannel("A")) > 200 for i in (a, b))
(m0, s0), (m1, s1) = stats(b, mb), stats(GAME.crop(BOX), mb)  # sheet light -> battle light
rgb = (np.asarray(a.convert("RGB")).astype(float) - m0) / s0 * s1 + m1
lit = Image.fromarray(np.clip(rgb, 0, 255).astype("uint8"))
lit.putalpha(a.getchannel("A"))

# Clone the ground over the mine of B: each half from the free ground on its side.
ground = GAME.copy()
old = Image.new("L", GAME.size)
old.paste(Image.fromarray((mb * 255).astype("uint8")), BOX[:2])
old = old.filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.GaussianBlur(5))
free = GAME.crop((640, 0, 1010, 100))
fill = Image.new("RGB", GAME.size)
for y in range(0, GAME.height, 100):
    for i, x in enumerate(range(0, GAME.width, 370)):
        tile = free if (y // 100 + i) % 2 else free.transpose(Image.FLIP_LEFT_RIGHT)
        fill.paste(tile, (x, y))
near = np.asarray(GAME.filter(ImageFilter.GaussianBlur(40))).astype(float)
soft = np.asarray(fill.filter(ImageFilter.GaussianBlur(40))).astype(float)
mud = np.array([46., 41., 35.])
fill = Image.fromarray(np.clip(np.asarray(fill).astype(float) - soft + mud, 0, 255).astype("uint8"))
ground.paste(fill, (0, 0), old)

shade = Image.new("L", GAME.size)
shade.paste(a.getchannel("A"), (BOX[0] + 14, BOX[1] + 8))
shade = shade.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * .6))
ground.paste(Image.new("RGB", GAME.size, (12, 11, 10)), (0, 0), shade)
ground.paste(lit, BOX[:2], lit)
ground.save(OUT / "a-in-game.png")

# The cart of C, front view, on the track of B.
shape = [(235, 215), (330, 105), (470, 105), (600, 215), (600, 360), (570, 420), (604, 420), (604, 590), (635, 590), (635, 722),
         (168, 722), (168, 590), (194, 590), (194, 425), (225, 420), (203, 360)]  # quarter pixels from (205, 440)
mask = Image.new("L", (800, 800))
ImageDraw.Draw(mask).polygon(shape, fill=255)
mask = mask.resize((200, 200), Image.LANCZOS)
cart = C.crop((205, 440, 405, 640))
cart.putalpha(mask)
cart = cart.crop(mask.getbbox())
b_sheet = B.copy()
b_sheet.paste(cart, (306 - cart.width // 2, 590 - cart.height), cart)
b_sheet.save(OUT / "b-sheet.png")
