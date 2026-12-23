"""Generate tileable dark-fantasy ground textures for the Dark Plains map.

Writes 1024x1024 PNGs to WarlordsSpike/SourceArt/Terrain/Textures:
  T_Grass_A / T_Grass_N   dark, desaturated grass with dirt patches
  T_Mud_A   / T_Mud_N     wet dark mud for lake shores and the road
  T_Rock_A  / T_Rock_N    cold grey cracked rock for hills
  T_Macro                 large-scale brightness variation (anti-tiling)
  T_Ripple_N              soft water ripple normal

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


def ridged(beta, lo):
    n = fractal(beta, lo)
    return 1.0 - np.abs(n * 2 - 1)


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def normal_map(h, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    n = np.dstack([-dx, -dy, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n * 0.5 + 0.5


def mix(a, b, t):
    return a + (b - a) * t[..., None]


def save(name, arr):
    img = (np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8)
    Image.fromarray(img).save(os.path.join(OUT, f"{name}.png"))
    print(f"{name}.png")


def grass():
    clumps = fractal(1.6, 4)
    blades = fractal(0.6, 80)
    patches = smooth(fractal(2.2, 2), 0.55, 0.8)
    dark = np.array([0.20, 0.22, 0.16])
    light = np.array([0.33, 0.34, 0.25])
    dirt = np.array([0.25, 0.21, 0.17])
    col = mix(np.broadcast_to(dark, (N, N, 3)), light, clumps * 0.7 + blades * 0.3)
    col = mix(col, dirt, patches * 0.35)
    col *= (0.85 + 0.3 * blades)[..., None]
    h = clumps * 0.4 + blades * 0.6 - patches * 0.1
    return col, normal_map(h, 6.0)


def mud():
    base = fractal(1.8, 3)
    grit = fractal(0.5, 120)
    puddles = smooth(fractal(2.4, 3), 0.74, 0.80)
    col = mix(np.broadcast_to(np.array([0.34, 0.29, 0.23]), (N, N, 3)),
              np.array([0.24, 0.21, 0.17]), base)
    col = mix(col, np.array([0.12, 0.12, 0.12]), puddles * 0.6)
    col *= (0.9 + 0.2 * grit)[..., None]
    h = base * 0.5 + grit * 0.3 - puddles * 0.5
    return col, normal_map(h, 4.0)


def rock():
    big = fractal(2.0, 2)
    cracks = smooth(ridged(1.9, 3), 0.965, 0.995)
    grain = fractal(0.4, 150)
    moss = smooth(fractal(2.0, 3), 0.6, 0.72)
    col = mix(np.broadcast_to(np.array([0.27, 0.27, 0.28]), (N, N, 3)),
              np.array([0.40, 0.40, 0.41]), big)
    col = mix(col, np.array([0.18, 0.20, 0.15]), moss * 0.7)
    col = mix(col, np.array([0.06, 0.06, 0.06]), cracks)
    col *= (0.88 + 0.24 * grain)[..., None]
    h = big * 0.8 + grain * 0.2 - cracks * 0.6
    return col, normal_map(h, 10.0)


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, fn in (("Grass", grass), ("Mud", mud), ("Rock", rock)):
        a, n = fn()
        save(f"T_{name}_A", a)
        save(f"T_{name}_N", n)
    save("T_Macro", np.repeat(fractal(1.8, 1)[..., None], 3, 2))
    save("T_Ripple_N", normal_map(fractal(1.2, 8, 60), 3.0))


if __name__ == "__main__":
    main()
