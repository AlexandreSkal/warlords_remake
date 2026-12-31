"""Dragonstone of the High Elves, BPDI, the Dais of WBC2 (T704): an open ring of marble round a stone from which a golden hand lifts the moon."""
import math

import numpy as np

from kit import UP, Building, circle, vec


def make(level=1):
    b = Building("Dragonstone")
    gap, r = .72, 5.55
    a = np.linspace(-math.pi / 2 + gap, 1.5 * math.pi - gap, 21)
    b.rampart("marble", [(math.cos(t) * r, math.sin(t) * r * .92) for t in a], 1.05, 1.75, outer=.20)
    for t in (a[0], a[-1]):
        s = math.copysign(1, math.cos(t))
        x, y = math.cos(t) * r + s * .02, math.sin(t) * r * .92 - .45
        b.box("marble", (x - .58, x + .58), (y - .58, y + .62), (0, 1.62), "wall")
        b.turned("gold", (x, y, 1.62), [(0, .34), (.10, .34), (.14, .2)], 10, "trim", solid=False)
        b.ball((x, y, 2.16), .50, n=14, rows=9)
    hexa = lambda q: circle(q, 6)  # noqa: E731
    b.courses("marble", lambda z: hexa(3.35), 0, .95, thick=.5, phase="base", smooth=False)
    b.disc("marble", hexa(3.35), .95, phase="base")
    b.courses("marble", lambda z: hexa(2.75), .95, 1.95, thick=.5, smooth=False)
    b.hoop("gold", .97, 1.16, hexa(2.75), .12, .2, smooth=False)
    b.hoop("blue", 1.16, 1.78, hexa(2.75), .05, .2, smooth=False)
    b.hoop("gold", 1.78, 1.96, hexa(2.75), .12, .2, smooth=False)
    b.disc("marble", hexa(2.70), 1.97, phase="wall")
    for i in range(12):
        t = (i + .5) * math.tau / 12
        b.ball(vec(math.cos(t) * 2.02, math.sin(t) * 2.02, 1.97), .25, phase="trim", n=8, rows=4, tall=.62, low=0)
    b.courses("marble", lambda z: circle(1.12 - .26 * (z - 1.97) / 2.0, 18), 1.97, 3.97, thick=.4)
    b.turned("gold", (0, 0, 3.92), [(0, .90), (.25, .80), (.42, .60)], 14, "top", solid=False)
    b.claws((0, 0), 4.25, .55, 1.42, 1.98, 6, .20, math.pi / 6, .30)
    z = b.pearls((0, 0), 4.30, .58, 2, 10, .185)
    b.turned("gold", (0, 0, z - .08), [(0, .52), (.35, .50), (.75, .66), (1.10, .62), (1.35, .30)], 12, "top", solid=False)
    m = z + 2.55
    b.crescent((0, 0, m), 2.05, .46, gap=.24, waist=.70)
    for s, k in ((-1, .30), (-1, .95), (1, .30), (1, .95)):      # fingers over the front, thumb and heel of the hand behind
        x = s * k * .34
        b.tube("gold", [(x * 1.2, -.42, z + .55), (x * 1.25, -.62, z + 1.05), (x * 1.15, -.50, z + 1.55), (x * 1.05, -.10, z + 1.98)], [.17, .18, .16, .12], 7)
        b.tube("gold", [(x * 1.6, .1, z + 1.5), (x * 1.9, .05, z + 2.0), (x * 2.1, 0, z + 2.52)], [.17, .13, .02], 6)
    b.tube("gold", [(.45, -.2, z + .5), (.72, -.45, z + .95), (.35, -.62, z + 1.22), (-.10, -.60, z + 1.20)], [.18, .18, .16, .12], 7)
    b.tube("gold", [(0, .45, z + .5), (0, .60, z + 1.2), (0, .30, z + 2.05), (0, .02, z + 2.65)], [.22, .24, .16, .03], 7)
    for s in (-1, 1):                                           # signs on the moon, on both faces
        for y in (-.235, .235):
            for t, q in ((-.62, 1.40), (-.22, 1.50), (.22, 1.62)):
                b.ball((s * math.cos(t) * q, y, m + math.sin(t) * q), .115, n=6, rows=5)
            for t in (-.42, .02, .42):
                p = np.array((s * math.cos(t) * 1.62, y * 1.03, m + math.sin(t) * 1.62))
                b.tube("iron", [p + vec(math.cos(v) * .22, 0, math.sin(v) * .22) for v in np.linspace(.4, 4.4, 6)], [.02, .05, .06, .055, .045, .015], 4)
    b.rounds, b.scaffolds = [(0, 0, 1.75, 6.6, 1.9)], []
    b.crane = dict(at=(7.7, 1.2), hook=(.6, .1), head=11.0)
    return b
