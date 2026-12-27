"""The right wing of the Harpy alone, four sides (T526). No image generator.

    python3 make_wing.py ../character-wip/front-1.png <out folder>

front = the face seen in VA02, back = the other face: same outline and rear row, coverts laid another way.
The edges are computed from the two faces, a thickness and a curve that are ours. left (from the subject's
left) looks at the root, right at the tip; the front of the creature points left in left.png, right in right.png.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_front as bf

N = 2048
bf.K = 2.0


def lay(coverts):
    bf.rng = np.random.default_rng(520)
    return bf.wing(coverts)


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(2) as pool:
        (fc, fa), (bc, ba) = pool.map(lay, (None, 526))
    mask = ndimage.binary_fill_holes(fa > .5)
    r, c = np.flatnonzero(mask.any(1)), np.flatnonzero(mask.any(0))
    cut = np.s_[r[0]:r[-1] + 1, c[0]:c[-1] + 1]
    mask, alpha = mask[cut], fa[cut]
    near = ndimage.distance_transform_edt(~(mask & (ba[cut] > .95)), return_distances=False, return_indices=True)
    front, back = fc[cut], bc[cut][tuple(near)]
    H, L = mask.shape
    at = ((N - L) // 2, (N - H) // 2)

    def save(name, rgb, a=None):
        if a is not None: rgb = rgb * a[..., None] + 255 * (1 - a[..., None])
        im = Image.fromarray(rgb.clip(0, 255).astype("uint8"))
        page = Image.new("RGB", (N, N), "white"); page.paste(im, ((N - im.width) // 2, at[1]))
        page.save(out / f"{name}.png", optimize=True)

    save("front", front, alpha); save("back", back[:, ::-1], alpha[:, ::-1])

    # Depth, positive to the back: the wing goes back from the root, is arched, and the rear edge comes forward.
    x = (L - np.arange(L)) / L                                        # 0 root, 1 tip
    smooth = lambda v: ndimage.gaussian_filter1d(v.astype(float), 25, mode="nearest")
    first, last = smooth(mask.argmax(0)), smooth(H - 1 - mask[::-1].argmax(0))
    t = np.clip((np.arange(H)[:, None] - first) / np.maximum(last - first, 1), 0, 1)
    arm = np.interp(x, (0, .55, .85, 1), (.085, .045, .0, .0)) * L    # flesh and bone near the leading edge
    feather = np.interp(x, (0, .9, 1), (.014, .014, .009)) * L        # thicker than real, so 3D keeps it
    thick = feather + arm * np.sqrt(np.clip(1 - ((t - .22) / np.where(t < .22, .22, .5)) ** 2, 0, 1))
    thick = thick * np.sqrt(np.clip(ndimage.distance_transform_edt(np.pad(mask, 1))[1:-1, 1:-1] / 12, .05, 1))
    mid = (.13 * np.sin(np.clip(x, 0, 1) * np.pi * .62) - .07 * np.clip(t - .2, 0, 1) ** 1.3) * L
    lo, hi = mid - thick * .4, mid + thick * .6
    z = np.arange(int(lo[mask].min()) - 2, int(hi[mask].max()) + 3)

    def edge(from_tip):
        order = np.arange(L) if from_tip else np.arange(L - 1, -1, -1)
        pic = np.full((H, len(z), 3), 255.)
        for r in range(H):
            hit = mask[r, order, None] & (z <= hi[r, order, None]) & (z >= lo[r, order, None])
            c, seen = order[hit.argmax(0)], hit.any(0)
            b = np.clip(((z - lo[r, c]) / np.maximum(thick[r, c], 1)) * 4 - 1.5, 0, 1)[:, None]
            pic[r, seen] = (front[r, c] * (1 - b) + back[r, c] * b)[seen]
        return np.asarray(Image.fromarray(pic.clip(0, 255).astype("uint8")).filter(ImageFilter.MedianFilter(3)))

    save("left", edge(False)); save("right", edge(True)[:, ::-1])


if __name__ == "__main__":
    main(Path(sys.argv[2]))
