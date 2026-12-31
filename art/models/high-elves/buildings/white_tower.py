"""White Tower of the High Elves, BKE0 to BKE4 (T704), after the approved drawings: a leaning round keep with golden battlements, a blue pointed door and four buttresses;
a second storey, its roof, two turrets, a third one higher than the roof. What stands from a lower level keeps its place."""
import math

import numpy as np

from kit import UP, Building, circle, vec

R0, R1, TOP = 3.85, 2.70, 11.9                                  # radius at the foot, under the crown; height of the crown's foot


def ring(z):
    return circle(R0 + (R1 - R0) * min(z / TOP, 1) ** .80, 28)


def radius(z):
    return float(np.linalg.norm(ring(z)[0]))


def on(a, z, off=0.0):
    return vec(math.cos(a), math.sin(a), 0) * (radius(z) + off) + UP * z


def turret(b, a, z, r, wall, dist, big=1.0):
    """A small round tower that hangs on the wall: corbel, window, balls, roof. z: foot of its wall."""
    c = vec(math.cos(a), math.sin(a), 0) * dist
    o = (c[0], c[1])
    b.turned("marble", c + UP * (z - 1.5 * big), [(0, .10), (.45 * big, r * .45), (.75 * big, r * .62), (1.0 * big, r * .95), (1.5 * big, r * 1.12)], 12, "trim", solid=False)
    b.courses("rubble", lambda _: circle(r, 14), z, z + wall, o, thick=.25)
    b.hoop("marble", z - .02, z + .22, circle(r, 14), .14, .3, o)
    b.square(c + vec(math.cos(a), math.sin(a), 0) * r * .97 + UP * (z + wall * .38), (math.cos(a), math.sin(a), 0), .52, .85, stand=.10, deep=.3)
    b.crown(z + wall, r, .32, 10, o, .10, 14, top=False)
    b.tiled(z + wall + .30, z + wall + 2.1 * big, r + .48, .22, o, 8, cap=.28, spire=1.7 * big, thick=.12)


def make(level=1):
    b = Building("WhiteTower")
    b.courses("rubble", ring, 0, TOP, foot="foot", thick=.7)
    b.steps(-R0 + 1.05, 2.35, .95, 3, wide=.36)
    b.crown(TOP, R1, 1.75, 14, ball=.24)
    b.disc("pave", circle(R1 + .2, 28), TOP + .30)
    b.arch(vec(0, -radius(1.5) - .02, .95), (0, -1, 0), 2.9, 4.3, bar=.55, stand=.42, deep=1.6, lean=.09, k=8, spring=.30)
    b.square(on(-math.pi / 2 - .72, 7.9, -.06), (math.cos(-math.pi / 2 - .72), math.sin(-math.pi / 2 - .72), 0), 1.0, 1.75)
    a = -math.pi / 2 + .58
    b.turned("gold", on(a, 8.7, -.12), [(0, .98), (.18, .98), (.22, .80)], 16, "trim", axis=(math.cos(a), math.sin(a), .05), solid=False)
    b.turned("gold", on(a, 8.7, .06), [(math.sin(t) * .60, max(math.cos(t) * .78, .001)) for t in np.linspace(0, math.pi / 2, 5)], 16, "trim", axis=(math.cos(a), math.sin(a), .05), solid=False)
    for t, front in ((-.62, 1), (math.pi + .62, 1), (.68, 0), (math.pi - .68, 0)):
        if front:
            p = b.pier(t, [(0, 5.85), (.55, 5.80), (.95, 5.45), (1.7, 4.95), (2.55, 4.72)], 1.5, inner=2.6, narrow=1.15)
            b.ball(p(4.25, 3.02), .54, n=14, rows=9)
        else:
            b.pier(t, [(0, 5.75), (.60, 5.70), (1.0, 5.3), (1.9, 4.75), (3.1, 4.35), (4.2, 4.2), (5.0, 3.3)], 1.5, inner=2.4, narrow=1.2)
    b.hull((-3.3, 3.3), (-3.3, 3.3), (0, TOP + 1.7), .5)
    b.hull((-2.6, 2.6), (-5.3, -2.8), (0, .9))
    b.rounds = [(0, 0, 4.0, 10.8)]
    b.scaffolds = []
    b.way_in = 5.6
    b.crane = dict(at=(7.2, 1.0), hook=(1.4, .2))
    if level == 1:
        b.box("planks", (-.85, .75), (-.95, .45), (TOP + .30, TOP + .42), "top")
        b.beam("gold", (-.2, -.15, TOP + .44), (.2, -.15, TOP + .44), .06, phase="top")
        return b
    b.crane_top = 17
    b.scaffolds = [(-3, 3, -3, 3, 6.6)]                         # not used: `climb_rounds` is
    z, r, h = TOP + .30, 2.12, 4.7                              # the second storey
    b.courses("rubble", lambda _: circle(r, 24), z, z + h, thick=.4)
    b.hoop("marble", z, z + .25, circle(r, 24), .12, .3)
    d = -math.pi / 2 + .42
    b.arch(vec(math.cos(d), math.sin(d), 0) * (r - .02) + UP * (z + .25), (math.cos(d), math.sin(d), 0), .95, 2.3, "door", "timber", .16, .16, .6)
    w = -math.pi / 2 - .75
    b.square(vec(math.cos(w), math.sin(w), 0) * (r - .04) + UP * (z + 1.6), (math.cos(w), math.sin(w), 0), .8, 1.4)
    b.climb_rounds = [(0, 0, 2.9, z + h, TOP - 1.2)]
    k = z + h
    if level == 2:
        b.crown(k, r, 1.35, 12, ball=.18, n=24)
        b.disc("pave", circle(r + .15, 24), k + .25)
        b.box("planks", (-.5, .5), (-.5, .5), (k + .25, k + .36), "top")
        return b
    b.crown(k, r, .62, 14, ball=.18, n=24, top=False)
    b.tiled(k + .52, k + 3.15, r + .95, .55, n=10, cap=.62, spire=2.9, thick=.2)
    b.climb_rounds = [(0, 0, 2.95, k + .4, z + 1.4)]
    if level == 3:
        return b
    turret(b, -math.pi / 2 - .95, TOP + .1, .86, 2.3, 3.15)
    turret(b, .10, TOP + 1.5, .80, 2.2, 2.85)
    b.climb_rounds = [(0, 0, 3.9, TOP + 4.0, TOP - 1.2)]
    if level == 4:
        return b
    turret(b, 1.15, k - 2.6, .82, 5.2, 2.55, 1.15)
    b.climb_rounds = [(0, 0, 3.4, k + 2.2, z + 1.4)]
    return b
