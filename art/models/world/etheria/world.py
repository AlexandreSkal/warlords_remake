# /// script
# dependencies = ["numpy", "scipy", "pillow"]
# ///
"""Put the new lands of world.json around the old map: uv run world.py <folder with maps.npz>

Writes world.npz, 3072x3072: the old map of extract.py untouched in the middle, new coasts, chains, woods, climates and
provinces around it. Province numbers: 0 to 66 as in WBC2, new ones from 100 in the order of world.json, 255 is the sea.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).parent))
from terrain import noise, smoothstep

OLD = 1536
CLIMATES = ("desert", "gold", "frost", "ash", "jungle", "swamp")
BIOMES = {"ice": {"frost": 1.0}, "taiga": {"frost": 0.42}, "desert": {"desert": 1.0}, "savanna": {"gold": 1.0, "desert": 0.2},
          "jungle": {"jungle": 1.0}, "swamp": {"swamp": 1.0}, "steppe": {"gold": 0.75, "desert": 0.36}, "highland": {"frost": 0.12}, "isles": {"jungle": 0.5}}


def load_plan():
    return json.loads(Path(__file__).with_name("world.json").read_text())


def old_climates(colour):
    """What the colours of the old map say about its land."""
    red, green, blue = np.moveaxis(colour, -1, 0)
    light = colour.mean(-1)
    v = np.linspace(0, 1, len(light))[:, None]
    desert = smoothstep(0.92, 1.12, red / green)
    gold = smoothstep(0.80, 0.92, red / green) * smoothstep(78, 95, light) * smoothstep(0.52, 0.42, blue / green) * (1 - desert)
    frost = smoothstep(0.55, 0.66, blue / green) * smoothstep(74, 88, light) * smoothstep(0.38, 0.30, v)
    ash = smoothstep(0.60, 0.72, blue / green) * smoothstep(0.78, 0.92, red / green) * (1 - frost) * (1 - desert)
    zero = np.zeros_like(light)
    return np.stack([desert, gold, frost, ash, zero, zero], -1)


def main(folder):
    plan, old = load_plan(), np.load(folder / "maps.npz")
    left, top, size = (plan["canvas"][key] for key in ("left", "top", "size"))
    inside = (slice(-top, -top + OLD), slice(-left, -left + OLD))
    outside = np.ones((size, size), bool)
    outside[inside] = False
    rows, columns = np.mgrid[0:size, 0:size].astype(np.float32)
    # Drawn with straight lines, then bent; nothing moves where it meets the old map.
    free = smoothstep(0, 60, nd.distance_transform_edt(outside).astype(np.float32))
    bend = [free * (26 * noise(size, 1 / 14, seed, 6, 0.55)) for seed in (41, 42)]

    def draw(shapes, kind="polygon", width=0):
        image = Image.new("L", (size, size))
        pen = ImageDraw.Draw(image)
        for shape in shapes:
            points = [(x - left, y - top) for x, y in shape]
            if kind == "polygon":
                pen.polygon(points, fill=255)
            else:
                pen.line(points, fill=255, width=width, joint="curve")
                for x, y in points:
                    pen.ellipse([x - width / 2, y - width / 2, x + width / 2, y + width / 2], fill=255)
        return np.asarray(image, np.float32) / 255

    def bent(mask, blur=0.0):
        mask = nd.gaussian_filter(mask, blur) if blur else mask
        return nd.map_coordinates(mask, [rows + bend[0], columns + bend[1]], order=1)

    land, biome = np.zeros((size, size), bool), np.zeros((size, size, len(CLIMATES)), np.float32)
    owner = np.full((size, size), -1, np.int16)
    for number, place in enumerate(plan["lands"]):
        shape = (bent(draw(place["coast"]), 2) > 0.5) & outside
        owner[shape & (owner < 0)] = number
        land |= shape
    sizes = np.bincount((labels := nd.label(land)[0]).ravel())
    land &= sizes[labels] > 120
    near = nd.distance_transform_edt(~land, return_distances=False, return_indices=True)
    spread = owner[near[0], near[1]]
    for number, place in enumerate(plan["lands"]):
        for name, amount in BIOMES[place["biome"]].items():
            biome[..., CLIMATES.index(name)] += amount * (spread == number)

    def paste(new, name, fill=None):
        result = new.astype(np.float32)
        result[inside] = old[name] if fill is None else fill
        return result

    sea = paste(outside & ~land, "sea") > 0.5
    old_biome = old_climates(old["colour"])
    # The paper is black at its torn sides: take the climate a little further in.
    old_biome[:, :70] = old_biome[:, 70:71]
    old_biome[:, -70:] = old_biome[:, -71:-70]
    biome[inside] = old_biome
    at_seam = np.clip(1 - np.abs(nd.distance_transform_edt(outside) - nd.distance_transform_edt(~outside)) / 230, 0, 1)
    at_seam = smoothstep(0.0, 0.8, at_seam)[..., None]
    wander = [45 * noise(size, 1 / 7, seed, 5, 0.6) for seed in (46, 47)]
    soft = np.stack([nd.map_coordinates(nd.gaussian_filter(biome[..., c], 80, truncate=2.5), [rows + wander[0], columns + wander[1]], order=1, mode="nearest") for c in range(len(CLIMATES))], -1)
    fringe = np.stack([bent(nd.gaussian_filter(biome[..., c], 9)) for c in range(len(CLIMATES))], -1)
    biome = np.where(outside[..., None], fringe, biome) * (1 - at_seam) + soft * at_seam

    mountain = np.zeros((size, size), np.float32)
    for chain in plan["chains"]:
        mountain = np.maximum(mountain, draw([chain["line"]], "line", chain["width"]) * chain["height"])
    mountain = paste(bent(mountain, 10) * outside * land, "mountain")
    forest = paste((bent(draw(plan["woods"]), 7) + 0.06 * noise(size, 1 / 60, 48, 4, 0.6) > 0.5) & land, "forest") > 0.5
    lakes = paste((bent(draw(plan["lakes"]), 9) > 0.5) & nd.binary_erosion(land | ~outside, iterations=6), "lakes") > 0.5

    corner = np.zeros_like(sea)                                 # slivers of sea in the torn corners of the paper
    corner[inside][:60] = lakes[inside][:60]
    sea, lakes = sea | corner, lakes & ~corner

    # Provinces: the old ones to the old edge, the new ones round their points.
    region = old["province"].astype(np.int16)
    known = nd.distance_transform_edt(region == 255, return_distances=False, return_indices=True)
    region = np.where(old["sea"], 255, region[known[0], known[1]])
    full = np.full((size, size), 255, np.int16)
    full[inside] = region
    best = np.full((size, size), np.inf, np.float32)
    ids = [place["id"] for place in plan["lands"]]
    wobble = [22 * noise(size, 1 / 12, seed, 5, 0.6) for seed in (43, 44)]
    for number, place in enumerate(plan["provinces"]):
        x, y = place["at"][0] - left, place["at"][1] - top
        away = np.hypot(columns + wobble[0] - x, rows + wobble[1] - y)
        mine = land & (owner == ids.index(place["land"])) & (away < best)
        full[mine] = 100 + number
        best[mine] = away[mine]

    # No border runs straight along the edge of the old map: its outer provinces reach a little into the new land.
    seam = nd.distance_transform_edt(outside, return_indices=True)
    reach = np.maximum(6, 46 + 52 * noise(size, 1 / 6, 45, 6, 0.6))
    beside = full[seam[1][0], seam[1][1]]
    full = np.where(land & (seam[0] < reach) & (beside != 255), beside, full)

    relief = np.zeros((size, size), np.float32)
    relief[inside] = old["relief"]
    rivers = np.zeros((size, size), bool)
    rivers[inside] = old["rivers"]
    np.savez(folder / "world.npz", sea=sea, lakes=lakes, rivers=rivers, forest=forest, mountain=mountain, relief=relief,
             biome=biome.astype(np.float32), province=full, outside=outside)
    tint = np.random.default_rng(3).integers(70, 230, (400, 3))
    show = tint[full] * 0.55 + mountain[..., None] * 90 + forest[..., None] * np.array([-40, 30, -40])
    show[sea] = (30, 60, 90)
    show[lakes | rivers] = (60, 140, 200)
    Image.fromarray(show.clip(0, 255).astype(np.uint8)).resize((1400, 1400)).save(folder / "world-plan.png")
    Image.fromarray((np.stack([biome[..., 0] + biome[..., 1] * 0.6 + biome[..., 2], biome[..., 4] + biome[..., 1] * 0.5 + biome[..., 2],
                               biome[..., 2] + biome[..., 5]], -1).clip(0, 1) * 255 * ~sea[..., None]).astype(np.uint8)).resize((1400, 1400)).save(folder / "climates.png")
    print("land", round(float((~sea).mean()), 3), "old", round(float((~sea & ~outside).mean()), 3))


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
