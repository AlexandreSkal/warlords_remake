"""The left view with a plain block in place of the foreleg: foot under the shoulder, claws as high as in the front (T500).

    python3 leg_guide.py <first left.png, 1672 x 941> <out.png>
"""
import sys

from PIL import Image, ImageDraw

im = Image.open(sys.argv[1]).convert("RGB")
d = ImageDraw.Draw(im)
d.rectangle((415, 535, 560, 725), fill="white")
RED = (190, 60, 60)
d.polygon([(478, 500), (560, 500), (556, 548), (540, 590), (524, 640), (490, 640), (492, 590), (482, 548)], fill=RED)
d.polygon([(490, 638), (524, 638), (532, 676), (474, 676)], fill=RED)
for x in (482, 503, 524):
    d.polygon([(x - 7, 674), (x + 7, 674), (x - 1, 702)], fill=(225, 200, 130))
im.save(sys.argv[2])
