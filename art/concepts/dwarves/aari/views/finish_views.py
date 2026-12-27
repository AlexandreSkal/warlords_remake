"""Body and wing of the Griffon, four views each, in one scale per piece (T499).

    uv run --with numpy,pillow,scipy python3 finish_views.py <folder of the drawings> <out folder>

Drawings: front2, left2, back2 (body), wing2 (upper side), wing-under2 (underside, mirrored outline), .png.
Body: 2048 px, all sides the same height and ground line; right is left mirrored, the animal is symmetrical.
Wing: the left one, upper side to the front, leading edge up. Its edges are computed from the two faces and a
thickness that is ours: ImageGen cannot draw an edge that fits. left = from the root, right = from the tip.
together.png puts the pieces at one scale; it is no source for 3D. Then run check_views.py.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

src, out = Path(sys.argv[1]), Path(sys.argv[2])
N = 2048
for d in ("body", "wing"):
    (out / d).mkdir(parents=True, exist_ok=True)


def cut(name):
    """The piece alone, cropped, on pure white: only pale grain joined to the edge goes, so white feathers stay."""
    px = np.asarray(Image.open(src / name).convert("RGB")).astype(int)
    pale, _ = ndimage.label((px.min(2) > 236) & (np.ptp(px, 2) < 10))
    rim = np.unique(np.concatenate([pale[0], pale[-1], pale[:, 0], pale[:, -1]]))
    solid = ndimage.median_filter(~np.isin(pale, rim[rim > 0]), 5)
    r, c = np.flatnonzero(solid.sum(1) > 3), np.flatnonzero(solid.sum(0) > 3)
    return Image.fromarray(np.where(solid[..., None], px, 255).astype("uint8")).crop((c[0], r[0], c[-1] + 1, r[-1] + 1))


def on_page(im, at):
    page = Image.new("RGB", (N, N), "white")
    page.paste(im, at)
    return page


# Body: the length of the side view fills 88 % of the page and sets the scale of all.
left = cut("left2.png")
tall = round(left.height * .88 * N / left.width)
ground = (N + tall) // 2
for name, im in dict(front=cut("front2.png"), left=left, back=cut("back2.png")).items():
    im = im.resize((round(im.width * tall / im.height), tall), Image.LANCZOS)
    page = on_page(im, ((N - im.width) // 2, ground - tall))
    page.save(out / "body" / f"{name}.png", optimize=True)
    if name == "left":
        page.transpose(Image.FLIP_LEFT_RIGHT).save(out / "body" / "right.png", optimize=True)

# Wing faces.
top = cut("wing2.png")
L, H = round(.88 * N), round(.88 * N * top.height / top.width)
at = ((N - L) // 2, (N - H) // 2)
top = top.resize((L, H), Image.LANCZOS)
under = cut("wing-under2.png").resize((L, H), Image.LANCZOS)
u = np.asarray(under).astype(float) / 255                        # drawn too dark: a quarter darker than above is enough
under = Image.fromarray((255 * u ** .80).astype("uint8"))
on_page(top, at).save(out / "wing" / "front.png", optimize=True)
on_page(under, at).save(out / "wing" / "back.png", optimize=True)

# Wing edges: both faces as heights over the outline, seen along the span. All lengths in pixels.
def face(im):
    """Outline of a face, and its colours carried a little over its pale rim."""
    p = np.asarray(im).astype(float)
    solid = ndimage.binary_fill_holes(p.min(2) < 238)
    near = ndimage.distance_transform_edt(~ndimage.binary_erosion(solid, iterations=5), return_distances=False, return_indices=True)
    return solid, p[tuple(near)]


mask, a = face(top)
_, b = face(under.transpose(Image.FLIP_LEFT_RIGHT))
x = np.arange(L) / L                                             # 0 tip, 1 root
first = np.array([np.flatnonzero(c)[0] if c.any() else 0 for c in mask.T], float)
last = np.array([np.flatnonzero(c)[-1] if c.any() else 1 for c in mask.T], float)
box = np.ones(61) / 61
first, last = (np.convolve(np.pad(v, 30, mode="edge"), box, "valid") for v in (first, last))
y = np.arange(H)[:, None]
t = np.clip((y - first) / np.maximum(last - first, 1), 0, 1)     # 0 leading edge, 1 rear edge
arm = np.interp(x, (0, .24, .42, 1), (.0, .0, .038, .085)) * L   # flesh and bone: from the wrist to the root
feather = np.interp(x, (0, .10, 1), (.008, .013, .013)) * L      # drawn thicker than real, so 3D keeps it
wing = np.sqrt(np.clip(1 - ((t - .20) / np.where(t < .20, .20, .62)) ** 2, 0, 1))
thick = feather + arm * wing
mid = -.055 * L * np.clip(t - .25, 0, 1) ** 1.4 * 1.3 + np.interp(x, (0, .3, 1), (.030, .0, .0)) * L * (1 - t)
root = np.array([np.flatnonzero(r)[-1] if r.any() else 0 for r in mask])[:, None]
root = ndimage.median_filter(root, (61, 1))
cap = np.clip((root - np.arange(L)) / (.10 * L), 0, 1)           # the root closes in a round end
thick = np.maximum(thick * np.sqrt(1 - (1 - cap) ** 2), feather * .6)
thick *= np.sqrt(np.clip(ndimage.distance_transform_edt(mask) / 9, 0, 1))
hi, lo = mid + thick * .62, mid - thick * .38


def edge(from_tip):
    """The first surface met along the span, for every row and height; up on the page is the leading edge."""
    pad = round(.10 * L)
    z = np.arange(pad, -pad, -1)                                 # first column: the upper side
    order = np.arange(L) if from_tip else np.arange(L - 1, -1, -1)
    pic = np.full((H, len(z), 3), 255.)
    for r in range(H):
        inside = mask[r, order, None] & (z <= hi[r, order, None]) & (z >= lo[r, order, None])
        c, seen = order[inside.argmax(0)], inside.any(0)
        up = np.clip((z - lo[r, c]) / np.maximum(thick[r, c], 1), 0, 1)[:, None]
        up = np.clip(up * 4 - 1.5, 0, 1)                         # the two faces meet in the middle of the rim
        pic[r, seen] = (a[r, c] * up + b[r, c] * (1 - up))[seen]
    return pic


from_root, from_tip = edge(False), edge(True)
for name, pic in (("left", from_root), ("right", from_tip[:, ::-1])):
    im = Image.fromarray(pic.clip(0, 255).astype("uint8")).filter(ImageFilter.MedianFilter(3))
    on_page(im, ((N - im.width) // 2, at[1])).save(out / "wing" / f"{name}.png", optimize=True)

# All pieces at one scale, as the approved front holds them: S = the span, by wbc2-details.md and the sheet.
S = 1850
body = cut("front2.png")
body = body.resize((round(body.width * .4226 * S / body.height), round(.4226 * S)), Image.LANCZOS)
tilt = .60                                                       # the wings turned towards the camera, as in VA02
wide = .234 * 1.08 * S                                            # a little larger than on the sheet, so the root goes in
w = top.resize((round(wide * L / H), round(wide * tilt)), Image.LANCZOS)
page = Image.new("RGB", (N, N), "white")
base = (N + body.height) // 2
for im, px in ((w, (N - S) // 2), (w.transpose(Image.FLIP_LEFT_RIGHT), (N + S) // 2 - w.width)):
    page.paste(im, (px, base - round(.93 * body.height)))
solid = Image.fromarray(((np.asarray(body).min(2) < 238) * 255).astype("uint8"))
page.paste(body, ((N - body.width) // 2, base - body.height), solid)
page.save(out / "together.png", optimize=True)
