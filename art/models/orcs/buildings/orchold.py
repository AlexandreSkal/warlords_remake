"""The Orchold (BKO0 to BKO4), five levels (T667). Metres of the model, twice those of the match: 20 x 16 m, 12 to 20 m high.

After the approved sheets (`content/art/orcs/orchold/concept`). Every level is the one below, raised on the same plot: the mound, the corner
posts, the brick house and the terrace are the same pieces in all levels that have them."""
import math

import numpy as np

from kit import UP, Building, unit, vec

CX = -1.5                    # the ridge, the ramp and the mound
MOUND = (-8.0, 5.0, -5.6, 7.4, 2.6)
FLOOR = 3.0                  # the terrace of levels 2 to 5
TERRACE = (-8.8, 3.2, -7.2, 7.6)


def mix(a, b, t):
    return a + (b - a) * t


def tent(eave_x, eave_z, ridge_z, y, sag=.6, wave=.12, lift=0.0, ridge_x=CX):
    """One slope: u is y in metres, v from the eave (0) to the ridge (1). eave_z, ridge_z: at the front and at the back."""
    y0, y1 = y

    def at(u, v):
        t = (u - y0) / (y1 - y0)
        z = mix(mix(*eave_z, t), mix(*ridge_z, t), v)
        w = min(max(v, 0), 1)
        z -= sag * 4 * w * (1 - w) * (.75 + .25 * math.sin(u * 1.1 + eave_x))
        z += wave * math.sin(u * 1.7 + v * 3 + eave_x) * (1 - w * .6)
        z += lift * (2 * t - 1) ** 2 * (1 - w)
        return vec(mix(eave_x, ridge_x, v), u, z)
    return at


def mound(b):
    x0, x1, y0, y1, h = MOUND
    c = 1.5
    ring = [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]
    b.heap(ring, h, .9)


def corner_posts(b, front=True, rear=True):
    """The posts of the open hall that stay at level 2."""
    if front:
        for e in (-1, 1):
            b.log((CX + e * 5.4, -1.0, 1.6), (CX + e * 5.4, -1.0, 7.9), .52, 1.7, ((1.5, 3), (4.9, 4)), "wall", at=.24 + .02 * e)
    if rear:
        for e in (-1, 1):
            b.log((CX + e * 5.4, 6.5, 1.6), (CX + e * 5.4, 6.5, 7.8), .48, 1.6, ((1.5, 3), (5.1, 4)), "wall", at=.28 + .02 * e)
        b.log((CX, 7.0, 1.6), (CX, 7.0, 10.2), .52, 1.9, ((1.5, 3), (7.9, 4)), "wall", at=.34)


def level_1(b):
    mound(b)
    x0, x1, y0, y1, h = MOUND
    gap = [(CX - x0 - 3.6, CX - x0 + 3.6)]
    b.stones((x0 + .4, y0 - .1), (x1 - .4, y0 - .1), 1.15, (.45, .85), skip=gap)
    b.stones((x1 + .1, y0 + .6), (x1 + .1, y1 - .4), 1.25, (.45, .9))
    b.stones((x1 - .5, y1 + .1), (x0 + .5, y1 + .1), 1.3, (.5, .9))
    b.stones((x0 - .1, y1 - .4), (x0 - .1, y0 + .6), 1.25, (.45, .9))
    corner_posts(b)
    for e in (-1, 1):
        b.log((CX + e * 5.6, 2.8, 1.6), (CX + e * 5.6, 2.8, 6.4), .42, .9, ((1.5, 3),), "wall", at=.30 + .02 * e)
        b.log((CX + e * 5.5, -1.7, 2.75), (CX + e * 5.5, 7.1, 2.85), .26, phase="wall", at=.21 + .01 * e, n=6)   # the sill along the side
    b.log((CX, -.3, 2.3), (CX, -.3, 8.3), .46, 0, ((.6, 2), (5.0, 3)), "wall", at=.36)
    # ridge, eave poles and rafters
    b.log((CX, -1.9, 8.55), (CX, 6.8, 9.95), .3, 0, (), "wall", at=.45, n=6)
    for e in (-1, 1):
        b.log((CX + e * 5.75, -1.9, 6.25), (CX + e * 5.75, 7.4, 6.35), .2, phase="wall", at=.47, n=6)
        slope = tent(CX + e * 6.9, (6.05, 6.15), (9.25, 10.65), (-2.1, 7.3), .55)
        for i in range(5):
            b.rafter(slope, -1.3 + i * 2.0, at=.49 + .012 * i)
        b.hides(slope, (-2.1, 7.3), (0, 1), rows=2, cols=2, nu=3, nv=3)
    b.log((CX, -2.5, 9.3), (CX, 7.4, 10.8), .3, 0, ((1.1, 3), (6.2, 3)), "top", n=7)
    # ramp
    run = vec(0, -8.0, .35), vec(0, -4.9, 2.75)
    for i in range(6):
        p = mix(*run, (i + .5) / 6)
        g = .03 * (i % 2)
        b.beam("board", (CX - 2.45, p[1], p[2] + g), (CX + 2.45, p[1], p[2] - g), .60, .16, across=unit(run[1] - run[0]), phase="ware", solid=False).at = .60 + .012 * i
    for e in (-1, 1):
        b.log((CX + e * 2.95, -7.75, -.2), (CX + e * 2.95, -7.75, 2.1), .58, 0, ((1.05, 4),), "wall", at=.40 + .01 * e, n=10)
        b.beam("board", (CX + e * 2.75, -7.5, 1.55), (CX + e * 2.75, -4.4, 3.45), .42, .34, phase="ware", solid=False).at = .69
        # the skulls on their posts
        b.log((CX + e * 3.15, -4.5, 1.8), (CX + e * 3.15, -4.5, 5.2), .42, 0, ((1.1, 2),), "wall", at=.42 + .01 * e)
        b.skull((CX + e * 3.15, -4.65, 5.75), (0, -1, 0), 2.1, at=.94 + .01 * e)
    # fire
    c = vec(CX, -2.6, 2.6)
    for i in range(9):
        a = i * math.tau / 9
        b.stone(c + vec(math.cos(a) * 1.25, math.sin(a) * 1.05, -.05), (.34, .30, .42), "stone", "ware", .84 + .004 * i, n=5)
    for i in range(6):
        a = i * math.tau / 6 + .3
        b.log(c + vec(math.cos(a) * .85, math.sin(a) * .75, .08), c + vec(-math.cos(a) * .12, -math.sin(a) * .12, .75), .13, 0, (), "ware", "coal", n=5, at=.885 + .003 * i)
    b.put("ember", [__import__("kit").Face([c + vec(math.cos(a) * .55, math.sin(a) * .5, .10) for a in np.arange(6) * math.tau / 6], [(.5 + .4 * math.cos(a), .5 + .4 * math.sin(a)) for a in np.arange(6) * math.tau / 6], None, "ember")], "ware", .95)
    for p in ((x1 + 1.05, -4.9), (x1 + 1.05, .6), (x1 + 1.0, 6.3)):   # posts with shields along the right side
        b.log((*p, -.2), (*p, 3.3), .44, 0, ((2.75, 2),), "wall", at=.50)
        b.shield((p[0] + .52, p[1], 2.1), (1, 0, -.05), 1.0, at=.96)
        b.stone((p[0] + .2, p[1] - .75, 0), (.6, .5, .7)); b.stone((p[0] + .1, p[1] + .8, 0), (.5, .55, .6))
    b.lights.append({"position": [CX, -2.6, 3.6], "radius": 9})
    b.smoke = (CX, -2.6, 3.6)
    b.scaffolds = [(-8.0, 5.0, -1.6, 7.6, 7.0)]
    b.hull((-8.3, 6.3), (-5.8, 7.8), (0, 2.8)); b.hull((-8.0, 5.0), (-2.0, 7.4), (2.8, 9.6), (3.6, .6)); b.hull((CX - 3.4, CX + 3.4), (-8.3, -5.6), (0, 2.3))


def antler_pair(b, y0, y1, z0, z1, small=.55, big=1.0, x=CX):
    b.antlers((x + .1, y0, z0), small, .2)
    b.antlers((x + .9, y1, z1), big, .35)


def terrace(b, level):
    x0, x1, y0, y1 = TERRACE
    if level == 2:      # planks round the mound
        for i, (x, w) in enumerate(((x0, 6.0), (x0 + 6.0, 6.0))):
            for k in range(3):
                g = .06 * ((i + k) % 2)
                b.box("plank", (x, x + w - .04), (y0 - g, y0 + .5), (k * 1.0 + .02, k * 1.0 + .98), "wall", along=(1, 0, 0), solid=False)
        for x, e in ((x0, -1), (x1, 1)):
            for k in range(3):
                for j, (ya, yb) in enumerate(((y0, y0 + 7.4), (y0 + 7.4, y1))):
                    if e > 0 and j:
                        continue
                    b.box("plank", (x - .25 - .05 * ((j + k) % 2), x + .25 + .05 * ((j + k) % 2)), (ya + .02, yb - .02), (k * 1.0 + .02, k * 1.0 + .98), "wall", along=(0, 1, 0), solid=False)
        for k in range(3):
            b.box("plank", (x0, x1 + .2), (y1 - .3, y1 + .06 * (k % 2)), (k * 1.0 + .02, k * 1.0 + .98), "wall", along=(1, 0, 0), solid=False)
        b.box("earth", (x0 + .1, x1 - .1), (y0 + .1, -1.2), (2.3, FLOOR), "wall", solid=False)
        b.box("earth", (x0 + .1, x1 - .1), (-1.2, y1 - .1), (2.3, FLOOR), "wall", solid=False)


def make(level):
    b = Building("Orchold")
    b.smoke = None
    if level == 1:
        level_1(b)
    return b
