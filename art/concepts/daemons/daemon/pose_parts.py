"""Step 1 of the flying pose of option A (T244): cut the approved sheet in parts.

Usage: python3 pose_parts.py <v001/sheet.png> <v003/sheet.png> <work folder>   (this folder)

Writes front.png and back.png (body without wings and whip, painted past its
edge so that the texture has no white rim), wing.png (one whole wing) and
body.npy (depth of the body, front half) for pose_daemon.py. Needs Pillow and numpy.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

V1, V3, OUT = sys.argv[1], sys.argv[2], Path(sys.argv[3])
# Points are read on the 560 x 800 crops, enlarged twice.
BODY = [(555, 70), (485, 95), (480, 150), (482, 222), (420, 245), (385, 268), (330, 293), (288, 320), (262, 360),
        (250, 420), (238, 465), (212, 500), (202, 560), (165, 610), (140, 680), (135, 920), (160, 985),
        (212, 1003), (290, 960), (300, 1000), (298, 1330), (285, 1345), (235, 1470), (230, 1580), (890, 1580),
        (890, 1470), (850, 1340), (812, 1200), (810, 1000), (985, 1000), (980, 830), (965, 715), (1010, 690),
        (1010, 595), (985, 595), (952, 645), (944, 590), (915, 525), (903, 470), (885, 430), (864, 366),
        (830, 324), (793, 300), (735, 262), (690, 235), (636, 220), (636, 120), (605, 85)]
# The part of the back view that the wings do not hide.
BACK = [(420, 100), (420, 210), (500, 225), (545, 330), (500, 400), (430, 520), (330, 570), (150, 540), (100, 560),
        (100, 1600), (1000, 1600), (1000, 560), (960, 540), (780, 570), (690, 520), (630, 400), (575, 330),
        (620, 225), (700, 210), (700, 100)]

SKIN = (172, 58, 46)


def region(points):
    m = Image.new("L", (1120, 1600), 0)
    ImageDraw.Draw(m).polygon(points, fill=255)
    return np.asarray(m.resize((560, 800), Image.BOX), float) / 255


def ink(im):
    m = np.clip((238 - np.asarray(im, float).min(axis=2)) / 45, 0, 1)
    m[130:480, 200:365] = 1     # bright spots on the gold are not holes
    return m


def blur(a, r):
    """Gaussian blur of a float array, by FFT."""
    fy, fx = np.fft.fftfreq(a.shape[0])[:, None], np.fft.rfftfreq(a.shape[1])[None]
    k = np.exp(-2 * (np.pi * r) ** 2 * (fy ** 2 + fx ** 2))
    return np.fft.irfft2(np.fft.rfft2(a) * k, a.shape)


def spread(rgb, mask, detail=None):
    """Paints past the mask with the nearest colours, then with plain skin."""
    out, known = rgb * mask[..., None], mask.copy()
    for r in (1, 2, 4, 8, 16, 32):
        w = blur(mask, r)
        fill = np.stack([blur(rgb[..., c] * mask, r) for c in range(3)], -1) / np.maximum(w, 0.02)[..., None]
        use = np.clip((w - 0.03) * 12, 0, 1) * (1 - known)
        out += np.clip(fill, 0, 255) * use[..., None]
        known += use
    out += np.array(SKIN) * (1 - known)[..., None]
    if detail is not None:
        out += detail * (1 - mask)[..., None]
    return np.clip(out, 0, 255)


sheet = Image.open(V3).convert("RGB")
front, back = (sheet.crop((x, 320, x + 560, 1120)) for x in (420, 3220))
mask = np.minimum(region(BODY), ink(front))
solid = (blur(mask, 1) > 0.5).astype(float)
inner = (blur(solid, 1.5) > 0.85).astype(float)
skin = spread(np.asarray(front, float), inner)
Image.fromarray(skin.astype("uint8")).save(OUT / "front.png")

bmask = np.minimum(region(BACK), ink(back))
# No whip: it hangs under the hand, at the right.
bmask[455:, 408:] = 0
bmask = (blur(bmask, 1.5) > 0.85).astype(float)
# Where the wings hid the back: plain skin with the muscle lines of the front.
fine = skin - np.stack([blur(skin[..., c], 9) for c in range(3)], -1)
fine[:215] = 0
bskin = spread(np.asarray(back, float), bmask, 0.8 * fine[:, ::-1].mean(axis=2, keepdims=True))
Image.fromarray(bskin.astype("uint8")).save(OUT / "back.png")

# Depth: a membrane blown up inside the outline (Poisson equation).
h = np.zeros_like(solid)
for step in (8, 4, 2, 1):
    s = solid[::step, ::step]
    h = np.kron(h[::step * 2, ::step * 2], np.ones((2, 2)))[:s.shape[0], :s.shape[1]] if step < 8 else np.zeros_like(s)
    for _ in range(1500):
        p = np.pad(h, 1)
        h = (p[2:, 1:-1] + p[:-2, 1:-1] + p[1:-1, 2:] + p[1:-1, :-2] + step * step) / 4 * s
    if step > 1:
        h = np.kron(h, np.ones((step, step)))[:800, :560]
np.save(OUT / "body.npy", np.stack([solid, np.sqrt(h * 2)]))

# One wing, cut and enlarged exactly as in VA02.
code = (Path(__file__).parent / "bigger-wings.py").read_text().split("right = left")[0]
sys.argv = ["", V1]
scope = {}
exec(code, scope)
scope["left"].save(OUT / "wing.png")
print("wing joint", scope["jx"], scope["jy"], scope["left"].size, "depth", np.sqrt(h * 2).max())
