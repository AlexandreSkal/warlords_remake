# /// script
# dependencies = ["numpy", "scipy", "pillow"]
# ///
"""Where the castle or the landmark of each province stands: uv run places.py <folder of terrain.py> <region folder of the whole world>

Writes places.json beside this file: x, y and z in units of the world (east, north, up), how wide its open ground is and what stands there.
The landmark is chosen here from the stage and the climate; `kind` may be changed by hand, a new run keeps it.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

HERE = Path(__file__).parent
DATA = HERE.parents[4] / "content/world/etheria.json"
CASTLE, LANDMARK = 3.0, 1.35      # units
BY_GOAL = {"raze": "tower", "hold": "tower", "treasure": "ruin", "boss": "ruin", "stockpile": "mine", "keep": "village", "survive": "tower", "escort": "village"}
BY_RACE = {"Orcs": "totem", "Humans": "village", "Dwarves": "mine", "Dark Dwarves": "mine", "Undead": "ruin", "Daemons": "ruin"}


def main(world, whole):
    province = np.load(world / "terrain.npz")["province"]
    height = np.load(whole / "region.npz")["height"]
    n = province.shape[0]
    cell = 200 / n
    assert height.shape == province.shape
    gy, gx = np.gradient(nd.gaussian_filter(height, 4), cell)
    slope = np.hypot(gx, gy)
    file = HERE / "places.json"
    kept = {place["id"]: place["kind"] for place in json.loads(file.read_text())["places"]} if file.exists() else {}
    places = []
    for row in json.loads(DATA.read_text())["provinces"]:
        wide = CASTLE if row["capital"] else LANDMARK
        rows, columns = np.nonzero(province == row["number"])
        top, left = max(rows.min() - 2, 0), max(columns.min() - 2, 0)
        cut = np.s_[top:rows.max() + 3, left:columns.max() + 3]
        inside = province[cut] == row["number"]
        edge = nd.distance_transform_edt(np.pad(inside, 1))[1:-1, 1:-1] * cell
        dry = nd.distance_transform_edt(height[cut] > 0.005) * cell
        # Far from the border, dry all round and not on a slope.
        worth = np.minimum(edge, 5) * 0.5 + np.minimum(dry, wide * 0.9) * 2 - 2.2 * nd.gaussian_filter(slope[cut], wide / 3 / cell) - 0.5 * np.maximum(height[cut] - 0.8, 0)
        worth[~inside | (height[cut] < 0.01)] = -99
        y, x = np.unravel_index(worth.argmax(), worth.shape)
        around = height[max(top + y - 8, 0):top + y + 9, max(left + x - 8, 0):left + x + 9]
        kind = "castle" if row["capital"] else kept.get(row["id"]) or BY_GOAL.get(row["stage"]["goal"]) or BY_RACE.get(row["race"], "village")
        places.append({"id": row["id"], "kind": kind, "x": round((left + x + 0.5) * cell - 100, 2), "y": round(100 - (top + y + 0.5) * cell, 2),
                       "z": round(float(max(np.median(around), 0.05)), 3), "wide": wide})
    file.write_text('{"places": [\n' + ",\n".join(json.dumps(place) for place in places) + "\n]}\n")
    print(len(places), "places")


if __name__ == "__main__":
    main(Path(sys.argv[1]).expanduser(), Path(sys.argv[2]).expanduser())
