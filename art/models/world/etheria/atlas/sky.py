# /// script
# dependencies = ["numpy", "scipy", "pillow"]
# ///
"""The clouds, the glint of the sea and the light behind a far castle, for the map of tiles: uv run sky.py (T716)."""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd

OUT = Path(__file__).parents[5] / "content/world/etheria/atlas/sky"


def noise(rng, high, wide, cells, octaves=6, gain=0.55):
    total = np.zeros((high, wide), np.float32)
    for octave in range(octaves):
        grid = rng.standard_normal((cells * 2 ** octave + 3, cells * 2 ** octave * 2 + 3)).astype(np.float32)
        total += nd.zoom(grid, (high / (grid.shape[0] - 2), wide / (grid.shape[1] - 2)), order=3)[:high, :wide] * gain ** octave
    return total / total.std()


def save(name, alpha, light=None):
    light = np.ones_like(alpha) if light is None else light
    rgba = np.stack([light * 255, light * 255, np.minimum(light * 262, 255), alpha * 255], -1)
    Image.fromarray(rgba.clip(0, 255).round().astype(np.uint8)).save(OUT / f"{name}.png", optimize=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    wide, high = 640, 368
    y, x = np.mgrid[0:high, 0:wide].astype(np.float32)
    for number in range(4):
        rng = np.random.default_rng(80 + number)
        body, wisps = noise(rng, high, wide, 2, 7, 0.58), noise(rng, high, wide, 5, 5, 0.6)
        away = np.hypot((x / wide - 0.5) / 0.5, (y / high - 0.5) / 0.5)
        thick = np.clip(1.15 - 1.55 * away ** 1.6 + 0.34 * body, 0, None)
        alpha = np.clip(thick * 1.1, 0, 1) ** 1.5 * np.clip((1 - away) * 4, 0, 1)
        slope = np.gradient(nd.gaussian_filter(thick, 5), axis=1) * 30          # lit from the west
        save(f"cloud-{number + 1}", alpha, np.clip(0.90 + 0.12 * slope + 0.03 * wisps, 0.70, 1))
    y, x = np.mgrid[-1:1:24j, -1:1:96j]
    save("glint", np.clip(1 - np.abs(x) ** 1.2 - np.abs(y + 0.35 * x ** 2 - 0.15) * 1.6, 0, 1) ** 1.4)
    y, x = np.mgrid[-1:1:192j, -1:1:192j]
    save("glow", np.clip(1 - np.hypot(x, y), 0, 1) ** 2.2)


if __name__ == "__main__":
    main()
