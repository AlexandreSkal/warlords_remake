"""Reads what time_battle.sh recorded: the marks of time_battle.py in the log
and the frames of the CSV profiler. Prints, for the empty map, the meeting and
the fight: milliseconds a frame (mean and the worst 5%) for the whole frame,
the game thread without its wait for the others, the render thread and the
GPU, and what the game thread and the render thread spent most on during the
fight."""
import csv
import re
import sys

log, table, side = sys.argv[1], sys.argv[2], sys.argv[3]
marks = {}
for line in open(log, errors="replace"):
    found = re.search(r"LOOK mark (\S+) row (\d+) units (-?\d+) moving (\d+)", line)
    if found:
        marks[found.group(1)] = tuple(int(found.group(i)) for i in (2, 3, 4))

rows = list(csv.reader(open(table, errors="replace")))
# The header is written again at the end, with the columns that came late.
names = [r for r in rows if "FrameTime" in r][-1]
frames = [r + [""] * (len(names) - len(r)) for r in rows if "FrameTime" not in r and not r[0].startswith("[")]


def column(name, part):
    index = names.index(name)
    out = []
    for row in part:
        try:
            out.append(float(row[index]))
        except ValueError:
            out.append(0.0)  # a column that came late has no value in the first frames
    return out


WAIT = "Exclusive/GameThread/EventWait"


def mean(values):
    return sum(values) / len(values) if values else 0.0


def worst(values):
    values = sorted(values)
    return values[int(len(values) * 0.95)] if values else 0.0


print(f"\n{side} a side ({2 * int(side)} units)")
print(f"{'part':8} {'units':>5} {'frame':>12} {'game':>12} {'render':>12} {'gpu':>12} {'draws':>6} {'tris M':>7}")
for part in ("empty", "meet", "fight", "march", "still"):
    if part not in marks or part + "-end" not in marks:
        continue
    cut = frames[marks[part][0]:marks[part + "-end"][0]]
    cells = []
    for name in ("FrameTime", "GameThreadTime", "RenderThreadTime", "GPUTime"):
        values = column(name, cut) if name in names else []
        if name == "GameThreadTime":
            # What it worked, not what it waited for the render thread and the GPU.
            values = [sum(parts) for parts in zip(*(column(n, cut) for n in names if n.startswith("Exclusive/GameThread/") and n != WAIT))]
        cells.append(f"{mean(values):5.1f}/{worst(values):5.1f}")
    draws = mean(column("RHI/DrawCalls", cut)) if "RHI/DrawCalls" in names else 0
    tris = mean(column("RHI/PrimitivesDrawn", cut)) / 1e6 if "RHI/PrimitivesDrawn" in names else 0
    asleep = f"  asleep {mean(column('WarUnits/Asleep', cut)):.0f} of {mean(column('WarUnits/All', cut)):.0f}" if "WarUnits/Asleep" in names else ""
    print(f"{part:8} {marks[part + '-end'][1]:5d} {cells[0]:>12} {cells[1]:>12} {cells[2]:>12} {cells[3]:>12} {draws:6.0f} {tris:7.2f}{asleep}")

for busy in ("fight", "march"):
    if busy not in marks or busy + "-end" not in marks:
        continue
    cut = frames[marks[busy][0]:marks[busy + "-end"][0]]
    for thread in ("GameThread", "RenderThread"):
        costs = sorted(((mean(column(n, cut)), n.split("/")[-1]) for n in names if n.startswith(f"Exclusive/{thread}/") and n != WAIT), reverse=True)
        print(f"  {thread} in the {busy}, ms: " + ", ".join(f"{name} {value:.2f}" for value, name in costs[:8] if value >= 0.05))
    # Our own systems (WAR_TIME in the code); Step holds the phases that follow it.
    ours = sorted(((mean(column(n, cut)), max(column(n, cut)), n.split("/")[-1]) for n in names if n.startswith("War/")), reverse=True)
    if ours:
        print(f"  ours in the {busy}, ms mean (worst frame): " + ", ".join(f"{name} {value:.2f} ({top:.1f})" for value, top, name in ours))
