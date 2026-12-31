#!/usr/bin/env python3
"""Draw the armies of Battle.Ranks from above, one picture for each meeting (T713).

    draw_ranks.py <log of the tests with -RanksTrace> <folder> [seconds ...]

Blue and red are the sides; dark: an enemy in reach, bright: on his way, yellow rim: stuck. A line leads to his enemy.
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

from PIL import Image, ImageDraw

SIZE, SCALE = 620, 0.22  # px a panel, px a cm


def main():
    log, out, wanted = Path(sys.argv[1]), Path(sys.argv[2]), [float(each) for each in sys.argv[3:]]
    meetings = defaultdict(lambda: defaultdict(list))
    for line in log.read_text(errors='replace').splitlines():
        if found := re.search(r'RANKS (\S+) (\S+) (\d) (\S+) (\S+) (\S+) (\S+) (\d) (\S+) (\S+)', line):
            name, time, side, kind, *numbers = found.groups()
            meetings[name][float(time)].append((int(side), kind, *map(float, numbers)))
    out.mkdir(parents=True, exist_ok=True)
    for name, times in meetings.items():
        shown = [min(times, key=lambda t: abs(t - each)) for each in wanted or (2, 4, 5, 6, 8, 10, 13, 16)]
        wide = min(4, len(shown))
        sheet = Image.new('RGB', (SIZE * wide, SIZE * -(-len(shown) // wide)), (60, 74, 52))
        for index, time in enumerate(shown):
            panel = Image.new('RGB', (SIZE - 4, SIZE - 4), (92, 110, 80))
            draw = ImageDraw.Draw(panel)
            middle = SIZE / 2
            for side, kind, x, y, radius, state, tx, ty in times[time]:
                px, py, r = middle + x * SCALE, middle + y * SCALE, radius * SCALE
                colour = ((40, 70, 150), (90, 150, 255))[state != 2] if side == 1 else ((140, 35, 30), (255, 110, 90))[state != 2]
                if tx or ty:
                    draw.line((px, py, middle + tx * SCALE, middle + ty * SCALE), fill=colour)
                draw.ellipse((px - r, py - r, px + r, py + r), fill=colour, outline=(255, 230, 0) if state == 1 else (20, 20, 20), width=3 if state == 1 else 1)
            draw.text((8, 6), f'{name} {time:.1f} s', fill='white')
            sheet.paste(panel, (index % wide * SIZE, index // wide * SIZE))
        sheet.save(out / f'{name}.png')
        print(out / f'{name}.png')


main()
