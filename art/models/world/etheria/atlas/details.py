# /// script
# dependencies = ["numpy", "scipy", "scikit-image"]
# ///
"""Roads, small villages and wonders of nature on the campaign map (T716): uv run details.py <folder of terrain.py> <region folder of the whole world>

Writes details.json beside this file, in units of the world (east, north). region.py lays the roads and the wonders into the land, render.py
sets the bridges, lines.py hands the villages to the game, which draws them over the tiles: they can change without a new render.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as nd
from skimage.graph import route_through_array

HERE = Path(__file__).parent
DATA = HERE.parents[4] / "content/world/etheria.json"
GRID, CELL = 1024, 200 / 1024
CRATERS = [{"x": 83.0, "y": -2.4, "radius": 2.3}]
# race: provinces with villages and how many. Few, to try them (owner, 2026-12-31).
VILLAGES = {"orcs": {"western-kor": 2, "kor": 2, "riders-road": 1}}
FORMS = 3                                        # figures of villages for each race, see figures.py
APART = 4.0                                      # units between a village and a castle, a banner or another village


def cell_of(x, y):
    return min(GRID - 1, max(0, int((100 - y) / CELL))), min(GRID - 1, max(0, int((x + 100) / CELL)))


def shrink(a, way):
    times = a.shape[0] // GRID
    return way(a[:GRID * times, :GRID * times].reshape(GRID, times, GRID, times), axis=(1, 3))


def main(world, whole):
    land, height = np.load(world / "terrain.npz"), np.load(whole / "region.npz")["height"]
    high = shrink(height, np.mean)
    sea, lakes, rivers = (shrink(land[name], np.max) for name in ("sea", "lakes", "rivers"))
    gy, gx = np.gradient(nd.gaussian_filter(high, 1), CELL)
    slope = np.hypot(gx, gy)
    east, north = np.meshgrid((np.arange(GRID) + 0.5) * CELL - 100, 100 - (np.arange(GRID) + 0.5) * CELL)
    rng = np.random.default_rng(12)
    wander = nd.gaussian_filter(rng.standard_normal((GRID, GRID)), 4)
    wander /= wander.std()
    closed = (sea > -0.35) | (lakes > -0.15)
    for crater in CRATERS:
        closed |= np.hypot(east - crater["x"], north - crater["y"]) < crater["radius"] * 1.6
    cost = 1 + 14 * np.clip(slope - 0.12, 0, 1.2) + 1.2 * np.clip(high - 0.4, 0, 2) + 0.35 * wander.clip(-2, 2)
    cost = np.where(rivers > -0.05, 9, cost)                      # one crosses a river seldom and straight
    cost = np.where(closed, 400, np.maximum(cost, 0.4))

    places = {place["id"]: place for place in json.loads((HERE / "places.json").read_text())["places"]}
    provinces = json.loads(DATA.read_text())["provinces"]
    links = sorted({tuple(sorted((row["id"], other))) for row in provinces for other in row["land"]},
                   key=lambda pair: math.dist(*[(places[i]["x"], places[i]["y"]) for i in pair]))
    # The shortest links first; a later road joins one that is there.
    used, roads, left_out = np.zeros((GRID, GRID), bool), [], 0
    for one, other in links:
        start, end = (cell_of(places[i]["x"], places[i]["y"]) for i in (one, other))
        top, left = (max(0, min(a, b) - 40) for a, b in zip(start, end))
        cut = np.s_[top:max(start[0], end[0]) + 41, left:max(start[1], end[1]) + 41]
        way, total = route_through_array(np.where(used[cut], 0.25, cost[cut]), (start[0] - top, start[1] - left), (end[0] - top, end[1] - left), geometric=True)
        way = np.array(way) + (top, left)
        fresh = ~used[way[:, 0], way[:, 1]]
        if cost[way[:, 0], way[:, 1]][fresh].sum() > 5.5 * math.dist(start, end) + 40:
            left_out += 1                                         # over the peaks there is no road
            continue
        pieces, count = nd.label(fresh)
        for number in range(1, count + 1):
            at = np.flatnonzero(pieces == number)
            part = way[max(at[0] - 1, 0):at[-1] + 2]              # up to the road it joins
            if len(part) < 4:
                continue
            line = np.stack([(part[:, 1] + 0.5) * CELL - 100, 100 - (part[:, 0] + 0.5) * CELL], -1)
            soft = nd.gaussian_filter1d(line, 3.6, axis=0, mode="nearest")
            soft[0], soft[-1] = line[0], line[-1]
            keep = np.unique(np.r_[0:len(soft):2, len(soft) - 1])
            roads.append(np.round(soft[keep], 2).tolist())
        used[way[:, 0], way[:, 1]] = True

    villages, number_of = [], {row["id"]: row["number"] for row in provinces}
    province = land["province"][::3, ::3][:GRID, :GRID]
    near_road, wet = nd.distance_transform_edt(~used) * CELL, (sea > -0.6) | (lakes > -0.6) | (rivers > -0.5) | closed
    dry = nd.distance_transform_edt(~wet) * CELL
    wood = shrink(land["forest"], np.max)
    for race, wanted in VILLAGES.items():
        for name, count in wanted.items():
            for _ in range(count):
                inside = province == number_of[name]
                border = nd.distance_transform_edt(inside) * CELL
                worth = np.minimum(border, 2.5) + np.minimum(dry, 1.5) - 8 * nd.gaussian_filter(slope, 3) - np.abs(near_road - 0.8) - 3 * (wood > -0.2) + 0.2 * wander
                for other in [*places.values(), *villages]:
                    away = np.hypot(east - other["x"], north - other["y"])
                    worth -= 6 * np.clip(APART - away, 0, None)
                worth[~inside] = -1e9
                row, column = np.unravel_index(worth.argmax(), worth.shape)
                villages.append({"figure": f"village-{race}-{len(villages) % FORMS + 1}", "province": name, "x": round(float(east[row, column]), 2),
                                 "y": round(float(north[row, column]), 2), "z": round(float(max(high[row, column], 0.02)), 3)})
    text = {"craters": CRATERS, "villages": villages, "roads": roads}
    (HERE / "details.json").write_text("{\n" + ",\n".join(f'"{key}": [\n' + ",\n".join(json.dumps(row) for row in rows) + "\n]" for key, rows in text.items()) + "\n}\n")
    print(len(roads), "roads,", left_out, "links without one,", villages)


if __name__ == "__main__":
    main(Path(sys.argv[1]).expanduser(), Path(sys.argv[2]).expanduser())
