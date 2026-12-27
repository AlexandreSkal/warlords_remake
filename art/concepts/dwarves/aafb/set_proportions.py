"""Bring head and body of a drawn Firebat to the size of the list, as a guide to redraw from (T517).

    python3 set_proportions.py <front|top> <drawn.png 1672x941> <guide.png>

The wings are right; the middle strip with head and body is scaled round the height of the
arms and the wings move in to meet it.
"""
import sys

from PIL import Image

LEFT, RIGHT, ARM, KX, KY = {"front": (690, 985, 440, .85, .85), "top": (683, 990, 415, .80, .93)}[sys.argv[1]]
im = Image.open(sys.argv[2]).convert("RGB")
w, h = im.size
body = im.crop((LEFT, 0, RIGHT, h)).resize((round((RIGHT - LEFT) * KX), round(h * KY)), Image.LANCZOS)
shift = (RIGHT - LEFT - body.width) // 2
out = Image.new("RGB", im.size, "white")
out.paste(im.crop((0, 0, LEFT, h)), (shift, 0))
out.paste(im.crop((RIGHT, 0, w, h)), (LEFT + shift + body.width, 0))
out.paste(body, (LEFT + shift, ARM - round(ARM * KY)))
out.save(sys.argv[3])
