"""Shape and colours of the high detail left wing of the Griffon, from its approved drawings (T504).

    uv run --with numpy,pillow,scipy,scikit-image python3 shape_wing.py <views/wing folder> <out folder> [voxel]

Pixels of the 2048 px drawing: u from the tip to the root, v from the leading to the rear edge, x up. Thickness and
bend are those of art/concepts/dwarves/aari/views/finish_views.py, which drew the approved edges; the feathers of
both faces stand out by their light. Writes wing.npz and padded drawings for paint.py.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd
from skimage import measure

views, out = Path(sys.argv[1]), Path(sys.argv[2])
S = float(sys.argv[3]) if len(sys.argv) > 3 else 2.
out.mkdir(parents=True, exist_ok=True)


def face(name, flip):
    im = Image.open(views / name).convert("RGB")
    a = np.asarray(im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im).astype(np.float32) / 255
    on = nd.binary_fill_holes(a.min(2) < .93)
    lab, _ = nd.label(on)
    on = lab == np.argmax(np.bincount(lab[lab > 0]))
    core = nd.binary_erosion(on, iterations=6)
    a = a[tuple(nd.distance_transform_edt(~core, return_distances=False, return_indices=True))]
    lum = a.mean(2)
    edge = nd.gaussian_gradient_magnitude(lum, 2.5)                # dark gaps between feathers, whatever their colour
    return a, on, np.clip((nd.gaussian_filter(lum, 2) - nd.gaussian_filter(lum, 12)) / .10, -1, 1) - np.clip(edge / .03, 0, 1) * .3


top, mask, relief_top = face("front.png", False)
under, _, relief_under = face("back.png", True)
Image.fromarray((top * 255).round().astype("uint8")).save(out / "wing-top-full.png")
Image.fromarray((under * 255).round().astype("uint8")).save(out / "wing-under-full.png")
r, c = np.flatnonzero(mask.any(1)), np.flatnonzero(mask.any(0))
u0, u1, v0, v1 = c[0], c[-1] + 1, r[0], r[-1] + 1
m = mask[v0:v1, u0:u1]
H, L = m.shape
q = np.arange(L) / L
first, last = np.argmax(m, 0).astype(float), (H - 1 - np.argmax(m[::-1], 0)).astype(float)
box = np.ones(61) / 61
first, last = (np.convolve(np.pad(k, 30, mode="edge"), box, "valid") for k in (first, last))
k = round(.955 * L)
first[k:], last[k:] = first[k], last[k]                             # beyond it only the end of the last feather is left
t = np.clip((np.arange(H)[:, None] - first) / np.maximum(last - first, 1), 0, 1)
arm = np.interp(q, (0, .24, .42, 1), (0, 0, .038, .085)) * L
feather = np.interp(q, (0, .10, 1), (.008, .013, .013)) * L
thick = feather + arm * np.sqrt(np.clip(1 - ((t - .20) / np.where(t < .20, .20, .62)) ** 2, 0, 1))
mid = -.055 * L * np.clip(t - .25, 0, 1) ** 1.4 * 1.3 + np.interp(q, (0, .3, 1), (.030, 0, 0)) * L * (1 - t)
root = nd.median_filter(np.array([np.flatnonzero(k)[-1] if k.any() else 0 for k in m])[:, None], (61, 1))
cap = np.clip((root - np.arange(L)) / (.10 * L), 0, 1)
thick = np.maximum(thick * np.sqrt(1 - (1 - cap) ** 2), feather * .6)
rim = np.sqrt(np.clip(nd.distance_transform_edt(m) / 9, 0, 1))
grow = 4.0 * np.clip(nd.distance_transform_edt(m) / 14, 0, 1)
hi = mid + thick * .62 * rim + relief_top[v0:v1, u0:u1] * grow
lo = mid - thick * .38 * rim - relief_under[v0:v1, u0:u1] * grow
hi = np.maximum(hi, mid + 2.5)
lo = np.minimum(lo, mid - 2.5)

i, j = np.arange(-6, H + 6, S), np.arange(-6, L + 6, S)
x = np.arange(lo.min() - 8, hi.max() + 8, S)
I, J = np.meshgrid(i, j, indexing="ij")
pad = lambda a, how, **k: np.pad(a, 12, mode=how, **k)
out_in = nd.distance_transform_edt(pad(m, "constant")) - nd.distance_transform_edt(~pad(m, "constant"))
take = lambda a: nd.map_coordinates(a, [I + 12, J + 12], order=1).astype(np.float32)
hi_, lo_, d = take(pad(hi, "edge")), take(pad(lo, "edge")), take(nd.gaussian_filter(out_in, 1.5))
X = x[:, None, None].astype(np.float32)
field = np.maximum(np.maximum(X - hi_, lo_ - X), -d)
p, f, _, _ = measure.marching_cubes(field, 0.)
p = p * S + (x[0], v0 - 6, u0 - 6)
edges = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
count = np.bincount(edges.ravel(), minlength=len(p))
for _ in range(2):
    near = np.stack([np.bincount(edges[:, 0], p[edges[:, 1], k], len(p)) + np.bincount(edges[:, 1], p[edges[:, 0], k], len(p)) for k in range(3)], 1) / count[:, None]
    p = p * .5 + near * .5
tri = p[f]
n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
vol = (tri[:, 0] * n).sum()
if vol < 0:
    f = f[:, ::-1]
    n = -n
no = np.stack([np.bincount(f.ravel(), np.repeat(n[:, k], 3), len(p)) for k in range(3)], 1)
no /= np.maximum(np.linalg.norm(no, axis=1), 1e-9)[:, None]
w = np.clip(.5 + no[:, 0] * 2.5, 0, 1)
spot = np.stack([p[:, 2], p[:, 1]], 1)
colour = sum(k[:, None] * np.stack([nd.map_coordinates(a[..., b], [p[:, 1].clip(0, 2047), p[:, 2].clip(0, 2047)], order=1) for b in range(3)], 1) for k, a in ((w, top), (1 - w, under)))
label, pieces = nd.label(field < 0)
print("pieces", pieces, "corners", len(p), "faces", len(f), "outline", u0, u1, v0, v1, "up", p[:, 0].min().round(), p[:, 0].max().round())
np.savez(out / "wing.npz", p=p, f=f, w_top=w, w_under=1 - w, s_top=spot, s_under=spot, n_top=(2048, 2048), n_under=(2048, 2048), colour=colour)
