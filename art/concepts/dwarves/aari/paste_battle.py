"""Paste the two redrawn griffons into the battle, cut round the animal so the ground stays (T495).

    python3 paste_battle.py <battle.png> <glide part> <strike part> <out.png>
"""
import sys

from PIL import Image, ImageDraw, ImageFilter

# Place of each part in the battle, as in fix_battle.sh, and the outline on the 1672x941 part.
# The strike outline leaves out stray golden feathers on the front edge of the far wing.
PARTS = [
    ((590, 230, 480, 270), [(30, 150), (90, 70), (230, 40), (400, 100), (850, 250), (1100, 310), (1250, 180), (1400, 70),
     (1530, 130), (1400, 210), (1260, 300), (1200, 350), (1520, 450), (1620, 610), (1550, 760), (1400, 740), (1200, 640),
     (1190, 720), (1100, 740), (950, 680), (880, 650), (700, 870), (600, 830), (500, 800), (510, 740), (620, 640),
     (540, 600), (560, 480), (620, 420), (80, 290)]),
    ((150, 572, 400, 225), [(70, 160), (80, 70), (170, 0), (340, 0), (460, 100), (600, 260), (740, 480), (960, 260),
     (1000, 200), (1110, 140), (1230, 200), (1310, 300), (1310, 410), (1250, 500), (1200, 560), (1000, 690), (1200, 730),
     (1560, 870), (1540, 900), (1330, 860), (1160, 830), (1250, 930), (300, 930), (290, 880), (420, 820), (390, 790),
     (270, 730), (270, 660), (330, 590), (460, 510), (430, 440), (340, 310), (205, 305), (120, 245)]),
]
out = Image.open(sys.argv[1]).convert("RGB")
for path, ((x, y, w, h), outline) in zip(sys.argv[2:4], PARTS):
    part = Image.open(path).convert("RGB")
    mask = Image.new("L", part.size, 0)
    ImageDraw.Draw(mask).polygon(outline, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(8))
    out.paste(part.resize((w, h), Image.LANCZOS), (x, y), mask.resize((w, h), Image.LANCZOS))
out.save(sys.argv[4], optimize=True)
