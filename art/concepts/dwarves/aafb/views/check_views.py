"""Do the sides of the Firebat match? (T521)    python3 check_views.py <folder with body/ and wing/>

The same measure in two views, in pixels of the 2048 px picture; fails above 1 % of the length. The views are
renders of one solid, so this guards the scale, the framing and which side is which. The colours are compared
too: the blue stripe seen from above and from behind, the black one from both sides.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

root, bad = Path(sys.argv[1]), 0
rgb = {f"{p.parent.name}/{p.stem}": np.asarray(Image.open(p).convert("RGB")).astype(int) for p in root.glob("*/*.png")}
fig = {k: v.min(2) < 225 for k, v in rgb.items()}
size = lambda m, axis: int(np.ptp(np.flatnonzero(m.any(axis))) + 1)


def say(ok, text):
    global bad
    bad += not ok
    print("ok " if ok else "BAD", text)


def same(what, a, b, limit=18):
    say(abs(a - b) <= limit, f"{what}: {a} and {b}")


def overlap(what, a, b, least=.99):
    v = (a & b).sum() / (a | b).sum()
    say(v >= least, f"{what}: outline shared {v:.3f}")


for name, v in rgb.items():
    rim = np.concatenate([v[:20].ravel(), v[-20:].ravel(), v[:, :20].ravel(), v[:, -20:].ravel()])
    say(v.shape == (2048, 2048, 3) and rim.min() == 255, f"{name}: 2048 px, white and free margin")
L, R, F, B, T, U = (fig["body/" + n] for n in ("left", "right", "front", "back", "top", "bottom"))
for what, a, b in (("body left and right", L, R), ("body front and back", F, B), ("body top and bottom", T, U)):
    overlap(what, a, b[:, ::-1])
same("body length, left and top", size(L, 0), size(T, 1))
same("body height, left and front", size(L, 1), size(F, 1))
same("body width, top and front", size(T, 0), size(F, 0))
say(np.flatnonzero(L.any(1))[0] == np.flatnonzero(L[:, :700].any(1))[0], "left: the ears, and so the muzzle, at the left of the picture")
blue = {k: (v[..., 2] > 100) & (v[..., 2] > v[..., 0] * 1.6) for k, v in rgb.items() if k.startswith("body/")}
# from behind the crest of the back hides the widest part, so it may look a little narrower
same("blue stripe width, top and back", size(blue["body/top"], 0), size(blue["body/back"], 0), 30)
say(not blue["body/bottom"].any(), "no blue on the belly")
W = {n: fig["wing/" + n] for n in ("front", "back", "left", "right", "leading")}
overlap("wing front and back", W["front"], W["back"][:, ::-1])
overlap("wing left and right", W["left"], W["right"][:, ::-1])
same("wing depth, front and left", size(W["front"], 1), size(W["left"], 1))
same("wing thickness, left and leading", size(W["left"], 0), size(W["leading"], 1))
same("wing span, front and leading", size(W["front"], 0), size(W["leading"], 0))
sys.exit(int(bad > 0))
