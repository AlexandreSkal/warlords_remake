"""Side view of the Dragon (T493): take away the second, lower cheek spike by cloning the neck beside it.

    python3 fix_side_spike.py <side.png, 1536 x 1024> <out.png>
"""
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

im = Image.open(sys.argv[1]).convert("RGB")
mask = Image.new("L", im.size, 0)
ImageDraw.Draw(mask).polygon([(213, 692), (222, 694), (242, 722), (237, 725), (220, 715), (205, 706)], fill=255)
mask = mask.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1))
im.paste(ImageChops.offset(im, -23, 1), (0, 0), mask)
ImageDraw.Draw(im).polygon([(226, 712), (242, 711), (242, 724), (226, 724)], fill="white")  # the tip, below the neck
im.save(sys.argv[2])
