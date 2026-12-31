"""Shooting Range of the High Elves, BASR (T704): a long court with a round end between low walls with blue signs, targets and dummies at the back under crossed golden hoops."""
import math

import numpy as np

from kit import UP, Building, Face, polygon, unit, vec

X, Y0, Y1 = 4.75, -6.5, 1.7                                     # middle of the side walls, front, where the round end begins
HIGH, WIDE = 1.15, 1.0


def make(level=1):
    b = Building("ShootingRange")
    arc = [(X * math.cos(a), Y1 + X * .98 * math.sin(a)) for a in np.linspace(0, math.pi, 15)]
    path = [(X, y) for y in np.linspace(Y0, Y1, 6)[:-1]] + arc + [(-X, y) for y in np.linspace(Y1, Y0, 6)[1:]]
    b.rampart("marble", path, WIDE, HIGH)
    floor = [(X - .3, Y0 + .05), (X - .3, Y1)] + [(x * .94, Y1 + (y - Y1) * .94) for x, y in arc] + [(-X + .3, Y1), (-X + .3, Y0 + .05)]
    b.add("ground", [polygon([vec(*p, .10) for p in floor])], "base", solid=False)
    b.add("ground", [polygon([vec(-X + .3, Y0 + .05, 0), vec(X - .3, Y0 + .05, 0), vec(X - .3, Y0 + .05, .10), vec(-X + .3, Y0 + .05, .10)])], "base", solid=False)
    for k in range(8):
        y = Y0 + .5 + k * 1.02
        b.add("line", [polygon([vec(-X + .5, y, .115), vec(X - .5, y, .115), vec(X - .5, y + .09, .115), vec(-X + .5, y + .09, .115)])], "base", solid=False)
    for s in (-1, 1):                                           # signs on the walls
        for k in range(5):
            y = Y0 + 1.7 + k * 1.32
            q = [vec(s * X - .47, y - .62, HIGH + .012), vec(s * X + .47, y - .62, HIGH + .012), vec(s * X + .47, y + .62, HIGH + .012), vec(s * X - .47, y + .62, HIGH + .012)]
            b.add("rune", [Face(q, [(0, 0), (1, 0), (1, 1), (0, 1)] if k % 2 else [(1, 1), (0, 1), (0, 0), (1, 0)])], "trim", solid=False)
    for x, y in ((X, Y0 + .5), (X, Y1 - .1), (X * .74, Y1 + X * .66)):
        for s in (-1, 1):
            b.turned("gold", (s * x, y, HIGH), [(0, .34), (.10, .34), (.14, .22)], 10, "trim", solid=False)
            b.ball((s * x, y, HIGH + .54), .48, n=12, rows=8)
    top = HIGH - .05
    for a, c, h in (((-X, .1), (2.1, 6.0), 5.4), ((X, .1), (-2.1, 6.0), 5.4), ((-X, 1.9), (4.2, 3.9), 5.0), ((-4.2, 3.9), (X, 1.0), 4.3), ((-1.7, 6.15), (1.2, 6.25), 3.4)):
        a, c = vec(*a, top), vec(*c, top)
        t = np.linspace(0, math.pi, 15)
        if h < 4:                                               # the one at the back leans over the targets
            lines = [(a + c) / 2 + (a - c) / 2 * math.cos(x) * (1 + .5 * math.sin(x)) + (UP * h + vec(0, -2.6, 0)) * math.sin(x) for x in t]
        else:
            lines = [(a + c) / 2 + (a - c) / 2 * math.cos(x) + UP * h * math.sin(x) for x in t]
        b.tube("gold", lines, .085, 6)
    y = 4.65                                                    # the rack with three targets
    for x in (-2.75, -.95, .95, 2.75):
        b.beam("timber", (x, y + .15, 0), (x, y + .15, 2.35), .20, phase="ware")
        b.beam("timber", (x, y + 1.0, .1), (x, y + .2, 1.7), .14, phase="ware")
    for z in (.75, 2.0):
        b.beam("timber", (-3.05, y + .02, z), (3.05, y + .02, z), .17, phase="ware")
    for x in (-1.85, 0, 1.85):
        c, f = vec(x, y - .30, 1.55), unit((0, -1, .16))
        s, u, n = vec(1, 0, 0), np.cross(f, vec(-1, 0, 0)), 16
        u = u if u[2] > 0 else -u
        ring = [c + s * math.cos(t) * .80 + u * math.sin(t) * .80 for t in np.arange(n) * math.tau / n]
        b.add("target", [Face(ring, [(.5 + .49 * math.cos(t), .5 + .49 * math.sin(t)) for t in np.arange(n) * math.tau / n])], "ware", solid=False)
        b.add("hay", [polygon([ring[i], ring[i] - f * .26, ring[(i + 1) % n] - f * .26, ring[(i + 1) % n]]) for i in range(n)] + [polygon([p - f * .26 for p in ring[::-1]])], "ware", solid=False)
    for s in (-1, 1):                                           # two dummies in mail on crosses
        c = vec(s * 2.75, 1.75, .1)
        b.beam("timber", c, c + UP * 2.95, .20, phase="ware")
        b.beam("timber", c + vec(-1.05, -.05, 2.15), c + vec(1.05, -.05, 2.15), .17, phase="ware")
        b.turned("linen", c + UP * .55, [(0, .50), (.30, .52), (.62, .37), (1.15, .48), (1.62, .42), (1.80, .16)], 9, "ware", solid=False)
        b.ball(c + UP * 2.62, .27, "linen", "ware", 8, 6, 1.15)
        for e in (-1, 1):
            b.tube("linen", [c + vec(e * .36, -.05, 2.06), c + vec(e * .62, -.06, 2.10), c + vec(e * .82, -.05, 2.12)], [.20, .17, .15], 7, "ware")
            b.tube("linen", [c + vec(e * .22, 0, .75), c + vec(e * .25, -.02, .05)], [.20, .15], 7, "ware")
    t = vec(-3.45, Y0 + 1.75, .1)                               # table with a bow, a quiver beside it
    b.box("planks", (t[0] - .72, t[0] + .72), (t[1] - .5, t[1] + .5), (.98, 1.10), "ware")
    for dx in (-.60, .60):
        for dy in (-.38, .38):
            b.beam("timber", t + vec(dx, dy, 0), t + vec(dx, dy, .90), .13, phase="ware")
    for dy in (-.38, .38):
        b.beam("timber", t + vec(-.6, dy, .80), t + vec(.6, dy, .80), .10, phase="ware")
    b.tube("fresh", [t + vec(-.66 + 1.32 * k, -.16 + .40 * math.sin(math.pi * k), 1.06) for k in np.linspace(0, 1, 9)], [.02, .035, .045, .05, .055, .05, .045, .035, .02], 5, "ware")
    q = t + vec(1.02, .15, 0)
    b.turned("timber", q, [(0, .17), (.85, .23), (.84, .02)], 8, "ware", solid=False)
    for i in range(5):
        a = i * 1.3
        p = q + vec(math.cos(a) * .10, math.sin(a) * .10, .4)
        b.beam("fresh", p, p + vec(math.cos(a) * .07, math.sin(a) * .07, 1.0), .045, phase="ware")
    b.rounds, b.scaffolds = [], [(-3.3, 3.3, 4.2, 5.4, 2.0)]
    b.crane = dict(at=(6.9, 1.2), hook=(1.0, .6), head=11.0)
    return b
