"""Tower of the Moon, BPMT (T704): eight round lobes that spread at the foot, a blue rim, and inside it a lantern with pointed windows under a steep roof."""
import math

import numpy as np

from kit import UP, Building, circle, lobes, vec

S = -math.pi / 2 - math.pi / 8                                  # a lobe looks to the front


def make(level=1):
    b = Building("TowerOfTheMoon")
    r = lambda z: 3.12 + .80 * max(0, 1 - z / 4.6) ** 1.7  # noqa: E731
    ring = lambda z: lobes(r(z), 8, .20, 5, S)  # noqa: E731
    b.courses("rubble", ring, 0, 9.3, foot="foot", thick=.7)
    for z in (4.55, 6.35):
        b.hoop("gold", z, z + .16, ring(z), .07, .2)
    b.hoop("blue", 9.05, 10.05, ring(9.3), .22, .26, flare=.10)
    b.disc("pave", ring(9.3) * .95, 9.28)
    for i in range(8):
        a = i * math.tau / 8 - math.pi / 2
        f = vec(math.cos(a), math.sin(a), 0)
        b.opening(f * 3.11 + UP * 6.75, f, .52, 1.35, bar=.15, stand=.12)
    b.arch(vec(0, -3.93, .12), (0, -1, 0), 2.2, 3.2, "archdoor", "gold", .42, .42, 1.5, lean=.20, k=7)
    b.steps(-3.75, 1.6, .12, 1)
    n = 16                                                      # the lantern
    b.courses("rubble", lambda z: circle(2.28, 24), 9.3, 12.0, thick=.3)
    b.hoop("gold", 9.95, 10.55, circle(2.28, 24), .16, .3, flare=.12)
    for i in range(n):                                          # small dark triangles cut in the band
        a = (i + .5) * math.tau / n
        f, s = vec(math.cos(a), math.sin(a), 0), vec(-math.sin(a), math.cos(a), 0)
        p = f * 2.55
        b.add("void", [_tri(p, s)], "trim", solid=False)
    m, z0, z1, r0 = 12, 12.0, 17.0, 2.62
    for i in range(m):
        a = i * math.tau / m - math.pi / 2
        f, s = vec(math.cos(a), math.sin(a), 0), vec(-math.sin(a), math.cos(a), 0)
        b.opening(f * 2.24 + UP * 10.62, f, .60, 1.45, bar=.17, stand=.20, deep=.45)
        # a small gable over each window
        tip, w, low = 12.72, .66, 11.98
        for e in (-1, 1):
            q = [f * 2.78 + s * e * w + UP * low, f * 2.78 + UP * tip, f * 1.9 + UP * tip, f * 2.0 + s * e * w + UP * low]
            q = q if np.cross(q[1] - q[0], q[3] - q[0])[2] > 0 else q[::-1]
            b.slab("shingle", q, .13, "top")
        b.slab("gold", [f * 2.70 - s * w * .86 + UP * low, f * 2.70 + s * w * .86 + UP * low, f * 2.70 + UP * (tip - .14)], .5, "top")
    b.tiled(z0 + .05, z1, r0 - .06, .40, n=16, cap=.55, spire=2.0)
    b.hull((-3.1, 3.1), (-3.1, 3.1), (0, 9.9), .15)
    b.hull((-2.3, 2.3), (-2.3, 2.3), (9.9, 17), 1.7)
    b.rounds, b.scaffolds = [(0, 0, 3.75, 9.6)], []
    b.way_in = 3.8
    b.crane = dict(at=(7.6, 1.0), hook=(1.4, .1))
    return b


def _tri(p, s):
    from kit import polygon
    return polygon([p - s * .17 + UP * 10.08, p + s * .17 + UP * 10.08, p + UP * 10.42])
