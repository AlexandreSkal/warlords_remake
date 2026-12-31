"""Merchant of the High Elves, BPME (T704): a round tower under a tall roof with a blue pointed door, between two lower towers with golden battlements and bands."""
import math

import numpy as np

from kit import UP, Building, circle, vec

X, R = 3.95, 1.82


def make(level=1):
    b = Building("Merchant")
    b.courses("rubble", lambda z: circle(1.80 - .05 * z / 9.6, 22), 0, 9.6, foot="foot", thick=.45)
    b.arch(vec(0, -1.78, .30), (0, -1, 0), 1.95, 3.75, bar=.42, stand=.75, deep=1.4, k=7)
    b.steps(-1.75, 1.65, .30, 2, wide=.34)
    for i in range(10):                                         # drops of gold under the eaves
        a = (i + .5) * math.tau / 10 - math.pi / 2
        f = vec(math.cos(a), math.sin(a), 0)
        c = f * 2.12
        b.turned("gold", c + UP * 8.42, [(0, .02), (.10, .17), (.24, .20), (.42, .11), (.95, .13), (1.25, .24)], 6, "trim", solid=False)
        b.beam("gold", f * 1.7 + UP * 9.4, f * 2.3 + UP * 9.62, .16, .22, phase="trim")
    b.tiled(9.55, 13.4, 2.72, .52, n=12, cap=.62, spire=1.95, sag=.12)
    for s in (-1, 1):
        o = (s * X, .12)
        c = np.array((*o, 0.0))
        b.courses("rubble", lambda z: circle(R, 22), 0, 6.65, o, foot="foot", thick=.4)
        for z in (3.35, 5.20):
            b.hoop("gold", z, z + .17, circle(R, 22), .10, .2, o)
        for i in range(8):                                      # openings between golden bones
            a = i * math.tau / 8 - math.pi / 2
            f, q = vec(math.cos(a), math.sin(a), 0), vec(-math.sin(a), math.cos(a), 0)
            b.on_wall("void", c + f * R * .985 + UP * 3.82, f, .32, 1.05, stand=.02, thick=.05)
            for x in (-.34, .34):
                p = c + f * (R + .02) + q * x
                b.beam("gold", p + UP * 3.62, p + UP * 5.05, .14, .12, across=q, phase="trim")
                for z in (3.66, 5.02):
                    b.ball(p + UP * z + f * .02 + q * math.copysign(.05, x), .17, phase="trim", n=6, rows=4)
        b.crown(6.65, R, 1.05, 12, o, .10, 22)
        b.disc("pave", circle(R + .1, 22), 6.85, o)
        b.box("planks", (o[0] - .42, o[0] + .42), (o[1] - .3, o[1] + .5), (6.85, 6.95), "top")
        x0, x1 = sorted((s * 1.35, s * 2.75))                   # the wall between, with its small roof
        b.box("rubble", (x0, x1), (-.85, .95), (0, 5.05), "wall")
        a, d = s * 1.45, s * 2.55
        for y, side in ((-1.25, -1), (1.35, 1)):
            q = [vec(a, y, 4.80), vec(d, y, 4.80), vec(d, .05, 6.05), vec(a, .05, 6.05)]
            q = q if (s * side) < 0 else q[::-1]
            b.slab("shingle", q, .14, "roof")
    b.hull((-1.8, 1.8), (-2.5, 1.8), (0, 9.6))
    b.hull((-X - R, X + R), (-1.8, 1.9), (0, 7.5))
    b.hull((-2, 2), (-2, 2), (9.6, 14), 1.4)
    b.rounds, b.scaffolds = [(0, .3, 2.0, 9.4)], []
    b.scaffolds = [(-X - R, X + R, -1.75, 2.0, 5.0)]
    b.rounds = []
    b.crane = dict(at=(8.9, 1.2), hook=(1.0, .1))
    return b
