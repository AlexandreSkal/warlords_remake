"""The one picture set of every building of the Orcs (T667): colour, normal (GL), ORM and glow, 4096 px.

    python3 textures.py <folder with <name>.png or <name>/tile.png> <out dir>

A building is made of pieces cut from these materials, so nothing is baked: `kit.py` puts each face on its place here. The materials and
drawings were made after the approved sheets of the Orchold (prompts.md); height, relief and gloss are read from them here.
REGIONS: x, y, width, height in pixels; metres of the tile, or None for a drawing used once as a whole."""
import math
import sys

import numpy as np

PREFIX, PICTURES = "orcs", "OrcBuildings"
PLAIN = 2048
DYE = {"kind": 7, "worn": .066, "share": .46, "pure": .60}  # told by main(): usual brightness of the blue on the shields
SIZE, PAD = 4096, 12
REGIONS = {
    "hide": (0, 0, 1024, 1024, 9.0), "brick": (1024, 0, 1024, 1024, 4.2), "straw": (2048, 0, 1024, 1024, 6.0), "mound": (3072, 0, 1024, 1024, 5.0),
    "log": (0, 1024, 1024, 1024, 3.0), "plank": (1024, 1024, 1024, 1024, 5.0), "stone": (2048, 1024, 1024, 1024, 4.0), "mudwall": (3072, 1024, 1024, 640, 6.0),
    "earth": (3072, 1664, 512, 384, 6.0), "mud": (3584, 1664, 256, 384, 3.0), "oldiron": (3840, 1664, 256, 384, 2.0),   # the wall, clay and iron of the Prison (T687)
    "shield": (0, 2048, 512, 512, None), "logend": (512, 2048, 512, 512, None), "rope": (1024, 2048, 512, 512, .72), "iron": (1536, 2048, 512, 512, 2.0),
    "archdoor": (2048, 2048, 512, 512, None), "plankdoor": (2560, 2048, 512, 512, None), "mudfold": (2048, 2560, 1024, 512, 6.5),   # the wall of the Hovel took half the room of the two doors (T689)
    "horn": (3072, 2048, 512, 1024, None), "skull": (0, 2560, 512, 512, None), "redwall": (0, 3072, 512, 512, 3.6), "burntskull": (512, 2560, 512, 512, None), "ogreskull": (512, 3072, 512, 512, None),   # the skull of the Totem (T691) took half the room of the burnt one, the wall of the Orc Tower (T690) that of the other
    "thatch": (3584, 2048, 256, 256, 1.5), "ember": (3712, 2432, 128, 64, 1.0), "brew": (3584, 2304, 256, 128, None), "slime": (3584, 2432, 128, 128, .8), "void": (3584, 2560, 256, 256, 1.0),
    "paint": (3712, 2496, 128, 64, 1.0), "cloth": (3840, 2304, 256, 256, 2.0), "coal": (3840, 2560, 256, 256, 1.0), "bone": (1024, 2560, 512, 512, 1.5),
    "blue": (1536, 2560, 512, 512, 2.0), "cut": (1024, 3072, 512, 512, 2.0), "clay": (1536, 3072, 512, 512, 3.0),
    "darklog": (2048, 3072, 512, 512, 3.0), "redrope": (2560, 3072, 512, 512, .72), "daub": (2048, 3584, 1024, 512, 4.2), "pole": (3072, 3072, 512, 512, 3.0), "board": (0, 3584, 1024, 512, 3.0),
    "terrace": (1024, 3584, 512, 512, 4.0), "bluewall": (1536, 3584, 512, 256, 3.6), "footwall": (1536, 3840, 512, 256, 3.6), "greylog": (3584, 2816, 512, 256, 2.4),
    "wornlog": (3584, 3072, 512, 512, 3.0), "oxskull": (3072, 3584, 512, 512, None), "oldshield1": (3584, 3584, 256, 256, None), "oldshield2": (3840, 3584, 256, 256, None),
    "paletip": (3584, 3840, 512, 256, None), "brownrope": (3840, 2048, 256, 256, .72),
}
TEAM = ("shield", "blue", "paint", "cloth", "bluewall")
TIP_UP = True     # the top row of a picture is v = 1
RUNS_ON = ("hide", "mudfold")      # one skin over many faces: never moved on the picture, only cut
# the names the shared work of the Humans asks for (scaffold, crane, stock)
ALIAS = {"timber": "darklog", "fresh": "pole", "hay": "rope", "marble": "stone", "shingle": "straw", "rubble": "mound", "dark": "darklog", "rust": "clay"}
REGIONS.update({k: REGIONS[v] for k, v in ALIAS.items()})


def main():
    from pathlib import Path
    from PIL import Image, ImageFilter
    src, out = map(Path, sys.argv[1:3])
    out.mkdir(parents=True, exist_ok=True)
    rnd = np.random.default_rng(7)

    def load(name, size, crop=None):
        f = src / name / "tile.png"
        im = Image.open(f if f.exists() else src / f"{name}.png").convert("RGB")
        if crop:
            im = im.crop([int(v * im.width) for v in crop])
        return np.asarray(im.resize(size, Image.LANCZOS), np.float32) / 255

    def blur(a, r):
        """Blur that tiles."""
        h, w = a.shape[:2]
        p = int(r * 3) + 1
        b = np.pad(a, ((p, p), (p, p)) + ((0, 0),) * (a.ndim - 2), "wrap")
        def one(c):
            return np.asarray(Image.fromarray(c.astype(np.float32)).filter(ImageFilter.GaussianBlur(r)) if False else gauss(c, r))
        b = one(b) if b.ndim == 2 else np.stack([one(b[..., i]) for i in range(b.shape[2])], 2)
        return b[p:p + h, p:p + w]

    def gauss(c, r):
        k = np.exp(-.5 * (np.arange(-int(r * 3), int(r * 3) + 1) / r) ** 2)
        k = (k / k.sum()).astype(np.float32)
        f = np.fft.rfft
        n0, n1 = c.shape
        def along(x):
            m = x.shape[1]
            K = f(np.roll(np.pad(k, (0, m - len(k))), -(len(k) // 2)))
            return np.fft.irfft(f(x, axis=1) * K, m, axis=1).astype(np.float32)
        return along(along(c).T).T

    def seamless(a, border=.10):
        """The two ends of the tile grow into each other."""
        for axis in (0, 1):
            n = a.shape[axis]
            b = int(n * border)
            t = np.linspace(0, 1, b, dtype=np.float32)
            t = (t * t * (3 - 2 * t)).reshape((b, 1, 1) if axis == 0 else (1, b, 1))
            head = np.take(a, range(b), axis)
            tail = np.take(a, range(n - b, n), axis)
            mixed = tail * (1 - t) + head * t   # what follows the cut edge
            body = np.take(a, range(b, n - b), axis)
            a = np.concatenate([body, mixed], axis)
        return a

    def even(a, r=140, keep=.35):
        """Large bright and dark clouds out, so that the tile does not show."""
        low = blur(a, r)
        mean = a.mean((0, 1), keepdims=True)
        return np.clip(a * (mean / np.maximum(low, .02)) ** (1 - keep), 0, 1)

    def bumps(h, strength):
        dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength
        dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
        n = np.stack([-dx, dy, np.ones_like(dx)], 2)
        return n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5

    color, normal, orm, glow = (np.zeros((SIZE, SIZE, 3), np.float32) for _ in range(4))
    normal[:] = (.5, .5, 1)
    orm[:] = (1, .9, 0)

    def inner(name):
        return REGIONS[name][2] - 2 * PAD, REGIONS[name][3] - 2 * PAD

    def put(name, c, relief=6.0, rough=.88, metal=0.0, deep=.55):
        """relief: strength of the normals read from the light of the picture; deep: how dark its hollows get."""
        x, y, w, h, tile = REGIONS[name]
        light = c @ np.array((.3, .59, .11), np.float32)
        height = .6 * light + .4 * blur(light, 3)
        big = blur(light, 9)
        hollow = np.clip((big - light) * 3.2, 0, 1)
        n = bumps(height, relief)
        o = np.stack([1 - deep * hollow, np.clip(rough + .25 * hollow - .10 * (light - light.mean()), .2, 1), np.broadcast_to(np.float32(metal), light.shape)], 2)
        how = "wrap" if tile else "edge"
        for sheet, v in ((color, c), (normal, n), (orm, o)):
            sheet[y:y + h, x:x + w] = np.pad(np.clip(v, 0, 1), ((PAD, PAD), (PAD, PAD), (0, 0)), how)

    def toned(a, rgb, keep=.6):
        """Its mean colour drawn to rgb (0 to 255)."""
        m, want = a.mean((0, 1)), np.array(rgb, np.float32) / 255
        return np.clip(a * (keep + (1 - keep) * want / np.maximum(m, .01)), 0, 1)

    def clouds(w, h, cells, seed):
        g, total = np.random.default_rng(seed), np.zeros((h, w), np.float32)
        for k, c in enumerate(cells):
            im = Image.fromarray(np.tile(g.random(c if isinstance(c, tuple) else (c, c), np.float32), (3, 3))).resize((w * 3, h * 3), Image.BICUBIC)
            total += np.asarray(im)[h:2 * h, w:2 * w] * .5 ** k
        return (total - total.min()) / np.ptp(total)

    def tile(name, source=None, tone=None, keep=.0, gain=1.0, flat=.35, crop=None, turn=False, sooty=0, worn=0, **k):
        """worn: how pale the long streaks get where the bark is gone; sooty: how black its scattered dark patches get; turn: a quarter, so that the grain runs along u, as `along` in the kit wants it for boards."""
        w, h = inner(name)
        a = load(source or name, (int(w * 1 / .9) // 2 * 2, int(h * 1 / .9) // 2 * 2), crop)
        a = np.rot90(load(source or name, a.shape[:2], crop)).copy() if turn else a
        a = even(a, keep=flat)
        a = seamless(a)
        a = np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((w, h), Image.LANCZOS), np.float32) / 255
        if tone:
            a = toned(a, tone, keep)
        if worn:
            c = clouds(w, h, ((3, 11), (7, 29), (15, 61)), 31)[..., None]
            grain = (a @ np.array((.3, .59, .11), np.float32))[..., None]
            pale = np.array((204, 186, 166), np.float32) / 255 * (grain / grain.mean()) ** .8
            a = a + (pale - a) * worn * np.clip((c - .56) * 7, 0, 1)
        if sooty:
            c = clouds(w, h, (3, 7, 17, 41), len(name) + 40)
            a = a * (1 - sooty * np.clip((c - .52) * 3.2, 0, 1))[..., None]
        put(name, a * gain, **k)

    tile("hide", flat=.6, relief=5, rough=.78, tone=(158, 92, 40), keep=.30, sooty=.55)
    tile("brick", relief=7, tone=(102, 55, 36), keep=.3)
    tile("straw", relief=7, tone=(164, 102, 46), keep=.5, flat=.5, sooty=.3)
    tile("mound", relief=8, tone=(98, 74, 60), keep=.45)
    tile("greylog", "log", relief=6, tone=(132, 120, 104), keep=.1)
    tile("log", relief=6, tone=(112, 74, 47), keep=.2)
    tile("darklog", "log", relief=6, tone=(104, 72, 48), keep=.2)
    tile("wornlog", "log", relief=7, tone=(122, 72, 42), keep=.2, worn=.62, sooty=.5)      # bark half gone (T686)
    tile("pole", "log", relief=5, tone=(160, 116, 72), keep=.2)
    tile("plank", turn=True, relief=8, tone=(112, 80, 54), keep=.4)
    tile("board", "log", turn=True, relief=6, tone=(122, 86, 56), keep=.35, crop=(0, 0, .5, 1))
    tile("stone", relief=8, tone=(128, 120, 110), keep=.4)
    tile("earth", relief=6, tone=(88, 72, 58), keep=.4)
    tile("clay", "earth", relief=7, tone=(120, 72, 46), keep=.1)
    tile("mudwall", relief=10, tone=(110, 58, 47), keep=.25, flat=.5, deep=.8)
    tile("mud", "earth", relief=6, tone=(108, 54, 44), keep=.1)
    tile("terrace", "plank", turn=True, relief=9, tone=(100, 86, 70), keep=.1, crop=(0, 0, .5, 1))
    tile("rope", relief=9, rough=.95, deep=.8)
    tile("redrope", "rope", relief=9, rough=.95, deep=.8, tone=(112, 44, 32), keep=.0)
    tile("brownrope", "rope", relief=7, rough=.95, deep=.8, tone=(104, 68, 40), keep=.0)
    # thin golden stalks that run down, for a roof seen from near (T688)
    w, h = inner("thatch")
    a = clouds(w, h, ((2, 29), (3, 61), (4, 117), (6, 232)), 33)
    a = np.clip((a - a.mean()) / a.std() * .24 + 1, .35, 1.7)[..., None] * (.86 + .28 * clouds(w, h, (3, 7), 34))[..., None]
    put("thatch", np.clip(np.array((178, 121, 52), np.float32) / 255 * a, 0, 1), relief=6, rough=.92)
    # the brick again, smeared with pale clay from the foot to half its height: goes over into the clean one above without a seam
    x, y, w, h, _ = REGIONS["brick"]
    a = color[y + PAD:y + h - PAD, x + PAD:x + w - PAD]
    light = (a @ np.array((.3, .59, .11), np.float32))[..., None]
    up = np.linspace(1, 0, len(a), dtype=np.float32)[:, None]
    much = np.interp(up, (0, .14, .30, .62, .85), (.60, .60, .57, .50, 0)).astype(np.float32)
    smear = np.clip((clouds(a.shape[1], len(a), (5, 11, 29, 67), 684) - (1 - much)) * 5, 0, 1)[..., None] * np.clip(light / light.mean() * 1.1, .25, 1)
    mud = np.array((128, 104, 84), np.float32) / 255 * np.clip(light / light.mean(), .45, 1.5) ** .7
    b = np.clip(a * (1 - smear * .85) + mud * smear * .85, 0, 1)
    put("daub", np.asarray(Image.fromarray((b * 255).astype(np.uint8)).resize(inner("daub"), Image.LANCZOS), np.float32) / 255, relief=7)
    tile("bone", "horn", relief=4, rough=.6, crop=(0, 0, 1, .6))
    tile("cut", "logend", relief=5, crop=(.25, .25, .75, .75), tone=(172, 128, 82), keep=.3)

    def drawing(name, crop=None, **k):
        put(name, load(name, inner(name), crop), **k)

    a = load("shield", inner("shield"))          # a worn blue: the wood under it comes through
    grey = (a @ np.array((.3, .59, .11), np.float32))[..., None] * np.array((1.02, 1.0, .94), np.float32)
    put("shield", a + (grey - a) * (.18 + .45 * clouds(*inner("shield"), (6, 17, 45), 12)[..., None] ** 2), relief=5, rough=.8)
    drawing("logend", relief=6)
    drawing("mudfold", relief=11, rough=.92, deep=.7)      # out of the approved sides of the Hovel: make_mudfold.py (T689)
    drawing("archdoor", (.25, 0, .75, 1), relief=6)
    drawing("plankdoor", (.25, 0, .75, 1), relief=7)
    drawing("horn", relief=4, rough=.5)
    drawing("oldshield1", relief=4, rough=.7)     # cut out of the approved views of the Goblin Tower (T686)
    drawing("oldshield2", relief=4, rough=.7)
    drawing("oxskull", relief=4, rough=.6)
    # the point of a post: bark cut away down to the white wood, chipped at its lower edge, with dark runs (T686)
    w, h = inner("paletip")
    grain = load("log", (w, h), (0, 0, 1, .5)) @ np.array((.3, .59, .11), np.float32)
    grain = np.clip(grain / grain.mean(), .5, 1.5)[..., None]
    up = np.linspace(1, 0, h, dtype=np.float32)[:, None] if TIP_UP else np.linspace(0, 1, h, dtype=np.float32)[:, None]
    chips = clouds(w, h, ((2, 9), (3, 23), (7, 47)), 51)
    runs = clouds(w, h, ((2, 17), (2, 41)), 52)
    bark = np.clip((chips * .55 - up + .02) * 14, 0, 1)[..., None]
    dark = (np.clip((runs - .56) * 6, 0, 1) * np.clip(1.15 - up * 1.3, 0, 1))[..., None] * .75
    pale = np.array((226, 214, 192), np.float32) / 255 * grain ** .6
    put("paletip", ((pale * (1 - dark) + np.array((52, 38, 30), np.float32) / 255 * dark) * (1 - bark) + np.array((116, 66, 38), np.float32) / 255 * grain * bark).astype(np.float32), relief=5, rough=.75)
    if (src / "skull.png").exists() or (src / "skull" / "tile.png").exists():
        drawing("skull", relief=5, rough=.65)
        drawing("burntskull", relief=5, rough=.65)

    if (src / "ogreskull.png").exists():
        drawing("ogreskull", relief=4, rough=.65)
        x, y, w, h, _ = REGIONS["ogreskull"]                 # only the embers in its eyes give light
        c = color[y:y + h, x:x + w]
        glow[y:y + h, x:x + w] = c * np.clip((c[..., 0] - 2.6 * c[..., 1] - .30) * 5, 0, .75)[..., None]
    w, h = inner("iron")
    a, b = clouds(w, h, (4, 9, 21), 1), clouds(w, h, (9, 31, 77), 2)
    rust = np.clip((b - .5) * 4, 0, 1)[..., None] * .5
    put("iron", np.array((74, 72, 72), np.float32) / 255 * (.7 + .5 * a)[..., None] * (1 - rust) + np.array((92, 56, 38), np.float32) / 255 * rust, relief=9, rough=.55, metal=.55)
    w, h = inner("oldiron")                      # robbed and rusty: the cages of the Prison (T687)
    a, b = clouds(w, h, (4, 9, 21), 1), clouds(w, h, (9, 31, 77), 2)
    rust, fresh = np.clip((b - .34) * 3.2, 0, 1)[..., None] * .82, np.clip((clouds(w, h, (7, 23, 61), 3) - .60) * 5, 0, 1)[..., None] * .7
    old = np.array((88, 82, 78), np.float32) * (1 - rust) + np.array((84, 54, 42), np.float32) * rust
    put("oldiron", (old * (1 - fresh) + np.array((122, 66, 40), np.float32) * fresh) / 255 * (.72 + .5 * a)[..., None], relief=9, rough=.72, metal=.35)
    w, h = inner("blue")
    grain = load("plank", (w, h)) @ np.array((.3, .59, .11), np.float32)
    paint = np.array((47, 95, 168), np.float32) / 255 * np.clip(grain / grain.mean(), .4, 1.6)[..., None] * .8
    worn = np.clip((clouds(w, h, (7, 19, 47, 97), 21) - .60) * 7, 0, 1)[..., None]      # rubbed off down to the wood, in patches
    put("blue", paint * (1 - worn) + np.array((92, 66, 46), np.float32) / 255 * np.clip(grain / grain.mean(), .4, 1.6)[..., None] * worn, relief=6)
    # the wall of the Orc Tower, cut from its approved view (T690): red clods, their dirty foot that goes over into the red
    # at its upper edge, and the same clods from 1.2 to 3.0 m under a worn coat of blue
    w, h = inner("redwall")
    a = load("clodwall", (int(w / .9) // 2 * 2, int(h / .9) // 2 * 2))
    column = np.polynomial.Polynomial.fit(np.arange(a.shape[1]), a.mean((0, 2)), 4)(np.arange(a.shape[1])).astype(np.float32)   # it was round: its sides are dark
    a = seamless(np.clip(a * (column.mean() / column)[None, :, None], 0, 1))
    a = even(np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((w, h), Image.LANCZOS), np.float32) / 255, 45, .25)
    light = a @ np.array((.3, .59, .11), np.float32)
    a = a * (np.minimum(light, light.mean() + .35 * np.maximum(light - light.mean(), 0)) / np.maximum(light, .02))[..., None]      # its shine
    put("redwall", toned(a, (120, 64, 46), .35), relief=6, deep=.45)
    x, y, w, h, _ = REGIONS["redwall"]
    red = color[y + PAD:y + h - PAD, x + PAD:x + w - PAD].copy()
    def part(name, lo, hi):
        """The red wall between two heights of its picture, as large as another picture, and its light."""
        w, h = inner(name)
        a = red[round((1 - hi) * len(red)):round((1 - lo) * len(red))]
        a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((w, h), Image.LANCZOS), np.float32) / 255
        light = a @ np.array((.3, .59, .11), np.float32)
        return a, (light / light.mean())[..., None], w, h
    a, light, w, h = part("footwall", 0, .5)
    up = np.linspace(1, 0, h, dtype=np.float32)[:, None]
    much = np.clip((clouds(w, h, (4, 9, 21, 47), 692) - .5) * 1.6 + np.interp(up, (0, .3, 1), (1.3, .95, -.45)), 0, 1) * np.clip((1 - up) * 8, 0, 1)
    dirt = np.array((96, 64, 42), np.float32) / 255 * light ** .9
    put("footwall", (a + (dirt - a) * much[..., None].astype(np.float32) * .85).astype(np.float32), relief=7, deep=.5)
    a, light, w, h = part("bluewall", 1.2 / 3.6, 3.0 / 3.6)
    low = np.clip((.80 - light[..., 0]) * 3, 0, 1)                       # hollows the brush did not get into
    rub = np.clip((clouds(w, h, (5, 13, 37, 83), 690) * .75 + light[..., 0] * .22 - .69) * 9, 0, 1)
    worn = np.clip(rub + .6 * low, 0, 1)[..., None]
    paint = np.array((47, 95, 168), np.float32) / 255 * np.clip(light, .5, 1.4) ** .6 * (.78 + .25 * clouds(w, h, (4, 9, 21), 691))[..., None]
    put("bluewall", (paint * (1 - worn) + a * worn).astype(np.float32), relief=6, deep=.5)
    w, h = inner("ember")
    fire = np.clip(np.array((1.0, .40, .09), np.float32) * (.30 + clouds(w, h, (4, 9, 23), 5))[..., None], 0, 1)
    put("ember", fire, relief=2)
    x, y, w, h, _ = REGIONS["ember"]
    glow[y:y + h, x:x + w] = color[y:y + h, x:x + w]
    # the brew of the shamans (T688): half a round of black liquid, the other half is its mirror; its foam also covers the bubbles that stand up
    def foam(w, h, n, seed, small, large):
        """Round bubbles, some over others: their light (0 to 1) and where they are."""
        g, light, there = np.random.default_rng(seed), np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
        yy, xx = np.mgrid[:h, :w].astype(np.float32)
        for _ in range(n):
            x, y, r = g.uniform(0, w), g.uniform(0, h), g.uniform(small, large)
            d = np.hypot((xx - x + w / 2) % w - w / 2, (yy - y + h / 2) % h - h / 2) / r
            on = d < 1
            shine = np.exp(-(((xx - x + w / 2) % w - w / 2 + r * .35) ** 2 + ((yy - y + h / 2) % h - h / 2 + r * .35) ** 2) / (r * .3) ** 2)
            light[on] = (.35 + .35 * d ** 3 + .5 * shine)[on]
            there[on] = 1
        return light, there
    w, h = inner("slime")
    l, _ = foam(w, h, 200, 21, 4, 18)
    put("slime", np.clip((.22 + l)[..., None] * np.array((.36, .54, .10), np.float32), 0, 1), relief=6, rough=.45)
    w, h = inner("brew")
    l, on = foam(w, h, 110, 22, 2, 8)
    heaps = clouds(w, h, (5, 11, 23), 23)
    on = on * (heaps > .52)
    dark = np.array((.055, .052, .028), np.float32) * (.6 + clouds(w, h, (4, 9, 21), 24))[..., None] + np.clip(heaps - .42, 0, 1)[..., None] * np.array((.22, .36, .05), np.float32)
    put("brew", dark * (1 - on)[..., None] + (.2 + l)[..., None] * np.array((.42, .66, .10), np.float32) * on[..., None], relief=5, rough=.82)
    # torn cloth in soft folds that run down, dirtier in streaks; and the same blue as paint on iron, chipped (T688)
    w, h = inner("cloth")
    x, y = np.meshgrid(np.arange(w) / w, np.arange(h) / h)
    fold = .5 + .28 * np.sin(math.tau * (3 * x + .10 * np.sin(math.tau * y))) + .16 * np.sin(math.tau * (7 * x + .3 + .08 * np.sin(math.tau * 2 * y)))
    weave = .5 + .5 * np.sin(math.tau * x * 58) * np.sin(math.tau * y * 58)
    old = clouds(w, h, (3, 8, 19), 25)
    a = np.array((47, 95, 168), np.float32) / 255 * ((.62 + .42 * fold) * (.93 + .10 * weave))[..., None]
    dirt = np.clip((old - .55) * 2.4, 0, .5)[..., None]
    put("cloth", (a * (1 - dirt) + np.array((34, 50, 78), np.float32) / 255 * dirt).astype(np.float32), relief=5, rough=.95)
    w, h = inner("paint")
    chip = np.clip((clouds(w, h, (6, 14, 31), 26) - .56) * 9, 0, 1)[..., None]
    a = np.array((47, 95, 168), np.float32) / 255 * (.72 + .38 * clouds(w, h, (5, 12, 27), 27))[..., None]
    put("paint", (a * (1 - chip) + np.array((78, 66, 60), np.float32) / 255 * chip).astype(np.float32), relief=5, rough=.6)
    for name, k in (("slime", .10), ("brew", .06)):
        x, y, w, h, _ = REGIONS[name]
        glow[y:y + h, x:x + w] = color[y:y + h, x:x + w] * k
    put("void", np.full((*inner("void")[::-1], 3), .020, np.float32), relief=0)
    w, h = inner("coal")
    put("coal", (.03 + .10 * clouds(w, h, (5, 13, 40), 8))[..., None] * np.array((1, .92, .86), np.float32), relief=8, rough=1)

    for kind, v in (("color", color), ("normal", normal), ("orm", orm), ("glow", glow)):
        Image.fromarray((np.clip(v, 0, 1) * 255 + .5).astype(np.uint8)).save(out / f"{PREFIX}_{kind}.png", compress_level=2)
    # what the dye of the side needs to know: usual brightness of the blue
    for name in TEAM:
        x, y, w, h, _ = REGIONS[name]
        c = color[y:y + h, x:x + w]
        lin = ((c + .055) / 1.055) ** 2.4
        blue = lin[(c[..., 2] > c[..., 0] * 1.4)]
        print("TEXTURES", name, "usual brightness", round(float((blue @ np.array((.3, .59, .11))).mean()), 4), "colour", blue.mean(0).round(3).tolist())


if __name__ == "__main__":
    main()
