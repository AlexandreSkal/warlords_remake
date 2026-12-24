"""Pictures of whole sprays of leaves for the plants of the Westeros map (T269).
  python3 make_leaf_sprays.py <PolyHaven dir> <out-dir>
Single leaves are cut out of Poly Haven's scans (CC0) and laid along a twig:
four sprays a picture, stem at the bottom of each. westeros_plants.py puts them
where the scanned plant had its leaves."""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

SRC, OUT = sys.argv[1], sys.argv[2]
CELL = 512
# picture: colour, alpha, part of the scan where the leaves are, turn that puts the stem at the
# bottom, leaves on a spray, their length in pixels, how far they stand off the twig
KINDS = {
    "broad": ("island_tree_02/textures/island_tree_02_leaves", (0, 0, 1, 1), 0, 46, (95, 135), 62),
    "narrow": ("othonna_cerarioides/textures/othonna_cerarioides", (0, 0, 1, 0.42), None, 44, (100, 150), 34),
    "small": ("searsia_burchellii/textures/searsia_burchellii", (0, 0, 0.6, 0.38), 0, 70, (62, 100), 60),
    "fir": ("fir_tree_01/textures/fir_tree_01_twig", (0.18, 0, 1, 0.80), 0, 58, (90, 150), 50),
    "needle": ("wild_rooibos_bush/textures/wild_rooibos_bush", (0, 0, 0.62, 0.14), -35, 64, (95, 150), 30),
}


def leaves(stem, box, turn):
    path = os.path.join(SRC, stem)
    green = "twig" in stem  # the picture also has bark and dead twigs
    diff = Image.open(path + ("_diff_1k.png" if os.path.exists(path + "_diff_1k.png") else "_diff_1k.jpg")).convert("RGB")
    alpha = Image.open(path + "_alpha_1k.png").convert("L")
    w, h = diff.size
    area = [int(v * s) for v, s in zip(box, (w, h, w, h))]
    diff, alpha = diff.crop(area), alpha.crop(area)
    cover = np.asarray(alpha)
    label, n = ndimage.label(ndimage.binary_dilation(cover > 60, iterations=2))
    out = []
    for k, where in enumerate(ndimage.find_objects(label), 1):
        mask = (label[where] == k) & (cover[where] > 60)
        if not 250 < mask.sum() < 60000 or cover[where].shape[0] < 12:
            continue
        if np.asarray(diff)[where][mask].mean() > 165:
            continue  # an empty part of the scan, not a leaf
        r, g, _ = np.asarray(diff)[where][mask].mean(0)
        if green and (g < r * 1.08 or mask.sum() < 1500):
            continue
        cut = np.dstack((np.asarray(diff)[where], np.where(label[where] == k, cover[where], 0))).astype("uint8")
        img = Image.fromarray(cut, "RGBA")
        if turn is None:  # lay the long side upright
            img = img.rotate(90, expand=True) if img.width > img.height else img
        elif turn:
            img = img.rotate(turn, expand=True, resample=Image.BICUBIC)
        out.append(img.crop(img.getchannel("A").getbbox()))
    return out


def spray(kind, seed, pieces, count, size, lean):
    rng = random.Random(seed)
    img = Image.new("RGBA", (CELL, CELL))
    draw = ImageDraw.Draw(img)
    spots = []

    def twig(x, y, a, long, wide):
        steps = 10
        for s in range(steps):
            a += rng.uniform(-0.10, 0.10)
            nx, ny = x + math.sin(a) * long / steps, y - math.cos(a) * long / steps
            draw.line((x, y, nx, ny), fill=(74, 62, 48, 255), width=max(1, round(wide * (1 - s / steps * 0.7))))
            x, y = nx, ny
            if s > 1:
                spots.append((x, y, a))
            if wide > 4 and s in (2, 4, 5, 7):
                twig(x, y, a + rng.choice((-1, 1)) * rng.uniform(0.6, 1.0), long * rng.uniform(0.38, 0.55), wide * 0.5)

    twig(CELL / 2, CELL - 2, 0, CELL * 0.74, 7)
    chosen = [rng.choice(spots) for _ in range(count)]
    for i, (x, y, a) in enumerate(chosen):
        leaf = rng.choice(pieces)
        long = rng.uniform(*size)
        leaf = leaf.resize((max(4, int(leaf.width * long / leaf.height)), int(long)), Image.LANCZOS)
        dim = 0.60 + 0.42 * i / count  # what is laid on first lies in the shade
        r, g, b, al = leaf.split()
        leaf = Image.merge("RGBA", [c.point(lambda v: min(255, int(v * dim))) for c in (r, g, b)] + [al])
        pad = Image.new("RGBA", (2 * int(long) + 8,) * 2)
        pad.paste(leaf, (pad.width // 2 - leaf.width // 2, pad.height // 2 - leaf.height), leaf)
        turn = math.degrees(a) + rng.choice((-1, 1)) * rng.uniform(0.3, 1.25) * lean
        pad = pad.rotate(-turn, Image.BICUBIC)
        layer = Image.new("RGBA", (CELL, CELL))
        layer.paste(pad, (int(x) - pad.width // 2, int(y) - pad.height // 2))
        img = Image.alpha_composite(img, layer)
    return img


def spread(img):
    """The plain mean leaf colour under the clear parts, or small mips pick up black edges."""
    a = np.asarray(img).astype(float)
    solid = a[..., 3] > 128
    near = ndimage.distance_transform_edt(~solid, return_distances=False, return_indices=True)
    fill = a[..., :3][tuple(near)]
    mean = a[..., :3][solid].mean(0)
    far = np.clip(ndimage.distance_transform_edt(~solid) / 24, 0, 1)[..., None]
    return Image.fromarray((fill * (1 - far) + mean * far).clip(0, 255).astype("uint8"))


os.makedirs(OUT, exist_ok=True)
for kind, (stem, box, turn, count, size, lean) in KINDS.items():
    pieces = leaves(stem, box, turn)
    sheet = Image.new("RGBA", (2 * CELL, 2 * CELL))
    for k in range(4):
        sheet.paste(spray(kind, 10 + k, pieces, count, size, lean), (k % 2 * CELL, k // 2 * CELL))
    spread(sheet).save(os.path.join(OUT, f"spray_{kind}_diff.png"))
    sheet.getchannel("A").filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.8)).save(os.path.join(OUT, f"spray_{kind}_alpha.png"))
    print(kind, len(pieces), "leaves cut, covers", round((np.asarray(sheet)[..., 3] > 128).mean(), 2))
