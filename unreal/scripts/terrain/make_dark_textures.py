"""Generate the procedural helper textures for the Dark Plains map.

The ground itself uses scanned Poly Haven textures
(scripts/assets/fetch_polyhaven.py). This writes 1024x1024 PNGs to
WarlordsSpike/SourceArt/Terrain/Textures:
  T_Macro      large-scale brightness variation (anti-tiling)
  T_Ripple_N   soft water ripple normal

All noise is built in the frequency domain, so every texture tiles.
Usage: python3 make_dark_textures.py [out_dir]
"""
import os
import sys

import numpy as np
from PIL import Image

N = 1024
RNG = np.random.default_rng(11)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    HERE, "..", "..", "WarlordsSpike", "SourceArt", "Terrain", "Textures")


def fractal(beta, lo=1.0, hi=None):
    """Periodic 1/f^beta noise normalised to 0..1, frequencies in [lo, hi]."""
    f = np.fft.fftfreq(N) * N
    fx, fy = np.meshgrid(f, f)
    r = np.hypot(fx, fy)
    amp = np.where(r >= lo, 1.0 / np.maximum(r, 1e-6) ** beta, 0.0)
    if hi:
        amp = np.where(r <= hi, amp, 0.0)
    spec = amp * np.exp(2j * np.pi * RNG.random((N, N)))
    n = np.real(np.fft.ifft2(spec))
    return (n - n.min()) / (n.max() - n.min())


def normal_map(h, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    n = np.dstack([-dx, -dy, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n * 0.5 + 0.5


def save(name, arr):
    img = (np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8)
    Image.fromarray(img).save(os.path.join(OUT, f"{name}.png"))
    print(f"{name}.png")


def main():
    os.makedirs(OUT, exist_ok=True)
    save("T_Macro", np.repeat(fractal(1.8, 1)[..., None], 3, 2))
    save("T_Ripple_N", normal_map(fractal(1.2, 8, 60), 3.0))


if __name__ == "__main__":
    main()
