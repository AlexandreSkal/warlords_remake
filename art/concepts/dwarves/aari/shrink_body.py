"""Set the size of the body against the wings in the drawn front, as a guide for the correction (T495).

    python3 shrink_body.py <drawn front 1672x941> <out.png>

The first drawing had a body a fifth too large for its wings. The wings stay, the body
shrinks to 0.83 around the wing roots and the wings move in to meet it; the seams are for ImageGen.
"""
import sys

from PIL import Image

K, LEFT, RIGHT, ROOT_Y = 0.83, 655, 1022, 250   # body between the wing roots, height of the roots

im = Image.open(sys.argv[1]).convert("RGB")
w, h = im.size
body = im.crop((LEFT - 25, 0, RIGHT + 25, h))
small = body.resize((round(body.width * K), round(h * K)), Image.LANCZOS)
gap = round((RIGHT - LEFT) * (1 - K) / 2)
out = Image.new("RGB", (w, h), "white")
out.paste(im.crop((0, 0, LEFT + 12, 420)), (gap, 0))
out.paste(im.crop((RIGHT - 12, 0, w, 420)), (RIGHT - 12 - gap, 0))
mask = small.convert("L").point(lambda v: 255 if v < 244 else 0)
out.paste(small, ((LEFT + RIGHT) // 2 - small.width // 2, round(ROOT_Y * (1 - K))), mask)
out.save(sys.argv[2])
