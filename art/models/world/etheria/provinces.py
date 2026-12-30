# /// script
# dependencies = ["numpy", "scipy", "pillow"]
# ///
"""Bring the map into the province data: uv run provinces.py <folder with terrain.npz> <approved picture, 4:3> [--far]

content/world/etheria.json is written by hand: names, owner, tribute, bonus, stage. This fills only what the map knows, and keeps
the rest: at (where the name stands on the picture, 0 to 1), climate, size (share of all the land, in percent), land (neighbours
with a common border) and sea (neighbours by a sea route of the plan). --far: the picture was made from the far view of build.py (T631), with lower mountains. It also writes, beside it in etheria/:
map.jpg, the picture; borders.json, the shape of each province and each border once, as lines (T636); and regions.png, whose red channel is the number of the province at that place (255 is none).
"""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).parent))
import plane
from borders import tidy, trace
from climates import CLIMATES
from world import load_plan

CONTENT = Path(__file__).parents[4] / "content/world"
UNITS = 200.0                 # width of the world in build.py, where heights are in the same units
NONE = 255
LEAST = 25                    # pixels of the world: a shorter border is two corners that touch, and nobody marches there
WIDTH, HEIGHT = 2048, 1536    # the borders are traced on this; regions.png is half of it
SCRAP = 60                    # pixels: smaller pieces of a province are slopes hidden by a mountain
# The view "old" of build.py, 2400x1800, was cut twice before it went to Tripo: left, top, width, height, and each cut made 2048x1536.
CUTS = [(40, 30, 2320, 1740), (76, 108, 1900, 1425)]


def on_picture(height):
    """Column and row of regions.png for every point of the world on the traced picture, seen by the camera of the WBC2 screen."""
    n = height.shape[0]
    line = (np.arange(n) + 0.5) / n - 0.5
    eye = plane.camera()
    (_, back, up), pitch = eye["position"], eye["pitch"]
    ahead, above = -line[:, None] - back, height / UNITS - up
    depth = ahead * np.cos(pitch) - above * np.sin(pitch)
    rise = ahead * np.sin(pitch) + above * np.cos(pitch)
    lens = 0.5 / np.tan(np.radians(eye["fov"] / 2))
    x = (0.5 + line[None, :] / depth * lens - eye["shift_x"]) * 2400
    y = 900 - rise / depth * lens * 2400
    for left, top, wide, high in CUTS:
        x, y = (x - left) * 2048 / wide, (y - top) * 1536 / high
    return x * WIDTH / 2048, y * HEIGHT / 1536


def regions(province, height):
    x, y = (part.astype(int) for part in on_picture(height))
    seen = np.full((HEIGHT, WIDTH), NONE, np.uint8)
    for row in range(province.shape[0]):                          # from the far north to the near south, which hides it
        ok = (x[row] >= 0) & (x[row] < WIDTH) & (y[row] >= 0) & (y[row] < HEIGHT)
        seen[y[row][ok], x[row][ok]] = province[row][ok]
    for _ in range(2):                                            # points that no part of the land fell on, and ragged edges
        clean = nd.median_filter(seen, 5)
        seen = np.where((clean == NONE) | np.isin(clean, np.unique(province)), clean, seen).astype(np.uint8)
    return tidy(seen, SCRAP)


def borders(province):
    found = Counter()
    for a, b in ((province[:, :-1], province[:, 1:]), (province[:-1], province[1:])):
        touch = (a != b) & (a != NONE) & (b != NONE)
        found.update(zip(np.minimum(a, b)[touch].tolist(), np.maximum(a, b)[touch].tolist()))
    return {pair for pair, length in found.items() if length >= LEAST}


def written(value, indent=0):
    """JSON with short lists and objects on one line, so that a change of one province is a small diff."""
    flat = json.dumps(value, ensure_ascii=False)
    if not isinstance(value, (dict, list)) or len(flat) + indent <= 150:
        return flat
    pad = " " * (indent + 2)
    if isinstance(value, dict):
        parts = [pad + json.dumps(key) + ": " + written(part, indent + 2) for key, part in value.items()]
    else:
        parts = [pad + written(part, indent + 2) for part in value]
    left, right = "{}" if isinstance(value, dict) else "[]"
    return left + "\n" + ",\n".join(parts) + "\n" + " " * indent + right


def main(folder, picture, far=False):
    terrain, plan = np.load(folder / "terrain.npz"), load_plan()
    province, height, climate = terrain["province"], terrain["height"], terrain["climate"]
    file = CONTENT / "etheria.json"
    data = json.loads(file.read_text())
    rows = {row["number"]: row for row in data["provinces"]}
    number_of = {row["name"]: row["number"] for row in rows.values()}
    on_map = set(np.unique(province).tolist()) - {NONE}
    assert on_map == set(rows), f"on the map or in the data only: {on_map ^ set(rows)}"

    sea = {tuple(sorted((number_of[a], number_of[b]))) for a, b in plan["sea_routes"]}
    land = borders(province) - sea
    if far:
        height = plane.far_height(height, terrain["rivers"], terrain["sea"])
    seen = regions(province, height)
    coarse, kinds = province[::4, ::4], climate.argmax(-1)
    all_land = (province != NONE).sum()
    for number, row in rows.items():
        inside = nd.distance_transform_edt(np.pad(seen == number, 1))[1:-1, 1:-1]
        assert inside.max() >= 3, f"{row['name']} cannot be clicked on the picture"
        y, x = np.unravel_index(inside.argmax(), inside.shape)
        row["at"] = [round((int(x) + 0.5) / WIDTH, 4), round((int(y) + 0.5) / HEIGHT, 4)]
        row["climate"] = CLIMATES[np.bincount(kinds[coarse == number]).argmax()]
        row["size"] = round(float((province == number).sum() / all_land * 100), 2)
        for key, pairs in (("land", land), ("sea", sea)):
            row[key] = sorted(rows[b if a == number else a]["id"] for a, b in pairs if number in (a, b))
    order = ["id", "number", "name", "description", "realm", "race", "owner", "capital", "tribute", "bonus", "stage", "climate", "at", "size", "land", "sea"]
    data["provinces"] = [{key: row[key] for key in order if key in row} for row in data["provinces"]]
    file.write_text(written(data) + "\n")
    (CONTENT / "etheria").mkdir(exist_ok=True)
    Image.fromarray(np.stack([seen[::2, ::2]] * 3, -1)).save(CONTENT / "etheria/regions.png", optimize=True)
    size = Image.open(picture).size
    shapes, lines = trace(seen, size[0] / WIDTH)
    parts = [f'"{number}": "{path}"' for number, path in sorted(shapes.items())]
    drawn = [json.dumps(line) for line in sorted(lines)]
    (CONTENT / "etheria/borders.json").write_text(f'{{"format": "warlords-map-borders", "version": 1, "width": {size[0]}, "height": {size[1]},\n"shapes": {{\n'
        + ",\n".join(parts) + '\n},\n"borders": [\n' + ",\n".join(drawn) + "\n]}\n")
    Image.open(picture).convert("RGB").save(CONTENT / "etheria/map.jpg", quality=88)
    print(len(rows), "provinces,", len(land), "borders,", len(sea), "sea routes")
    print("one way in only:", [row["name"] for row in rows.values() if len(row["land"] + row["sea"]) < 2])


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), "--far" in sys.argv)
