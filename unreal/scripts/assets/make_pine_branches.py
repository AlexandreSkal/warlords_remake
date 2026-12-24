"""Lay the scanned twigs of Poly Haven's fir_sapling_medium (CC0) out as two
whole branches, the picture the quiet trees use (T263).
  python3 make_pine_branches.py SourceArt/PolyHaven <out-dir>
Left half: a full branch. Right half: a thin, half bare one. The stem runs up
the middle of each, root at the bottom."""
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

src = os.path.join(sys.argv[1], "fir_sapling_medium/textures/fir_sapling_medium_twigs_")
W, H = 512, 1024
# boxes of single twigs in the scan, 1024 wide: left, top, right, bottom; each has its stem at the bottom
TWIGS = [(320, 405, 670, 805), (650, 455, 990, 860), (680, 30, 960, 385), (190, 40, 455, 330)]
diff = Image.open(src + "diff_1k.png").convert("RGB")
alpha = Image.open(src + "alpha_1k.png").convert("L")
scan = diff.copy()
scan.putalpha(alpha)


def cut(box):
    """One twig: the pieces of its neighbours in the box are left out."""
    twig = scan.crop(box)
    cover = np.asarray(twig.getchannel("A"))
    joined = Image.fromarray((cover > 40).astype("uint8")).filter(ImageFilter.MaxFilter(7))
    n = 2
    for y in range(0, joined.height, 12):
        for x in range(0, joined.width, 12):
            if joined.getpixel((x, y)) == 1:
                ImageDraw.floodfill(joined, (x, y), n)
                n += 1
    parts = np.asarray(joined)
    best = max(range(2, n), key=lambda k: (parts == k).sum())
    twig.putalpha(Image.fromarray(np.where(parts == best, cover, 0).astype("uint8")))
    return twig


CUT = [cut(b) for b in TWIGS]


def branch(seed, step, bare):
    rng = random.Random(seed)
    img = Image.new("RGBA", (W, H))
    ImageDraw.Draw(img).polygon([(W / 2 - 7, H), (W / 2 + 7, H), (W / 2 + 1, 60), (W / 2 - 1, 60)], (52, 42, 34, 255))
    y, side = H * (1 - bare), 1
    while y > 60:
        t = 1 - y / H  # 0 root, 1 tip
        reach = (0.62 + 0.38 * min(1, t / 0.25)) * (1 - t) ** 0.6
        size = max(90, 330 * reach * rng.uniform(0.85, 1.1))
        twig = rng.choice(CUT)
        twig = twig.resize((max(1, int(twig.width * size / twig.height)), int(size)), Image.LANCZOS)
        dim = rng.uniform(0.72, 1.0)  # lower twigs lie in the shade of the ones over them
        twig = Image.merge("RGBA", [c.point(lambda v: int(v * dim)) for c in twig.split()[:3]] + [twig.split()[3]])
        pad = Image.new("RGBA", (twig.width * 2 + 2 * twig.height, 2 * twig.height))
        pad.paste(twig, (pad.width // 2 - twig.width // 2, 0))  # the stem's end sits in the middle
        pad = pad.rotate(-side * rng.uniform(38, 58) * (1 - 0.5 * t), Image.BICUBIC)
        layer = Image.new("RGBA", (W, H))
        layer.paste(pad, (W // 2 - pad.width // 2, int(y) - pad.height // 2))
        img = Image.alpha_composite(img, layer)
        side, y = -side, y - step * rng.uniform(0.7, 1.3)
    tip = CUT[1].resize((130, 155), Image.LANCZOS)
    layer = Image.new("RGBA", (W, H))
    layer.paste(tip, (W // 2 - 65, 4))
    return Image.alpha_composite(img, layer)


def spread(img):
    """Leaf colour under the clear parts, or small mips pick up black edges."""
    a = np.asarray(img).astype(float) / 255
    out, mask = a[..., :3] * a[..., 3:], a[..., 3:].copy()
    colour, cover = out.copy(), mask.copy()
    for r in (2, 6, 18, 60, 200):
        def blur(x):
            return np.asarray(Image.fromarray((x * 255).clip(0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(r))) / 255
        c, m = blur(out), blur(mask[..., 0])[..., None]
        fill = np.where(m > 0.02, c / np.maximum(m, 0.02), 0)
        new = (cover < 0.5) & (m > 0.02)
        colour = np.where(new, fill, colour)
        cover = np.where(new, 1, cover)
    solid = a[..., 3:] > 0.5
    return Image.fromarray((np.where(solid, a[..., :3], colour) * 255).clip(0, 255).astype("uint8"))


sheet = Image.new("RGBA", (2 * W, H))
sheet.paste(branch(3, 34, 0.04), (0, 0))
sheet.paste(branch(8, 80, 0.30), (W, 0))
os.makedirs(sys.argv[2], exist_ok=True)
spread(sheet).save(os.path.join(sys.argv[2], "pine_branch_diff.png"))
# Needles a little thicker than scanned: thinner than a pixel, they would sparkle.
sheet.getchannel("A").filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.7)).save(os.path.join(sys.argv[2], "pine_branch_alpha.png"))
