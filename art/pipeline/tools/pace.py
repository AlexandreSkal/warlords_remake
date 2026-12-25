"""How fast a unit walks in the match, for scripts that make or check its clips (T324).

The speeds are content/mechanics/move-speed.json, read as WarPace does in Unreal; what
a clip must reach is `movement` in content/art/unit-standard.json. No numbers of its own."""
import json
import math
import os

CONTENT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../content"))


def _read(path):
    with open(os.path.join(CONTENT, path)) as f:
        return json.load(f)


RULE = _read("art/unit-standard.json")["movement"]
STEPS = [row[1] for row in next(t for t in _read("mechanics/move-speed.json")["tables"] if t["id"] == "step")["rows"]]


def speed_of(unit):
    """Points of Speed in the balance."""
    return _read(f"balance/units/{unit}.json")["stats"]["speed"]


def walk(points):
    """cm/s on level ground; between two whole Speeds the time a cell takes is in proportion."""
    held = min(max(points, 0), len(STEPS) - 1); under = int(held); after = STEPS[min(under + 1, len(STEPS) - 1)]
    return RULE["cellCm"] * 1000 / (STEPS[under] + (after - STEPS[under]) * (held - under))


def of_unit(unit):
    return walk(speed_of(unit))


def fitting(own, need):
    """Whether the clip nearest to `need` cm/s fits it, and a line that says so. own: cm/s by clip."""
    clip = min(own, key=lambda c: abs(math.log(need / own[c]))); rate = need / own[clip]
    return (len(own) >= RULE["gaits"] and RULE["slowest"] <= rate <= RULE["fastest"],
            f"{len(own)} ways to move and the nearest fits {need:.0f} cm/s: {clip} plays at {rate:.2f} ("
            + ", ".join(f"{c} {v:.0f}" for c, v in own.items()) + " cm/s)")
