"""Healer of the High Elves, BPHE (T704): two basins of water, the upper one held by golden arms from four leaning piers, and in it a golden staff with two snakes."""
import math

import numpy as np

from kit import UP, Building, circle, outward, polygon, unit, vec


def make(level=1):
    b = Building("Healer")
    for z, h, r in ((0, .45, 2.95), (.45, .55, 2.6)):
        b.courses("marble", lambda _: circle(r, 28), z, z + h, thick=.9, phase="base", step=h)
    for i in range(3):                                          # steps before it
        w, y, z = 1.95 - i * .28, -3.55 + i * .42, .33 * (i + 1)
        ring = [(x, y + .42 * (x / w) ** 2 * .6) for x in np.linspace(-w, w, 7)]
        low, up = ([vec(*p, v) for p in ring] for v in (z - .33, z))
        back = [vec(w, -1.9, z), vec(-w, -1.9, z)]
        b.add("marble", [polygon([low[j], low[j + 1], up[j + 1], up[j]]) for j in range(6)] + [polygon(up + back)]
              + [polygon([low[6], back[0] - UP * .33, back[0], up[6]]), polygon([back[1] - UP * .33, low[0], up[0], back[1]])], "base", solid=False)
    b.turned("gold", (0, 0, 1.0), [(0, 2.44), (.12, 2.42), (.22, 2.22), (.20, 1.98), (.05, 1.94)], 30, "trim", lids=False, solid=False)
    b.disc("water", circle(1.99, 24), 1.10)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        f, s = vec(math.cos(a), math.sin(a), 0), vec(-math.sin(a), math.cos(a), 0)
        side = [(2.05, 0), (5.15, 0), (5.15, .42), (4.80, .62), (3.25, 3.05), (2.05, 3.05)]
        for k in (0, 1):                                        # in two courses: foot, then the leaning part
            q = [(2.05, 0), (5.15, 0), (5.15, .42), (4.80, .62), (2.05, .62)] if k == 0 else [(2.05, .62), (4.80, .62), (3.25, 3.05), (2.05, 3.05)]
            w = .56
            l, r = ([f * x + s * e * w + UP * z for x, z in q] for e in (-1, 1))
            m = len(q)
            outward(b.add("marble", [polygon(l), polygon(r[::-1])] + [polygon([l[j], r[j], r[(j + 1) % m], l[(j + 1) % m]][::-1]) for j in range(m)], "wall", solid=False))
        for e in (-1, 1):                                       # green stone let into both sides, and into the slope
            q = [(2.35, .85), (4.35, .85), (3.02, 2.80), (2.35, 2.80)]
            p = [f * x + s * e * .572 + UP * z for x, z in q]
            b.add("green", [polygon(p if e < 0 else p[::-1])], "trim", solid=False)
        d = unit((4.80 - 3.25, 0, .62 - 3.05))
        n = f * -d[2] + UP * d[0]
        p = [f * x + UP * z + n * .012 + s * e * .30 for x, z, e in ((4.62, .90, -1), (4.62, .90, 1), (3.42, 2.78, 1), (3.42, 2.78, -1))]
        b.add("green", [polygon(p)], "trim", solid=False)
        cap = lambda z: [f * x + s * y + UP * z for x, y in ((2.0, -.66), (3.36, -.66), (3.36, .66), (2.0, .66))]  # noqa: E731
        b.loft("marble", cap(3.02), cap(3.26), "wall", solid=False)
        b.ball(f * 2.78 + UP * 3.72, .52, n=14, rows=9)
        b.tube("gold", [f * 2.70 + UP * 3.62, f * 2.25 + UP * 4.02, f * 1.80 + UP * 4.26, f * 1.35 + UP * 4.42], [.20, .20, .19, .17], 7)
        b.beam("gold", f * 1.72 + UP * 4.3, f * 2.12 + UP * 5.32, .22, .16, across=s, phase="top")
    b.turned("marble", (0, 0, 3.55), [(0, .02), (.06, .42), (.40, 1.12), (.95, 1.72)], 24, "top", solid=False)
    b.torus("gold", (0, 0, 4.50), 1.78, .10, 28, 6, "top")
    b.turned("blue", (0, 0, 4.50), [(0, 1.86), (.68, 1.94)], 28, "top", solid=False)
    b.torus("gold", (0, 0, 5.20), 1.95, .09, 28, 6, "top")
    b.turned("marble", (0, 0, 5.24), [(0, 2.06), (.22, 2.06), (.24, 1.42), (.02, 1.38)], 28, "top", lids=False, solid=False)
    b.torus("gold", (0, 0, 5.47), 1.42, .05, 28, 5, "top")
    b.disc("water", circle(1.42, 24), 5.34, phase="top")
    b.tube("gold", [(0, 0, 4.6), (0, 0, 7.4)], .11, 8)
    b.turned("gold", (0, 0, 7.35), [(0, .10), (.05, .22), (.18, .20), (.55, .005)], 8, "top", solid=False)
    for k, (turns, r0) in enumerate(((2.5, .50), (2.0, .34))):  # the snakes
        t = np.linspace(0, 1, 34)
        path = [vec(math.cos(k * math.pi + x * turns * math.tau) * (r0 - .10 * x), math.sin(k * math.pi + x * turns * math.tau) * (r0 - .10 * x), 5.38 + 1.75 * x) for x in t]
        end = path[-1]
        path += [end + vec(end[0] * .5, end[1] * .5, .12), end + vec(end[0] * 1.25, end[1] * 1.25, .10)]
        b.tube("scale", path, np.r_[np.linspace(.09, .15, 20), np.linspace(.15, .11, 14), .16, .06], 7)
    b.rounds, b.scaffolds = [(0, 0, 2.3, 5.0, 1.0)], []
    b.crane = dict(at=(6.3, 1.0), hook=(1.0, .1), head=10.5)
    return b
