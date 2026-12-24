"""Option A with bigger wings (T239): edit VA01 instead of drawing it again.

Usage: python3 bigger-wings.py <v001/sheet.png> <out.png>

The wings of the back view are complete, so they are cut out, enlarged round
the shoulder joint and used in all three views. Nothing of the body changes.
Needs Pillow only.
"""
import sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter

K = 2                 # the output has twice the pixels of the source
SX, SY = 2.55, 1.50   # how much wider and taller the wings become
CELL = 2100
W, H = 3 * CELL, 1740
src = Image.open(sys.argv[1]).convert("RGB")


def poly(points, off):
    """Mask from points read on a 3x enlarged crop that starts at `off`."""
    m = Image.new("L", (src.width * K, src.height * K), 0)
    ImageDraw.Draw(m).polygon(
        [((x / 3 + off[0]) * K, (y / 3 + off[1]) * K) for x, y in points], fill=255)
    return m.filter(ImageFilter.GaussianBlur(1.2))


big = src.resize((src.width * K, src.height * K), Image.LANCZOS)
# Everything that is not the white background.
low = ImageChops.darker(ImageChops.darker(*big.split()[:2]), big.split()[2])
ink = low.point(lambda v: 255 if v < 160 else max(0, int((228 - v) * 255 / 68)))

# Left wing of the back view, with the joint on the shoulder blade.
BACK = (890, 30)
WING = [(330, 20), (420, 60), (450, 200), (445, 330), (478, 480), (518, 555),
        (545, 598), (590, 620), (612, 665), (595, 700), (556, 716), (575, 790), (545, 864),
        (500, 822), (428, 808), (366, 852), (369, 876), (388, 922), (372, 908), (346, 868),
        (310, 850), (272, 858), (232, 915), (238, 1004), (205, 975), (188, 915), (146, 900),
        (100, 960), (92, 1050), (118, 1135), (50, 1080), (10, 780), (60, 480),
        (160, 270), (320, 120)]
JOINT = (580, 665)
mask = ImageChops.multiply(poly(WING, BACK), ink)
left = big.copy()
left.putalpha(mask)
box = [int((v / 3 + BACK[i % 2]) * K) for i, v in enumerate((0, 0, 625, 1145))]
left = left.crop(box)
left = left.resize((int(left.width * SX), int(left.height * SY)), Image.LANCZOS)
jx, jy = JOINT[0] / 3 * K * SX, JOINT[1] / 3 * K * SY
right = left.transpose(Image.FLIP_LEFT_RIGHT)

# Bodies: x range in the source, the old wings to erase, centre, shoulder height.
F, M = (20, 30), (455, 30)
FRONT_L = [(0, 0), (520, 0), (512, 545), (430, 607), (345, 645), (300, 700),
           (281, 790), (240, 880), (225, 960), (120, 1109), (0, 1109)]
FRONT_R = [(1319, 0), (760, 0), (768, 545), (850, 607), (935, 640), (985, 700),
           (1002, 790), (1032, 850), (1045, 930), (1150, 960), (1319, 1109)]
MID_L = [(0, 0), (535, 0), (546, 562), (455, 625), (360, 668), (310, 720),
         (290, 800), (250, 880), (225, 1000), (150, 1109), (0, 1109)]
MID_R = [(1299, 0), (765, 0), (758, 562), (850, 610), (940, 655), (995, 715),
         (1018, 800), (1050, 870), (1075, 990), (1170, 1000), (1299, 1109)]
BACK_L = [(0, 0), (520, 0), (530, 575), (470, 620), (400, 690), (330, 780),
          (290, 855), (240, 1004), (200, 1000), (172, 985), (150, 1140), (0, 1190)]
BACK_R = [(1330 - x, y) for x, y in
          BACK_L[:7] + [(248, 1000), (228, 1035), (150, 1140), (0, 1190)]]
VIEWS = [(233, F, (FRONT_L, FRONT_R), 640, False),
         (671, M, (MID_L, MID_R), 700, False),
         (1112, BACK, (BACK_L, BACK_R), JOINT[1], True)]

out = Image.new("RGB", (W, H), "white")
FEET = H - 60
for i, (cx, off, old, joint_y, behind) in enumerate(VIEWS):
    keep = ink.copy()
    for points in old:
        keep = ImageChops.multiply(keep, ImageChops.invert(poly(points, off)))
    body = big.copy()
    body.putalpha(keep)
    body = body.crop(((cx - 170) * K, 100 * K, (cx + 170) * K, 730 * K))
    x = CELL // 2 + i * CELL
    top = FEET - body.height
    shoulder = top + (joint_y / 3 + off[1] - 100) * K
    gap = (665 - JOINT[0]) / 3 * K
    wings = [(left, (int(x - gap - jx), int(shoulder - jy))),
             (right, (int(x + gap - right.width + jx), int(shoulder - jy)))]
    if behind:
        # The tips of the old wings lie on the arms: cover them with arm skin.
        for x0, dx in ((345, -48), (1330 - 402, 48)):
            spot = [int((v / 3 + BACK[n % 2]) * K) for n, v in
                    enumerate((x0, 835, x0 + 57, 935))]
            skin = big.crop([v + (int(dx / 3 * K) if n % 2 == 0 else 0)
                             for n, v in enumerate(spot)])
            soft = Image.new("L", skin.size, 0)
            ImageDraw.Draw(soft).rounded_rectangle(
                (5, 5, skin.width - 6, skin.height - 6), 8, fill=255)
            soft = soft.filter(ImageFilter.GaussianBlur(3))
            body.paste(skin, (spot[0] - (cx - 170) * K, spot[1] - 100 * K), soft)
        out.paste(body, (x - 170 * K, top), body)
    for w, at in wings:
        out.paste(w, at, w)
    if not behind:
        out.paste(body, (x - 170 * K, top), body)
out.resize((W * 2 // 3, H * 2 // 3), Image.LANCZOS).save(sys.argv[2], optimize=True)
