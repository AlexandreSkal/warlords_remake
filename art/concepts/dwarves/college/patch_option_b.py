"""Put the left window of the shaft back in the first view of option B: patch_option_b.py <round 2 sheet> <round 3 sheet> <out.png>

Round 3 moved it to the left turret. Turrets and window come from round 2, everything else from round 3.
"""
import sys

from PIL import Image, ImageDraw, ImageFilter

old, new = (Image.open(p).convert("RGB") for p in sys.argv[1:3])
mask = Image.new("L", new.size)
draw = ImageDraw.Draw(mask)
draw.polygon([(88, 268), (180, 268), (180, 303), (173, 306), (173, 334), (180, 336), (180, 402), (88, 372)], fill=255)  # left turret
draw.polygon([(393, 268), (485, 268), (485, 372), (393, 402)], fill=255)  # right turret
draw.polygon([(202, 326), (232, 326), (232, 374), (222, 392), (202, 392)], fill=255)  # window
new.paste(old, (0, 0), mask.filter(ImageFilter.GaussianBlur(1.5)))
new.save(sys.argv[3])
