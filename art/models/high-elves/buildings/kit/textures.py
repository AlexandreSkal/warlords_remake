"""The one picture set of every High Elf building (T704): colour, normal (GL), ORM and glow, 4096 px. Photographs of Poly Haven (CC0) in the colours of the approved drawings, and what is painted here.

    python3 textures.py <folder of the photographs> <out dir>

As the one of the Humans (`art/models/humans/buildings/textures.py`): a building is made of pieces cut from these materials.
REGIONS: x, y, width, height in pixels; metres of the tile, or None for a drawing used once as a whole."""
import math
import sys

import numpy as np

PREFIX, PICTURES = "elves", "HighElfBuildings"
PLAIN = 1600
DYE = {"kind": 7, "worn": .069, "share": .50, "pure": .62}
SIZE, PAD = 4096, 12
REGIONS = {
    "rubble": (0, 0, 1024, 1024, 3.3), "ashlar": (1024, 0, 1024, 1024, 4.4), "foot": (2048, 0, 1024, 1024, 3.3), "marble": (3072, 0, 1024, 1024, 4.0),
    "shingle": (0, 1024, 1536, 1536, 5.0), "gold": (1536, 1024, 1024, 1024, 3.6), "pave": (2560, 1024, 1024, 1024, 4.0), "blue": (3584, 1024, 512, 1024, 2.0),
    "bark": (0, 2560, 1024, 1024, 4.0), "ground": (1024, 2560, 1024, 1024, 5.0), "door": (2048, 2048, 512, 1024, None), "archdoor": (2560, 2048, 512, 1024, None),
    "target": (3072, 2048, 512, 512, None), "rune": (3584, 2048, 512, 512, None), "leaf": (3072, 2560, 512, 512, None), "leafdark": (3584, 2560, 512, 512, None),
    "planks": (2048, 3072, 512, 512, 2.0), "timber": (2560, 3072, 512, 512, 2.0), "fresh": (3072, 3072, 512, 512, 2.0), "water": (3584, 3072, 512, 512, 4.0),
    "green": (0, 3584, 512, 512, 2.0), "hay": (512, 3584, 256, 512, 1.0), "iron": (768, 3584, 256, 512, 1.0), "linen": (1024, 3584, 512, 512, 1.6),
    "pearl": (1536, 3584, 256, 256, 1.0), "void": (1536, 3840, 256, 256, 1.0), "line": (1792, 3840, 256, 256, 1.0), "menhir": (2048, 3584, 512, 512, 2.4),
    "leafmass": (1792, 3584, 256, 256, 1.6), "scale": (2560, 3584, 512, 512, 1.0), "window": (3072, 3584, 512, 512, None), "bluestone": (3584, 3584, 512, 512, None),
}
TEAM = ("blue", "rune", "bluestone")
RUNS_ON = ("bark",)
GREY = np.array((.3, .59, .11), np.float32)


def main():
    from PIL import Image, ImageDraw, ImageFilter
    src, out = sys.argv[1:3]
    color, normal, orm = (np.zeros((SIZE, SIZE, 3), np.float32) for _ in range(3))
    normal[:], orm[:] = (.5, .5, 1), (1, .9, 0)

    def clouds(w, h, cells, seed):
        """Soft noise that tiles, 0 to 1. A cell may be (rows, columns)."""
        g, total = np.random.default_rng(seed), np.zeros((h, w), np.float32)
        for k, c in enumerate(cells):
            im = Image.fromarray(np.tile(g.random(c if isinstance(c, tuple) else (c, c), np.float32), (3, 3))).resize((w * 3, h * 3), Image.BICUBIC)
            total += np.asarray(im)[h:2 * h, w:2 * w] * .5 ** k
        return (total - total.min()) / np.ptp(total)

    def mix(a, b, m):
        return a + (np.asarray(b, np.float32) - a) * np.asarray(m, np.float32)[..., None]

    def rgb(*v):
        return np.array(v, np.float32) / 255

    def bumps(height, strength):
        dx, dy = ((np.roll(height, -1, k) - np.roll(height, 1, k)) * strength for k in (1, 0))
        n = np.stack([-dx, dy, np.ones_like(dx)], 2)
        return n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5

    def soft(a, r):
        """Blurred, over the edges of a tile."""
        fy, fx = np.fft.fftfreq(a.shape[0])[:, None], np.fft.rfftfreq(a.shape[1])[None]
        return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * (math.pi * r) ** 2 * (fx * fx + fy * fy)), a.shape).astype(np.float32)

    def inner(name):
        return REGIONS[name][2] - 2 * PAD, REGIONS[name][3] - 2 * PAD

    def put(name, c, n=None, rough=.85, metal=0.0, ao=1.0):
        x, y, w, h, tile = REGIONS[name]
        n = np.broadcast_to(np.array((.5, .5, 1), np.float32), c.shape) if n is None else n
        o = np.stack([np.broadcast_to(np.asarray(v, np.float32), c.shape[:2]) for v in (ao, rough, metal)], 2)
        for sheet, v in ((color, c), (normal, n), (orm, o)):
            sheet[y:y + h, x:x + w] = np.pad(np.clip(v, 0, 1), ((PAD, PAD), (PAD, PAD), (0, 0)), "wrap" if tile else "edge")

    def photo(source, size, tone, keep=.3, contrast=1.0, turn=False, relief=1.0):
        """colour, normal, roughness, ao of a photograph with its mean colour drawn to `tone`."""
        def load(kind):
            s = size[::-1] if turn else size
            a = np.asarray(Image.open(f"{src}/{source}_{kind}.jpg").convert("RGB").resize(s, Image.LANCZOS), np.float32) / 255
            return np.rot90(a).copy() if turn else a
        c, n, r, a = (load(k) for k in ("diff", "nor_gl", "rough", "ao"))
        if turn:
            n[..., 0], n[..., 1] = 1 - n[..., 1].copy(), n[..., 0].copy()
        light = c @ GREY
        light = np.clip((light / light.mean() - 1) * contrast + 1, 0, 2.6)[..., None]
        want = rgb(*tone)
        own = c / np.maximum(c.mean((0, 1)), .01) * want
        n = n * 2 - 1
        n[..., :2] *= relief
        n /= np.linalg.norm(n, axis=2, keepdims=True)
        return np.clip(want * light * (1 - keep) + own * keep, 0, 1), n * .5 + .5, r[..., 0], a[..., 0]

    def aged(c, seed, much=.55, brown=(104, 82, 58)):
        """Brown that has run down the stone, and pale places."""
        h, w = c.shape[:2]
        run, spots = clouds(w, h, ((3, 23), (5, 61), (9, 120)), seed), clouds(w, h, (5, 13, 37, 90), seed + 1)
        m = np.clip((run * .5 + spots * .6 - .52) * 3.4, 0, 1) * much
        light = np.clip((c @ GREY) / max(float((c @ GREY).mean()), .01), .3, 1.5)[..., None]
        return mix(c * (.92 + .16 * clouds(w, h, (3, 8), seed + 2))[..., None], rgb(*brown) * light, m)

    # ---- stone
    w, h = inner("rubble")
    c, n, r, a = photo("white_sandstone_bricks_03", (w, h), (220, 192, 150), .22, 1.15, relief=1.5)
    walls = aged(c * (.45 + .55 * a)[..., None], 1, .45)
    put("rubble", walls, n, r, 0, a)
    up = np.linspace(1, 0, h, dtype=np.float32)[:, None]
    much = np.clip((clouds(w, h, (5, 13, 31, 71), 21) * .8 + .46 - up * 1.75) * 2.2, 0, 1)
    moss = mix(rgb(82, 72, 48)[None, None] * np.ones((h, w, 1), np.float32), rgb(84, 84, 42), np.clip((clouds(w, h, (9, 27, 60), 22) - .52) * 3, 0, 1))
    put("foot", mix(walls, moss * np.clip((c @ GREY) / (c @ GREY).mean(), .35, 1.5)[..., None], much * .72), n, r, 0, a)
    w, h = inner("ashlar")
    c, n, r, a = photo("sandstone_blocks_05", (w, h), (212, 192, 160), .15, .85, relief=1.1)
    put("ashlar", aged(c * (.5 + .5 * a)[..., None], 3, .42), n, r, 0, a)
    w, h = inner("pave")
    c, n, r, a = photo("grey_stone_path", (w, h), (196, 178, 148), .1, .9)
    put("pave", aged(c, 5, .45), n, r, 0, a)

    def slab(w, h, seed, tone, rows=4, much=.6):
        """Pale stone in large dressed blocks with worn edges."""
        g, y, x = np.random.default_rng(seed), *np.mgrid[0:h, 0:w].astype(np.float32)
        gap = np.full((h, w), 99, np.float32)
        shade, wob = np.ones((h, w), np.float32), (clouds(w, h, (9, 31), seed + 7) - .5) * 9
        for k in range(rows):
            a, b = h * k / rows, h * (k + 1) / rows
            here = (y >= a) & (y < b)
            gap = np.where(here, np.minimum(y - a, b - y), gap)
            cuts = np.sort((np.arange(3) + g.uniform(.05, .6) + g.uniform(-.12, .12, 3)) / 3 * w)
            near = np.min([np.abs((x - q + w / 2) % w - w / 2) for q in cuts], 0)
            gap = np.where(here, np.minimum(gap, near), gap)
            part = np.searchsorted(cuts, x[0]) % 3
            shade = np.where(here, g.uniform(.90, 1.08, 3)[part][None], shade)
        joint = np.clip(1 - (gap + wob * .35) / 4.5, 0, 1)
        fine = clouds(w, h, (17, 43, 101, 211), seed + 8)
        height = fine * .5 - soft(joint, 2) * 2.2 + clouds(w, h, (5, 11), seed + 9) * .8
        c = rgb(*tone)[None, None] * (shade * (.80 + .38 * fine))[..., None]
        c = aged(c, seed, much)
        c = mix(c, rgb(66, 54, 40), joint * .75)
        crack = np.abs(clouds(w, h, (6, 13, 29, 61), seed + 11) - .5)
        c = mix(c, rgb(92, 72, 52), np.clip(1 - crack * 110, 0, 1) * .38)
        return c, bumps(height, 5), 1 - .5 * joint
    c, n, a = slab(*inner("marble"), 31, (226, 201, 160))
    put("marble", c, n, .72, 0, a)

    # ---- roof: rows of wooden shingles, each its own board
    w, h = inner("shingle")
    boards, _, _, _ = photo("weathered_brown_planks", (1536, 1536), (152, 84, 48), .35, 1.5, turn=True)
    g = np.random.default_rng(5)
    c, height, ao = np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32), np.ones((h, w), np.float32)
    rows = 12
    tones = [rgb(166, 98, 56), rgb(146, 82, 48), rgb(128, 74, 48), rgb(156, 104, 68), rgb(114, 76, 54), rgb(172, 110, 66)]
    for k in range(rows):
        y0, y1 = round(h * k / rows), round(h * (k + 1) / rows)
        cuts = np.cumsum(g.uniform(.6, 1.4, 17))
        cuts = np.round((cuts - cuts[0]) / (cuts[-1] - cuts[0]) * w).astype(int)
        off = int(g.integers(w))
        for a, b in zip(cuts, cuts[1:]):
            long = y1 - y0 - int(g.integers(0, 14))                              # its lower end, a little uneven
            sx, sy = int(g.integers(1536 - (b - a))), int(g.integers(1536 - (y1 - y0)))
            wood = boards[sy:sy + y1 - y0, sx:sx + b - a]
            wood = wood / wood.mean((0, 1)) * tones[g.integers(len(tones))] * g.uniform(.78, 1.15)
            cols = (np.arange(a, b) + off) % w
            yy = np.linspace(0, 1, y1 - y0)[:, None]                             # 0 above, under the row over it
            edge = np.minimum(np.arange(b - a), b - a - 1 - np.arange(b - a))[None]
            low = np.arange(y1 - y0)[:, None] >= long
            shade = np.clip(.42 + yy * 2.6, 0, 1) * np.clip(.35 + edge / 5, 0, 1)
            c[y0:y1, cols] = np.where(low[..., None], .10, wood * (.55 + .45 * shade)[..., None])
            height[y0:y1, cols] = np.where(low, 0, .35 + yy * 1.0 + g.uniform(0, .3) - .6 * np.clip(1 - edge / 4, 0, 1)) + wood.mean(2) * .5
            ao[y0:y1, cols] = np.where(low, .35, .45 + .55 * shade)
    grey = clouds(w, h, (4, 11, 29, 60), 44)
    c = mix(c, (c @ GREY)[..., None] * rgb(255, 236, 214) * 1.05, np.clip((grey - .56) * 3, 0, 1) * .55)
    put("shingle", c * (.86 + .28 * clouds(w, h, (3, 7), 45))[..., None], bumps(height, 7), .86, 0, ao)

    # ---- metal, paint, water
    def metal(name, seed, scale=1):
        w, h = inner(name)
        a, b, fine = clouds(w, h, (4, 9, 21), seed), clouds(w, h, (7, 19, 47, 99), seed + 1), clouds(w, h, (60, 140, 260), seed + 2)
        worn = np.clip((b - .665) * 7, 0, 1)
        c = mix(rgb(204, 146, 50)[None, None] * (.60 + .54 * a + .14 * fine)[..., None], rgb(66, 48, 32), worn * .80)
        c = mix(c, rgb(255, 214, 120), np.clip((a * .6 + fine * .5 - .72) * 5, 0, 1) * .45)
        return c, a, b, fine, worn
    c, a, b, fine, worn = metal("gold", 51)
    put("gold", c, bumps(b * 1.3 + fine * .25 - worn * .5, 4), .30 + .38 * worn + .16 * a, .72 - .5 * worn)
    w, h = inner("scale")                                                        # the skin of the snakes: small scales in gold
    c, a, b, fine, worn = metal("scale", 61)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    n = 12
    best = np.zeros((h, w), np.float32)
    for shift in (0, .5):
        u, v = (x / w * n + shift) % 1 - .5, (y / h * n + shift) % 1 - .5
        best = np.maximum(best, np.clip(1 - (np.hypot(u, v) / .52) ** 2, 0, 1))
    put("scale", c * (.35 + .75 * best)[..., None], bumps(best, 8), .36, .62, .4 + .6 * best)

    def painted(w, h, seed, base, worn_to=.77):
        """The blue of the side on stone, flaked at places."""
        a, b, fine = clouds(w, h, (4, 11), seed), clouds(w, h, (6, 17, 43, 97), seed + 1), clouds(w, h, (50, 120, 240), seed + 2)
        c = rgb(30, 70, 150)[None, None] * (.74 + .32 * a + .20 * fine)[..., None]
        off = np.clip((b - worn_to) * 9, 0, 1)
        return mix(c, base, off * .9), bumps(b * .8 + fine * .3 - off, 3)
    w, h = inner("blue")
    stone, n, _ = slab(w, h, 71, (190, 176, 154), 2)
    c, m = painted(w, h, 72, stone)
    put("blue", c, m, .74)
    w, h = inner("water")
    a, b = clouds(w, h, (3, 7, 15), 81), clouds(w, h, (5, 13, 29), 82)
    put("water", mix(rgb(22, 74, 76)[None, None] * (.6 + .7 * a)[..., None], rgb(112, 184, 172), np.clip((b - .56) * 3.2, 0, 1) * .75), bumps(b, 3), .10)
    w, h = inner("pearl")
    put("pearl", mix(rgb(142, 186, 222)[None, None] * np.ones((h, w, 1), np.float32), rgb(224, 240, 250), clouds(w, h, (3, 6), 91)), None, .16)
    w, h = inner("void")
    put("void", np.full((h, w, 3), .022, np.float32))
    w, h = inner("iron")
    a, b = clouds(w, h, (5, 13, 31), 95), clouds(w, h, (9, 31, 77), 96)
    put("iron", mix(rgb(74, 66, 58)[None, None] * (.7 + .5 * a)[..., None], rgb(98, 60, 38), np.clip((b - .5) * 3, 0, 1) * .5), bumps(b, 2), .6, .45)
    w, h = inner("green")                                                        # the dark inlay of the Healer, veined
    a, vein = clouds(w, h, (4, 9, 23), 101), np.abs(clouds(w, h, (5, 11, 27), 102) - .5)
    put("green", mix(rgb(70, 84, 66)[None, None] * (.55 + .7 * a)[..., None], rgb(150, 156, 128), np.clip(1 - vein * 34, 0, 1) * .5), bumps(a, 2), .45)
    w, h = inner("line")
    put("line", rgb(178, 168, 150)[None, None] * (.7 + .5 * clouds(w, h, (6, 21, 50), 105))[..., None])

    # ---- wood, bark, leaves, ground, cloth
    for name, tone, keep in (("planks", (84, 58, 40), .3), ("timber", (106, 80, 58), .2), ("fresh", (158, 120, 80), .1)):
        c, n, r, a = photo("weathered_brown_planks" if name == "planks" else "rough_wood", inner(name), tone, keep, 1.3 if name == "planks" else .8, turn=name != "planks", relief=1.2)
        put(name, c, n, r, 0, a)
    w, h = inner("bark")
    c = np.asarray(Image.open(f"{src}/bark_brown_02_diff_2k.jpg").convert("RGB").resize((w, h), Image.LANCZOS), np.float32) / 255
    d = np.asarray(Image.open(f"{src}/bark_brown_02_disp_2k.jpg").convert("L").resize((w, h), Image.LANCZOS), np.float32) / 255
    light = c @ GREY
    light = light / soft(light, 60)
    c = rgb(166, 148, 118)[None, None] * np.clip((light - 1) * 1.25 + 1, .25, 1.7)[..., None]
    c = mix(c, rgb(104, 100, 52) * np.clip(light, .4, 1.5)[..., None], np.clip((clouds(w, h, (4, 9, 23), 111) - .60) * 4, 0, 1) * .6)
    put("bark", c, bumps(d, 12), .9, 0, np.clip(.4 + light * .6, 0, 1))
    for name, tone, seed in (("leaf", (228, 166, 24), 121), ("leafdark", (194, 126, 16), 122)):      # a blade: its middle rib runs up
        w, h = inner(name)
        y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        u, v = np.abs(x / w - .5) * 2, 1 - y / h
        rib = np.clip(1 - u * 16, 0, 1) + .55 * np.clip(1 - np.abs((v * 7 - u * 2.2) % 1 - .5) * 14, 0, 1)
        c = rgb(*tone)[None, None] * (.72 + .34 * v + .26 * clouds(w, h, (4, 11, 27), seed))[..., None]
        put(name, mix(c, rgb(246, 190, 60), rib * .4), bumps(rib, 2), .9)
    w, h = inner("leafmass")                                                     # the leaves deep in the crown: blades without number, dark between them
    g, y, x = np.random.default_rng(125), *np.mgrid[0:h, 0:w].astype(np.float32)
    c, deep = np.ones((h, w, 3), np.float32) * rgb(58, 36, 12), np.zeros((h, w), np.float32)
    for k in range(150):
        t, high = g.uniform(0, math.tau), .25 + .75 * k / 150
        dx, dy = ((q - g.uniform(0, size) + size / 2) % size - size / 2 for q, size in ((x, w), (y, h)))
        u, v = dx * math.cos(t) + dy * math.sin(t), -dx * math.sin(t) + dy * math.cos(t)
        blade = np.abs(v) < 8.5 * np.clip(1 - (u / 24) ** 2, 0, 1)
        c[blade], deep[blade] = rgb(206, 138, 26) * high * g.uniform(.8, 1.1), high
    put("leafmass", c, bumps(deep, 4), .75, 0, .4 + .6 * deep)
    c, n, r, a = photo("brown_mud", inner("ground"), (128, 98, 70), .2, 1.1)
    put("ground", mix(c, rgb(98, 92, 50), np.clip((clouds(*inner("ground"), (5, 13, 31, 80), 131) - .66) * 5, 0, 1) * .5), n, r, 0, a)
    w, h = inner("menhir")
    a, b = clouds(w, h, (5, 11, 29, 71), 141), clouds(w, h, (7, 19, 45), 142)
    raw = mix(rgb(128, 104, 82)[None, None] * (.6 + .7 * a)[..., None], rgb(88, 90, 48), np.clip((b - .62) * 4, 0, 1) * .55)
    put("menhir", raw, bumps(a, 7), .9)
    c, m = painted(*inner("bluestone"), 143, raw, .70)                           # a painted band on such a stone: ragged above and below
    v = np.linspace(1, 0, h, dtype=np.float32)[:, None] + (clouds(w, h, (3, 17), 144) - .5) * .16
    put("bluestone", mix(raw, c, np.clip((v - .16) * 30, 0, 1) * np.clip((.84 - v) * 30, 0, 1)), m, .8)
    w, h = inner("linen")
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    weave = .5 + .25 * np.sin(x / w * 2 * math.pi * 60) + .25 * np.sin(y / h * 2 * math.pi * 60)
    put("linen", rgb(142, 136, 126)[None, None] * (.55 + .35 * weave + .4 * clouds(w, h, (4, 11, 31), 151))[..., None], bumps(weave, 2), .95)
    w, h = inner("hay")
    put("hay", rgb(182, 142, 82)[None, None] * (.45 + .9 * clouds(w, h, ((3, 41), (5, 90)), 155))[..., None], None, .95)

    # ---- drawings used once
    def crop(name, size):
        x, y, w, h, _ = REGIONS[name]
        return tuple(np.tile(s[y + PAD:y + h - PAD, x + PAD:x + w - PAD], (3, 3, 1))[:size[1], :size[0]] for s in (color, normal, orm))

    def page(name):
        im = Image.new("L", inner(name), 0)
        return (*inner(name), im, ImageDraw.Draw(im))

    def raised(base, over, mask, name, strong=9):
        """`over` laid on `base` where the mask is, with a dark seam and edges."""
        m = np.asarray(mask, np.float32) / 255
        wide = np.asarray(mask.filter(ImageFilter.GaussianBlur(7)), np.float32) / 255
        near = np.asarray(mask.filter(ImageFilter.GaussianBlur(2)), np.float32) / 255
        c = mix(base[0] * (1 - .65 * np.clip(wide - m, 0, 1))[..., None], over[0], m)
        n = (mix(base[1], over[1], m) + bumps(near, strong) - (.5, .5, 1)) * 2 - 1
        n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), .01)
        o = mix(base[2], over[2], m)
        put(name, c, (n * .5 + .5).astype(np.float32), o[..., 1], o[..., 2], o[..., 0])

    def boards(name, count, seed):
        """Upright dark boards."""
        w, h = inner(name)
        c, n, r, a = photo("weathered_brown_planks", (w, h), (78, 52, 34), .3, 1.4, turn=True)
        g, x = np.random.default_rng(seed), np.arange(w)
        k = x * count // w
        c = c * g.uniform(.75, 1.25, count + 1)[k][None, :, None]
        gap = np.abs((x * count / w) % 1 - .5) > .47
        c[:, gap] *= .22
        return c, n, np.stack([a, r, np.zeros_like(r)], 2)
    for name, two in (("archdoor", True), ("door", False)):                      # archdoor: two leaves with hinges and rings; door: one with three bands
        w, h, im, d = page(name)
        base = boards(name, 8 if two else 5, 7)
        if two:
            for y in (.34, .80):
                for s in (0, 1):
                    q = lambda t: t * w if s == 0 else w - t * w  # noqa: E731
                    d.polygon([(q(.02), h * y - 17), (q(.24), h * y - 13), (q(.36), h * y - 30), (q(.33), h * y), (q(.36), h * y + 30), (q(.24), h * y + 13), (q(.02), h * y + 17)], fill=255)
            d.rectangle((w / 2 - 10, 0, w / 2 + 10, h), fill=255)
            for x in (.38, .62):
                d.ellipse((w * x - 30, h * .60 - 44, w * x + 30, h * .60 + 16), outline=255, width=9)
                d.ellipse((w * x - 13, h * .60 - 54, w * x + 13, h * .60 - 28), fill=255)
        else:
            for y in (.36, .60, .84):
                d.rectangle((0, h * y - 26, w, h * y + 26), fill=255)
            d.ellipse((w * .74 - 26, h * .70 - 34, w * .74 + 26, h * .70 + 18), outline=255, width=9)
        raised(base, crop("gold", (w, h)), im, name)
    w, h, im, d = page("window")                                                 # a dark opening behind bars, in a frame of wood
    d.rectangle((0, 0, w, h), outline=255, width=64)
    for x in (.40, .60):
        d.rectangle((w * x - 7, 0, w * x + 7, h), fill=255)
    d.rectangle((0, h * .55 - 7, w, h * .55 + 7), fill=255)
    dark = tuple(np.broadcast_to(np.array(v, np.float32), (h, w, 3)).copy() for v in ((.03, .028, .025), (.5, .5, 1), (1, .8, 0)))
    raised(dark, crop("timber", (w, h)), im, "window")
    w, h, im, d = page("rune")                                                   # the crescent and dragon sign the elves paint on their walls
    d.pieslice((w * .10, h * .10, w * .90, h * .90), 60, 390, fill=255)
    d.ellipse((w * .34, h * .22, w * .92, h * .80), fill=0)
    d.polygon([(w * .52, h * .30), (w * .66, h * .44), (w * .86, h * .40), (w * .70, h * .56), (w * .74, h * .78), (w * .58, h * .62), (w * .42, h * .70), (w * .52, h * .52)], fill=255)
    m = np.asarray(im.filter(ImageFilter.GaussianBlur(2)), np.float32) / 255 * np.clip((.86 - clouds(w, h, (6, 17, 43, 90), 161)) * 7, 0, 1)
    base = crop("marble", (w, h))
    put("rune", mix(base[0], rgb(30, 78, 184), m * .95), base[1], .8)
    w, h = inner("target")
    y, x = np.mgrid[0:h, 0:w]
    r = np.hypot(x - w / 2, y - h / 2) / (w / 2)
    ring = np.select([r < .16, r < .34, r < .66], [1, 0, 1], 0)[..., None]
    thread = .75 + .25 * np.sin(r * 2 * math.pi * 17)
    c = np.where(ring == 1, rgb(122, 36, 28), rgb(188, 168, 130)) * (thread * (.72 + .5 * clouds(w, h, (6, 21, 55), 171)))[..., None]
    put("target", np.where((r > .97)[..., None], rgb(70, 48, 32), c), bumps(thread.astype(np.float32), 3), .95)

    for kind, v in (("color", color), ("normal", normal), ("orm", orm), ("glow", np.zeros_like(color))):
        Image.fromarray((np.clip(v, 0, 1) * 255 + .5).astype(np.uint8)).save(f"{out}/{PREFIX}_{kind}.png", compress_level=2)
    x, y, w, h, _ = REGIONS["blue"]
    v = color[y:y + h, x:x + w]
    blue = v[..., 2] > v[..., 0] * 1.8
    lin = ((v[blue] + .055) / 1.055) ** 2.4
    print("TEXTURES blue: usual brightness", round(float((lin @ (.2126, .7152, .0722)).mean()), 4), "share", (lin[:, 2] / lin.sum(1)).mean().round(3), "of others at most", round(float(np.percentile(v[~blue][:, 2] / np.maximum(v[~blue].sum(1), .01), 99)), 3))


if __name__ == "__main__":
    main()
