# /// script
# dependencies = ["numpy", "scipy", "pillow"]
# ///
"""Borders and places on the tiles: uv run lines.py <folder of terrain.py> <region folder of the whole world> <folder of figures.py>

Writes content/world/etheria/atlas/: borders.json as provinces.py does, in points of a tenth of a unit, with `places` (where the figure of each
province stands, by id) and `villages`, regions.png and the figures. The game reads them in place of those of the first map (T716).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).parents[1]))
from borders import NONE, tidy, trace  # noqa: E402

OUT = Path(__file__).parents[5] / "content/world/etheria/atlas"
STEEP = math.radians(48)                          # as in render.py
POINTS, FINE = 10, 20                             # points of the map and traced pixels for a unit
WIDE, HIGH = 200, 200 * math.sin(STEEP)           # units of the picture


def seen(province, height, fine=FINE):
    """The number of the province at each pixel of the picture. A row nearer to the camera hides those behind it."""
    wide, high = WIDE * fine, int(HIGH * fine)
    n = province.shape[0]
    columns = ((np.arange(wide) + 0.5) / wide * n).astype(int)
    rows = np.arange(n * 2)
    ground = np.maximum(nd.zoom(height, (2, 1), order=1), 0)[:, columns]
    numbers = province[rows // 2][:, columns]
    y = ((rows + 0.5) / (2 * n) * 200)[:, None] * math.sin(STEEP) - ground * math.cos(STEEP)
    y = np.clip((y * fine).astype(int), 0, high - 1)
    picture = np.full((high, wide), NONE, np.uint8)
    across = np.arange(wide)
    for row in range(1, 2 * n):
        first, last = y[row - 1], y[row]
        for step in range(int((last - first).max()) + 1):
            ok = first + step <= last
            picture[(first + step)[ok], across[ok]] = numbers[row][ok]
    clean = nd.median_filter(picture, 7)
    return tidy(clean, 2500)          # a slope that looks out between two mountains is no land of its own


def main(world, whole, figures):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "figures").mkdir(exist_ok=True)
    province, height = np.load(world / "terrain.npz")["province"], np.load(whole / "region.npz")["height"]
    picture = seen(province, height)
    data = json.loads((OUT.parents[1] / "etheria.json").read_text())["provinces"]
    lost = {row["number"] for row in data} - set(np.unique(picture).tolist())
    assert not lost, f"hidden by mountains: {lost}"
    shapes, lines = trace(picture, POINTS / FINE)
    places, number_of = {}, {row["id"]: row["number"] for row in data}
    for place in json.loads((Path(__file__).parent / "places.json").read_text())["places"]:
        x, y = place["x"] + 100, (100 - place["y"]) * math.sin(STEEP) - place["z"] * math.cos(STEEP)
        if place["kind"] == "castle":
            places[place["id"]] = {"at": [round(x * POINTS, 1), round(y * POINTS, 1)], "figure": "castle"}
            continue
        # No landmarks for now (owner, 2026-12-31): the banner and the sword stand in the middle of what is seen of the land.
        inside = np.pad(picture == number_of[place["id"]], 1)
        rows, columns = np.nonzero(inside)
        deep = nd.distance_transform_edt(inside)
        off = np.hypot(rows - rows.mean(), columns - columns.mean())
        best = (np.minimum(deep[rows, columns], 0.7 * deep.max()) - 0.25 * off).argmax()
        places[place["id"]] = {"at": [round((columns[best] - 0.5) * POINTS / FINE, 1), round((rows[best] - 0.5) * POINTS / FINE, 1)], "figure": ""}
    villages, cell = [], 200 / height.shape[0]
    for each in json.loads((Path(__file__).parent / "details.json").read_text())["villages"]:
        up = max(float(height[int((100 - each["y"]) / cell), int((each["x"] + 100) / cell)]), 0)
        villages.append({"at": [round((each["x"] + 100) * POINTS, 1), round(((100 - each["y"]) * math.sin(STEEP) - up * math.cos(STEEP)) * POINTS, 1)], "figure": each["figure"]})
    drawn = [json.dumps(line) for line in sorted(lines)]
    (OUT / "borders.json").write_text(f'{{"format": "warlords-map-borders", "version": 1, "width": {WIDE * POINTS}, "height": {round(HIGH * POINTS)},\n"shapes": {{\n'
        + ",\n".join(f'"{number}": "{path}"' for number, path in sorted(shapes.items())) + '\n},\n"borders": [\n' + ",\n".join(drawn)
        + '\n],\n"places": {\n' + ",\n".join(f'"{key}": {json.dumps(value)}' for key, value in places.items())
        + '\n},\n"villages": [\n' + ",\n".join(json.dumps(each) for each in villages) + "\n]}\n")
    Image.fromarray(np.stack([picture[::4, ::4]] * 3, -1)).save(OUT / "regions.png", optimize=True)
    about = json.loads((figures / "figures.json").read_text())
    about = {name: figure for name, figure in about.items() if name.startswith(("castle-", "village-"))}
    for name, figure in about.items():
        image = np.asarray(Image.open(figures / f"{name}.png").convert("RGBA")).astype(np.float32)
        image[..., 3] = np.clip((image[..., 3] - 14) / (255 - 14) * 255, 0, 255)          # the plane that catches the shadow leaves a faint veil
        Image.fromarray(image.round().astype(np.uint8)).save(OUT / "figures" / f"{name}.png", optimize=True)
        figure["wide"], figure["high"] = round(figure["wide"] * POINTS, 2), round(figure["high"] * POINTS, 2)
    (OUT / "figures.json").write_text(json.dumps({"about": "Size in points of borders.json; foot is where in the picture the figure stands.", "figures": about}, indent=1) + "\n")
    print(len(shapes), "provinces,", len(lines), "lines")


if __name__ == "__main__":
    main(*(Path(part).expanduser() for part in sys.argv[1:4]))
