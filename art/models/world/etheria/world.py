# /// script
# dependencies = ["numpy", "scipy", "pillow"]
# ///
"""Lay the old map on the larger world and add what world.json says: uv run world.py <folder with maps.npz>

Writes world.npz, 3072x3072: water, woods, chains, climates and provinces. Province numbers: 0 to 66 as in WBC2, new ones from
100 in the order of world.json, 255 is the sea. Climates are kept at a quarter of the size, in the order of CLIMATES.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).parent))
import plane
import stretch
from climates import CLIMATES
from terrain import noise, smoothstep

OLD, N = 1536, stretch.SIZE


def load_plan():
    return json.loads(Path(__file__).with_name("world.json").read_text())


def load_old(folder, plan, campaign):
    """The maps of WBC2 and where its names stand, with the isles moved that the plan moves."""
    old = {name: value.copy() for name, value in np.load(folder / "maps.npz").items()}
    places = {row["id"]: [part * OLD for part in plane.to_map(row["x"], row["y"])] for row in json.loads(campaign.read_text())}
    for move in plan["moves"]:
        right, down = move["by"]
        isles = nd.binary_dilation((old["province"] == move["province"]) & ~old["sea"], iterations=3)
        there = np.roll(isles, (down, right), (0, 1))
        for name, value in old.items():
            taken = np.roll(value, (down, right), (0, 1))[there]
            value[isles] = {"sea": True, "province": 255}.get(name, 0) if name not in ("colour", "hidden") else value[isles]
            value[there] = taken
        places[move["province"]] = [places[move["province"]][0] + right, places[move["province"]][1] + down]
    return old, places


def polygons(shapes):
    image = Image.new("L", (N, N))
    for shape in shapes:
        ImageDraw.Draw(image).polygon([tuple(map(float, stretch.to_world(x, y))) for x, y in shape], fill=255)
    return np.asarray(image, np.float32) / 255


def lines(chains):
    result = np.zeros((N, N), np.float32)
    for chain in chains:
        image = Image.new("L", (N, N))
        pen, wide = ImageDraw.Draw(image), chain["width"] * 1.9
        points = [tuple(map(float, stretch.to_world(x, y))) for x, y in chain["line"]]
        pen.line(points, fill=255, width=int(wide), joint="curve")
        for x, y in points:
            pen.ellipse([x - wide / 2, y - wide / 2, x + wide / 2, y + wide / 2], fill=255)
        result = np.maximum(result, np.asarray(image, np.float32) / 255 * chain["height"])
    return result


def main(folder, campaign):
    plan = load_plan()
    old, label = load_old(folder, plan, campaign)
    rows, columns = np.mgrid[0:N, 0:N].astype(np.float32)
    bend = [46 * noise(N, 1 / 10, seed, 6, 0.58) for seed in (41, 42)]          # for what is drawn with straight lines
    soft = [11 * noise(N, 1 / 24, seed, 5, 0.6) for seed in (51, 52)]           # old coasts only get finer bays
    x_old, y_old = stretch.to_old(columns[0] + 0.0, rows[:, 0] + 0.0)

    def lay(mask, order=1, blur=1.0, move=soft):
        """Part of the old map on the world."""
        source = nd.gaussian_filter(mask.astype(np.float32), blur) if order else mask
        x, y = stretch.to_old(columns + move[1], rows + move[0])
        return nd.map_coordinates(source, [y, x], order=order, mode="nearest")

    def bent(mask, blur):
        return nd.map_coordinates(nd.gaussian_filter(mask, blur), [rows + bend[0], columns + bend[1]], order=1)

    # Land: the old one up to an outer coast close behind the mountains, and the new ones.
    in_x, in_y = np.minimum(x_old, OLD - x_old)[None, :], np.minimum(y_old + 20, OLD - 4 - y_old)[:, None]
    in_paper = np.minimum(in_x, in_y).astype(np.float32)
    corner = 300 - np.hypot(np.clip(320 - in_x, 0, None), np.clip(320 - in_y, 0, None))      # the paper of WBC2 curls up in its corners
    in_paper = np.minimum(in_paper, corner + 20)
    old_land = (lay(~old["sea"]) > 0.5) & (in_paper > 32 + 20 * noise(N, 1 / 9, 53, 6, 0.6) + 26 * noise(N, 1 / 3.5, 54, 3))
    new_land, owner = np.zeros((N, N), bool), np.full((N, N), -1, np.int16)
    for number, land in enumerate(plan["lands"]):
        shape = (bent(polygons(land["coast"]), 6) > 0.5) & ~old_land
        owner[shape & (owner < 0)] = number
        new_land |= shape
    land = old_land | new_land
    sizes = np.bincount((labels := nd.label(land)[0]).ravel())
    land &= sizes[labels] > 500
    pools = nd.label(~land)[0]                                               # slivers of sea left between old and new coast
    sizes = np.bincount(pools.ravel())
    filled = ~land & (sizes[pools] < 9000)
    land |= filled
    sea = ~land
    new_land &= land

    # Provinces: old ones by their place, those taken from them round their own points.
    region = old["province"].astype(np.int16)
    near = nd.distance_transform_edt(region == 255, return_distances=False, return_indices=True)
    full = lay(region[near[0], near[1]], order=0, move=[2.2 * item for item in soft]).astype(np.int16)
    wobble = [34 * noise(N, 1 / 10, seed, 6, 0.6) for seed in (43, 44)]

    def away(x, y):
        x, y = stretch.to_world(x, y)
        return np.hypot(columns + wobble[0] - x, rows + wobble[1] - y)

    best = np.full((N, N), np.inf, np.float32)
    names = [item["id"] for item in plan["lands"]]
    for number, item in enumerate(plan["lands"]):
        if "into" in item:
            full[owner == number] = item["into"]
    from_old = full.copy()
    for number, place in enumerate(plan["provinces"]):
        if "from" in place:
            mine = ~new_land & (from_old == place["from"])
            rival = np.minimum(best, away(*label[place["from"]]))
        else:
            mine, rival = new_land & (owner == names.index(place["land"])), best
        here = away(*place["at"])
        mine &= here < rival
        full[mine] = 100 + number
        best[mine] = here[mine]
    # Scraps cut off from the rest of their province go to a neighbour.
    for number in np.unique(full):
        pieces, count = nd.label(full * land == number if number else (full == 0) & land)
        if count > 1:
            sizes = np.bincount(pieces.ravel())
            scrap = (sizes[pieces] < 0.12 * sizes[1:].max()) & (pieces > 0)
            touching = nd.label(land)[0]                                      # isles stay with their province
            scrap &= np.isin(touching, np.unique(touching[(pieces > 0) & (sizes[pieces] == sizes[1:].max())]))
            full[scrap] = -1
    near = nd.distance_transform_edt((full < 0) | sea, return_distances=False, return_indices=True)
    full = np.where((full < 0) | filled, full[near[0], near[1]], full)

    # Climates follow the realms.
    climate_of = np.zeros(400, np.int16)
    realm_of = {realm["id"]: realm for realm in plan["realms"]}
    for realm in plan["realms"]:
        for number in realm["provinces"]:
            climate_of[number] = CLIMATES.index(realm["climate"])
    for item in plan["climates"]:
        climate_of[item["province"]] = CLIMATES.index(item["climate"])
    for number, place in enumerate(plan["provinces"]):
        climate_of[100 + number] = CLIMATES.index(place.get("climate", realm_of[place["realm"]]["climate"]))
    near = nd.distance_transform_edt(sea, return_distances=False, return_indices=True)      # a climate does not cross a strait
    shore = full[near[0], near[1]]
    drift = [40 * noise(N, 1 / 8, seed, 6, 0.65) for seed in (46, 47)]
    kind = nd.map_coordinates(climate_of[shore], [rows + drift[0], columns + drift[1]], order=0, mode="nearest")[::4, ::4]
    climate = np.stack([nd.gaussian_filter((kind == number).astype(np.float32), 7) for number in range(len(CLIMATES))], -1)

    mountain = np.maximum(lay(old["mountain"], blur=3), bent(lines(plan["chains"]), 9)) * land
    forest = ((lay(old["forest"], blur=2, move=[3.5 * item for item in soft]) > 0.5) | (bent(polygons(plan["woods"]), 8) + 0.06 * noise(N, 1 / 60, 48, 4, 0.6) > 0.5)) & land
    deep = nd.binary_erosion(land, iterations=8)
    lakes = ((lay(old["lakes"], blur=2) > 0.5) | (bent(polygons(plan["lakes"]), 9) > 0.45)) & deep
    rivers = (lay(nd.binary_dilation(old["rivers"]), blur=1.2) > 0.62) & land & ~new_land
    drawn = [{"height": 1, "width": 5, "line": line} for line in plan["rivers"]]
    rivers |= (bent(lines(drawn), 1.5) > 0.4) & land
    full[sea] = 255
    np.savez(folder / "world.npz", sea=sea, lakes=lakes, rivers=rivers, forest=forest, mountain=mountain.astype(np.float32),
             relief=lay(old["relief"]) * ~new_land, climate=climate, province=full, old_land=old_land)

    tint = np.random.default_rng(3).integers(70, 230, (400, 3))
    show = tint[full] * 0.6 + mountain[..., None] * 90
    show[forest] *= [0.6, 0.9, 0.6]
    show[sea] = (30, 60, 90)
    show[lakes | rivers] = (60, 140, 200)
    Image.fromarray(show.clip(0, 255).astype(np.uint8)).resize((1400, 1400)).save(folder / "world-plan.png")
    print("land", round(float(land.mean()), 3), "of it new", round(float(new_land.sum() / land.sum()), 3))


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
