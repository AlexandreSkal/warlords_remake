"""Pictures of the high detail Citadel from real scans (T300).

    python3 -I high_paint.py <dir with the scans> <out dir>

Scans: Poly Haven, CC0, 2k jpg named <asset>_<diff|nor_gl|rough|ao>.jpg. Writes, for each material of
high_shape.py, <name>_color.jpg, <name>_normal.jpg and <name>_orm.jpg (occlusion, roughness, metal).
"""
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SCAN, OUT = sys.argv[1:3]
rng = np.random.default_rng(7)


def pic(name, kind, mode="RGB", size=2048):
    return np.asarray(Image.open(f"{SCAN}/{name}_{kind}.jpg").convert(mode).resize((size, size), Image.LANCZOS), np.float32) / 255


def tint(c, target, keep, contrast=1.0):
    """New mean colour; the light and dark of the scan stay, and `keep` of its own hues."""
    g = c.mean(2, keepdims=True)
    m = g.mean()
    hue = c / np.maximum(g, .02) / (c.mean((0, 1)) / m)
    return np.array(target, np.float32) * np.clip((g / m) ** contrast, 0, 2.4) * (hue * keep + 1 - keep)


def save(name, color, normal=None, rough=.85, metal=0.0, ao=None):
    s = color.shape[:2]
    full = lambda v: np.broadcast_to(np.asarray(v, np.float32), s)
    out = lambda a, kind, q: Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + .5)).save(f"{OUT}/{name}_{kind}.jpg", quality=q, subsampling=0)
    out(color, "color", 85)
    out(np.stack([full(1 if ao is None else ao), full(rough), full(metal)], -1), "orm", 80)
    if normal is not None:
        out(normal, "normal", 85)


def noise(size, cells):
    """Smooth noise 0..1 that repeats at its edges."""
    a = rng.random((cells, cells))
    im = Image.fromarray(np.uint8(np.tile(a, (3, 3)) * 255)).resize((size * 3, size * 3), Image.BICUBIC)
    return np.asarray(im, np.float32)[size:2 * size, size:2 * size] / 255


def softer(normal, k):
    """A normal picture with less relief: the pits of the scan are deeper than the concept's stones."""
    return .5 + (normal - .5) * np.array((k, k, 1))


def stone():
    n = "white_sandstone_bricks"
    c, ao = pic(n, "diff"), pic(n, "ao", "L")
    save("stone", tint(c, (.59, .553, .458), .38, .9) * (.8 + .2 * ao[..., None]), softer(pic(n, "nor_gl"), .5), np.clip(pic(n, "rough", "L"), .7, 1), 0, ao)
    save("mortar", tint(pic("brown_mud", "diff", size=1024), (.31, .295, .245), .3), pic("brown_mud", "nor_gl", size=1024), .97)


def pale():
    n = "sandstone_blocks_05"
    save("pale", tint(pic(n, "diff"), (.57, .555, .485), .35, 1.2), pic(n, "nor_gl"), np.clip(pic(n, "rough", "L"), .65, 1), 0, pic(n, "ao", "L"))


def slate():
    n = "grey_stone_path"
    save("slate", tint(pic(n, "diff"), (.37, .385, .395), .25, 1.1), pic(n, "nor_gl"), np.clip(pic(n, "rough", "L") * .8, .45, .9), 0)


def wood():
    n = "weathered_brown_planks"
    save("wood", tint(pic(n, "diff"), (.29, .17, .11), .6, 1.2), pic(n, "nor_gl"), .8)


def mud():
    n = "brown_mud_leaves_01"
    save("mud", tint(pic(n, "diff"), (.34, .255, .18), .4, 1.15), pic(n, "nor_gl"), .95, 0, pic(n, "ao", "L"))


def iron():
    base = pic("rust_coarse_01", "diff").mean(2)
    base = base / base.mean()
    dots = np.asarray(Image.fromarray(np.uint8(pic("rusty_metal_04", "diff")[..., 2] * 255)).filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255
    dots = np.clip((np.median(dots) - dots) * 4 + .25, 0, 1)
    broad = noise(2048, 7) * .6 + noise(2048, 17) * .4
    rust = np.clip((broad - .56) * 5, 0, 1) * dots
    forged = .5 * noise(2048, 13) + .3 * noise(2048, 41) + .2 * noise(2048, 97)
    steel = np.array((.46, .45, .455)) * (.80 + .38 * forged * base)[..., None]
    streak = np.asarray(Image.fromarray(np.uint8(rng.random((2048, 2048)) * 255)).filter(ImageFilter.GaussianBlur(1)).resize((2048, 2048)), np.float32) / 255
    color = steel * (1 + .25 * (streak - .5))[..., None] * (1 - rust[..., None]) + np.array((.30, .165, .105)) * base[..., None] * rust[..., None]
    save("iron", color, pic("rust_coarse_01", "nor_gl"), np.clip(.33 + .20 * noise(2048, 23) + .35 * rust, 0, 1), np.clip(.62 - .5 * rust, 0, 1))
    b = tint(pic("rust_coarse_01", "diff", size=1024), (.37, .285, .245), .35, 1.1)
    save("band", b, pic("rust_coarse_01", "nor_gl", size=1024), .55, .35)


def cloth():
    w, h = 512, 1024
    im = Image.new("L", (w, h), 0)
    ImageDraw.Draw(im).polygon([(w * a, h * b) for a, b in ((.14, .38), (.30, .35), (.86, .35), (.86, .42), (.66, .455), (.60, .51), (.62, .55), (.76, .59), (.76, .63), (.26, .63), (.26, .59), (.40, .55), (.42, .51), (.38, .465), (.24, .43))], fill=255)
    anvil = np.asarray(im.filter(ImageFilter.GaussianBlur(1.5)), np.float32)[..., None] / 255
    y, x = np.mgrid[0:h, 0:w]
    weave = 1 + .10 * np.sin(x * 1.3) * np.sin(y * 1.3)
    dirt = .72 + .45 * noise(1024, 9)[:h, :w] - .35 * (y / h) ** 3
    hem = ((x < w * .05) | (x > w * .95) | (y < h * .025))[..., None]
    c = np.where(hem, (.17, .19, .24), np.array((.15, .235, .42)) * (1 - anvil) + np.array((.035, .04, .05)) * anvil)
    save("cloth", c * (weave * dirt)[..., None], None, .95)


def ember():
    heat = np.clip(noise(512, 9) * .55 + noise(512, 23) * .55 - .12, 0, 1)[..., None] ** 1.6
    save("ember", np.clip(heat * np.array((2.4, .85, .12)), 0, 1))


with ThreadPoolExecutor(4) as pool:
    for job in [pool.submit(f) for f in (stone, pale, slate, wood, mud, iron, cloth, ember)]:
        job.result()
