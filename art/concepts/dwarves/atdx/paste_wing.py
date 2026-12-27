"""Put the king's second helmet wing back into the battle picture (T513).

    python3 paste_wing.py <battle with boards.png> <battle with wing.png> <out.png>

Each redraw kept one part and lost another: the first has the side boards and thorns, the second the wing.
"""
import sys

from PIL import Image, ImageDraw, ImageFilter

# Outline of the wing, nine times enlarged from (770, 295).
WING = [(285, 160), (360, 205), (450, 255), (530, 305), (560, 370), (572, 440), (560, 465), (515, 485), (500, 525),
        (470, 560), (455, 600), (410, 590), (370, 550), (320, 528), (288, 480), (260, 400), (236, 330), (238, 250), (260, 215)]
base, wing = (Image.open(p).convert("RGB") for p in sys.argv[1:3])
assert base.size == wing.size
mask = Image.new("L", (base.width * 4, base.height * 4))
ImageDraw.Draw(mask).polygon([((770 + x / 9) * 4, (295 + y / 9) * 4) for x, y in WING], fill=255)
mask = mask.resize(base.size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.4))
base.paste(wing, mask=mask)
base.save(sys.argv[3], optimize=True)
