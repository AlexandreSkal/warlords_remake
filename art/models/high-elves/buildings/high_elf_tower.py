"""Tower of the High Elves, BWTM (T704): a round tower with a blue band, barred openings and a pointed roof between golden ribs that curl at the eaves. The base of the towers of all elves."""
import math

import numpy as np

from kit import UP, Building, circle, outward, unit, vec


def make(level=1):
    b = Building("HighElfTower")
    n, top = 24, 7.4
    ring = lambda z: circle(2.42 - .17 * min(z / 7, 1), n)  # noqa: E731
    b.courses("foot", lambda z: circle(2.62, n), 0, 1.0, thick=.6)
    b.courses("ashlar", ring, 1.0, top, thick=.45)
    b.hoop("gold", 1.0, 1.42, circle(2.42, n), .20, .3)
    for z, high in ((5.60, .16), (6.62, .16)):
        b.hoop("gold", z, z + high, circle(2.27, n), .16, .3)
    b.hoop("blue", 5.76, 6.62, circle(2.27, n), .09, .3)
    b.courses("ashlar", lambda z: circle(2.24, n), top, 8.7, thick=.45, step=.65)
    for i in range(8):                                          # openings behind golden bars
        a = i * math.tau / 8 - math.pi / 2
        f, s = vec(math.cos(a), math.sin(a), 0), vec(-math.sin(a), math.cos(a), 0)
        p = f * 2.20
        b.on_wall("void", p + UP * 7.12, f, 1.15, .95, stand=.02, thick=.05)
        for z in (7.05, 8.07):
            b.beam("gold", p - s * .70 + f * .06 + UP * z, p + s * .70 + f * .06 + UP * z, .16, .16, across=UP, phase="trim")
        for x in (-.62, -.21, .21, .62):
            b.beam("gold", p + s * x + f * .05 + UP * 7.05, p + s * x + f * .05 + UP * 8.07, .13, .13, across=s, phase="trim")
    for z, r, h in ((8.62, 2.36, .22), (8.84, 2.62, .22)):       # the eaves step out
        b.hoop("ashlar", z, z + h, circle(r - .1, n), .1, .5, smooth=True)
    for i in range(16):
        a = i * math.tau / 16
        f = vec(math.cos(a), math.sin(a), 0)
        outward(b.loft("gold", [f * 2.2 + vec(-f[1], f[0], 0) * x + UP * 8.35 for x in (-.12, .12)] + [f * 2.36 + vec(-f[1], f[0], 0) * x + UP * 8.35 for x in (.12, -.12)],
               [f * 2.2 + vec(-f[1], f[0], 0) * x + UP * 9.02 for x in (-.12, .12)] + [f * 2.78 + vec(-f[1], f[0], 0) * x + UP * 9.02 for x in (.12, -.12)], "trim", solid=False))
    z0, z1, r0, r1 = 9.0, 12.1, 3.05, .72
    b.tiled(z0, z1, r0, r1, n=8, trim="gold", bar=.17, cap=.62, spire=1.95)
    for i in range(8):                                          # each rib curls up and back at the eaves
        a = math.pi / 8 + i * math.tau / 8
        f = vec(math.cos(a), math.sin(a), 0)
        t = np.linspace(-.35, 1.32 * math.pi, 10)
        path = [f * (r0 + .02 + .36 * math.sin(x)) + UP * (z0 + .22 - .42 * math.cos(x)) for x in t]
        b.tube("gold", path, np.linspace(.13, .06, 10), 6, "top", side=np.cross(UP, f))
    b.arch(vec(0, -2.52, 0), (0, -1, 0), 1.15, 2.75, "door", "gold", .30, .30, .8, point=.35)
    b.hull((-2.3, 2.3), (-2.3, 2.3), (0, 9.0), .2)
    b.hull((-2.2, 2.2), (-2.2, 2.2), (9.0, 13.0), 1.6)
    b.rounds, b.scaffolds = [(0, 0, 2.75, 8.6)], []
    b.way_in = 3.2
    b.crane = dict(at=(6.2, .8), hook=(1.0, .1))
    return b
