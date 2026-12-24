"""Compose the pictures of the Citadel from real material scans (T183).

    python3 -I paint.py <dir with the scans> <dir with the baked pictures> <out dir>

Scans: Poly Haven, CC0, 2k (see README.md). The iron domes, the blue ring and the
door come from the pictures baked from the Tripo model. Writes citadel_color,
citadel_normal, citadel_orm (occlusion, roughness, metal) and citadel_glow.
The places are those of shape.AREA: left, top, width, height in pixels.
"""
import importlib.util, os, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SCAN, BAKED, OUT = sys.argv[1:4]
spec = importlib.util.spec_from_file_location("shape", os.path.join(os.path.dirname(os.path.abspath(__file__)), "shape.py"))
shape = importlib.util.module_from_spec(spec); spec.loader.exec_module(shape)
N, AREA = shape.SIZE, shape.AREA
color = np.zeros((N, N, 3), np.float32); normal = np.zeros((N, N, 3), np.float32) + (.5, .5, 1); orm = np.zeros((N, N, 3), np.float32) + (1, .85, 0); glow = np.zeros((N, N, 3), np.float32)
rng = np.random.default_rng(3)


def picture(path, mode="RGB", size=None):
    im = Image.open(path).convert(mode)
    if size: im = im.resize(size, Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    return a


def scan(name, size=2048):
    """colour, normal, occlusion and roughness of a scan"""
    get = lambda k, m: picture(f"{SCAN}/{name}_{k}_2k.jpg" if os.path.exists(f"{SCAN}/{name}_{k}_2k.jpg") else f"{SCAN}/{name}_{k}.jpg", m, (size, size))
    return get("diff", "RGB"), get("nor_gl", "RGB"), get("ao", "L"), get("rough", "L")


def blur(a, r): return np.asarray(Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255)).filter(ImageFilter.GaussianBlur(r)), np.float32) / 255


def tint(c, target, keep=.35, contrast=1.0):
    """Recolour a scan: its light and dark on a new mean colour; `keep` of its own hues stay."""
    g = c.mean(2, keepdims=True); m = g.mean(); hue = c / np.maximum(g, .02) / (c.mean((0, 1)) / m)
    v = np.clip((g / m) ** contrast, 0, 2.2)
    return np.clip(np.array(target, np.float32) * v * (hue * keep + 1 - keep), 0, 1)


def put(area, c, n=None, ao=None, r=.85, m=0.0, e=None):
    x, y, w, h = AREA[area]; s = np.s_[y:y + h, x:x + w]
    fit = lambda a: a[np.arange(h) % a.shape[0]][:, np.arange(w) % a.shape[1]]
    color[s] = fit(c)
    if n is not None: normal[s] = fit(n)
    orm[s][..., 0] = 1 if ao is None else fit(ao)
    orm[s][..., 1] = r if np.isscalar(r) else fit(r)
    orm[s][..., 2] = m if np.isscalar(m) else fit(m)
    if e is not None: glow[s] = fit(e)


# ---- walls: worn bricks of clay, joints darkened with earth
c, n, ao, r = scan("white_sandstone_bricks"); g = c.mean(2)
brick = tint(c, (.575, .415, .275), .9, 1.3)
deep = picture(f"{SCAN}/white_sandstone_bricks_disp.jpg", "L"); deep = (blur(deep, 70) - blur(deep, 3)) * 14 - .55
joint = np.clip(deep, 0, 1)[..., None]; clay = g[..., None] / g.mean()
brick = (brick * (1 - joint) + np.array((.42, .335, .25)) * clay * joint) * (.55 + .45 * ao[..., None])
put("brick", np.clip(brick, 0, 1), n, ao, np.clip(r + .05, .6, 1))
# ---- pale stone of the frames and steps
c, n, ao, r = scan("sandstone_blocks_05", 1024)
put("stone", tint(c, (.66, .565, .43), .5, 1.25) * (.55 + .45 * ao[..., None]), n, ao, r)
# ---- wood: ten boards, one under the other
c, n, ao, r = scan("weathered_brown_planks"); w, h = AREA["timber"][2:]; k = h // 10
boards = [81, 237, 395, 553, 710, 868, 1026, 1181, 1339, 1495, 1654]
cut = lambda a, m: np.concatenate([np.asarray(Image.fromarray(np.uint8(a[y0 + 5:y1 - 5] * 255)).resize((w, k), Image.LANCZOS), np.float32) / 255 for y0, y1 in zip(boards, boards[1:])])
edge = np.minimum(1, .45 + np.minimum(np.arange(k * 10) % k, k - 1 - np.arange(k * 10) % k) / 14)[:, None]
put("timber", cut(tint(c, (.40, .275, .17), .7, 1.15), 0) * edge[..., None], cut(n, 0), None, .82)
# ---- roof: paving of flat stones, a row of bricks round the raised part and the rim
c, n, ao, r = scan("grey_stone_path", 820); w = AREA["roof"][2]; yy, xx = (np.mgrid[0:w, 0:w] + .5) / w * 2 - 1; rad = np.hypot(xx, yy) * shape.RING; ang = np.arctan2(xx, -yy)
t = lambda a: a[np.arange(w) % 820][:, np.arange(w) % 820]
top = t(tint(c, (.42, .325, .235), .3, 1.3) * (.6 + .4 * ao[..., None])); tn = t(n)
R = lambda a: picture(f"{SCAN}/white_sandstone_bricks_{a}.jpg")
bc, bn = brick, R("nor_gl"); y0, y1 = shape.ROWS[5][0] + 6, shape.ROWS[5][1] - 6
for r0, r1, reps in ((shape.STEP - .30, shape.STEP, 2.6), (shape.RING_IN - .28, shape.RING_IN, 5.6)):
    on = (rad > r0) & (rad < r1); v = (rad[on] - r0) / (r1 - r0); u = (ang[on] / 2 / np.pi % 1) * reps * 2048
    top[on] = bc[(y0 + v * (y1 - y0)).astype(int), u.astype(int) % 2048]
dirt = np.clip((rad - 2.2) / 1.2, 0, 1) * (rad > shape.STEP) + np.exp(-np.abs(rad - shape.STEP - .05) / .12) * (rad > shape.STEP)
spots = blur(rng.random((w // 64, w // 64)), 1); spots = np.asarray(Image.fromarray(np.uint8(spots * 255)).resize((w, w), Image.BICUBIC), np.float32) / 255
top *= (1 - .38 * np.clip(dirt, 0, 1) - .8 * np.clip(spots - .5, 0, 1))[..., None]
put("roof", np.clip(top, 0, 1), tn, None, .88)
# ---- parts of the picture baked from the Tripo model
bake = [picture(f"{BAKED}/citadel_{k}.png") for k in ("color", "normal", "orm")]
OLD = {"dome-1": (.005, .44, .165, .165), "domeporch": (.345, .44, .135, .135), "domeroof": (.485, .44, .1, .1), "ring": (0, .385, 1, .026), "rim": (0, .415, 1, .014), "door": (.60, .44, .12, .164)}
for name, (u, v, uw, vh) in OLD.items():
    b = bake[0].shape[0]; s = np.s_[int((1 - v - vh) * b):int((1 - v) * b), int(u * b):int((u + uw) * b)]
    bc, bn, bo = (np.asarray(Image.fromarray(np.uint8(a[s] * 255)).resize(AREA[name][2:], Image.LANCZOS), np.float32) / 255 for a in bake)
    if name.startswith("dome"): bc = np.clip((bc - .5) * 1.15 + .5, 0, 1) * (.95, .93, .92); bo[..., 1] = np.clip(bo[..., 1] * .8, .42, .8); bo[..., 2] = np.maximum(bo[..., 2], .55)
    if name in ("ring", "rim"):  # sun bleached and scratched instead of toy blue
        grey = bc.mean(2, keepdims=True); w, h = AREA[name][2:]
        scuff = np.concatenate([picture(f"{SCAN}/rough_wood_diff.jpg", "L").T] * 2, 1)[300:300 + h]; scuff = (scuff / scuff.mean() - 1)[..., None]
        rust = np.clip((blur(rng.random((h, w)), 5)[..., None] - .5) * 9 - .55 + scuff, 0, 1) * .75
        bc = (bc * .62 + grey * .38) * (.86 + .55 * scuff); bc = bc * (1 - rust) + np.array((.27, .15, .09)) * (1 + scuff) * rust
    put(name, np.clip(bc, 0, 1), bn, None, bo[..., 1], bo[..., 2])


def lerp(a, b, t): return np.array(a, np.float32) * (1 - t) + np.array(b, np.float32) * t


# ---- glass lit from inside, behind a lattice of lead
def window(area, across, down, lead):
    w, h = AREA[area][2:]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); u, v = x / w, y / h
    fire = np.exp(-(((u - .5) / .42) ** 2 + ((v - .66) / .40) ** 2)); a, b = u * across, v * down
    d = np.minimum(np.abs((a + b + .5) % 1 - .5), np.abs((a - b + .5) % 1 - .5)); bars = np.clip((d - lead) / .05, 0, 1)
    cell = rng.random((64, 64))[np.floor(a + b).astype(int) % 64, np.floor(a - b).astype(int) % 64]
    e = lerp((.62, .17, .02), (1, .66, .20), np.clip(fire * 1.15, 0, 1)[..., None]) * (.70 + .30 * cell)[..., None] * bars[..., None]
    put(area, e * .5 + (.035, .03, .028), None, None, .4, 0, e)


window("glass", 3, 5, .055); window("slit", 1, 4, .05)
# ---- fire: from white yellow at the bottom to red at the tip; embers
w, h = AREA["flame"][2:]; v = (np.arange(h) / h)[:, None, None] * np.ones((1, w, 1))
f = np.where(v > .5, lerp((1, .42, .05), (1, .86, .42), (v - .5) * 2), lerp((.72, .10, .01), (1, .42, .05), v * 2)); put("flame", f * .6, None, None, 1, 0, f)
x = np.asarray(Image.fromarray(np.uint8(rng.random((14, 14)) * 255)).resize(AREA["ember"][2:], Image.BICUBIC), np.float32)[..., None] / 255
e = lerp((.05, .01, .0), (1, .38, .05), np.clip(x * 1.9 - .75, 0, 1)); put("ember", e * .4 + .04, None, None, 1, 0, e)
# ---- banner: blue cloth, black anvil, pale border
w, h = AREA["banner"][2:]; im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im); X = lambda *p: [(w * a, h * b) for a, b in p]
d.polygon(X((.12, .36), (.30, .33), (.86, .33), (.86, .42), (.66, .46), (.60, .53), (.62, .58), (.76, .63), (.76, .68), (.26, .68), (.26, .63), (.40, .58), (.42, .53), (.38, .47), (.24, .43)), fill=255)
anvil = np.asarray(im.filter(ImageFilter.GaussianBlur(1)), np.float32)[..., None] / 255
yy, xx = np.mgrid[0:h, 0:w]; weave = .92 + .05 * np.sin(xx * 1.6) + .05 * np.sin(yy * 1.6); folds = .86 + .14 * np.sin(xx / w * 14 + np.sin(yy / h * 3)); fade = 1 - .35 * (yy / h) ** 3
hem = ((xx < w * .06) | (xx > w * .94) | (yy > h * .955) | (yy < h * .03))[..., None]
cloth = np.where(hem, np.array((.52, .43, .27)), lerp((.10, .17, .40), (.045, .045, .055), anvil)) * (weave * folds * fade)[..., None]
put("banner", np.clip(cloth, 0, 1), None, None, .95)
# ---- iron, rope, mortar, earth, moss
w, h = AREA["iron"][2:]; x = blur(rng.random((h, w)), 2.5); x = (x - x.mean()) / x.std(); rust = np.clip(x - 1.0, 0, .7)[..., None]
put("iron", np.clip(lerp((.115, .11, .115), (.26, .13, .065), rust) * (1 + .12 * x[..., None]), 0, 1), None, None, .6, .6)
w, h = AREA["rope"][2:]; yy, xx = np.mgrid[0:h, 0:w]
put("rope", np.clip(np.array((.46, .37, .24)) * (.8 + .25 * np.sin((xx + yy) * .4))[..., None] + rng.normal(0, .02, (h, w, 1)), 0, 1))
put("mortar", np.clip(np.array((.60, .56, .49)) + rng.normal(0, .02, (h, w, 1)), 0, 1))
c, n, ao, r = scan("brown_mud", 512); put("soil", tint(c, (.235, .175, .12), .5, 1.1), n, ao, .95)
x = blur(rng.random((256, 256)), 1.2)[..., None]; put("moss", np.clip(lerp((.14, .17, .06), (.30, .31, .12), np.clip((x - .4) * 5, 0, 1)), 0, 1), None, None, 1)

for name, a in (("color", color), ("normal", normal), ("orm", orm), ("glow", glow)):
    Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + .5)).save(f"{OUT}/citadel_{name}.png", compress_level=2)
# ground of the preview pictures only, not part of the model
save = lambda name, a: Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255)).save(f"{OUT}/{name}.jpg", quality=92)
c, n, ao, r = scan("brown_mud"); save("ground_earth", tint(c, (.27, .205, .14), .4, 1.1)); save("ground_normal", n)
c, n, ao, r = scan("brown_mud_leaves_01"); save("ground_grass", tint(c, (.215, .215, .105), .45, .9))
i = AREA["brick"]; print("DONE brick mean", (color[i[1]:i[1] + 2048, i[0]:i[0] + 2048].mean((0, 1)) * 255).round())
