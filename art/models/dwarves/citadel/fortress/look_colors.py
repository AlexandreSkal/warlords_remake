"""Colours of the model against the four sides of the concept, material by material (T315).

    blender -b --factory-startup --python-exit-code 1 -P look_colors.py -- <model.glb> <pictures of look.py> <dir of views/body>

Draws which material shows at each pixel from the angles of look.py, lays the view of the concept over it
and prints, per material, the colour in the concept and in the model (sRGB, dark quarter, middle, light quarter).
"""
import os
import sys

import bpy
import numpy as np

GLB, LOOK, VIEWS = sys.argv[sys.argv.index("--") + 1:][:3]
os.environ["LOOK_IDS"] = "1"
sys.argv = ["blender", "--", GLB, LOOK + "/ids", "0"]
os.makedirs(LOOK + "/ids", exist_ok=True)
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "look.py")).read(), "look.py", "exec"))


def load(path):
    im = bpy.data.images.load(path)
    im.colorspace_settings.name = "Non-Color"
    w, h = im.size
    return np.array(im.pixels[:], np.float32).reshape(h, w, 4)[::-1]


def cut(a, on, size=900):
    """The building alone, at one size."""
    y, x = np.nonzero(on)
    yy = np.linspace(y.min(), y.max(), size).astype(int)
    xx = np.linspace(x.min(), x.max(), size).astype(int)
    return a[yy][:, xx]


found = {}
for side in ("front", "left", "back", "right"):
    ids, ours, view = (load(p) for p in (f"{LOOK}/ids/{side}.png", f"{LOOK}/{side}.png", f"{VIEWS}/{side}.png"))
    ids, ours, view = cut(ids, ids[..., 3] > .5), cut(ours, ours[..., 3] > .5), cut(view, view[..., :3].min(2) < .92)
    for name, code in IDS.items():
        m = (np.abs(ids[..., :3] - code).max(2) < .04) & (ids[..., 3] > .9)
        k = 1 if name in ("band", "pale", "wood") else 4  # Away from the edges, where the two do not fit exactly.
        for ax in (0, 1):
            for s in (-k, k):
                m &= np.roll(m, s, ax)
        found.setdefault(name, []).append((view[m][:, :3], ours[m][:, :3]))
for name, parts in found.items():
    a, b = (np.concatenate(p) for p in zip(*parts))
    if len(a) > 200:
        q = lambda c: "  ".join(" ".join(f"{v * 255:3.0f}" for v in np.percentile(c, p, axis=0)) for p in (25, 50, 75))
        print(f"COLOR {name:7s} n={len(a):7d} concept {q(a)} | model {q(b)}")
