"""The Orchold (BKO0 to BKO4), five levels (T667). Metres of the model, twice those of the match: 20 x 16 m, 12 to 20 m high.

After the approved sheets (`content/art/orcs/orchold/concept`). Every level is the one below, raised on the same plot: the mound, the corner
posts, the brick house and the terrace are the same pieces in all levels that have them."""
import math

import numpy as np

from kit import UP, Building, Face, unit, vec

CX = -1.5                    # the ridge, the ramp and the mound
MOUND = (CX - 7.8, CX + 7.8, -5.6, 8.0, 2.6)     # its top is wider than the roof: the posts rise from its edge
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
    at.eave, at.ridge = eave_x, ridge_x
    return at


def old_slope(e):
    """A slope of level 1, and the hides on it, which hang over the pole at the eave (e: -1 the building's right, 1 its left)."""
    slope = tent(CX + e * 6.9, (6.05, 6.15), (9.25, 10.65), (-2.1, 7.3), .55)

    def over(u, v):
        p, q = slope(u, v), slope(u, EAVE)
        lift = max(0, EAVE_POLE(u) + .30 - q[2])
        return p + UP * lift * math.exp(-((p[0] - q[0]) / 1.3) ** 2)
    over.eave, over.ridge = slope.eave, slope.ridge
    return slope, over


EAVE = 1.15 / 6.9                                         # where that pole lies on the slope


def EAVE_POLE(y):                                         # noqa: N802
    return 6.25 + .1 * (y + 1.9) / 9.3


def under(*roofs, gap=.07):
    """Height of the underside of these roofs at (x, y); the higher one where two lie over each other."""
    def z(x, y):
        found = [f(y, (x - f.eave) / (f.ridge - f.eave))[2] for f in roofs if -.001 <= (x - f.eave) / (f.ridge - f.eave) <= 1.001]
        return max(found) - gap
    return z


def wall(b, a, c, low, roof, **k):
    """Masonry from a to c (x, y) that ends under the roof."""
    a, c = np.asarray(a, float), np.asarray(c, float)
    d = (c - a) / np.linalg.norm(c - a)
    deep = np.array((-d[1], d[0])) * k.get("thick", .45)      # its inner edge has to stay under the roof too

    def top(t):
        p, z = a + d * t, []
        for q in (p, p + deep):
            try:
                z.append(roof(*q))
            except ValueError:                                # past the end of the roof
                pass
        return min(z)
    b.masonry(a, c, low, top, **k)


def around(x0, x1, front, back, decks):
    """Scaffold at both sides and behind; the front stays open, where the ramp or the terrace is."""
    return [(x1, front, x1, back, 0, decks, True), (x1, back, x0, back, 0, decks, False), (x0, back, x0, front, 0, decks, False)]


def boards(b, corner):
    """The old boards that hold the earth of the terrace, the same from level 2 to 5; corner: also where the stair cuts in later."""
    x0, x1, y0, y1 = TERRACE
    for k in range(2):
        z = (k * 1.45, k * 1.45 + 1.45)
        for i, (xa, xb) in enumerate(((-5.2, -1.2), (-1.2, x1))):
            b.box("terrace", (xa, xb), (y0 - .08 * ((i + k) % 2), y0 + .4), z, "wall", along=(1, 0, 0), solid=False)
        for i, (xa, xb) in enumerate(((x0, -3.0), (-3.0, 3.5))):
            b.box("terrace", (xa, xb), (y1 - .4, y1 + .08 * ((i + k) % 2)), z, "wall", along=(1, 0, 0), solid=False)
        for i, (ya, yb) in enumerate(((-4.5, 1.6), (1.6, y1))):
            b.box("terrace", (x0 - .08 * ((i + k) % 2), x0 + .4), (ya, yb), z, "wall", along=(0, 1, 0), solid=False)
        b.box("terrace", (x1 - .4, x1 + .05 * k), (y0, -1.9), z, "wall", along=(0, 1, 0), solid=False)
        if corner:
            b.box("terrace", (x0, -5.2), (y0 - .04 * k, y0 + .4), z, "wall", along=(1, 0, 0), solid=False)
            b.box("terrace", (x0 - .04 * k, x0 + .4), (y0, -4.5), z, "wall", along=(0, 1, 0), solid=False)
        else:
            b.box("terrace", (-5.2, -4.8), (y0, -4.5), z, "wall", along=(0, 1, 0), solid=False)


def horns_behind(b, slope, x, y):
    """The large antlers behind, their root sunk into the hide."""
    z = slope(y, (x - slope.eave) / (slope.ridge - slope.eave))[2]
    b.antlers((x, y, z + .02), 1.05, .35)


def block_post(b, x, y, z):
    """A thick post with a square block for a head."""
    b.log((x, y, FLOOR - .3), (x, y, z), .36, 0, ((1.6, 3),), "wall")
    b.box("log", (x - .46, x + .46), (y - .46, y + .46), (z - .05, z + .72), "wall", top=.10)


def mound(b):
    x0, x1, y0, y1, h = MOUND
    c = .9
    ring = [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]
    b.heap(ring, h, .6)


def edge_post(b, e, y, at):
    """A thick pointed post at the edge of the roof of levels 1 and 2 (e: -1 the building's right side, 1 its left)."""
    x = CX + e * 6.55
    b.log((x, y, -.2), (x, y, 7.3), .5, 1.6, ((3.2, 3), (6.2, 4)), "wall", at=at)


def ridge_post(b):
    b.log((CX, 7.05, -.2), (CX, 7.05, 10.2), .52, 1.9, ((3.3, 3), (9.7, 4)), "wall", at=.34)


def level_1(b):
    mound(b)
    x0, x1, y0, y1, h = MOUND
    gap = [(CX - x0 - 3.6, CX - x0 + 3.6)]
    b.stones((x0 + .4, y0 - .1), (x1 - .4, y0 - .1), 1.15, (.45, .85), skip=gap)
    b.stones((x1 + .1, y0 + .6), (x1 + .1, y1 - .4), 1.25, (.45, .9))
    b.stones((x1 - .5, y1 + .1), (x0 + .5, y1 + .1), 1.3, (.5, .9))
    b.stones((x0 - .1, y1 - .4), (x0 - .1, y0 + .6), 1.25, (.45, .9))
    b.stone((CX + .1, y1 + .05, 0), (.85, .62, .95))             # at the foot of the ridge post
    ridge_post(b)
    for i, (e, y) in enumerate(((-1, -1.0), (1, -1.0), (1, 2.8), (1, 6.6), (-1, 6.6), (-1, 2.8))):
        edge_post(b, e, y, .23 + .012 * i)
    for e in (-1, 1):
        b.log((CX + e * 5.82, -1.9, 2.82), (CX + e * 5.82, 7.2, 2.88), .27, 0, ((.9, 3), (4.7, 3), (8.5, 3)), "wall", at=.345 + .01 * e, n=6)   # the sill along the side
    b.log((CX, -.3, 2.3), (CX, -.3, 8.62), .46, 0, ((.6, 2), (5.0, 3)), "wall", at=.36)
    # ridge, eave poles and rafters
    b.log((CX, -1.9, 8.55), (CX, 6.8, 9.95), .3, 0, (), "wall", at=.45, n=6)
    for e in (-1, 1):
        b.log((CX + e * 5.75, -1.9, 6.25), (CX + e * 5.75, 7.4, 6.35), .2, phase="wall", at=.47, n=6)
        slope, over = old_slope(e)
        for i in range(5):
            b.rafter(slope, -1.3 + i * 2.0, at=.49 + .012 * i)
        b.hides(over, (-2.1, 7.3), (0, 1), rows=2, cols=1, nu=6, nv=3)
    b.log((CX, -2.5, 9.3), (CX, 6.75, 10.7), .3, 0, ((1.1, 3), (6.2, 3)), "top", n=7)
    # ramp
    for e in (-1.5, 1.5):
        b.log((CX + e, -7.9, -.05), (CX + e, -4.6, 2.45), .2, phase="ware", at=.59, n=6)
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
    ash = [c + vec(math.cos(a) * 1.15, math.sin(a) * .95, .02) for a in np.arange(9) * math.tau / 9]
    b.put("stone", [Face(ash, [p[:2] for p in ash], None, "stone")], "ware", .88)
    for i, (a, up, far, r) in enumerate(((.3, .42, .30, .15), (1.5, .30, .42, .12), (2.5, .46, .22, .16), (3.7, .24, .50, .13), (4.6, .40, .30, .14), (5.6, .30, .36, .12))):
        d = vec(math.cos(a), math.sin(a) * .85, 0)              # burnt logs that fell in, no two alike
        b.log(c + d * 1.18 + UP * .09, c - d * far + UP * up, r, 0, (), "ware", "coal", n=6, at=.885 + .003 * i, wobble=.14)
    for p in ((x1 + 1.05, -4.9), (x1 + 1.05, .6), (x1 + 1.0, 6.3)):   # posts with shields along the right side
        b.log((*p, -.2), (*p, 3.3), .44, 0, ((2.75, 2),), "wall", at=.50)
        b.shield((p[0] + .52, p[1], 2.1), (1, 0, -.05), 1.0, at=.96)
        b.stone((p[0] + .2, p[1] - .75, 0), (.6, .5, .7)); b.stone((p[0] + .1, p[1] + .8, 0), (.5, .55, .6))
    b.scaffolds = around(-9.5, 6.5, -2.5, 8.55, (4.3, 6.4))     # open in front, between the posts of the roof and those of the shields
    b.hull((-9.6, 6.6), (-5.8, 8.3), (0, 2.8)); b.hull((-8.0, 5.0), (-2.0, 7.4), (2.8, 9.6), (3.6, .6)); b.hull((CX - 3.4, CX + 3.4), (-8.3, -5.6), (0, 2.3)); b.hull((6.6, 8.1), (-5.6, 7.1), (0, 3.2))


SHIELDS = (-4.3, -2.2, -.1, 2.0)     # on the front of the terrace, in every level from 2 on
FRONT = -4.4                         # of the wing: the corner of the terrace stands free before it
DOOR, OUT = 2.0, 10.25               # middle of the door in the left wall, and the outer posts of its pergola


def shields(b, more=()):
    x0, x1, y0, y1 = TERRACE
    for x in (*SHIELDS, *more):
        b.shield((x, y0 - .16, 1.75), (0, -1, 0), .92)
    for y in (-6.3, -4.5):
        b.shield((x1 + .16, y, 1.85), (1, 0, 0), .72)


def foot(b, level):
    """Boulders round levels 2 to 5."""
    x0, x1, y0, y1 = TERRACE
    left = x0 if level == 2 else -5.2
    b.stones((left + .2, y0 - .35), (x1, y0 - .35), 1.15, (.5, .85), phase="wall")
    b.stones((x1 + .3, y0 + .2), (x1 + .3, FRONT - .3), .9, (.35, .55), phase="wall")
    b.stones((x0 - .25, -4.2 if level > 2 else y0 + .4), (x0 - .25, y1), 1.25, (.5, .95), phase="wall")
    b.stones((8.6, y1 + .15), (x0, y1 + .15), 1.3, (.5, .95), phase="wall")
    if level > 3:
        b.stones((4.0, FRONT - .45), (9.2, FRONT - .45), 1.25, (.5, .85), phase="wall")
        b.stones((9.15, FRONT + .3), (9.15, DOOR - 2.1), 1.25, (.5, .9), phase="wall")
        b.stones((9.15, DOOR + 2.1), (9.15, y1), 1.25, (.5, .9), phase="wall")
    else:
        b.stones((4.1, -2.5), (9.0, -2.5), 1.2, (.5, .85), phase="wall")
        b.stones((9.3, 6.3), (9.3, y1), 1.0, (.5, .8), phase="wall")
        for y in (-1.95, 5.95):
            b.stone((OUT + .1, y, 0), (.6, .5, .7)); b.stone((OUT - .7, y - .1, 0), (.45, .5, .5))


def side_house(b, roof):
    """The low brick house at the right, levels 2 to 5: its rows are the same in all of them, only the last follows the roof."""
    wall(b, (8.6, -2.0), (8.6, 7.3), 0, roof)
    wall(b, (8.6, 7.3), (3.4, 7.3), 0, roof)
    wall(b, (3.4, 7.3), (3.4, -2.0), 2.7, roof, bump=.05)


def porch(b, roof):
    """Front wall of the side house; door and pergola on the building's own left, as in WBC2 (owner, T667): levels 2 and 3."""
    wall(b, (3.15, -2.0), (8.6, -2.0), 0, roof)          # into the edge of the terrace: no slit between them
    for k in range(2):
        b.box("terrace", (8.5, OUT + .35 - .2 * k), (-1.75, 5.75), (k * .26, k * .26 + .25), "wall", along=(0, 1, 0), solid=False)
    b.box("void", (8.5, 8.78), (DOOR - 1.2, DOOR + 1.2), (.5, 3.9), "trim", solid=False)
    b.leaf("plankdoor", (8.6, DOOR, .5), (1, 0, 0), 2.3, 3.5, "trim", stand=.22)
    for e in (-1, 1):
        b.log((8.84, DOOR + e * 1.45, .4), (8.84, DOOR + e * 1.45, 4.05), .2, phase="trim", n=6)
        b.log((OUT, DOOR + e * 3.4, -.1), (OUT, DOOR + e * 3.4, 5.15), .36, 0, ((4.5, 3),), "wall")
    b.log((8.84, DOOR - 1.9, 4.15), (8.84, DOOR + 1.9, 4.15), .2, phase="trim", n=6)
    b.log((OUT, DOOR - 4.0, 5.38), (OUT, DOOR + 4.0, 5.42), .27, 0, ((.6, 2), (7.4, 2)), "top", n=7)
    b.log((9.4, DOOR - 3.7, 5.44), (9.4, DOOR + 3.7, 5.48), .17, phase="top", n=6)
    for k in range(4):
        y = DOOR + (k - 1.5) * 2.27
        b.log((8.45, y, 5.62), (OUT + .5, y, 5.72), .17, phase="top", n=6)


def level_2(b):
    x0, x1, y0, y1 = TERRACE
    boards(b, True)
    b.box("earth", (x0 + .1, x1 - .1), (y0 + .1, -1.9), (2.3, FLOOR - .04), "wall", solid=False)
    b.box("earth", (x0 + .1, 3.7), (-1.9, y1 - .35), (2.3, FLOOR - .04), "wall", solid=False)
    ridge_post(b)
    for y in (-1.0, 2.8, 6.6):
        edge_post(b, -1, y, None)
    b.log((2.88, -2.92, FLOOR - .3), (2.88, -2.92, 7.1), .42, 1.5, ((2.3, 3), (3.9, 4)), "wall")   # the tall post at the end of the rail
    b.log((CX, -1.9, 8.55), (CX, 6.8, 9.95), .3, 0, (), "wall", n=6)
    # the left slope is that of level 1; the right one reaches down over the house
    left = old_slope(-1)[1]
    right = tent(9.5, (5.95, 6.0), (9.25, 10.65), (-2.3, 7.9), .45)
    roof = under(left, right)
    for y in (-2.0, 7.0):
        b.log((9.25, y, -.2), (9.25, y, 6.9), .46, 1.5, ((2.6, 3), (6.0, 3)), "wall")
    side_house(b, roof)
    porch(b, roof)
    # the hall is open to the roof; a thin rim of bricks follows the hides
    o, half = CX - .35, 5.0
    bow = lambda x: FLOOR - .2 if abs(x - o) >= half - .001 else 4.3 + (roof(x, -1.0) - .75 - 4.3) * (1 - (abs(x - o) / half) ** 3) ** .4  # noqa: E731
    marks = [o + half * math.cos(k * math.pi / 10) + 7.9 for k in range(11)] + [o - half + 7.9 - .01, o + half + 7.9 + .01]
    wall(b, (-7.9, -1.0), (3.8, -1.0), lambda t: bow(t - 7.9), roof, bump=.06, thick=.7, step=2.0, marks=marks)
    for y in (-1.1, -.22):   # poles close what is left between the bricks and the hides
        for slope, v in ((left, (.0, .97)), (right, (.42, .97))):
            b.rafter(slope, y, r=.15, under=.0, phase="wall", points=np.linspace(*v, 7))
    for z in (4.1, 5.0):
        b.log((-7.6, -.6, z), (-7.6, 6.8, z), .15, phase="trim", n=5)
        b.log((-7.8, 6.8, z), (3.6, 6.8, z), .15, phase="trim", n=5)
    b.hides(left, (-2.1, 7.3), (0, 1), rows=2, cols=1, nu=6, nv=3)
    for i in range(5):
        b.rafter(right, -1.6 + i * 2.1, phase="frame")
    b.hides(right, (-2.3, 7.9), (0, 1), rows=3, cols=1, nu=6, nv=2)
    b.log((CX, -2.5, 9.3), (CX, 6.75, 10.7), .3, 0, ((1.1, 3), (6.2, 3)), "top", n=7)
    b.antlers((CX + .1, -2.3, 9.5), .6, .2)
    horns_behind(b, right, CX + 1.5, 6.6)
    b.rail([(x0 + .2, -1.9), (x0 + .2, y0 + .25), (x1 - .25, y0 + .25), (x1 - .25, -2.4)], FLOOR)
    for x in (-7.7, -5.4):   # the two climbing frames
        b.log((x, -8.3, -.1), (x + .1, -7.15, 5.0), .19, phase="ware", n=6)
        for i in range(5):
            t = (i + .7) / 5.4
            p = vec(x + .1 * t, -8.3 + 1.15 * t - .2, -.1 + 5.1 * t)
            b.log(p + (-.95, 0, .05 * (-1) ** i), p + (.95, 0, -.05 * (-1) ** i), .14, phase="ware", n=5, more=b.rope(p, (1, 0, 0), .14, 2, .10, 6))
    shields(b, (-6.55,))
    foot(b, 2)
    b.climb = around(-9.75, 11.55, -2.6, 8.9, (2.4, 4.7))
    b.hull((-9.1, 3.3), (-7.6, 7.9), (0, 3.1)); b.hull((3.3, 9.1), (-2.4, 7.9), (0, 5.8)); b.hull((9.1, OUT + .45), (-2.1, 6.1), (0, 5.8)); b.hull((-8.4, 9.3), (-2.0, 7.8), (3.1, 10.2), (5.4, .5))


def stair(b):
    """Split logs at the left front of the terrace, levels 3 to 5, with two frames of poles over them."""
    lo, hi = vec(0, -8.0, .25), vec(0, -4.75, 3.0)
    for i in range(9):
        p = mix(lo, hi, (i + .3) / 9)
        b.log((-8.75, p[1], p[2]), (-5.35, p[1], p[2] + .04 * (-1) ** i), .24, phase="ware", mat="greylog", n=6)
    b.box("earth", (-8.7, -5.3), (-5.6, -4.5), (0, 2.2), "wall", solid=False)
    b.loft("earth", [(-8.6, -7.6, -.1), (-5.4, -7.6, -.1), (-5.4, -4.6, -.1), (-8.6, -4.6, -.1)], [(-8.6, -7.5, .25), (-5.4, -7.5, .25), (-5.4, -4.6, 2.75), (-8.6, -4.6, 2.75)], "wall", solid=False)
    for x in (-8.05, -6.1):
        a, c = vec(x, -8.35, .25), vec(x + .1, -4.3, 3.65)
        b.log(a, c, .15, phase="ware", n=5)
        for i in range(4):
            p = mix(a, c, (i + .6) / 4.2) + UP * .16
            b.log(p + (-.85, 0, .05 * (-1) ** i), p + (.85, 0, -.05 * (-1) ** i), .12, phase="ware", n=5, more=b.rope(p, (1, 0, 0), .12, 2, .10, 5))
    b.stones((-9.05, -4.6), (-9.05, -8.0), 1.0, (.45, .75), phase="wall")


def hall(b, level, right):
    """The house of levels 3 to 5 on its terrace; the great roof stands one floor higher. right: its right slope."""
    x0, x1, y0, y1 = TERRACE
    boards(b, False)
    b.box("earth", (-5.15, x1 - .05), (y0 + .05, -1.0), (2.2, FLOOR), "wall", solid=False)
    b.box("earth", (x0 + .05, -5.15), (-4.45, y1 - .05), (2.2, FLOOR - .01), "wall", solid=False)
    b.box("earth", (-5.15, 3.7), (-1.7, y1 - .35), (2.2, FLOOR - .01), "wall", solid=False)
    stair(b)
    left = tent(-8.9, (8.55, 8.6), (13.0, 13.3), (-2.6, 7.9), .75)
    roof = under(left, right)
    wall(b, (-7.5, -1.6), (4.2, -1.6), FLOOR - .2, roof)
    wall(b, (4.2, 7.3), (-7.5, 7.3), FLOOR - .2, roof)
    wall(b, (-7.5, 7.3), (-7.5, -1.6), FLOOR - .2, roof)
    for x, y in ((-7.5, -1.6), (4.0, -1.6), (-7.5, 7.12)):     # thick corners
        b.box("brick", (x - .5, x + .5), (y - .42, y + .42), (FLOOR - .2, 7.9), "wall", top=.1)
    b.loose_bricks((-7.0, -1.6), (3.6, -1.6), (3.3, 7.9), 26, roof=roof,
                   clear=[((x, -1.6, 7.45), .95, 1.0) for x in (-5.9, -4.2, .1, 1.8)] + [((x, -1.6, 5.3), 1.2, .7) for x in (-2.5, -1.0)])
    b.loose_bricks((-7.5, 6.8), (-7.5, -1.0), (3.4, 7.6), 12, roof=roof)
    b.loose_bricks((3.6, 7.3), (-7.0, 7.3), (3.4, 7.9), 12, roof=roof)
    b.loose_bricks((-7.0, -1.6), (3.6, -1.6), (8.4, 11.5), 14, level, roof=roof)     # those above go and come with their rows
    b.loose_bricks((3.6, 7.3), (-7.0, 7.3), (8.4, 11.5), 8, level, roof=roof)
    for x, w in ((-5.9, .8), (-4.2, .9), (.1, .85), (1.8, .75)):
        b.opening((x, -1.6, 7.0 + .08 * math.sin(x * 3)), (0, -1, 0), w, .95, stand=.36)
    for x, z, w in ((-2.85, 4.95, 1.4), (-.75, 5.1, 1.3)):     # the slot, broken in two
        b.opening((x, -1.6, z), (0, -1, 0), w, .5, stand=.32)
    b.log((CX, -2.2, 12.52), (CX, 7.6, 12.82), .32, phase="wall", n=7)            # the ridge log closes the peak under the hides
    for i in range(5):
        b.rafter(left, -1.9 + i * 2.2, phase="frame")
    b.hides(left, (-2.6, 7.9), (0, 1), rows=3, cols=1, nu=6, nv=2)
    block_post(b, x0 + .45, -2.1, 5.7)
    b.rail([(x0 + .2, -2.4), (x0 + .2, -4.3)], FLOOR)
    b.rail([(-5.0, y0 + .25), (x1 - .25, y0 + .25), (x1 - .25, -2.4 if level == 3 else FRONT)], FLOOR)
    shields(b)
    b.log((CX, -2.55, 12.97), (CX, 7.85, 13.27), .17, phase="top", mat="hide", n=6)   # a roll of hide over the seam of the two slopes
    horns_behind(b, right, CX + 1.6, 6.7)
    foot(b, level)
    b.climb = around(-9.75, 11.55, -2.7, 8.9, (2.4, 4.7, 7.0))
    b.hull((-9.1, 3.3), (-7.6, 7.9), (0, 3.1)); b.hull((-8.6, 5.4), (-2.4, 7.8), (3.1, 13.0), (5.6, .3))
    return left


def level_3(b):
    right = tent(9.6, (6.95, 7.0), (13.0, 13.3), (-2.6, 7.9), .70)
    hall(b, 3, right)
    side_house(b, under(right))
    porch(b, under(right))
    block_post(b, 2.85, -2.95, 5.6)
    b.loose_bricks((8.6, -1.6), (8.6, 7.0), (.8, 6.6), 14, roof=under(right), clear=[((8.6, DOOR, 2.4), 1.8, 2.3)])
    for i in range(5):
        b.rafter(right, -1.9 + i * 2.2, phase="frame")
    b.hides(right, (-2.6, 7.9), (0, 1), rows=4, cols=1, nu=6, nv=2)
    b.antlers((CX + .3, -2.55, 12.9), .6, .2)
    b.hull((3.3, 9.1), (-2.4, 7.9), (0, 7.0)); b.hull((9.1, OUT + .45), (-2.1, 6.1), (0, 5.8))


def level_4(b, level=4):
    right = tent(5.6, (9.25, 9.35), (13.0, 13.3), (-2.6, 7.9), .45)
    wing = tent(10.0, (6.0, 6.2), (9.05, 9.15), (FRONT - .9, 7.9), .40, .10, ridge_x=3.4)
    left = hall(b, level, right)
    low = under(wing)
    side_house(b, low)
    wall(b, (4.2, -1.6), (4.2, 7.3), 7.4, under(right))
    wall(b, (8.6, FRONT), (8.6, -2.0), 0, low)
    wall(b, (3.4, -2.0), (3.4, FRONT), 0, low, bump=.05)
    wall(b, (3.4, FRONT), (8.6, FRONT), 0, low)
    b.loose_bricks((8.6, FRONT + .2), (8.6, 7.0), (.8, 6.2), 18, roof=low, clear=[((8.6, DOOR, 2.4), 2.1, 2.9)])
    b.loose_bricks((3.8, FRONT), (8.4, FRONT), (5.2, 8), 8, roof=low, clear=[((6.0, FRONT, 3.9), .6, .9)])
    for x in (3.55, 8.55):
        b.box("brick", (x - .42, x + .42), (FRONT - .3, FRONT + .45), (0, 5.4 if x > 5 else 7.2), "wall", top=.08)
    for i in range(5):
        b.rafter(right, -1.9 + i * 2.2, phase="frame")
    for i in range(6):
        b.rafter(wing, FRONT - .3 + i * 2.2, phase="frame")
    b.hides(wing, (FRONT - .9, 7.9), (0, 1), rows=3, cols=1, nu=6, nv=1)
    b.hides(right, (-2.6, 7.9), (0, 1), rows=3, cols=1, nu=6, nv=2)
    b.log((3.42, FRONT - .75, 8.86), (3.42, -1.7, 8.92), .26, phase="top", n=6)    # closes the upper edge of the wing before the hall
    # the great door under a round head of clay
    b.door((8.7, DOOR, 0), (1, 0, 0), 2.9, 4.4, "clay", .4, True, False)
    b.leaf("archdoor", (8.7, DOOR, 0), (1, 0, 0), 2.9, 4.4, "trim", True, .12)
    b.opening((6.0, FRONT, 3.6), (0, -1, 0), .45, .85, stand=.32)
    # the post of the gable and its horns
    b.log((CX, -3.1, FLOOR - .2), (CX, -3.1, 12.0), .5, 0, ((7.9, 4), (6.9, 3)), "wall", n=9)
    b.antlers((CX, -3.1, 12.1), .62, .2)
    for e in (-1, 1):
        b.log((CX, -3.0, 9.7), (CX + e * 2.6, -2.3, 10.7), .17, phase="trim", n=5)
    # the horns along the stair
    for i in range(4):
        t = i / 3
        p = vec(-9.0, mix(-7.8, -4.3, t), mix(.2, 2.6, t))
        b.horn(p, p + vec(.15, -.1, 3.2), .40, (-.55, 0, .1), 7, 5)
    for p in (vec(-5.0, -5.0, 2.8), vec(-8.4, -3.4, 2.8)):
        b.horn(p, p + vec(.35, 0, 2.6), .33, (-.45, 0, .1), 7, 5)
    b.shield((TERRACE[0] - .16, -3.0, 1.75), (-1, 0, 0), .92)
    b.hull((3.3, 9.3), (FRONT - .4, 7.9), (0, 8.8), (0, 0)); b.hull((CX - .6, CX + .6), (-3.7, -2.4), (3.1, 12.6))
    b.climb = [(11.55, FRONT - 1.2, 11.55, 8.9, 0, (2.4, 4.7), True), (11.55, 8.9, 1.0, 8.9, 0, (2.4, 4.7, 7.0), False)]   # only the side that changes
    return left, right, wing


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
    roofs = level_4(b, 5)
    turret(b, CX + .5, 3.0, 2.2, 10.0, 15.7, 18.2, 1.8)
    turret(b, 3.3, -.3, 1.7, 8.0, 12.5, 14.6, 1.7)
    b.hull((CX - 2.3, CX + 3.3), (.2, 5.8), (10.5, 18.5), .9); b.hull((1.0, 5.6), (-2.6, 2.0), (7.5, 14.8), .8)
    on = under(*roofs, gap=-.12)                                 # scaffold only round the towers, its poles stand on the hides
    b.climb = [(2.4, 1.9, 2.4, 6.05, on, (14.1,), False), (2.4, 6.05, -4.4, 6.05, on, (14.1,), False), (-4.4, 6.05, -4.4, -.4, on, (14.1,), False),
               (6.1, -2.4, 6.1, 2.5, on, (11.3,), False), (6.1, 2.5, 2.8, 2.5, on, (11.3,), False)]


def ruin(level):
    """What is left of a destroyed Orchold: mound or terrace and its stones stay, walls broken low, the hides lie on the heap with their logs."""
    b, g = Building("Orchold"), np.random.default_rng(6670 + level)
    first = level == 1

    def ragged(low, most, k):
        """The broken top of a wall, over the metres along it."""
        return lambda t: low + max(.15, most * (.46 + .30 * math.sin(t * .83 + k) + .24 * math.sin(t * 2.3 + k * 2.1)))

    def fallen(c, half, high, turn, k, mat="hide", rows=2):
        """A hide that lies over a heap at c, its edges on the ground."""
        m = math.radians(turn)

        def at(u, v):
            q, r = u / half[1], v * 2 - 1
            z = high * max(0, 1 - .8 * q * q - .8 * r * r) + .16 * math.sin(u * 1.9 + k) * math.cos(v * 6 + k) + .10
            x, y = r * half[0], u
            return vec(c[0] + x * math.cos(m) - y * math.sin(m), c[1] + x * math.sin(m) + y * math.cos(m), c[2] + max(.05, z))
        b.hides(at, (-half[1], half[1]), (0, 1), rows=rows, cols=1, nu=4, nv=2, mat=mat)

    def lies(x, y, z, turn, lean, long, r, tip=0.0):
        t, l = math.radians(turn), math.radians(lean)
        d, c = vec(math.cos(t) * math.cos(l), math.sin(t) * math.cos(l), math.sin(l)), vec(x, y, z)
        b.log(c - d * long / 2, c + d * long / 2, r, tip, ((long * .3, 2),) if r > .3 else (), "top", n=7)

    if first:
        mound(b)
        x0, x1, y0, y1, h = MOUND
        b.stones((x0 + .4, y0 - .1), (x1 - .4, y0 - .1), 1.15, (.45, .85), skip=[(CX - x0 - 3.6, CX - x0 + 3.6)])
        b.stones((x1 + .1, y0 + .6), (x1 + .1, y1 - .4), 1.25, (.45, .9))
        b.stones((x1 - .5, y1 + .1), (x0 + .5, y1 + .1), 1.3, (.5, .9))
        b.stones((x0 - .1, y1 - .4), (x0 - .1, y0 + .6), 1.25, (.45, .9))
        z = h
    else:
        boards(b, level == 2)
        x0, x1, y0, y1 = TERRACE
        z, wide = FLOOR, 1.05 if level < 4 else 1.35
        if level == 2:
            b.box("earth", (x0 + .1, x1 - .1), (y0 + .1, -1.9), (2.3, z - .04), "wall", solid=False)
        else:
            b.box("earth", (-5.15, x1 - .05), (y0 + .05, -1.0), (2.2, z), "wall", solid=False)
            b.box("earth", (x0 + .05, -5.15), (-4.45, -1.0), (2.2, z - .01), "wall", solid=False)
            stair(b)
        b.box("earth", (x0 + .1, 3.7), (-1.9, y1 - .35), (2.3, z - .03), "wall", solid=False)
        b.box("earth", (3.3, 8.5), (-1.9 if level < 4 else FRONT + .1, 7.2), (-.1, .12), "base", solid=False)
        for k in range(2):                                      # the house hid this side of the terrace
            b.box("terrace", (x1 - .35, x1 + .22), (-1.95, y1 - .3), (k * 1.47, k * 1.47 + 1.47), "wall", along=(0, 1, 0), solid=False)
        foot(b, level)
        y = -2.0 if level < 4 else FRONT
        for i, (p, q) in enumerate((((3.4, y), (8.6, y)), ((8.6, y), (8.6, .4)), ((8.6, 3.6), (8.6, 7.3)), ((8.6, 7.3), (3.6, 7.3)))):
            b.masonry(p, q, 0, ragged(0, 2.6 + .3 * level, i * 1.7), high=wide, bump=.10, step=wide)
        if level > 2:
            for i, (p, q) in enumerate((((-7.5, -1.6), (3.4, -1.6)), ((3.4, 7.3), (-7.5, 7.3)), ((-7.5, 7.3), (-7.5, -1.6)))):
                b.masonry(p, q, z - .1, ragged(z, 1.5 + .35 * level, i * 2.3 + 1), high=wide, bump=.10, step=wide)
        else:
            for x, k in ((-7.9, 1), (2.4, 2)):
                b.masonry((x, -1.0), (x + 1.4, -1.0), z - .1, ragged(z, 2.4, k), high=.9, bump=.05, step=.7)
        lies(9.6, 3.6, .55, 84, 3, 5.6, .30)
        for y in (-1.4, 5.4):
            b.log((OUT if level < 4 else 8.95, y, -.1), (OUT + .15 if level < 4 else 9.0, y, 1.5 + .12 * y), .34, 0, (), "wall")
        b.leaf("plankdoor" if level < 4 else "archdoor", (8.9, 2.0, .15), unit((.75, 0, .66)), 2.3, 2.6, "trim", level > 3, .12)
        for x in (-3.8, .9):
            b.shield((x, y0 - .14, 1.75), (0, -1, 0), .92)
        if level < 5:                                           # the caps of its turrets need the triangles
            b.rail([(-2.0, y0 + .25), (x1 - .25, y0 + .25)], z)
    # posts broken at all heights; the one of the ridge is still tall
    for i, (e, y) in enumerate(((-1, -1.0), (1, -1.0), (1, 2.8), (1, 6.6), (-1, 6.6), (-1, 2.8))):
        if first or (level == 2 and e < 0):
            h = z + (1.6, .9, 2.9, 1.3, 2.4, .7)[i]
            b.log((CX + e * 6.55, y, -.2), (CX + e * 6.5, y + .1, h), .5, 0, ((h - 1.0, 3),), "wall")
    if level < 3:
        b.log((CX, 7.05, -.2), (CX + .3, 6.9, z + 4.3), .52, 0, ((z + 2.4, 4),), "wall")
    fallen((CX - 2.3, 3.4, z), (3.6, 3.4), 1.3 + .12 * level, 12, 1.0)
    fallen((CX + 2.6, 2.1, z), (2.9, 3.6), 1.0 + .12 * level, -24, 2.6)
    if not first:
        fallen((6.0, 2.6, .1), (2.4, 4.0), 1.7 + .15 * level, 5, 4.2)
    for q in ((-3.6, 1.5, z + 1.75, 28, 9, 8.0, .28), (-.4, 3.6, z + 1.9, -40, 12, 7.2, .28), (1.3, -.2, z + .75, 12, 7, 5.4, .18), (-5.6, 4.4, z + .95, 78, 6, 5.0, .18), (-2.2, 5.6, z + 1.15, 165, 7, 5.6, .18), (.8, 1.4, z + 1.65, 70, 13, 5.2, .16)):
        lies(*q)
    b.antlers((CX - .9, -2.6, z + .15), .8, 1.3)
    if first:
        for e in (-1, 1):
            b.log((CX + e * 2.95, -7.75, -.2), (CX + e * 2.95, -7.75, 1.2 + .3 * e), .58, 0, ((.7, 3),), "wall", n=10)
        for i in range(3):
            q = mix(vec(0, -8.0, .35), vec(0, -4.9, 2.75), (i * 2 + .5) / 6)
            b.beam("board", (CX - 2.45 + .4 * i, q[1], q[2]), (CX + 2.2, q[1] + .3 * i, q[2] - .1), .60, .16, across=unit((0, 3.1, 2.4)), phase="ware", solid=False)
        b.skull((CX + 3.0, -4.2, z + .75), unit((.4, -1, .2)), 2.0)
        for y, h in ((-4.9, 1.1), (.6, 2.6), (6.3, .8)):
            b.log((x1 + 1.05, y, -.2), (x1 + 1.05, y, h), .44, 0, (), "wall")
        b.shield((x1 + 1.57, .6, 1.75), (1, 0, -.05), 1.0)
    if level > 3:
        b.log((CX, -3.1, z - .2), (CX + .2, -3.2, z + 3.6), .5, 0, ((2.6, 4),), "wall", n=9)
        for i in (0, 2):
            q = vec(-9.0, mix(-7.8, -4.3, i / 3), mix(.2, 2.6, i / 3))
            b.horn(q, q + vec(.15, -.1, 3.2), .40, (-.55, 0, .1), 7, 5)
        lies(5.4, 1.2, 2.6, 60, 12, 6.0, .26)
    if level == 5:                                              # the caps of the turrets came down whole, the round walls broke
        b.turned("brick", (3.0, -.2, 0), [(z - .1, 1.75), (z + 1.5, 1.7)], 12, "wall")
        b.straw_cone((3.0, -.2), 2.3, z + 1.35, z + 3.5, rows=3, n=10)
        b.straw_cone((-3.9, 4.0), 2.7, z + 1.6, z + 4.1, rows=3, n=10)
        b.horn((-3.9, 4.0, z + 3.7), (-3.5, 3.8, z + 5.6), .34, (.08, 0, 0), 7, 4)
    for i in range(24 if level < 4 else 16):                             # lumps of the walls, or stones of the mound
        s = g.uniform(.24, .55)
        x, y = g.uniform(-7.0, 2.6), g.uniform(-4.4, 6.8)
        low = z
        if not first and i % 2:
            x, y, low = g.uniform(3.9, 8.2), g.uniform(-1.5, 6.8), .1
        b.stone((x, y, low - .03), (s * 1.3, s, s * .9), "stone" if first else "brick", "ware", n=5)
    return b


def make(level):
    b = Building("Orchold")
    b.smoke = None
    (level_1, level_2, level_3, level_4, level_5)[level - 1](b)
    return b
