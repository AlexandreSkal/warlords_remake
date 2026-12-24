"""Puts the roof and dome of the back view on the left and right views (T293).

    python3 same_roof.py <back.png> <left.png> <right.png> <out_dir>

The keep is round, so its roof is the same from every side; the image model kept
drawing the dome 17 % wider there. Seams are cleaned afterwards by the model
with seam.txt. Pixel positions belong to the pictures of views/body v005.
"""
import sys
from PIL import Image, ImageDraw, ImageFilter

BACK, LEFT, RIGHT, OUT = sys.argv[1:]
back = Image.open(BACK).convert("RGB")
K, BX, BY = 4, 400, 380  # mask drawn 4x larger; coordinates below are 2x the crop at (BX, BY)
mask = Image.new("L", (460 * K, 300 * K))
d = ImageDraw.Draw(mask)
p = lambda x, y: (x * K / 2, y * K / 2)
d.polygon([p(*q) for q in [(66, 305), (72, 268), (95, 230), (135, 193), (200, 163), (272, 146), (655, 146), (715, 163),
                           (795, 203), (835, 243), (858, 290), (860, 330)]], fill=255)
d.pieslice([p(66, 95), p(860, 519)], 0, 180, fill=255)
d.ellipse([p(270, 49), p(655, 330)], fill=255)
mask = mask.resize((460, 300), Image.LANCZOS)
roof = back.crop((BX, BY, BX + 460, BY + 300))
SCALE, CX, RIM = 1.045, 232, 257.5  # centre and lowest point of the rim in the crop
size = (round(460 * SCALE), round(300 * SCALE))
roof, mask = roof.resize(size, Image.LANCZOS), mask.resize(size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(.6))
# centre of the roof, lowest point of the rim, box of the old dome
for name, path, cx, rim, old in (("left", LEFT, 726, 592, (612, 340, 848, 470)), ("right", RIGHT, 535, 617, (410, 335, 645, 485))):
    im = Image.open(path).convert("RGB")
    ImageDraw.Draw(im).ellipse(old, fill="white")
    im.paste(roof, (round(cx - CX * SCALE), round(rim - RIM * SCALE)), mask)
    im.save(f"{OUT}/roof-{name}.png")
