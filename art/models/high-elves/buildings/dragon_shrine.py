"""Dragon Shrine of the High Elves, BPDS (T704): a pillar with golden signs and horns that stands in a round basin between four piers."""
import math

import numpy as np

from kit import UP, Building, circle, polygon, unit, vec


def make(level=1):
    b = Building("DragonShrine")
    n = 32
    b.courses("marble", lambda z: circle(4.35, n), 0, .38, thick=1.0, phase="base", step=.4)
    b.courses("marble", lambda z: circle(4.22, n), .38, 1.15, thick=.8, step=.8)
    b.hoop("blue", .42, 1.08, circle(4.22, n), .05, .2)
    b.turned("marble", (0, 0, 1.15), [(-.06, 4.40), (.24, 4.40), (.28, 4.30), (.28, 3.52), (-.5, 3.48)], n, "trim", lids=False, solid=False)
    b.disc("water", circle(3.54, 24), .98, phase="trim")
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        f = vec(math.cos(a), math.sin(a), 0)
        c = f * 4.25
        for z0, z1, w0, w1 in ((0, 1.05, .98, .90), (1.05, 2.10, .90, .80), (2.10, 3.05, .80, .70)):
            q = lambda w, z: [c + vec(x * w, y * w, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]  # noqa: E731
            b.loft("marble", q(w0, z0), q(w1, z1), "wall", solid=False)
        b.turned("gold", c + UP * 3.05, [(0, .42), (.10, .42), (.15, .28)], 10, "trim", solid=False)
        b.ball(c + UP * 3.72, .66, n=14, rows=9)
        for o in ((0, math.copysign(1, f[1]), 0), (math.copysign(1, f[0]), 0, 0)):       # a dragon of gold on the outer faces
            o = np.array(o, float)
            s = np.cross(UP, o)
            at = lambda x, z: c + s * x + o * (.985 - z * .094) + UP * z  # noqa: E731
            b.tube("gold", [at(.20, .45), at(-.10, .72), at(.04, 1.10), at(0, 1.55), at(0, 1.98), at(-.16, 2.20)], [.02, .10, .14, .17, .13, .03], 6, "trim", flat=1.0)
            for e in (-1, 1):
                b.tube("gold", [at(e * .08, 1.42), at(e * .30, 1.95), at(e * .54, 1.86), at(e * .60, 1.35), at(e * .44, .92)], [.10, .14, .15, .13, .02], 5, "trim")
    r = lambda z: 1.62 - .72 * (z / 6.0) ** .8  # noqa: E731
    b.courses("marble", lambda z: circle(r(z), 8, math.pi / 8), .3, 6.0, thick=.4, step=1.15, smooth=False)
    b.turned("marble", (0, 0, 6.0), [(0, r(6.0)), (.16, .72)], 8, "wall", smooth=False, start=math.pi / 8, solid=False)
    for k, z in enumerate((5.15, 4.15, 3.15, 2.15)):            # four signs on the front, from the moon to the flame
        at = lambda x, dz, z=z: vec(x, -r(z + dz) * math.cos(math.pi / 8) - .02, z + dz)  # noqa: E731
        if k in (0, 3):
            v = np.linspace(math.pi * .72, math.pi * 2.28, 10)
            b.tube("gold", [at(math.cos(x) * .27, math.sin(x) * .27) for x in v], [.02, .05, .08, .09, .10, .10, .09, .08, .05, .02], 5, "trim")
        if k == 3:
            b.tube("gold", [at(0, -.2), at(.05, 0), at(-.03, .32)], [.08, .08, .01], 5, "trim")
        if k in (1, 2):
            for e in (-1, 0, 1):
                b.tube("gold", [at(e * .05, -.24), at(e * .20, .02), at(e * (.34 if k == 1 else .24), .26 - abs(e) * .06)], [.05, .10, .01], 5, "trim")
            b.tube("gold", [at(0, -.36), at(0, -.05)], [.03, .06], 5, "trim")
    b.turned("gold", (0, 0, 6.10), [(0, .80), (.25, .74), (.40, .55)], 14, "top", solid=False)
    b.claws((0, 0), 6.38, .52, 1.16, 4.75, 8, .17, math.pi / 8, .22)
    z = b.pearls((0, 0), 6.42, .56, 2, 10, .18)
    b.turned("gold", (0, 0, z - .08), [(0, .52), (.30, .62), (.62, .60), (.95, .25)], 12, "top", solid=False)
    m = z + 1.92
    b.crescent((0, 0, m), 1.75, .80, gap=.36, waist=.52, round_=True, n=24)
    for s in (-1, 1):                                           # the horns inside, and a snout
        b.tube("gold", [(s * .22, 0, z + .5), (s * .52, 0, z + .95), (s * .56, 0, z + 1.45), (s * .36, 0, z + 2.0)], [.20, .18, .12, .01], 7)
        b.tube("gold", [(s * .30, -.35, z + .25), (s * .60, -.50, z + .45), (s * .82, -.42, z + .75)], [.17, .14, .02], 6)
    b.tube("gold", [(0, -.15, z + 1.15), (0, -.42, z + .75), (0, -.62, z + .28)], [.10, .22, .13], 7)
    b.tube("gold", [(0, 0, z + .5), (0, .02, z + 1.45)], [.20, .01], 6)
    b.rounds, b.scaffolds = [(0, 0, 1.75, 7.0, .9)], []
    b.crane = dict(at=(6.4, 1.0), hook=(1.0, .1), head=12.0)
    return b
