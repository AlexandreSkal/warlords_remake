#!/usr/bin/env python3
"""The table of measure_battles.sh from its logs."""
import statistics
import sys

battles, bad = {}, []
for path in sys.argv[1:]:
    text = open(path, errors="replace").read()
    if "Result={Success}" not in text or "Result={Fail" in text:
        bad.append(path)
    for line in text.splitlines():
        if "BATTLE\t" in line:
            _, _, name, winner, took, one, two, cost_one, cost_two = line.split("BATTLE")[1].split("\t")
            battles.setdefault(name, []).append((int(winner), float(took), float(one), float(two), cost_one, cost_two))

print("| Battle | Cost 1 / 2 | Fights | Side 1 wins | Side 2 wins | Nobody | Seconds | Left of the winner |")
print("|---|---|---|---|---|---|---|---|")
for name, fights in battles.items():
    n = len(fights)
    won = [sum(f[0] == side for f in fights) for side in (1, 2, 0)]
    left = [f[f[0] + 1] for f in fights if f[0]]
    print(f"| {name} | {fights[0][4]} / {fights[0][5]} | {n} | " + " | ".join(f"{100 * w / n:.0f}%" for w in won)
          + f" | {statistics.median(f[1] for f in fights):.0f} | {f'{100 * statistics.mean(left):.0f}%' if left else '-'} |")
if bad or not battles:
    sys.exit("failed: " + ", ".join(bad))
