# /// script
# dependencies = ["numpy", "scipy", "pillow"]
# ///
"""Check the world: uv run verify.py <folder with maps.npz, terrain.npz>. Fails when a check fails.

1. The land, lakes and rivers of WBC2 are still there, laid on the world by stretch.py. 2. The growth is inside the mountains.
3. Every name of WBC2 stands on its own province. 4. Every castle has the climate of its race. 5. Every new province is one piece
of land of a useful size. 6. Every province can be reached, by land or by a sea route.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).parent))
import plane
import stretch
from climates import CLIMATES
from world import OLD, load_plan

CASTLES = {"Bane's Citadel": "snow", "Ohtar": "horn", "Khaz-Tor": "coal", "Siria": "farm", "Firewoods": "feywild", "Kor": "badland", "Silvermyr": "greenwood",
           "Yrm": "dusk", "Lunarion": "silver", "Daros": "savanna", "Sundered Isle": "burnt", "Drak-Dum": "moor"}
BEHIND = (0, 7, 8, 17, 30, 31, 46, 66)                            # provinces of WBC2 outside its mountains


def main(folder, campaign):
    plan, failed = load_plan(), []
    old, terrain = np.load(folder / "maps.npz"), np.load(folder / "terrain.npz")
    province, height = terrain["province"], terrain["height"]
    names = {row["id"]: row["name"] for row in json.loads(campaign.read_text())}
    points = {row["id"]: stretch.to_world(*(part * OLD for part in plane.to_map(row["x"], row["y"]))) for row in json.loads(campaign.read_text())}
    names |= {100 + i: place["name"] for i, place in enumerate(plan["provinces"])}

    def check(good, text):
        print("ok  " if good else "FAIL", text)
        if not good:
            failed.append(text)

    # Where the picture of WBC2 has land or water, away from its paper edge and from the coasts, which got finer bays.
    at = np.arange(OLD, dtype=float)
    columns, rows = (axis.round().astype(int).clip(0, stretch.SIZE - 1) for axis in stretch.to_world(at, at))
    now = height[np.ix_(rows, columns)] > 0
    dry = ~(old["sea"] | old["lakes"] | old["rivers"])
    paper = np.zeros((OLD, OLD), bool)
    paper[110:-90, 90:-90] = True
    clear = paper & ~old["hidden"]
    kept_land = now[nd.binary_erosion(dry, iterations=9) & clear].mean()
    kept_sea = (~now)[nd.binary_erosion(old["sea"], iterations=9) & clear].mean()
    check(kept_land > 0.96, f"{kept_land:.2%} of the old land away from water is still land (the rest are new rivers and lakes)")
    print("     ", f"{1 - kept_sea:.1%} of the old sea inside the frame is new land")
    was = {i: int((old["province"] == i).sum()) for i in range(67)}
    owner = {100 + i: place.get("from") for i, place in enumerate(plan["provinces"])}
    behind = np.isin(province, [i for i in owner if owner[i] in BEHIND] + list(BEHIND))
    grown = behind.sum() / sum(was[i] for i in BEHIND), ((province != 255) & ~behind).sum() / sum(was[i] for i in was if i not in BEHIND)
    check(grown[1] > 1.4 * grown[0], f"land behind the mountains is {grown[0]:.2f} times what it was, land inside them {grown[1]:.2f} times")
    lost = [names[i] for i in range(67) if not (province == i).any()]
    check(not lost, f"all 67 old provinces are there {lost}")
    wrong = []
    for number, (x, y) in points.items():
        x, y = int(x), int(y)
        near = province[max(0, y - 40):y + 40, max(0, x - 40):x + 40]
        if number not in near:
            wrong.append(names[number])
    check(not wrong, f"names of WBC2 stand on their province {wrong}")
    number_of = {name: number for number, name in names.items()}
    wrong = []
    for name, climate in CASTLES.items():
        x, y = points[number_of[name]]
        found = CLIMATES[int(terrain["climate"][int(y) // 4, int(x) // 4].argmax())]
        if found != climate:
            wrong.append((name, found))
    check(not wrong, f"the {len(CASTLES)} castles stand in the climate of their race {wrong}")
    smallest = ("", 1e9)
    for number in range(100, 100 + len(plan["provinces"])):
        labels, count = nd.label(province == number)
        sizes = np.sort(np.bincount(labels.ravel())[1:])[::-1]
        isles = names[number] in ("Corsair Isles", "Pearl Isles")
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
