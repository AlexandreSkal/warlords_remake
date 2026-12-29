# /// script
# dependencies = ["numpy", "scipy", "pillow"]
# ///
"""Raise the land of Etheria from the maps of world.py: uv run terrain.py <folder with world.npz> [--again, to keep the last erosion]

Writes terrain.npz (3072x3072, north up, the world is 200 units wide, the sea is at 0) and height.png, 16 bits, for Unreal.
"""
import ctypes
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).parent))
import stretch
from climates import CLIMATES

SIDE, N = 200.0, 3072
PEAK = 2.9                       # height of the highest chain: about ten times too high for its width, as on a relief map
HEIGHT_RANGE = (-2.0, 8.0)       # what 0 and 65535 mean in height.png


def noise(n, scale, seed, octaves=5, gain=0.5):
    """Smooth noise of about -1 to 1; scale is the size of the largest shape, in parts of half the world."""
    scale = scale * 100 / SIDE
    rng = np.random.default_rng(seed)
    total, weight = np.zeros((n, n), np.float32), 0.0
    for octave in range(octaves):
        cells = int(np.ceil(2 ** octave / scale))
        if cells * 2 > n:
            break
        grid = rng.standard_normal((cells + 4, cells + 4)).astype(np.float32)
        spline = weights(np.linspace(1, cells + 1, n), cells + 4, 3)
        total += spline @ grid @ spline.T * gain ** octave
        weight += gain ** (2 * octave)
    return total / np.sqrt(weight) * 1.5


def weights(at, size, order):
    """Matrix that reads a row of `size` values at the places `at`; used on both axes, much faster than point by point."""
    return nd.map_coordinates(np.eye(size, dtype=np.float32), np.stack(np.meshgrid(at, np.arange(size), indexing="ij")),
                              order=order, mode="nearest", prefilter=False) if order == 1 else _cubic(at, size)


def _cubic(at, size):
    first = np.floor(at).astype(int)
    t = (at - first).astype(np.float32)
    parts = ((1 - t) ** 3, 3 * t ** 3 - 6 * t ** 2 + 4, -3 * t ** 3 + 3 * t ** 2 + 3 * t + 1, t ** 3)
    matrix = np.zeros((len(at), size), np.float32)
    for offset, part in enumerate(parts):
        np.add.at(matrix, (np.arange(len(at)), np.clip(first - 1 + offset, 0, size - 1)), part / 6)
    return matrix


def resize(a, n):
    m = a.shape[0]
    if m == n:
        return a.astype(np.float32)
    matrix = weights((np.arange(n) + 0.5) * m / n - 0.5, m, 1)
    return matrix @ a.astype(np.float32) @ matrix.T


def distance(mask, smooth=1.5):
    """Signed distance to the edge of a mask in map units at N, positive inside, so its edge can be drawn finer than the source."""
    d = nd.distance_transform_edt(mask) - nd.distance_transform_edt(~mask)
    return resize(nd.gaussian_filter(d.astype(np.float32), smooth), N) * SIDE / mask.shape[0]


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def library(folder):
    source, built = Path(__file__).with_name("erode.c"), folder / "erode.so"
    subprocess.run(["cc", "-O3", "-march=native", "-ffast-math", "-shared", "-fPIC", str(source), "-o", str(built), "-lm"], check=True)
    call = ctypes.CDLL(str(built)).erode
    grid, bytes_ = np.ctypeslib.ndpointer(np.float32, flags="C"), np.ctypeslib.ndpointer(np.uint8, flags="C")
    call.argtypes = [ctypes.c_int, ctypes.c_int] + [ctypes.c_float] * 6 + [grid, grid, bytes_, grid, ctypes.c_uint32]
    return call


def main(folder, again=False):
    maps, plan = np.load(folder / "world.npz"), json.loads(Path(__file__).with_name("world.json").read_text())
    erode = library(folder)
    ragged = noise(N, 1 / 60, 3, 5, 0.6)
    sea = distance(maps["sea"]) + ragged * 0.07
    lakes = distance(maps["lakes"], 2) + ragged * 0.05
    rivers = distance(nd.binary_dilation(maps["rivers"]), 1.2) + ragged * 0.02
    traced = resize(nd.gaussian_filter(maps["mountain"], 9), N)                # bend the straight sides of the traced shapes
    rows, columns = np.mgrid[0:N, 0:N].astype(np.float32)
    chain = nd.map_coordinates(traced, [rows + 22 * noise(N, 1 / 22, 21, 4), columns + 22 * noise(N, 1 / 22, 22, 4)], order=1, mode="nearest")
    chain = np.clip(chain * (1 + 0.25 * noise(N, 1 / 16, 5)), 0, 1.2) * (1 - smoothstep(0.15, 0.6, resize(maps["forest"], N)) * 0.8)
    ridges = resize(maps["relief"], N).clip(-2, 2)
    water = (sea > 0) | (lakes > 0) | (rivers > 0)

    def climate(**shares):
        return sum(share * resize(maps["climate"][..., CLIMATES.index(name)], N) for name, share in shares.items())


    # The chains rise; low hills everywhere else.
    hills = np.clip(noise(N, 1 / 14, 7, 5) * 0.5 + 0.45, 0.06, 2)
    uplift = chain ** 1.1 * np.clip(1 + 0.9 * ridges + 0.4 * noise(N, 1 / 35, 9), 0.15, 2.8) + 0.08 * hills
    level = np.where(sea > 0, 0, np.where(lakes > 0, 0.05, 0.04)).astype(np.float32)
    height, flow = None, None
    kept = folder / "eroded.npz"
    if again and kept.exists():
        height, flow = (np.load(kept)[name] for name in ("height", "flow"))
        rivers = np.load(kept)["rivers"]
        water |= rivers > 0
    for n, steps, k, creep in ((768, 90, 1.0, 0.06), (1536, 24, 1.0, 0.12), (N, 5, 1.0, 0.15)) * (not (again and kept.exists())):
        fixed = resize(water, n) > (0.5 if n == N else 0.35)
        fixed[[0, -1]] = True
        fixed[:, [0, -1]] = True
        up = resize(nd.gaussian_filter(uplift, N / n / 2), n) if n < N else uplift.astype(np.float32)
        height = resize(height, n) if height is not None else noise(n, 1 / 40, 11) * 0.02 + 0.1
        height = np.where(fixed, resize(level, n), np.maximum(height, 0.05)).astype(np.float32)
        flow = np.zeros((n, n), np.float32)
        if erode(n, steps, SIDE / n, 0.05, k * 1.2, 3.0, creep, 0.12, height, np.ascontiguousarray(up, np.float32) * 0.75,
                 np.ascontiguousarray(fixed, np.uint8), flow, 7):
            raise SystemExit("erode: out of memory")
        if n == 768:                                            # the water itself says where the smaller rivers run
            dry = climate(desert=1, savanna=0.5, badland=0.5, burnt=0.5, snow=0.2)
            stream = (resize(flow, N) > 15 + 90 * dry) & (resize(height, N) < 0.5)
            labels, _ = nd.label(stream, np.ones((3, 3)))
            stream &= np.bincount(labels.ravel())[labels] > 700        # no loose pieces of river
            rivers = np.maximum(rivers, distance(stream, 2.5) + 0.05 + ragged * 0.02)
            water |= rivers > 0
        print(n, "highest", round(float(height.max()), 2), "99 %", round(float(np.percentile(height, 99)), 2))
    np.savez(kept, height=height, flow=flow, rivers=rivers)
    # Rock is rough at every size: break the planes that the eight directions of the water leave.
    high = smoothstep(0.03, 0.8, height)
    height = nd.gaussian_filter(height, 1.0) + high * (0.07 * noise(N, 1 / 110, 23, 4, 0.6) - 0.07 * np.abs(noise(N, 1 / 70, 24, 4, 0.55)))
    height *= PEAK / np.percentile(height[chain > 0.6], 99.5)

    dry = climate(desert=1, savanna=0.35) * (1 - smoothstep(0.02, 0.2, chain))
    dunes = np.sin((columns * 0.9 + rows * 0.35) * SIDE / N * 5 + noise(N, 1 / 12, 13) * 6)
    height += dry * (0.022 * dunes * np.clip(noise(N, 1 / 9, 19) + 0.3, 0, 1) + 0.04 * noise(N, 1 / 30, 15)) * ~water
    # Volcanoes: a cone with gullies and a crater.
    lava = np.zeros((N, N), np.float32)
    for cone in plan["volcanoes"]:
        x, y = stretch.to_world(*cone["at"])
        away = np.hypot(columns - x, rows - y) / cone["radius"]
        around = np.arctan2(rows - y, columns - x)
        gully = 1 + 0.035 * np.sin(around * 17 + 9 * noise(N, 1 / 16, 27))  * smoothstep(0.1, 0.5, away) + 0.16 * noise(N, 1 / 24, 28)
        shape = cone["height"] * np.clip(1 - away * gully, 0, 1) ** 1.5
        rim = cone["height"] * 0.80
        shape = np.where(away < 0.16, np.minimum(shape, rim - 0.35 * cone["height"] * (1 - smoothstep(0.03, 0.14, away))), shape)
        height = np.where(water, height, np.maximum(height, shape + 0.5 * height * (away < 1)))
        lava = np.maximum(lava, 1 - away)
    shore = -np.maximum(np.maximum(sea, lakes), rivers)
    height = np.where(water, height, np.minimum(height, 0.05 + 1.5 * np.maximum(shore, 0)) + 0.012)
    floor = -0.03 - 0.16 * np.maximum(sea, 0) ** 0.8 * (1 + 0.35 * noise(N, 1 / 20, 17))
    height = np.where(sea > 0, np.maximum(floor, -1.6), height)
    height = np.where((lakes > 0) & (sea <= 0), 0.03 - 0.25 * np.clip(lakes, 0, 1.2), height)
    height = np.where((rivers > 0) & (sea <= 0) & (lakes <= 0), 0.03 - 0.12 * np.clip(rivers * 4, 0, 1), height)
    height = height.astype(np.float32)

    forest = distance(maps["forest"], 2) + ragged * 0.45
    np.savez(folder / "terrain.npz", height=height, sea=sea.astype(np.float32), lakes=lakes.astype(np.float32),
             rivers=rivers.astype(np.float32), forest=forest.astype(np.float32), chain=chain.astype(np.float32),
             flow=flow, lava=lava, climate=maps["climate"], province=maps["province"])
    low, high = HEIGHT_RANGE
    Image.fromarray(((height - low) / (high - low)).clip(0, 1).__mul__(65535).astype(np.uint16)).save(folder / "height.png")

    gy, gx = np.gradient(height, SIDE / N)
    lit = ((-gx * -0.6 + gy * 0.6 + 0.8) / np.sqrt(gx ** 2 + gy ** 2 + 1)).clip(0, 1.2)
    ground = np.where(water[..., None], np.array([40, 70, 100]), np.array([150, 150, 130]))
    ground = np.where((forest > 0)[..., None] & ~water[..., None], np.array([60, 90, 50]), ground)
    Image.fromarray((ground * lit[..., None]).clip(0, 255).astype(np.uint8)).save(folder / "hillshade.png")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), "--again" in sys.argv)
