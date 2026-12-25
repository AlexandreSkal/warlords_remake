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
# Mean colours (sRGB), set so that the lit model gives the colours of the concept: look_colors.py compares them.
# Stone is greyer than the concept and the mortar close to it (owner, 2026-12-24, T317).
STONE, PALE, MORTAR = (.55, .54, .51), (.55, .54, .505), (.43, .42, .395)
IRON, RUST, BAND, BAND_RUST = (.60, .585, .595), (.44, .345, .30), (.47, .435, .405), (.49, .395, .335)
SLATE, WOOD, MUD, CLOTH = (.46, .47, .485), (.52, .385, .28), (.54, .45, .345), (.32, .38, .485)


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


def field(size, power, low=1, high=None):
    """Noise that repeats at its edges, as strong at each scale as 1 / frequency ** power; middle 0, spread 1."""
    f = np.hypot(np.fft.fftfreq(size)[:, None], np.fft.rfftfreq(size)[None]) * size
    keep = (f >= low) & (f <= (high or size))
    amp = np.where(keep, 1 / np.maximum(f, 1) ** power, 0)
    a = np.fft.irfft2(amp * np.exp(2j * np.pi * rng.random(f.shape)), (size, size))
    return np.float32((a - a.mean()) / a.std())


def relief(h, k):
    """Normal picture (OpenGL) of a height field, k: its strength in pixels."""
    dx, dy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k
    n = np.stack([-dx, dy, np.ones_like(h)], -1)
    return n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5


def hewn(name, colour, warm, cool, grain, spots):
    """Smooth hewn stone, two metres wide, with the soft patches of the concept and no joints or pits of a scan."""
    n = 2048
    worn, fine, broad = field(n, 1.15, 8), field(n, .6, 120), field(n, 1.6, 2, 40)
    tan, lichen = field(n, 1.5, 3, 60), field(n, 1.4, 5, 200)
    pits = np.clip(-field(n, .9, 60, 420) - 2.1, 0, 1)
    light = np.clip(1 + grain * (.55 * worn + .30 * fine + .55 * broad) - .5 * pits, .45, 1.6)
    mix = np.clip(.5 + .35 * tan, 0, 1)[..., None]
    c = np.array(colour) * (np.array(cool) * (1 - mix) + np.array(warm) * mix) * light[..., None]
    k = (np.clip(lichen - 1.5, 0, 1) * spots)[..., None]
    c = c * (1 - k) + np.array((.60, .60, .47)) * k
    save(name, c, relief(worn * 1.3 + fine * .20 - pits * 3, .5), np.clip(.86 + .04 * fine, 0, 1), 0, np.clip(1 - pits * .6, 0, 1))


def stone():
    hewn("stone", STONE, (1.02, 1.0, .96), (.98, 1.0, 1.01), .13, .15)
    save("mortar", tint(pic("brown_mud", "diff", size=1024), MORTAR, .15, .6), pic("brown_mud", "nor_gl", size=1024), .97)


def pale():
    hewn("pale", PALE, (1.02, 1.0, .96), (.98, 1.0, 1.02), .10, .12)


def slate():
    n = "grey_stone_path"
    save("slate", tint(pic(n, "diff"), SLATE, .25, 1.25), pic(n, "nor_gl"), np.clip(pic(n, "rough", "L") * .8, .45, .9), 0)


def wood():
    n = "weathered_brown_planks"
    save("wood", tint(pic(n, "diff"), WOOD, .45, 1.2), pic(n, "nor_gl"), .8)


def mud():
    n = "brown_mud_leaves_01"
    save("mud", tint(pic(n, "diff"), MUD, .15, .9), pic(n, "nor_gl"), .95, 0, pic(n, "ao", "L"))


def iron():
    n = 2048
    cloud, broad, fine = field(n, 1.7, 3), field(n, 1.7, 2, 24), field(n, .8, 80)
    rust = np.clip(field(n, 1.35, 3, 500) * .5 + broad * .55 - 1.05, 0, 1)
    blue = np.clip(.5 + .4 * field(n, 1.7, 2, 40), 0, 1)[..., None]
    steel = np.array(IRON) * (np.array((.98, .99, 1.035)) * blue + np.array((1.02, .99, .98)) * (1 - blue))
    c = steel * (1 + .035 * cloud + .02 * fine)[..., None]
    r = (rust * .6)[..., None]
    c = c * (1 - r) + np.array(RUST) * (1 + .18 * cloud + .10 * fine)[..., None] * r
    save("iron", c, relief(cloud * 1.6 + fine * .05 + rust * 1.5, .15), np.clip(.40 + .05 * cloud + .30 * rust, .25, 1), np.clip(.45 - .4 * rust, 0, 1))
    worn = np.clip(.5 + .4 * field(n, 1.4, 4, 300), 0, 1)[..., None]
    c = np.array(BAND) * (1 - worn) + np.array(BAND_RUST) * worn
    save("band", c * (1 + .12 * cloud + .06 * fine)[..., None], relief(cloud * 2 + fine * .3, .25), .62, .15)


def cloth():
    w, h = 512, 1024
    im = Image.new("L", (w, h), 0)
    ImageDraw.Draw(im).polygon([(w * a, h * b) for a, b in ((.14, .38), (.30, .35), (.86, .35), (.86, .42), (.66, .455), (.60, .51), (.62, .55), (.76, .59), (.76, .63), (.26, .63), (.26, .59), (.40, .55), (.42, .51), (.38, .465), (.24, .43))], fill=255)
    anvil = np.asarray(im.filter(ImageFilter.GaussianBlur(1.5)), np.float32)[..., None] / 255
    y, x = np.mgrid[0:h, 0:w]
    weave = 1 + .10 * np.sin(x * 1.3) * np.sin(y * 1.3)
    dirt = .80 + .40 * noise(1024, 9)[:h, :w] - .25 * (y / h) ** 3
    hem = ((x < w * .05) | (x > w * .95) | (y < h * .025))[..., None]
    c = np.where(hem, np.array(CLOTH) * 1.25, np.array(CLOTH) * (1 - anvil) + np.array((.10, .11, .14)) * anvil)
    save("cloth", c * (weave * dirt)[..., None], None, .95)


def ember():
    heat = np.clip(noise(512, 9) * .55 + noise(512, 23) * .55 - .12, 0, 1)[..., None] ** 1.6
    save("ember", np.clip(heat * np.array((2.4, .62, .07)), 0, 1))
    y = np.linspace(1, 0, 512)[:, None]  # The back of the hearth: bright over the coals, dark red above.
    glow = np.clip(1.15 - 1.5 * y + .35 * (noise(512, 7) - .5) + .3 * (noise(512, 19) - .5), 0, 1)[..., None]
    save("fire", np.clip(np.concatenate([glow * 1.1, glow ** 2.4 * .55, glow ** 5 * .10], 2), 0, 1))


with ThreadPoolExecutor(4) as pool:
    for job in [pool.submit(f) for f in (stone, pale, slate, wood, mud, iron, cloth, ember)]:
        job.result()
