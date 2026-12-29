# /// script
# dependencies = ["numpy", "scipy", "pillow"]
# ///
"""Check the world: uv run verify.py <folder with maps.npz, terrain.npz>. Fails when a check fails.

1. The old map: the land of the finished terrain is where the picture of WBC2 has it. 2. Every name of WBC2 stands on its own
province. 3. Every new province is one piece of land of a useful size. 4. Every province can be reached, by land or by a sea route.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).parent))
import plane
from world import OLD, load_plan


def main(folder, campaign):
    plan, failed = load_plan(), []
    old, terrain = np.load(folder / "maps.npz"), np.load(folder / "terrain.npz")
    province, height = terrain["province"], terrain["height"]
    left, top = plan["canvas"]["left"], plan["canvas"]["top"]
    inside = (slice(-top, -top + OLD), slice(-left, -left + OLD))
    names = {row["id"]: row["name"] for row in json.loads(campaign.read_text())}
    points = {row["id"]: plane.to_map(row["x"], row["y"]) for row in json.loads(campaign.read_text())}
    names |= {100 + i: place["name"] for i, place in enumerate(plan["provinces"])}

    def check(good, text):
        print("ok  " if good else "FAIL", text)
        if not good:
            failed.append(text)

    seen = ~old["hidden"] & (np.mgrid[0:OLD, 0:OLD][0] > 60)
    same = ((height[inside] > 0) == ~(old["sea"] | old["lakes"] | old["rivers"]))[seen].mean()
    check(same > 0.985, f"old coast, lakes and rivers: {same:.2%} of the map agrees with the picture")
    lost = [names[i] for i in range(67) if not (province == i).any()]
    check(not lost, f"all 67 old provinces are there {lost}")
    wrong = []
    for number, (u, v) in points.items():
        x, y = int(u * OLD), int(v * OLD)
        near = province[inside][max(0, y - 40):y + 40, max(0, x - 40):x + 40]
        if number not in near:
            wrong.append(names[number])
    check(not wrong, f"names of WBC2 stand on their province {wrong}")
    smallest = ("", 1e9)
    for number in range(100, 100 + len(plan["provinces"])):
        labels, count = nd.label(province == number)
        sizes = np.sort(np.bincount(labels.ravel())[1:])[::-1]
        isles = names[number] in ("Corsair Isles", "Pearl Isles", "Isle of Mists")
        if not count or (not isles and sizes[0] < 0.9 * sizes.sum()):
            check(False, f"{names[number]} is in pieces {sizes[:4]}")
        smallest = min(smallest, (names[number], int(sizes.sum())), key=lambda item: item[1])
    middle = int(np.median([(province == i).sum() for i in range(67)]))
    check(smallest[1] > 2500, f"smallest new province: {smallest}, the middle one of WBC2 has {middle}")

    links = set()
    for step in (1, 3):                                    # 3 pixels: the thin lines between the old provinces
        for a, b in ((province[:, :-step], province[:, step:]), (province[:-step], province[step:])):
            pair = np.stack([a, b], -1)[(a != b) & (a != 255) & (b != 255)]
            links |= {tuple(sorted(row)) for row in np.unique(pair, axis=0).tolist()}
    ids = {name: number for number, name in names.items()}
    links |= {tuple(sorted((ids[a], ids[b]))) for a, b in plan["sea_routes"]}
    rows = json.loads(campaign.read_text())
    links |= {tuple(sorted((row["id"], other))) for row in rows for other in row["neighbours"]}
    reached, front = {19}, [19]
    while front:
        here = front.pop()
        for a, b in links:
            for one, other in ((a, b), (b, a)):
                if one == here and other not in reached:
                    reached.add(other)
                    front.append(other)
    missing = [names[i] for i in names if i not in reached]
    check(not missing, f"{len(reached)} of {len(names)} provinces can be reached from Siria {missing}")
    if failed:
        raise SystemExit(f"{len(failed)} checks failed")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
