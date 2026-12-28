"""A rough guide of dwarf proportions made from a T-pose that came out human (T600).

    python3 stocky.py <front.png> <out.png> <chin, px under the top of the head> <head scale> <body height scale> <half width of the head, px>

The body is pressed down, the head is made bigger and put back on it. Only a guide for draw.sh: never a view of its own.
"""
import sys

import numpy as np
from PIL import Image

src, dst = sys.argv[1:3]
chin, half = int(sys.argv[3]), int(sys.argv[6])
head_scale, body_scale = float(sys.argv[4]), float(sys.argv[5])
im = Image.open(src).convert("RGB")
ink = np.asarray(im).min(2) < 235
rows = np.where(ink.sum(1) > 8)[0]
top, bottom = rows[0], rows[-1]
middle = int(np.where(ink[top:top + chin].any(0))[0].mean())
head = im.crop((middle - half, top, middle + half, top + chin))
head = head.resize((round(head.width * head_scale), round(chin * head_scale)), Image.LANCZOS)
body = im.crop((0, top + chin, im.width, bottom + 1))
body = body.resize((im.width, round(body.height * body_scale)), Image.LANCZOS)
out = Image.new("RGB", im.size, "white")
y = (im.height - head.height - body.height) // 2
out.paste(body, (0, y + head.height))
out.paste(head, (middle - head.width // 2, y))
out.save(dst)
print(f"{(head.height + body.height) / head.height:.1f} heads tall, height {(head.height + body.height) / np.ptp(np.where(ink.any(0))[0]):.2f} of the arm span")
