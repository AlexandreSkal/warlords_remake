"""Tree of Gold, BATG (T704): an old tree with a door in its trunk, golden leaves, and standing stones with blue bands round it. The base of the trees of all elves."""
import math

import numpy as np

from kit import UP, Building, Face, unit, vec

STONES = ((-.75, -4.55, 1.0), (-4.9, -3.35, 1.0), (4.75, -3.35, 1.0), (-6.15, .25, .95), (6.15, .35, .95), (-4.4, 3.85, .95), (4.5, 3.85, .95))


def bend(p, k=5):
    """A smooth line through a few points."""
    p = np.asarray(p, float)
    q = np.concatenate([[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]])
    out = []
    for i in range(1, len(q) - 2):
        for t in np.linspace(0, 1, k, endpoint=False):
            a, b, c, d = q[i - 1:i + 3]
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [p[-1]])


def make(level=1):
    b, rnd = Building("TreeOfGold"), np.random.default_rng(11)
    n, folds, cut = 30, 9, np.array((0, 1.05, 2.1, 3.1, 4.2, 5.3))
    def trunk(z, a):
        r = 1.38 + 1.45 * math.exp(-z / 1.35) + .10 * max(0, z - 3.6)
        return r * (1 + (.17 * math.exp(-z / 3) + .07) * math.cos(folds * a + z * .55) + .05 * math.cos(3 * a - z * .8))
    ang = np.arange(n) * math.tau / n
    for i in range(len(cut) - 1):                               # the trunk grows in drums, so that it can be built
        zs = np.linspace(cut[i], cut[i + 1], 3)
        b.surface("bark", [[(math.cos(a) * trunk(z, a), math.sin(a) * trunk(z, a) * .92, z) for a in ang] for z in zs], "wall", ends=i == 4)
    m = 11
    for i in range(m):                                          # roots
        a = -math.pi / 2 + (i + .5) * math.tau / m + rnd.uniform(-.09, .09)
        far = (5.1 if i % 2 else 4.2) * (1.12 - .20 * abs(math.sin(a)))
        f, s = vec(math.cos(a), math.sin(a), 0), vec(-math.sin(a), math.cos(a), 0)
        w = rnd.uniform(-.7, .7)
        path = bend([f * .7 + UP * 2.5, f * 1.75 + UP * 1.55, f * (far * .52) + s * w * .5 + UP * .72, f * (far * .78) + s * w + UP * .34, f * far + s * w * .7 + UP * .02], 3)
        k = np.linspace(0, 1, len(path))
        b.tube("bark", path, .62 * (1 - k) ** .75 + .07, 8, "base", wave=lambda _, x, i=i: 1 + .14 * math.cos(3 * x + i))
    tops = [(0, -.2, 10.6, 2.0), (-2.9, -.7, 9.0, 1.9), (2.9, -.6, 9.1, 1.9), (-1.3, -2.3, 8.5, 1.8), (1.6, -2.3, 8.3, 1.8), (-1.4, 2.0, 9.2, 1.9), (1.7, 1.9, 9.4, 1.9),
            (-4.1, .2, 7.1, 1.6), (4.1, .3, 7.0, 1.6), (-3.1, -2.2, 6.9, 1.5), (3.3, -2.1, 6.8, 1.5), (-3.0, 2.5, 7.0, 1.6), (3.0, 2.6, 7.1, 1.6), (0, -3.0, 7.0, 1.6), (0, -1.6, 9.6, 1.7), (0, 3.2, 7.2, 1.6)]
    tops = [(x, y, z - .65, r) for x, y, z, r in tops]
    for i, (x, y, z, r) in enumerate(tops):                     # boughs, and at their ends the leaves
        a = math.atan2(y, x)
        foot = vec(math.cos(a) * .75, math.sin(a) * .7, 3.9 + .1 * (i % 3))
        path = bend([foot, foot + vec(x * .22, y * .22, .9), vec(x * .72, y * .72, z - 1.0), vec(x, y, z)], 3)
        b.tube("bark", path, np.linspace(.46 if i < 7 else .34, .10, len(path)), 6, "roof")
        c = vec(x, y, z)
        b.ball(c + UP * .05, r * .74, "leafmass", "top", 9, 6, .86)
        count = round(33 * (r / 1.6) ** 2)
        for k in range(count):                                  # twigs on the ball of leaves, only where it looks out of the crown
            up = 1 - 2 * (k + .5) / count
            t = k * 2.39996 + i
            d = vec(math.cos(t) * math.sqrt(1 - up * up), math.sin(t) * math.sqrt(1 - up * up), up)
            p = c + d * r * vec(1, 1, .86) * rnd.uniform(.56, .74)
            if any(np.linalg.norm((p - vec(*q[:3])) / vec(1, 1, .86)) < q[3] * .60 for j, q in enumerate(tops) if j != i):
                continue
            out = unit(d + unit(p - vec(0, 0, 6.6)) * .5)
            way = unit(np.cross(out, (math.cos(t * 1.7), math.sin(t * 1.7), .3)) * .7 + out * .75 - UP * .10)
            b.leaves(p, way, out + UP * .5, rnd.uniform(.50, .66), 7, "leaf" if rnd.random() < .72 else "leafdark", droop=.22, rnd=rnd)
    y, z = -2.30, 2.15                                          # the door, oval, in a golden ring
    o = unit((0, -1, .12))
    u = unit(np.cross(vec(1, 0, 0), o)) * (1 if np.cross(vec(1, 0, 0), o)[2] > 0 else -1)
    t = np.arange(18) * math.tau / 18
    c = vec(0, y, z)
    b.add("door", [Face([c + vec(.72, 0, 0) * math.cos(x) + u * 1.12 * math.sin(x) for x in t], [(.5 + .49 * math.cos(x), .5 + .49 * math.sin(x)) for x in t])], "trim", solid=False)
    ring = [c + vec(.80, 0, 0) * math.cos(x) + u * 1.20 * math.sin(x) for x in np.linspace(0, math.tau, 23)]
    b.surface("gold", [[p + unit(p - c) * r + o * h for r, h in ((-.10, -.5), (.16, -.5), (.16, .10), (.04, .17), (-.10, .10))][::-1] for p in ring], "trim", ends=False)
    b.box("planks", (-.75, .75), (y - .75, y + .35), (.88, 1.0), "trim")
    for i in range(6):                                          # steps of planks down to the right
        p = vec(.35 + i * .20, y - .85 - i * .33, .86 - i * .145)
        d = unit((.52, -.85, 0))
        b.beam("planks", p - np.cross(UP, d) * .58, p + np.cross(UP, d) * .58, .30, .08, across=d, phase="trim")
    for e in (-.42, .42):
        s = np.cross(UP, unit((.52, -.85, 0))) * e
        b.beam("timber", vec(.25, y - .70, .80) + s, vec(1.45, y - 2.65, .05) + s, .10, phase="trim")
    for i, (x, y, k) in enumerate(STONES):
        r = lambda z, i=i: k * (.78 - .10 * z - .10 * max(0, z - 1.2) ** 2)  # noqa: E731
        c = vec(x, y, 0)
        q = i * 1.1
        b.turned("menhir", c, [(0, r(0) * 1.06), (.45, r(.4)), (.98, r(.95))], 9, "base", start=q, solid=False)
        b.turned("blue", c, [(.98, r(.95) + .015), (1.62, r(1.6) + .02)], 9, "base", start=q, solid=False)
        b.turned("menhir", c, [(1.62, r(1.6)), (2.05, r(1.95)), (2.32, k * .30), (2.42, .02)], 9, "base", start=q, solid=False)
    b.rounds, b.scaffolds = [(0, 0, 2.9, 7.2)], []
    b.crane = dict(at=(5.9, -1.3), hook=(1.0, .3), head=14.5)
    return b
