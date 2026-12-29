"""The one picture set of every Human building (T607): colour, normal (GL) and ORM, 4096 px, from Poly Haven photographs (CC0).

    python3 textures.py <folder of the 2k jpg files> <lion.png> <out dir>

A building is made of pieces cut from these materials, so nothing is baked: `kit.py` puts each face on its place here.
REGIONS: x, y, width, height in pixels; metres of the tile, or None for a drawing used once as a whole (door, window, banner)."""
import math
import sys

import numpy as np

SIZE, PAD = 4096, 16
REGIONS = {
    "shingle": (0, 0, 2048, 2048, 8.0), "ashlar": (2048, 0, 1024, 1024, 4.0), "brick": (3072, 0, 1024, 1024, 3.2),
    "rubble": (2048, 1024, 1024, 1024, 3.2), "planks": (3072, 1024, 1024, 1024, 3.6), "marble": (0, 2048, 1024, 1024, 4.0),
    "timber": (1024, 2048, 1024, 1024, 3.0), "cloth": (2048, 2048, 1024, 1024, 3.0), "banner": (3072, 2048, 1024, 1024, None),
    "canvas": (0, 3072, 512, 512, 2.0), "hay": (512, 3072, 512, 512, 2.0), "gold": (1024, 3072, 512, 512, 2.5), "iron": (1536, 3072, 512, 512, 2.0),
    "door": (2048, 3072, 512, 1024, None), "glass": (2560, 3072, 512, 1024, None), "window": (3072, 3072, 512, 512, None),
    "ember": (3584, 3072, 512, 512, 1.0), "void": (0, 3584, 256, 256, 1.0), "water": (256, 3584, 256, 256, 2.0),
    "earth": (512, 3584, 512, 512, 2.0), "fresh": (1024, 3584, 512, 512, 2.0), "dark": (1536, 3584, 512, 512, 2.0),
    "target": (3072, 3584, 512, 512, None), "blue": (3584, 3584, 512, 512, 2.0),
}
TEAM = ("cloth", "banner", "blue")


def main():
    from PIL import Image, ImageDraw, ImageFilter
    src, lion, out = sys.argv[1:4]
    rnd = np.random.default_rng(7)

    def load(name, kind, size):
        im = Image.open(f"{src}/{name}_{kind}_2k.jpg").convert("RGB").resize(size, Image.LANCZOS)
        return np.asarray(im, np.float32) / 255

    def clouds(w, h, cells, seed):
        """Soft noise that tiles, 0 to 1."""
        g = np.random.default_rng(seed)
        total = np.zeros((h, w), np.float32)
        for k, c in enumerate(cells):
            small = g.random((c, c), np.float32)
            im = Image.fromarray(np.tile(small, (3, 3))).resize((w * 3, h * 3), Image.BICUBIC)
            total += np.asarray(im)[h:2 * h, w:2 * w] * .5 ** k
        return (total - total.min()) / np.ptp(total)

    def tinted(c, rgb, keep=.25, gain=1.0, contrast=1.0):
        """The drawing of the photograph in another colour (sRGB, 0 to 255)."""
        light = c @ np.array((.3, .59, .11), np.float32)
        light = np.clip((light / light.mean() - 1) * contrast + 1, 0, 3)[..., None]
        want = np.array(rgb, np.float32) / 255
        own = c / np.maximum(c.mean((0, 1)), .01) * want
        return np.clip((want * light * (1 - keep) + own * keep) * gain, 0, 1)

    color, normal, orm = (np.zeros((SIZE, SIZE, 3), np.float32) for _ in range(3))
    normal[:] = (.5, .5, 1)
    orm[:] = (1, .9, 0)

    def put(name, c, n=None, o=None):
        x, y, w, h, tile = REGIONS[name]
        n = np.broadcast_to(np.array((.5, .5, 1), np.float32), c.shape) if n is None else n
        o = np.broadcast_to(np.array((1, .85, 0), np.float32), c.shape) if o is None else o
        for sheet, v in ((color, c), (normal, n), (orm, o)):
            sheet[y:y + h, x:x + w] = np.pad(v, ((PAD, PAD), (PAD, PAD), (0, 0)), "wrap" if tile else "edge")

    def inner(name):
        return REGIONS[name][2] - 2 * PAD, REGIONS[name][3] - 2 * PAD

    def photo(name, source, tint, keep=.25, contrast=1.0, stain=.25, relief=1.0, turn=False, metal=0.0, rough=1.0):
        w, h = inner(name)
        c, n, a = (load(source, k, (h, w) if turn else (w, h)) for k in ("diff", "nor_gl", "arm"))
        if turn:  # a quarter turn, with the directions of the normal
            c, n, a = (np.rot90(v).copy() for v in (c, n, a))
            n[..., 0], n[..., 1] = 1 - n[..., 1].copy(), n[..., 0].copy()
        c = tinted(c, tint, keep, 1, contrast) * (1 - stain * clouds(w, h, (3, 7, 13), len(name)))[..., None] * (1 + stain / 2)
        n = n * 2 - 1
        n[..., :2] *= relief
        n /= np.linalg.norm(n, axis=2, keepdims=True)
        o = np.stack([a[..., 0], np.clip(a[..., 1] * rough, .05, 1), np.full((h, w), metal, np.float32)], 2)
        put(name, np.clip(c, 0, 1), n * .5 + .5, o)

    photo("shingle", "roof_slates_02", (112, 97, 80), .35, 1.25, .35, 1.3)
    photo("ashlar", "medieval_blocks_03", (134, 131, 128), .15, 1.15, .22, 1.1)
    photo("brick", "medieval_red_brick", (122, 73, 54), .6, 1.1, .3)
    photo("rubble", "rustic_stone_wall_02", (112, 93, 73), .5, 1.15, .28)
    photo("planks", "old_planks_02", (108, 86, 64), .4, 1.2, .3)
    photo("marble", "grey_plaster_03", (172, 165, 156), .3, 1.3, .3, 1.2)
    photo("timber", "dark_wooden_planks", (84, 72, 62), .4, 1.2, .3)
    photo("dark", "dark_wooden_planks", (52, 46, 42), .3, 1.1, .3)
    photo("fresh", "dark_wooden_planks", (176, 138, 92), .1, .9, .15)
    photo("hay", "reed_roof_03", (186, 150, 82), .3, 1.2, .2)
    photo("canvas", "rough_linen", (190, 178, 150), .05, .8, .3, .6)
    photo("cloth", "rough_linen", (47, 95, 168), 0, .8, .32, .6)
    photo("blue", "dark_wooden_planks", (47, 95, 168), 0, .55, .3, .8)
    photo("earth", "grey_plaster_03", (92, 70, 50), .1, 1.8, .5, 1.5)

    def bumps(height, strength):
        """Normal (GL) of a height map that tiles."""
        dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * strength
        dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * strength
        n = np.stack([-dx, dy, np.ones_like(dx)], 2)
        return n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5

    w, h = inner("gold")
    a, b = clouds(w, h, (4, 9, 21), 1), clouds(w, h, (9, 31, 77), 2)
    worn = np.clip((b - .55) * 5, 0, 1) * .35
    c = np.array((246, 182, 70), np.float32) / 255 * (.80 + .35 * a)[..., None]
    c = c * (1 - worn[..., None]) + np.array((104, 82, 56), np.float32) / 255 * worn[..., None]
    put("gold", np.clip(c, 0, 1), bumps(b, 1.2), np.stack([np.ones((h, w)), .36 + .3 * worn + .12 * a, .55 - .3 * worn], 2).astype(np.float32))
    c = np.array((92, 91, 90), np.float32) / 255 * (.7 + .5 * a)[..., None]
    rust = np.clip((b - .5) * 4, 0, 1)[..., None] * .5
    c = c * (1 - rust) + np.array((98, 62, 42), np.float32) / 255 * rust
    put("iron", c, bumps(b, 1.0), np.stack([np.ones((h, w)), .5 + .3 * rust[..., 0], .8 - .9 * rust[..., 0]], 2).astype(np.float32))
    w, h = inner("ember")
    a = clouds(w, h, (4, 9, 23), 5)[..., None]
    put("ember", np.clip(np.array((1.0, .42, .10), np.float32) * (.35 + a), 0, 1))
    w, h = inner("void")
    put("void", np.full((h, w, 3), .022, np.float32))
    put("water", np.array((.10, .16, .17), np.float32) * (.8 + .4 * clouds(*inner("water"), (3, 8), 6))[..., None], None, np.broadcast_to(np.array((1, .12, 0), np.float32), (*inner("water")[::-1], 3)))

    # ---- drawings used once
    def crop(name, size):
        """A part of a finished material, for frames and boards."""
        x, y, w, h, _ = REGIONS[name]
        return tuple(np.tile(s[y + PAD:y + h - PAD, x + PAD:x + w - PAD], (3, 3, 1))[:size[1], :size[0]] for s in (color, normal, orm))

    def layer(base, over, mask):
        m = np.asarray(mask, np.float32)[..., None] / 255
        return tuple(a * (1 - m) + b * m for a, b in zip(base, over))

    def relief(sheets, mask, strength=1.5, blur=2):
        """Raised where the mask is: edges in the normal, a dark seam round it."""
        m = np.asarray(mask.filter(ImageFilter.GaussianBlur(blur)), np.float32) / 255
        n = (bumps(m * 6, strength) - (.5, .5, 1)) + sheets[1]
        n = n * 2 - 1
        n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), .01)
        wide = np.asarray(mask.filter(ImageFilter.GaussianBlur(blur * 4)), np.float32) / 255
        seam = 1 - .6 * np.clip(wide - np.asarray(mask, np.float32) / 255, 0, 1)
        return sheets[0] * seam[..., None], (n * .5 + .5).astype(np.float32), sheets[2]

    def page(name):
        w, h = inner(name)
        im = Image.new("L", (w, h), 0)
        return w, h, im, ImageDraw.Draw(im)

    # door: upright boards, two iron bands with studs, a ring
    w, h = inner("door")
    boards = tuple(load("medieval_wood", k, (w, h)) for k in ("diff", "nor_gl", "arm"))
    boards = tinted(boards[0], (112, 74, 44), .4, 1, 1.2), boards[1], np.stack([boards[2][..., 0], np.clip(boards[2][..., 1], .5, 1), np.zeros((h, w), np.float32)], 2)
    _, _, im, d = page("door")
    for y in (.16, .52, .86):
        d.rectangle((0, h * y - 22, w, h * y + 22), fill=255)
    d.ellipse((w * .72 - 34, h * .62 - 34, w * .72 + 34, h * .62 + 34), outline=255, width=11)
    put("door", *relief(layer(boards, crop("iron", (w, h)), im), im))
    # window: a crossed frame of pale stone round small dark panes, a sill
    w, h, im, d = page("window")
    dark = tuple(np.broadcast_to(np.array(v, np.float32), (h, w, 3)).copy() for v in ((.05, .055, .06), (.5, .5, 1), (1, .25, 0)))
    d.rectangle((0, 0, w, h), outline=255, width=66)
    d.rectangle((0, h - 92, w, h), fill=255)
    d.rectangle((w / 2 - 15, 0, w / 2 + 15, h), fill=255)
    d.rectangle((0, h * .45 - 15, w, h * .45 + 15), fill=255)
    put("window", *relief(layer(dark, crop("marble", (w, h)), im), im))
    # glass: a tall pointed window, gilded mullions, small panes in warm and grey glass
    w, h, im, d = page("glass")
    panes = np.zeros((h, w, 3), np.float32)
    tones = np.array(((186, 150, 92), (150, 110, 74), (140, 146, 140), (104, 110, 118), (164, 84, 58)), np.float32) / 255
    for i in range(0, h, 38):
        for j in range(0, w, 32):
            panes[i:i + 36, j:j + 30] = tones[rnd.integers(5)] * rnd.uniform(.45, .95)
    lead = (panes.sum(2) == 0)[..., None]
    base = np.where(lead, .04, panes).astype(np.float32), np.broadcast_to(np.array((.5, .5, 1), np.float32), panes.shape), np.broadcast_to(np.array((1, .22, 0), np.float32), panes.shape)
    for x in (0, w / 3, 2 * w / 3, w):
        d.rectangle((x - 17, 0, x + 17, h), fill=255)
    d.rectangle((0, h - 34, w, h), fill=255)
    d.rectangle((0, h * .36, w, h * .36 + 20), fill=255)
    put("glass", *relief(layer(base, crop("gold", (w, h)), im), im))
    # banner: blue cloth with the hand painted lion
    w, h = inner("banner")
    cloth = crop("cloth", (w, h))
    beast = Image.open(lion).convert("L")
    beast = beast.crop(beast.point(lambda v: 255 if v > 90 else 0).getbbox())
    k = min(w * .74 / beast.width, h * .74 / beast.height)
    beast = beast.resize((int(beast.width * k), int(beast.height * k)), Image.LANCZOS)
    im = Image.new("L", (w, h), 0)
    im.paste(beast, ((w - beast.width) // 2, (h - beast.height) // 2))
    thin = np.asarray(im, np.float32) * (.80 + .2 * clouds(w, h, (9, 40), 9))
    paint = np.clip(tinted(cloth[0], (206, 199, 184), 0, 1, .8), 0, 1), cloth[1], cloth[2]
    put("banner", *layer(cloth, paint, thin))
    # target of the archers: rings of straw rope, red and pale
    w, h = inner("target")
    y, x = np.mgrid[0:h, 0:w]
    r = np.hypot(x - w / 2, y - h / 2) / (w / 2)
    ring = np.select([r < .2, r < .45, r < .75], [0, 1, 0], 1)
    base = crop("hay", (w, h))
    red, pale = np.array((150, 62, 42), np.float32) / 255, np.array((206, 188, 150), np.float32) / 255
    c = np.where(ring[..., None] == 0, red, pale) * (base[0].mean(2, keepdims=True) / base[0].mean())
    put("target", np.clip(c, 0, 1).astype(np.float32), base[1], base[2])

    glow = np.zeros_like(color)
    x, y, w, h, _ = REGIONS["ember"]
    glow[y:y + h, x:x + w] = color[y:y + h, x:x + w]
    for kind, v in (("color", color), ("normal", normal), ("orm", orm), ("glow", glow)):
        Image.fromarray((np.clip(v, 0, 1) * 255 + .5).astype(np.uint8)).save(f"{out}/humans_{kind}.png", compress_level=3)
    x, y, w, h, _ = REGIONS["cloth"]
    lin = ((color[y:y + h, x:x + w] + .055) / 1.055) ** 2.4
    print("TEXTURES cloth: usual brightness", round(float((lin @ (.3, .59, .11)).mean()), 4), "colour", lin.mean((0, 1)).round(3).tolist())


if __name__ == "__main__":
    main()
