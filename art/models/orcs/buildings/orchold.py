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
    c = .9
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
        b.log((CX + e * 5.6, 2.8, 1.6), (CX + e * 5.6, 2.8, 5.5), .42, 0, ((1.5, 3),), "wall", at=.30 + .02 * e)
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
        b.log((CX + e * 3.15, -4.5, 1.8), (CX + e * 3.15, -4.5, 5.45), .42, 0, ((1.1, 2),), "wall", at=.42 + .01 * e)
        b.skull((CX + e * 3.15, -4.7, 5.55), (0, -1, 0), 2.0, at=.94 + .01 * e, soot=e < 0)
    # fire
    c = vec(CX, -2.6, 2.6)
    for i in range(9):
        a = i * math.tau / 9
        b.stone(c + vec(math.cos(a) * 1.25, math.sin(a) * 1.05, -.05), (.34, .30, .42), "stone", "ware", .84 + .004 * i, n=5)
    for i in range(6):
        a = i * math.tau / 6 + .3
        b.log(c + vec(math.cos(a) * .85, math.sin(a) * .75, .08), c + vec(-math.cos(a) * .12, -math.sin(a) * .12, .75), .13, 0, (), "ware", "coal", n=5, at=.885 + .003 * i)
    for p in ((x1 + 1.05, -4.9), (x1 + 1.05, .6), (x1 + 1.0, 6.3)):   # posts with shields along the right side
        b.log((*p, -.2), (*p, 3.3), .44, 0, ((2.75, 2),), "wall", at=.50)
        b.shield((p[0] + .52, p[1], 2.1), (1, 0, -.05), 1.0, at=.96)
        b.stone((p[0] + .2, p[1] - .75, 0), (.6, .5, .7)); b.stone((p[0] + .1, p[1] + .8, 0), (.5, .55, .6))
    b.scaffolds = [(-8.0, 5.0, -1.6, 7.6, 7.0)]
    b.hull((-8.3, 6.3), (-5.8, 7.8), (0, 2.8)); b.hull((-8.0, 5.0), (-2.0, 7.4), (2.8, 9.6), (3.6, .6)); b.hull((CX - 3.4, CX + 3.4), (-8.3, -5.6), (0, 2.3))


def prism(b, mat, y0, y1, profile, phase="wall"):
    """A house body along y: profile (x, z) against the clock seen from the front."""
    return b.loft(mat, [(x, y1, z) for x, z in profile], [(x, y0, z) for x, z in profile], phase)


SHIELDS = (-4.3, -2.2, -.1, 2.0)     # on the front of the terrace, in every level from 2 on


def foot(b, level):
    """Boulders round levels 2 to 5."""
    x0, x1, y0, y1 = TERRACE
    left = x0 if level == 2 else -5.2
    b.stones((left + .2, y0 - .35), (x1, y0 - .35), 1.15, (.5, .85), phase="wall")
    b.stones((x0 - .25, -4.2 if level > 2 else y0 + .4), (x0 - .25, y1), 1.25, (.5, .95), phase="wall")
    b.stones((8.6, y1 + .15), (x0, y1 + .15), 1.3, (.5, .95), phase="wall")
    if level < 4:
        b.stones((3.4, -6.9), (4.4, -6.9), 1.0, (.5, .8), phase="wall")
        b.stones((8.0, -6.9), (8.9, -6.9), 1.0, (.5, .8), phase="wall")
        b.stones((9.0, -6.2), (9.0, y1), 1.35, (.5, .9), phase="wall")
    else:
        b.stones((3.4, -7.35), (4.7, -7.35), .9, (.55, .85), phase="wall")
        b.stones((8.0, -7.35), (9.1, -7.35), .9, (.55, .85), phase="wall")
        b.stones((9.35, -6.6), (9.35, y1), 1.3, (.5, .9), phase="wall")


def side_house(b):
    """The low brick house at the right, levels 2 to 5."""
    prism(b, "brick", -2.0, 7.3, [(3.4, 0), (8.6, 0), (8.6, 5.5), (3.4, 7.3)])


def porch(b):
    """Porch, door and pergola before it, levels 2 and 3."""
    for k in range(2):
        b.box("plank", (3.3, 8.9), (-6.6, -2.0), (k * .8, k * .8 + .78), "wall", along=(1, 0, 0), solid=False)
    b.leaf("plankdoor", (6.1, -2.0, 1.58), (0, -1, 0), 2.3, 3.5, "trim", stand=.10)
    q = b.box("void", (4.9, 7.3), (-2.05, -1.9), (1.6, 4.9), "trim", solid=False)
    q.name = "doorway"
    for e in (-1, 1):
        b.log((6.1 + e * 1.45, -2.12, 1.5), (6.1 + e * 1.45, -2.12, 5.0), .2, phase="trim", n=6)
        b.log((6.1 + e * 2.45, -6.25, -.1), (6.1 + e * 2.45, -6.25, 5.7), .36, 0, ((5.1, 3),), "wall")
        b.log((6.1 + e * 2.45, -6.9, 5.75), (6.1 + e * 2.45, -1.2, 5.95), .22, phase="top", n=6)
    b.log((4.2, -2.12, 5.1), (8.0, -2.12, 5.1), .2, phase="trim", n=6)
    b.log((3.0, -6.3, 6.05), (9.3, -6.3, 6.0), .27, 0, ((.7, 2), (5.6, 2)), "top", n=7)
    for x in (5.3, 6.9):
        b.log((x, -6.8, 6.3), (x, -1.6, 6.35), .17, phase="top", n=6)
    b.log((4.6, -7.0, .35), (7.6, -7.0, .35), .34, phase="wall", n=7)


def antlers(b, front, back):
    b.antlers(front, .6, .2)
    b.antlers(back, 1.05, .35)


def level_2(b):
    x0, x1, y0, y1 = TERRACE
    mound(b)
    for k in range(3):       # raw planks round the mound
        z = (k, k + 1.0)
        for i, x in enumerate((x0, x0 + 6.0)):
            b.box("plank", (x, x + 6.0), (y0 - .07 * ((i + k) % 2), y0 + .5), z, "wall", along=(1, 0, 0), solid=False)
            b.box("plank", (x, x + 6.0), (y1 - .3, y1 + .07 * ((i + k) % 2)), z, "wall", along=(1, 0, 0), solid=False)
        for j, (ya, yb) in enumerate(((y0, y0 + 7.4), (y0 + 7.4, y1))):
            b.box("plank", (x0 - .06 * ((j + k) % 2), x0 + .3), (ya, yb), z, "wall", along=(0, 1, 0), solid=False)
        b.box("plank", (x1 - .3, x1), (y0 + .02, -2.0), z, "wall", along=(0, 1, 0), solid=False)
    b.box("earth", (x0 + .1, x1 - .1), (y0 + .1, -1.2), (2.3, FLOOR - .04), "wall", solid=False)
    b.box("earth", (x0 + .1, x1 + .4), (-1.2, y1 - .1), (2.3, FLOOR - .04), "wall", solid=False)
    corner_posts(b)
    b.log((CX - 5.6, 2.8, 1.6), (CX - 5.6, 2.8, 5.5), .42, 0, ((1.5, 3),), "wall")
    b.log((CX, -1.9, 8.55), (CX, 6.8, 9.95), .3, 0, (), "wall", n=6)
    side_house(b)
    porch(b)
    b.box("plank", (3.2, 4.5), (-5.75, -2.0), (0, FLOOR), "wall", along=(1, 0, 0), solid=False)   # the mound ends under the porch
    # brick pillar and arch of the hall
    b.box("brick", (-8.2, -7.2), (-1.5, -.5), (FLOOR, 6.4), "wall")
    n, r = 9, (5.0, 2.75)
    for i in range(n):
        a, c = math.pi * (1 - i / n), math.pi * (1 - (i + 1) / n)
        o = CX - .35, 4.0
        q = [(o[0] + math.cos(t) * (r[0] + w) * 1.06, o[1] + math.sin(t) * (r[1] + w)) for t, w in ((a, 0), (c, 0), (c, .6), (a, .6))]
        b.loft("brick", [(x, -.55, z) for x, z in q], [(x, -1.35, z) for x, z in q], "trim", solid=False)
    for x in (CX - .35 - 5.3 - .75, CX - .35 + 5.3):
        b.box("brick", (x, x + .8), (-1.35, -.55), (FLOOR, 4.2), "wall", solid=False)
    for y in (5.0, 7.0):     # low rails between the posts at the left and behind
        pass
    for z in (4.1, 5.0):
        b.log((-7.1, -.6, z), (-7.1, 6.8, z), .15, phase="trim", n=5)
        b.log((-7.4, 6.6, z), (3.6, 6.6, z), .15, phase="trim", n=5)
    # the left slope is that of level 1; the right one reaches down over the house
    left = tent(CX - 6.9, (6.05, 6.15), (9.25, 10.65), (-2.1, 7.3), .55)
    b.hides(left, (-2.1, 7.3), (0, 1), rows=2, cols=2, nu=3, nv=3)
    right = tent(9.5, (5.95, 6.0), (9.25, 10.65), (-2.3, 7.9), .30)
    for i in range(5):
        b.rafter(right, -1.6 + i * 2.1, phase="frame")
    b.hides(right, (-2.3, 7.9), (0, 1), rows=3, cols=2, nu=3, nv=2)
    b.log((CX, -2.5, 9.3), (CX, 7.4, 10.8), .3, 0, ((1.1, 3), (6.2, 3)), "top", n=7)
    antlers(b, (CX + .1, -2.3, 9.5), (CX + 1.5, 6.6, 10.3))
    b.rail([(x0 + .2, -1.9), (x0 + .2, y0 + .25), (x1 - .25, y0 + .25), (x1 - .25, -2.4)], FLOOR)
    for x in (-7.7, -5.4):   # the two climbing frames
        b.log((x, -8.3, -.1), (x + .1, -7.15, 5.0), .19, phase="ware", n=6)
        for i in range(5):
            t = (i + .7) / 5.4
            p = vec(x + .1 * t, -8.3 + 1.15 * t - .2, -.1 + 5.1 * t)
            b.log(p + (-.95, 0, .05 * (-1) ** i), p + (.95, 0, -.05 * (-1) ** i), .14, phase="ware", n=5, more=b.rope(p, (1, 0, 0), .14, 2, .10, 6))
    for x in (*SHIELDS, -6.55):
        b.shield((x, y0 - .16, 1.75), (0, -1, 0), .92)
    foot(b, 2)
    b.scaffolds = [(-8.8, 8.9, -2.0, 7.6, 7.0)]
    b.hull((-9.1, 3.3), (-7.6, 7.9), (0, 3.1)); b.hull((3.3, 9.1), (-6.8, 7.9), (0, 5.8)); b.hull((-8.4, 9.3), (-2.0, 7.8), (3.1, 10.2), (5.4, .5))


def stair(b):
    """Split logs at the left front of the terrace, levels 3 to 5."""
    lo, hi = vec(0, -8.0, .25), vec(0, -4.75, 3.0)
    for i in range(9):
        p = mix(lo, hi, (i + .3) / 9)
        b.log((-8.75, p[1], p[2]), (-5.35, p[1], p[2] + .04 * (-1) ** i), .24, phase="ware", mat="darklog", n=6)
    b.box("earth", (-8.7, -5.3), (-5.6, -4.5), (0, 2.2), "wall", solid=False)
    b.loft("earth", [(-8.6, -7.6, -.1), (-5.4, -7.6, -.1), (-5.4, -4.6, -.1), (-8.6, -4.6, -.1)], [(-8.6, -7.5, .25), (-5.4, -7.5, .25), (-5.4, -4.6, 2.75), (-8.6, -4.6, 2.75)], "wall", solid=False)
    b.stones((-9.05, -4.6), (-9.05, -8.0), 1.0, (.45, .75), phase="wall")


def hall(b, level):
    """The house of levels 3 to 5 on its terrace; the great roof stands one floor higher."""
    x0, x1, y0, y1 = TERRACE
    mound(b)
    for (xa, xb), (ya, yb) in (((-5.2, x1), (y0, -1.0)), ((x0, -5.2), (-4.5, -1.0)), ((x0, x1), (-1.0, y1))):
        b.box("terrace", (xa, xb), (ya, yb), (0, FLOOR - .12), "wall", top=.0)
    b.box("earth", (-5.25, x1), (y0 - .08, -1.0), (FLOOR - .14, FLOOR), "wall", solid=False)
    b.box("earth", (x0 - .08, -5.25), (-4.58, -1.0), (FLOOR - .14, FLOOR), "wall", solid=False)
    stair(b)
    side_house(b)
    prism(b, "brick", -1.6, 7.3, [(-7.5, FLOOR), (4.2, FLOOR), (4.2, 9.55), (CX, 12.95), (-5, 10.5), (-7.5, 9.2)])
    prism(b, "brick", -1.98, 7.28, [(3.45, 7.2), (8.58, 5.45), (8.58, 7.3), (4.2, 9.5), (3.45, 9.5)] if level == 3 else [(3.45, 7.2), (8.58, 5.45), (8.58, 6.55), (4.2, 8.65), (3.45, 8.9)]).solid = False
    for x, y in ((-7.5, -1.6), (4.0, -1.6), (-7.5, 7.3), (4.1, 7.3)):     # thick corners
        b.box("brick", (x - .5, x + .5), (y - .42, y + .42), (FLOOR if x < 0 or y < 0 else 0, 8.3), "wall", top=.1)
    for x in (-5.7, -4.0, .1, 1.8):
        b.opening((x, -1.6, 7.0), (0, -1, 0), .85, .95)
    b.opening((-1.7, -1.6, 4.9), (0, -1, 0), 3.2, .6)
    left = tent(-8.9, (8.55, 8.6), (13.0, 13.3), (-2.6, 7.9), .45)
    for i in range(5):
        b.rafter(left, -1.9 + i * 2.2, phase="frame")
    b.hides(left, (-2.6, 7.9), (0, 1), rows=3, cols=2, nu=3, nv=2)
    b.log((x0 + .35, -1.9, FLOOR - .3), (x0 + .35, -1.9, 6.4), .34, 0, ((2.2, 3),), "wall")
    b.rail([(x0 + .2, -2.4), (x0 + .2, -4.3)], FLOOR)
    b.rail([(-5.0, y0 + .25), (x1 - .25, y0 + .25)] + ([(x1 - .25, -2.4)] if level == 3 else []), FLOOR)
    for x in SHIELDS:
        b.shield((x, y0 - .16, 1.75), (0, -1, 0), .92)
    b.antlers((CX + 1.6, 6.7, 12.75), 1.05, .35)
    foot(b, level)
    b.scaffolds = [(-8.8, 9.0, -1.8, 7.6, 9.0)]
    b.hull((-9.1, 3.3), (-7.6, 7.9), (0, 3.1)); b.hull((-8.6, 5.4), (-2.4, 7.8), (3.1, 13.0), (5.6, .3))


def level_3(b):
    hall(b, 3)
    porch(b)
    b.box("terrace", (3.2, 4.5), (-5.75, -2.0), (0, FLOOR), "wall", solid=False)
    right = tent(9.6, (6.95, 7.0), (13.0, 13.3), (-2.6, 7.9), .35)
    for i in range(5):
        b.rafter(right, -1.9 + i * 2.2, phase="frame")
    b.hides(right, (-2.6, 7.9), (0, 1), rows=4, cols=2, nu=3, nv=2)
    b.antlers((CX + .3, -2.55, 12.9), .6, .2)
    b.shield((6.1, -6.75, .95), (0, -1, 0), .8)
    b.hull((3.3, 9.1), (-6.8, 7.9), (0, 7.0))


def level_4(b, level=4):
    hall(b, level)
    prism(b, "brick", -7.0, -1.9, [(3.4, 0), (9.0, 0), (9.0, 6.4), (3.4, 8.95)])
    for x in (3.6, 8.8):
        b.box("brick", (x - .42, x + .42), (-7.35, -6.6), (0, 5.6 if x > 5 else 7.4), "wall", top=.08)
    right = tent(5.6, (9.25, 9.35), (13.0, 13.3), (-2.6, 7.9), .30)
    wing = tent(10.0, (6.0, 6.2), (9.05, 9.15), (-7.9, 7.9), .12, .10, ridge_x=3.4)
    for i in range(5):
        b.rafter(right, -1.9 + i * 2.2, phase="frame")
    for i in range(7):
        b.rafter(wing, -7.2 + i * 2.3, phase="frame")
    b.hides(wing, (-7.9, 7.9), (0, 1), rows=3, cols=3, nu=3, nv=1)
    b.hides(right, (-2.6, 7.9), (0, 1), rows=3, cols=2, nu=3, nv=2)
    # the great door under a round head of clay
    b.door((6.4, -7.0, 0), (0, -1, 0), 2.9, 4.4, "terrace", .4, True, False)
    b.leaf("archdoor", (6.4, -7.0, 0), (0, -1, 0), 2.9, 4.4, "trim", True, .12)
    b.opening((4.25, -7.36, 3.3), (0, -1, 0), .55, .8)
    # the post of the gable and its horns
    b.log((CX, -3.1, FLOOR - .2), (CX, -3.1, 12.0), .5, 0, ((7.9, 4), (6.9, 3)), "wall", n=9)
    b.antlers((CX, -3.1, 12.1), .62, .2)
    for e in (-1, 1):
        b.log((CX, -3.0, 9.7), (CX + e * 2.6, -2.3, 10.9), .17, phase="trim", n=5)
    # the horns along the stair
    for i in range(4):
        t = i / 3
        p = vec(-9.0, mix(-7.8, -4.3, t), mix(.2, 2.6, t))
        b.horn(p, p + vec(.15, -.1, 3.2), .40, (-.55, 0, .1), 7, 5)
    for p in (vec(-5.0, -5.0, 2.8), vec(-8.4, -3.4, 2.8)):
        b.horn(p, p + vec(.35, 0, 2.6), .33, (-.45, 0, .1), 7, 5)
    b.shield((TERRACE[0] - .16, -3.0, 1.75), (-1, 0, 0), .92)
    b.hull((3.3, 9.3), (-7.3, 7.9), (0, 8.8), (0, 0))


def turret(b, x, y, r, z0, z1, tip, horn):
    b.turned("brick", (x, y, 0), [(z0, r * 1.04), (z1, r)], 12, "wall")
    for i in range(6):
        a = i * math.tau / 6 + .5
        d = vec(math.cos(a), math.sin(a), 0)
        b.log(vec(x, y, z1 - .25) + d * r * .8, vec(x, y, z1 - .30) + d * (r + .75), .17, phase="top", n=5)
    for a in (-1.9, -1.0, .6, 2.4):
        d = vec(math.cos(a), math.sin(a), 0)
        b.opening(vec(x, y, z1 - 1.75) + d * r * 1.0, d, .55, 1.0, "top")
    b.straw_cone((x, y), r + .6, z1 - .15, tip)
    b.horn((x, y, tip - .35), (x + .1, y, tip + horn), .34, (.08, 0, 0), 7, 4)


def level_5(b):
    level_4(b, 5)
    turret(b, CX + .5, 3.0, 2.2, 10.0, 15.7, 18.2, 1.8)
    turret(b, 3.3, -.3, 1.7, 8.0, 12.5, 14.6, 1.7)


def make(level):
    b = Building("Orchold")
    b.smoke = None
    (level_1, level_2, level_3, level_4, level_5)[level - 1](b)
    return b
