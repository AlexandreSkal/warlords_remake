"""The buildings of the Humans (T607), after the WBC2 pictures named beside each: every part that identifies the original, in the
materials of textures.py. The left face of a WBC2 picture is our front (-Y), the right face our +X side."""
import math

import numpy as np

from kit import UP, Building, unit, vec

NAMES = {}


def design(code, name, *footprint):
    def keep(f):
        NAMES[f.__name__.replace("_", "-")] = dict(code=code, name=name, make=f, footprint=footprint)
        return f
    return keep


def make(which, level=1):
    d = NAMES[which]
    b = d["make"](level) if d["code"] == "BKP0" else d["make"]()
    b.cells = d["footprint"]
    return b


# ---------------------------------------------------------------- Palace, BKP0 to BKP4
@design("BKP0", "Palace", 9, 8)
def palace(level=1):
    b = Building("Palace")
    P = 1.5                      # top of the plinth
    X, Y, E = 7.6, 6.7, 6.4      # half width, half depth of the walls, height of the eaves
    b.box("marble", (-8.9, 8.9), (-7.5, 7.9), (0, .45), "base", top=.12)
    b.box("marble", (-8.6, 8.6), (-7.2, 7.6), (.45, P - .25), "base", top=.22)
    b.box("marble", (-8.55, 8.55), (-7.15, 7.55), (P - .25, P), "base")
    # stairs between two cheeks
    for k in range(7):
        b.box("ashlar", (-2.4, 2.4), (-9.2 + .33 * k, -6.9), (0 if k == 0 else P * k / 7, P * (k + 1) / 7), "base")
    for s in (-1, 1):
        x = (2.4, 3.0) if s > 0 else (-3.0, -2.4)
        b.loft("marble", [(x[0], -9.4, 0), (x[1], -9.4, 0), (x[1], -7.0, 0), (x[0], -7.0, 0)], [(x[0], -9.4, .55), (x[1], -9.4, .55), (x[1], -7.0, P + .5), (x[0], -7.0, P + .5)], "base")
        # balustrade beside the stairs
        a, c = (3.0, 6.4) if s > 0 else (-6.4, -3.0)
        b.box("marble", (a, c), (-7.1, -6.85), (P + .62, P + .8), "trim")
        for i in range(7):
            x0 = a + .25 + (c - a - .5) * i / 6
            b.box("marble", (x0 - .1, x0 + .1), (-7.06, -6.88), (P, P + .62), "trim")
    # walls round an open court; the front opening is the door
    for s in (-1, 1):
        x = (3.1, X) if s > 0 else (-X, -3.1)
        b.box("ashlar", x, (-Y + .9, Y), (P, E), "wall")
        b.box("dark", (s * X - s * .06, s * X + s * .02), (-Y + 1.4, Y - .4), (P + 1.0, P + 1.25), "trim")
    b.box("ashlar", (-3.1, 3.1), (-Y + .9, -Y + 1.6), (P, E), "wall")
    b.box("ashlar", (-3.1, 3.1), (Y - .7, Y), (P, E), "wall")
    b.box("marble", (-3.1, 3.1), (-Y + 1.6, Y - .7), (P, P + .1), "base")
    # columns with gilded feet and heads, an entablature on them
    cols = [(x, -Y + .25) for x in (-X, -5.0, -3.35, 3.35, 5.0, X)] + [(s * X, y) for s in (-1, 1) for y in (-3.6, -1.0, 1.6, 4.2, Y)] + [(-3.8, Y), (0, Y), (3.8, Y)]
    for x, y in cols:
        ox, oy = (.28 if x > 0 else -.28) if abs(x) == X else 0, (.28 if y == Y else 0)
        c = (x + ox, y + oy, 0)
        b.turned("gold", c, [(P, .46), (P + .22, .46), (P + .3, .36)], 8, "wall", solid=False)
        b.turned("marble", c, [(P + .3, .34), (E - .45, .29)], 8, "wall")
        b.turned("gold", c, [(E - .45, .32), (E - .1, .44)], 8, "wall", solid=False)
    F = Y + .45
    b.box("marble", (-X - .5, X + .5), (-Y, -Y + 1.0), (E - .1, E + .25), "top")
    for s in (-1, 1):
        b.box("marble", (s * X - s * .3, s * (X + .55)), (-Y + 1.0, F), (E - .1, E + .25), "top")
    b.box("marble", (-X, X), (Y - .3, F), (E - .1, E + .25), "top")
    # windows between the columns
    for s in (-1, 1):
        for y in (-5.0, -2.3, .3, 2.9, 5.4):
            b.on_wall("window", (s * X, y, P + 1.6), (s, 0, 0), .85, 1.3)
        b.on_wall("window", (s * 6.3, -Y + .9, P + 1.6), (0, -1, 0), .75, 1.2)
        b.on_wall("window", (s * 2.0, Y, P + 1.6), (0, 1, 0), .85, 1.3)
        b.on_wall("window", (s * 5.6, Y, P + 1.6), (0, 1, 0), .85, 1.3)
        # blue niches with a gilded figure
        cx = s * 4.18
        b.box("void", (cx - .55, cx + .55), (-Y + .8, -Y + .92), (P + .9, P + 2.6), "trim")
        b.turned("gold", (cx, -Y + .72, P + .9), [(0, .2), (.5, .13), (1.0, .2), (1.25, .08), (1.5, .13), (1.65, .02)], 7, "trim", solid=False)
        fan = [(cx + math.cos(t) * .72, -Y + .62, P + 2.6 + math.sin(t) * .72) for t in np.linspace(0, math.pi, 7)]
        b.slab("blue", fan, .35, "trim")
        b.box("marble", (cx - .75, cx + .75), (-Y + .5, -Y + .95), (P + .6, P + .9), "trim")
    # the porch: two pairs of columns, a small roof with a blue pediment
    for s in (-1, 1):
        for y in (-Y - .2, ):
            c = (s * 1.7, y, 0)
            b.turned("gold", c, [(P, .36), (P + .2, .36), (P + .28, .28)], 8, "trim", solid=False)
            b.turned("marble", c, [(P + .28, .27), (4.5, .24)], 8, "trim")
            b.turned("gold", c, [(4.5, .25), (4.75, .36)], 8, "trim", solid=False)
    b.box("marble", (-2.15, 2.15), (-Y - .6, -Y + 1.0), (4.75, 5.0), "trim")
    b.gable("blue", (-1.9, -Y - .42), (1.9, -Y - .42), 5.0, 6.35, .3, "top")
    for s in (-1, 1):
        e0, e1 = vec(s * 2.35, -Y - .75, 4.98), vec(s * 2.35, -Y + 1.0, 4.98)
        r0, r1 = vec(0, -Y - .75, 6.7), vec(0, -Y + 1.0, 6.7)
        ring = [e0, e1, r1, r0] if s > 0 else [e1, e0, r0, r1]
        b.roof("shingle", *ring, .16, "top")
        b.beam("gold", e0, r0, .16, .2, phase="top")
    b.finial((0, -Y - .6, 6.7), .8)
    b.on_wall("door", (0, -Y + .9, P), (0, -1, 0), 2.3, 2.9, stand=.1)
    for s in (-1, 1):
        b.beam("marble", (s * 1.3, -Y + .8, P), (s * 1.3, -Y + .8, P + 2.9), .3, .3, phase="trim")
        b.beam("gold", (s * 1.17, -Y + .68, P), (s * 1.17, -Y + .68, P + 2.9), .08, .08, phase="trim")
    b.beam("gold", (-1.6, -Y + .75, P + 3.0), (1.6, -Y + .75, P + 3.0), .2, .3, phase="trim")

    # ---- the outer slopes, the same at every level
    W, R, H = X + .75, 2.95, 9.4
    ends = (-Y - .1, F + .2)
    for s in (-1, 1):
        e0, e1, r0, r1 = vec(s * W, ends[0], E + .25), vec(s * W, ends[1], E + .25), vec(s * R, ends[0], H), vec(s * R, ends[1], H)
        ring = [e0, e1, r1, r0] if s > 0 else [e1, e0, r0, r1]
        b.roof("shingle", *ring, .22)
        b.rafters(*ring, 8)
        n = unit(vec(s * (H - E - .25), 0, W - R))
        b.beam("gold", e0 + n * .05, e1 + n * .05, .24, .24, phase="top")
        for y in (0, 1):
            b.beam("gold", (e0, e1)[y] + n * .05, (r0, r1)[y] + n * .05, .2, .2, phase="top")
        if level > 1:
            for t in np.arange(1, 7) / 7:
                b.beam("gold", e0 + (e1 - e0) * t + n * .02, r0 + (r1 - r0) * t + n * .02, .1, .1, phase="top")
        for y, sign in ((-Y + .35, -1), (Y, 1)):  # wall under the slope, front and back
            q = [(s * (X + .3), y, E + .2), (s * R, y, E + .2), (s * R, y, H - .25)]
            q = q if (s < 0) == (sign < 0) else q[::-1]
            b.slab("marble", q, .4, "wall")
    if level == 1:  # the open court
        for s in (-1, 1):
            b.box("gold", (s * 2.7, s * 3.0), ends, (H - .28, H + .06), "top")
            b.box("marble", (s * 2.15, s * 2.75), (-Y + 1.6, Y - .7), (E - .1, E + .3), "top")
            b.box("ashlar", (s * 2.7, s * 3.05), (-Y + .9, Y), (E, H - .25), "wall")
            for y in (-3.4, -1.1, 1.2, 3.5):
                b.turned("marble", (s * 2.4, y, 0), [(P + .1, .28), (E - .1, .24)], 7, "wall")
                b.box("dark", (s * 3.02, s * 3.08), (y - .5, y + .5), (P + .4, P + 2.6), "trim")
            b.finial((s * 2.85, ends[0] + .1, H), .9)
            b.finial((s * 2.85, ends[1] - .1, H), .9)
        for y0, y1, out in ((-Y + .35, -Y + 1.0, -1), (Y - .6, Y, 1)):
            b.box("ashlar", (-3, 3), (y0, y1), (E, 7.7), "wall")
            b.box("gold", (-3, 3), (y0 - .1, y1 + .1), (7.7, 7.95), "top")
            for x in (-1.6, 1.6) if out < 0 else (-1.7, 0, 1.7):
                b.on_wall("void", (x, y1 if out < 0 else y0, E), (0, -out, 0), .9, 1.1, stand=.03, thick=.04)
                if out < 0:
                    b.on_wall("void", (x * 1.35, y0, E + .1), (0, -1, 0), .7, 1.0, stand=.03, thick=.04)
        b.box("marble", (-2.7, 2.7), (-Y + 1.6, -Y + 2.2), (E - .1, E + .3), "top")
        b.box("marble", (-2.7, 2.7), (Y - 1.3, Y - .7), (E - .1, E + .3), "top")
    if level >= 2:  # a second storey between the slopes: walls and a gabled roof
        U, T, D = 4.4, 9.9, 12.4
        y0, y1 = -Y + .1, Y + .1
        whole = level == 2
        spans = [(y0, y1)] if whole else [(y0, -3.7), (3.9, y1)]
        for a, c in spans:
            b.box("ashlar", (-U, U), (a + .15, c - .15), (E, T), "wall")
            b.box("marble", (-U - .25, U + .25), (a - .05, c + .05), (T - .35, T), "top")
            for s in (-1, 1):
                e0, e1, r0, r1 = vec(s * (U + .5), a - .25, T), vec(s * (U + .5), c + .25, T), vec(0, a - .25, D), vec(0, c + .25, D)
                ring = [e0, e1, r1, r0] if s > 0 else [e1, e0, r0, r1]
                b.roof("shingle", *ring, .22)
                b.rafters(*ring, 6 if whole else 2)
                n = unit(vec(s * (D - T), 0, U + .5))
                b.beam("gold", e0 + n * .05, e1 + n * .05, .24, .24, phase="top")
                for p, q in ((e0, r0), (e1, r1)):
                    b.beam("gold", p + n * .05, q + n * .05, .2, .2, phase="top")
                if whole:
                    for t in np.arange(1, 7) / 7:
                        b.beam("gold", e0 + (e1 - e0) * t + n * .02, r0 + (r1 - r0) * t + n * .02, .1, .1, phase="top")
                b.finial(e0 + (0, .1, 0), .8)
                b.finial(e1 - (0, .1, 0), .8)
            b.beam("gold", (0, a - .25, D + .03), (0, c + .25, D + .03), .28, .24, phase="top")
        b.gable("marble", (-U, y0 + .05), (U, y0 + .05), T, D - .15, .35, "wall")
        b.gable("marble", (U, y1 - .05), (-U, y1 - .05), T, D - .15, .35, "wall")
        b.finial((0, y0 - .1, D), 1.1)
        b.finial((0, y1 + .1, D), 1.1)
        for x in (-2.9, -1.45, 1.45, 2.9):
            b.box("marble", (x - .16, x + .16), (y0 + .05, y0 + .2), (E + .3, T - .35), "trim")
    if level >= 3:  # the main block over the crossing, flying buttresses, a pyramid roof
        Q, T, y0, y1 = 4.9, 12.6, -4.2, 4.4
        b.box("ashlar", (-Q, Q), (y0, y1), (E, T), "wall")
        b.box("marble", (-Q - .2, Q + .2), (y0 - .2, y1 + .2), (T - .4, T), "top")
        ring = [vec(-Q - .5, y0 - .5, T), vec(Q + .5, y0 - .5, T), vec(Q + .5, y1 + .5, T), vec(-Q - .5, y1 + .5, T)]
        b.cone("shingle", ring, (0, .1, 16.4), .22, "gold", .2)
        for p in ring:
            b.finial(p + (0, 0, .05), .8)
        for s in (-1, 1):
            for y in (-3.3, -1.1, 1.2, 3.4):
                x = s * 6.35
                b.box("ashlar", (x - .5, x + .5), (y - .38, y + .38), (E + .2, 9.6), "wall")
                b.box("marble", (x - .6, x + .6), (y - .46, y + .46), (9.6, 9.9), "top")
                q = [(x + s * .55, y - .33, 9.9), (x + s * .55, y - .33, 10.5), (s * Q, y - .33, 12.3), (s * Q, y - .33, 11.2)]
                q = q if s < 0 else q[::-1]
                b.slab("marble", q, .66, "top")
        if level == 3:
            b.turned("gold", (0, .1, 0), [(16.0, .5), (16.3, .42), (16.9, .4), (17.0, .55), (17.3, .62), (17.8, .4), (18.4, .1), (18.9, .02)], 10, "top", solid=False)
    if level >= 4:  # the golden dome on its drum
        c = (0, .1, 0)
        b.turned("marble", c, [(13.6, 3.75), (15.2, 3.6)], 20, "wall")
        b.turned("gold", c, [(15.2, 3.72), (15.42, 3.72), (15.5, 3.5)], 20, "top", solid=False)
        dome = [(15.45 + 3.55 * math.sin(t) * 1.02, 3.5 * math.cos(t)) for t in np.linspace(0, math.pi / 2 * .93, 7)]
        b.turned("gold", c, dome, 20, "roof", solid=False)
        for i in range(10):
            a = i * math.tau / 10
            for (h0, r0), (h1, r1) in zip(dome, dome[1:]):
                d = vec(math.cos(a), math.sin(a), 0)
                b.beam("dark", vec(*c) + d * (r0 + .02) + UP * h0, vec(*c) + d * (r1 + .02) + UP * h1, .12, .12, phase="top")
        b.turned("gold", c, [(18.9, .62), (19.0, .4), (19.7, .4), (19.8, .62), (20.1, .6), (20.6, .36), (21.2, .1), (21.8, .02)], 10, "top", solid=False)
    if level >= 5:  # four corner towers with lanterns
        for sx in (-1, 1):
            for y in (-4.2, 4.4):
                x = sx * 4.9
                b.box("ashlar", (x - .95, x + .95), (y - .95, y + .95), (E, 14.4), "wall")
                b.box("marble", (x - 1.1, x + 1.1), (y - 1.1, y + 1.1), (14.4, 14.75), "top")
                b.box("blue", (x - .82, x + .82), (y - .82, y + .82), (14.75, 15.7), "top")
                b.box("gold", (x - 1.0, x + 1.0), (y - 1.0, y + 1.0), (15.7, 15.9), "top")
                for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1), (0, -1), (1, 0), (0, 1), (-1, 0)):
                    b.box("gold", (x + i * .7 - .09, x + i * .7 + .09), (y + j * .7 - .09, y + j * .7 + .09), (15.9, 17.4), "top")
                b.box("gold", (x - 1.05, x + 1.05), (y - 1.05, y + 1.05), (17.4, 17.6), "top")
                r = [(x - 1.0, y - 1.0, 17.6), (x + 1.0, y - 1.0, 17.6), (x + 1.0, y + 1.0, 17.6), (x - 1.0, y + 1.0, 17.6)]
                b.cone("shingle", r, (x, y, 20.6), .1, "gold", .1, "top")
                b.finial((x, y, 20.4), 1.1)
    b.scaffolds = [(-8.9, 8.9, -7.2, 7.6, 6.5)]
    b.hull((-8.7, 8.7), (-7.3, 7.7), (0, 1.5))
    b.hull((-8.2, 8.2), (-7.0, 7.2), (1.5, 6.6))
    b.hull((-8.3, 8.3), (-7.0, 7.3), (6.6, 9.5), (5.3, 0))
    b.hull((-3.0, 3.0), (-9.4, -7.0), (0, 2.0), (0, .9))
    if level > 1:
        b.hull((-5.0, 5.0), (-6.9, 7.1), (6.6, 12.4 if level == 2 else 10), (3.5, 0) if level == 2 else 0)
    if level > 2:
        b.hull((-5.3, 5.3), (-4.7, 4.9), (6.6, 12.8))
        b.hull((-5.3, 5.3), (-4.7, 4.9), (12.8, 16.4), (4.6, 4.2))
    if level > 3:
        b.hull((-3.6, 3.6), (-3.5, 3.7), (13, 19.5), 1.2)
    if level > 4:
        for sx in (-1, 1):
            for y in (-4.2, 4.4):
                b.hull((sx * 4.9 - 1, sx * 4.9 + 1), (y - 1, y + 1), (6.6, 20), .3)
    return b


# ---------------------------------------------------------------- Barracks, BABA
@design("BABA", "Barracks", 8, 8)
def barracks():
    """Four wings round a yard, corners cut off; brick below, boards above; a gate with a raised portcullis between two lion banners."""
    b = Building("Barracks")
    O, I, C, E, T = 7.2, 3.0, 2.6, 5.4, 9.0
    outer = [(-O + C, -O), (O - C, -O), (O, -O + C), (O, O - C), (O - C, O), (-O + C, O), (-O, O - C), (-O, -O + C)]
    inner = [(-I + .9, -I), (I - .9, -I), (I, -I + .9), (I, I - .9), (I - .9, I), (-I + .9, I), (-I, I - .9), (-I, -I + .9)]
    g = 2.0  # half the gate
    def ring(a, c, z0, z1, mat, k=1.0, phase="wall"):
        a, c = np.array(a, float) * k, np.array(c, float)
        b.loft(mat, [(*p, z0) for p in (a[0], a[1], c[1], c[0])], [(*p, z1) for p in (a[0], a[1], c[1], c[0])], phase)
    for i in range(8):
        a, c = (outer[i], outer[(i + 1) % 8]), (inner[i], inner[(i + 1) % 8])
        if i == 0:
            for s in (-1, 1):
                x0, x1 = sorted((s * g, s * (O - C)))
                q0, q1 = sorted((s * g, s * (I - .9)))
                if s * g > 0:
                    lo = [(g, -O), (O - C, -O), (I - .9, -I), (g, -I + .001)]
                else:
                    lo = [(-O + C, -O), (-g, -O), (-g, -I + .001), (-I + .9, -I)]
                for mat, z0, z1 in (("brick", 0, 2.7), ("planks", 2.7, E)):
                    b.loft(mat, [(*p, z0) for p in lo], [(*p, z1) for p in lo])
            b.loft("planks", [(-g, -O, 3.6), (g, -O, 3.6), (g, -I, 3.6), (-g, -I, 3.6)], [(-g, -O, E), (g, -O, E), (g, -I, E), (-g, -I, E)])
        else:
            ring(a, c, 0, 2.7, "brick")
            ring(a, c, 2.7, E, "planks")
        p, q = np.array(a[0]), np.array(a[1])
        d = unit(q - p)
        out = vec(d[1], -d[0], 0)
        for z, w in ((2.7, .22), (E - .15, .22)):
            if i == 0 and z < 3:
                for s in (-1, 1):
                    b.beam("dark", (s * g, -O - .04, z), (s * (O - C), -O - .04, z), w, .16, across=UP, phase="trim")
            else:
                b.beam("dark", np.r_[p, z] + out * .04, np.r_[q, z] + out * .04, w, .16, across=UP, phase="trim")
        b.beam("dark", np.r_[p, 0] + out * .02, np.r_[p, E] + out * .02, .26, phase="trim")
        # roof: outer slope up to the ridge, inner slope down to the yard
        m = lambda u, v: (np.array(u) + np.array(v)) / 2  # noqa: E731
        k = 1.075
        ea, eb = np.r_[p * k, E - .1], np.r_[q * k, E - .1]
        ra, rb = np.r_[m(p, c[0]), T], np.r_[m(q, c[1]), T]
        ia, ib = np.r_[np.array(c[0]) * .86, E + .4], np.r_[np.array(c[1]) * .86, E + .4]
        b.roof("shingle", ea, eb, rb, ra, .24)
        b.roof("shingle", ib, ia, ra, rb, .24)
        b.rafters(ea, eb, rb, ra, 3)
        b.beam("dark", ea + UP * .05, ra + UP * .06, .26, .26, phase="top")
        b.beam("dark", ia + UP * .05, ra + UP * .06, .22, .22, phase="top")
        b.beam("dark", ra + UP * .05, rb + UP * .05, .3, .26, phase="top")
        b.beam("dark", ea, eb, .2, .24, phase="top")
    # windows of the wings
    for s, ys in ((1, (-3.0, 0, 3.0)), (-1, (-3.0, 0, 3.0))):
        for y in ys:
            b.window((s * O, y, 3.4), (s, 0, 0), .8, 1.1)
    for sx in (-1, 1):
        for t in (.3, .7):
            p = np.array((sx * (O - C), -O)) * (1 - t) + np.array((sx * O, -O + C)) * t
            b.window((*p, 3.4), (sx, -1, 0), .7, 1.05)
    for x in (-3, 0, 3):
        b.window((x, O, 3.4), (0, 1, 0), .8, 1.1)
    # gate: stone jambs, arch, portcullis half up, doors folded back
    b.door((0, -O - .05, 0), (0, -1, 0), 2 * g - .5, 3.9, "ashlar", .5, arch=.75, leaf=False)
    for s in (-1, 1):
        b.slab("planks", [(s * g, -O - .02, 2.6), (s * g, -O - .02, 3.65), (s * .2, -O - .02, 3.65), (s * 1.2, -O - .02, 3.3)][::1 if s < 0 else -1][::-1], .3, "trim")
        b.on_wall("door", (s * (g - .12), -O + 1.3, .05), (-s, 0, 0), 1.9, 3.0)
        b.picture("banner", [(s * 3.55 - .85, -O - .25, .9), (s * 3.55 + .85, -O - .25, .9), (s * 3.55 + .85, -O - .12, 4.7), (s * 3.55 - .85, -O - .12, 4.7)], "ware", .05)
        b.beam("timber", (s * 3.55 - 1.05, -O - .16, 4.75), (s * 3.55 + 1.05, -O - .16, 4.75), .14, phase="ware")
    for x in np.linspace(-1.75, 1.75, 8):
        b.beam("iron", (x, -O + .3, 2.05), (x, -O + .3, 3.7), .1, phase="trim")
    for z in (2.4, 3.0):
        b.beam("iron", (-1.9, -O + .3, z), (1.9, -O + .3, z), .1, phase="trim")
    # dormers and four chimneys
    slope = (T - E + .1) / (O * 1.075 - (O + I) / 2)
    on = lambda r: E - .1 + (O * 1.075 - r) * slope  # noqa: E731  height of the outer slope at a distance from the middle
    for x, y, out in ((-2.3, -6.75, (0, -1)), (2.3, -6.75, (0, -1)), (6.75, -1.4, (1, 0)), (6.75, 1.8, (1, 0)), (-6.75, 0, (-1, 0)), (0, 6.75, (0, 1))):
        b.dormer((x, y, on(6.75)), (*out, 0), 1.7, 1.55, slope)
    for x, y in ((-4.7, 3.4), (-.6, 5.1), (2.6, 4.9), (4.9, -1.2)):
        b.chimney(x, y, 7.2, 9.8, .95, "rubble", None)
    # boulders at the corners
    for x, y in ((-4.7, -7.4), (4.7, -7.4), (7.4, -4.7), (7.5, 0), (7.4, 4.7), (4.7, 7.4), (-4.7, 7.4), (-7.4, 4.7), (-7.4, -4.7)):
        d = unit((x, y, 0))
        b.loft("rubble", *[[vec(x, y, z) + np.cross(UP, d) * i * r + d * j * r for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))][::-1] for z, r in ((0, .75), (1.4, .42))], phase="base")
    # yard: a post for weapons, a table
    b.box("earth", (-2.9, 2.9), (-7.0, 2.9), (0, .06), "base")
    b.beam("timber", (-1.2, 1.6, 0), (-1.2, 1.6, 1.9), .18, phase="ware")
    b.beam("timber", (-1.9, 1.6, 1.5), (-.5, 1.6, 1.5), .14, phase="ware")
    b.box("planks", (.6, 2.2), (1.3, 2.0), (.75, .87), "ware")
    for x in (.75, 2.05):
        b.box("timber", (x - .07, x + .07), (1.4, 1.9), (0, .75), "ware")
    b.scaffolds = [(-7.4, 7.4, -7.4, 7.4, 5.4)]
    for x0, x1, y0, y1 in ((-7.4, -2.6, -5, 5), (2.6, 7.4, -5, 5), (-5, 5, 2.6, 7.4), (-5, -2, -7.4, -2.6), (2, 5, -7.4, -2.6)):
        b.hull((x0, x1), (y0, y1), (0, 5.4))
        b.hull((x0, x1), (y0, y1), (5.4, 9.0), (1.9, .1) if x1 - x0 < y1 - y0 else (.1, 1.9))
    b.hull((-2, 2), (-7.4, -2.6), (3.6, 9.0), (.1, 1.9))
    return b


def polygon_up(q):
    q = np.asarray(q, float)
    c = q - q.mean(0)
    return np.cross(c, np.roll(c, -1, 0)).sum(0)[2]


# ---------------------------------------------------------------- Smithy, BPSM
@design("BPSM", "Smithy", 8, 7)
def smithy():
    """A brick shed of four roofs, a tall round stack with a blue head, two furnaces with iron hoods, a cart, a pen."""
    b = Building("Smithy")
    b.box("brick", (-2.6, 2.9), (-.6, 6.0), (0, 4.6))        # back house, high
    b.box("brick", (-3.6, 1.2), (-4.0, -.6), (0, 3.4))       # front left
    b.box("brick", (1.2, 6.2), (-3.4, 1.6), (0, 3.2))        # front right
    b.box("brick", (2.9, 6.6), (1.6, 5.4), (0, 3.6))         # back right
    # roofs: long slopes that fall to the front, one over the other
    def lean(x, y, z0, z1, over=.55, walls=True):
        a, c, d, e = vec(x[0] - over, y[0] - over, z0), vec(x[1] + over, y[0] - over, z0), vec(x[1] + over, y[1] + over * .4, z1), vec(x[0] - over, y[1] + over * .4, z1)
        b.roof("shingle", a, c, d, e, .24)
        b.rafters(a, c, d, e, max(3, int((x[1] - x[0]) / 1.4)))
        for p, q in ((a, c), (c, d), (a, e), (e, d)):
            b.beam("timber", p - UP * .12, q - UP * .12, .2, .24, phase="top")
        if walls:
            for s, xx in ((-1, x[0]), (1, x[1])):
                q = [(xx, y[0], z0 - .1), (xx, y[1], z0 - .1), (xx, y[1], z1 - .25)]
                b.slab("brick", q if s > 0 else [q[1], q[0], q[2]], .35, "wall")
            b.box("brick", x, (y[1] - .35, y[1]), (z0 - .1, z1 - .3), "wall")
    lean((-2.6, 2.9), (-.6, 6.0), 4.8, 7.4)
    lean((-3.6, 1.2), (-4.0, -.6), 3.5, 5.5)
    lean((1.2, 6.2), (-3.4, 1.6), 3.3, 5.0)
    lean((2.9, 6.6), (1.6, 5.4), 3.8, 5.6)
    b.chimney(-.4, 4.2, 6.2, 8.4, .85)
    b.chimney(5.6, 3.4, 4.4, 6.6, .85)
    # the great stack
    c = (5.0, 6.1, 0)
    b.turned("brick", c, [(0, 1.05), (11.6, .66)], 14, "wall")
    b.turned("cloth", c, [(9.2, .80), (11.4, .74)], 14, "trim", solid=False)
    for z in (9.2, 10.2, 11.3):
        b.turned("brick", c, [(z, .86), (z + .22, .85)], 14, "trim", solid=False)
    b.turned("void", c, [(11.5, .52), (11.75, .5)], 12, "top", solid=False)
    # two furnaces: brick foot, glowing ring between posts, iron hood
    def furnace(x, y, r, foot, ring, top, head):
        b.turned("brick", (x, y, 0), [(0, r), (foot, r * .86)], 14, "base")
        b.turned("ember", (x, y, 0), [(foot, r * .66), (foot + ring, r * .62)], 14, "ware", solid=False)
        for i in range(8):
            a = i * math.tau / 8
            d = vec(math.cos(a), math.sin(a), 0)
            b.beam("brick", vec(x, y, foot) + d * r * .76, vec(x, y, foot + ring) + d * r * .74, .16, .2, phase="trim")
        b.turned("iron", (x, y, 0), [(foot + ring, r * .92), (foot + ring + .12, r * .9), (top, head)], 14, "top", solid=False)
        b.turned("ember", (x, y, 0), [(top - .1, head * .72), (top + .02, head * .7)], 12, "top", solid=False)
        b.turned("iron", (x, y, 0), [(top - .25, head * 1.12), (top + .06, head * 1.1)], 14, "top", solid=False)
    furnace(-3.0, -5.6, 1.35, 1.35, .7, 5.0, .48)
    furnace(5.3, -5.6, 1.2, 1.1, .7, 3.1, .58)
    # doors, windows, the blue cloth over the side door
    b.door((-2.3, -4.0, 0), (0, -1, 0), 1.3, 2.3)
    b.window((.2, -4.0, 1.5), (0, -1, 0), .7, .9)
    b.window((4.9, -3.4, 1.5), (0, -1, 0), .8, .9)
    b.window((-3.6, -2.3, 1.5), (-1, 0, 0), .8, .9)
    b.window((-2.6, 2.6, 2.4), (-1, 0, 0), .8, 1.0)
    b.window((-2.6, 4.8, 2.4), (-1, 0, 0), .8, 1.0)
    b.window((.2, 6.0, 2.2), (0, 1, 0), .8, 1.0)
    b.door((6.6, 3.5, 0), (1, 0, 0), 1.7, 2.5)
    b.window((6.2, -1.0, 1.5), (1, 0, 0), .8, .9)
    b.picture("banner", [(7.0, 1.0, 1.4), (7.0, 2.1, 1.4), (6.8, 2.1, 3.0), (6.8, 1.0, 3.0)], "ware", .05)
    b.beam("timber", (6.3, .9, 3.05), (7.1, .9, 3.05), .12, phase="ware")
    b.beam("timber", (6.3, 2.2, 3.05), (7.1, 2.2, 3.05), .12, phase="ware")
    b.beam("timber", (6.95, .8, 3.05), (6.95, 2.3, 3.05), .12, phase="ware")
    # steps with logs between two brick cheeks
    for x in (1.5, 3.6):
        b.box("brick", (x - .32, x + .32), (-5.0, -3.4), (0, 1.5), "base")
    for k in range(5):
        for j in range(3 - k // 2):
            b.turned("timber", (1.9, -4.7 + .45 * k * .5 + .3 * j, .22 + .28 * k), [(0, .15), (1.4, .15)], 6, "ware", axis=(1, 0, 0), solid=False)
    # handcart with a grate
    cx, cy = .7, -6.3
    b.box("planks", (cx - 1.1, cx + 1.1), (cy - .62, cy + .62), (.62, .74), "ware")
    for y in (-.62, .62):
        b.box("planks", (cx - 1.1, cx + 1.1), (cy + y - .05, cy + y + .05), (.74, 1.15), "ware")
        b.beam("timber", (cx + .4, cy + y * .9, .68), (cx + 2.6, cy + y * .9, .15), .1, phase="ware")
        b.turned("timber", (cx - .3, cy + y * 1.25 - .06, .5), [(0, .5), (.12, .5)], 12, "ware", axis=(0, 1, 0), solid=False)
    for x in np.linspace(-.9, .9, 7):
        b.beam("iron", (cx + x, cy - .6, 1.1), (cx + x, cy + .6, 1.1), .06, phase="ware")
    # pots and the pen
    for x, y in ((3.0, -5.6), (3.5, -5.1), (6.9, 0.2), (7.3, -.5), (7.4, 4.9), (7.0, 5.6)):
        b.barrel(x, y, 0, .34, .8, mat="hay")
    b.fence([(-4.0, -3.0), (-6.9, -3.0), (-6.9, 3.2), (-3.0, 3.2)])
    b.fence([(-4.6, -3.0), (-4.6, .8), (-6.9, .8)])
    b.scaffolds = [(-3.6, 6.4, -4.0, 6.2, 3.6)]
    b.hull((-2.7, 3.0), (-.7, 6.1), (0, 4.8)); b.hull((-2.9, 3.2), (-.9, 6.3), (4.8, 7.5), (0, 1.5))
    b.hull((-3.7, 1.3), (-4.2, -.5), (0, 4.4)); b.hull((1.1, 6.4), (-3.7, 1.6), (0, 4.2)); b.hull((2.8, 6.8), (1.5, 5.5), (0, 4.6))
    b.hull((4.0, 6.0), (5.1, 7.1), (0, 11.7), .3); b.hull((-4.3, -1.7), (-6.9, -4.3), (0, 5), .7); b.hull((4.1, 6.5), (-6.8, -4.4), (0, 3.1), .5)
    b.lights = [dict(position=[-3.0, -7.1, 1.7], kind="fire", strength=.5), dict(position=[5.3, -7.0, 1.5], kind="fire", strength=.5)]
    b.smoke = (5.0, 6.1, 11.8)
    return b


# ---------------------------------------------------------------- Stables, BPSB
@design("BPSB", "Stables", 8, 7)
def stables():
    """A square tower under a curved roof with a blue cap, a long house, a walled yard with blue merlons, hay, a trough, a gate."""
    b = Building("Stable")
    # tower, back left
    x, y = (-6.0, -.6), (.9, 6.3)
    b.box("rubble", x, y, (0, 7.0))
    for z in (3.6, 6.8):
        b.box("marble", (x[0] - .1, x[1] + .1), (y[0] - .1, y[1] + .1), (z, z + .22), "trim")
    c = ((x[0] + x[1]) / 2, (y[0] + y[1]) / 2)
    ring = [vec(x[0] - .6, y[0] - .6, 7.0), vec(x[1] + .6, y[0] - .6, 7.0), vec(x[1] + .6, y[1] + .6, 7.0), vec(x[0] - .6, y[1] + .6, 7.0)]
    b.cone("shingle", ring, (*c, 11.4), .2, "dark", .22, curve=.75, rows=3)
    b.turned("marble", (*c, 0), [(11.1, .85), (11.35, .85)], 10, "top", solid=False)
    b.turned("cloth", (*c, 0), [(11.35, .72), (11.6, .86), (11.9, .8), (12.2, .5), (12.35, .06)], 10, "top", solid=False)
    # long house, right
    hx, hy = (1.2, 6.2), (-5.2, 5.6)
    b.box("rubble", hx, hy, (0, 5.0))
    for z in (2.7,):
        b.box("marble", (hx[0] - .06, hx[1] + .08), (hy[0] - .08, hy[1] + .06), (z, z + .2), "trim")
    b.gabled("shingle", hx, hy, 5.0, 8.4, "y", .55, .24, "dark", "rubble", .35)
    for px, py in ((2.6, -2.8), (4.9, -.6), (2.7, 1.2), (4.8, 3.6)):
        b.chimney(px, py, 6.0, 8.45, .8, "rubble", "marble")
    b.on_wall("void", (3.7, hy[0], 5.9), (0, -1, 0), .8, 1.1, stand=.03)
    b.beam("timber", (3.1, hy[0] - .1, 5.8), (4.3, hy[0] - .1, 5.8), .16, phase="trim")
    b.door((3.7, hy[0], 0), (0, -1, 0), 1.9, 2.5)
    for xx in (1.95, 5.45):
        b.window((xx, hy[0], 3.3), (0, -1, 0), .7, 1.0)
    for yy in (-3.8, -1.6, .6, 2.8, 4.8):
        b.window((hx[1], yy, 3.4), (1, 0, 0), .7, 1.0)
    for yy in (-3.0, -.9):
        b.window((hx[0], yy, 3.3), (-1, 0, 0), .7, 1.0)
    for xx in (2.4, 5.0):
        b.window((xx, hy[1], 3.3), (0, 1, 0), .7, 1.0)
    b.door((-3.3, y[0], 0), (0, -1, 0), 1.9, 2.6)
    for xx in (-5.1, -1.5):
        b.window((xx, y[0], 4.3), (0, -1, 0), .75, 1.1)
    for yy in (2.4, 4.8):
        b.window((x[0], yy, 4.3), (-1, 0, 0), .75, 1.1)
    for xx in (-4.6, -2.0):
        b.window((xx, y[1], 4.3), (0, 1, 0), .75, 1.1)
    b.box("rubble", (-.6, 1.2), (3.6, 5.0), (0, 3.4))       # a passage between the two
    b.roof("shingle", (-.6, 3.3, 3.3), (1.2, 3.3, 3.3), (1.2, 5.2, 4.3), (-.6, 5.2, 4.3), .2)
    # walls of the yard with merlons, a gate of timber
    def wall(p, q, h=2.3):
        p, q = np.array(p, float), np.array(q, float)
        d = unit(q - p)
        s = vec(-d[1], d[0], 0)[:2] * .25
        lo = [p - s, q - s, q + s, p + s]
        b.loft("rubble", [(*v, 0) for v in lo], [(*v, h) for v in lo])
        b.merlons(p, q, h)
    wall((-7.2, 1.2), (-7.2, -5.9))
    wall((-7.2, -5.9), (-3.4, -5.9))
    wall((.6, -5.9), (2.2, -5.9))
    b.loft("rubble", [(-7.3, 1.0, 0), (-5.9, 1.0, 0), (-5.9, 1.5, 0), (-7.3, 1.5, 0)], [(-7.3, 1.0, 2.3), (-5.9, 1.0, 2.3), (-5.9, 1.5, 2.3), (-7.3, 1.5, 2.3)])
    for z in (.45, 1.0, 1.55):
        b.beam("fresh", (-3.1, -5.9, z), (.3, -5.9, z), .1, .16, across=UP, phase="ware")
    for xx in (-3.1, -1.4, .3):
        b.beam("fresh", (xx, -5.9, 0), (xx, -5.9, 1.9), .2, phase="ware")
    b.beam("fresh", (-3.0, -5.98, .4), (-1.5, -5.98, 1.6), .1, .1, phase="ware")
    b.fence([(-7.4, -6.9), (-3.4, -6.9)], 1.0, 1, 2.0)
    b.fence([(.4, -6.9), (4.4, -6.9)], 1.0, 1, 2.0)
    for px, py, o in ((-7.45, -5.0, (-1, 0)), (-7.45, .6, (-1, 0)), (6.2, -5.0, (1, 0)), (6.2, .2, (1, 0)), (6.2, 5.0, (1, 0)), (1.2, -5.0, (-1, 0)), (3.7, 5.6, (0, 1)), (-6.0, 5.6, (-1, 0))):
        b.buttress(px, py, o, 1.9)
    # trough and hay
    b.box("planks", (-6.7, -5.7), (-3.9, -1.2), (0, .75), "ware")
    b.box("water", (-6.55, -5.85), (-3.75, -1.35), (.6, .78), "ware")
    for px, py, r in ((-1.6, -2.6, .95), (-.4, -1.3, .85), (-.5, -3.6, .8)):
        b.turned("hay", (px, py, 0), [(0, r), (r * .7, r * .85), (r * 1.3, r * .5), (r * 1.7, .05)], 10, "ware", solid=False)
    b.scaffolds = [(-6.0, 6.2, .9, 6.3, 6.6), (1.2, 6.2, -5.2, .9, 4.8)]
    b.hull(x, y, (0, 7.0)); b.hull((-6.5, -.1), (.4, 6.8), (7.0, 12.2), 2.6); b.hull(hx, hy, (0, 5.0)); b.hull((.8, 6.6), (-5.7, 6.1), (5.0, 8.5), (2.7, 0))
    b.hull((-7.5, -6.9), (-6.2, 1.4), (0, 2.8)); b.hull((-7.4, -3.4), (-6.2, -5.6), (0, 2.8)); b.hull((-3.4, 2.3), (-6.2, -5.6), (0, 2.0)); b.hull((-2.6, .4), (-4.3, -.6), (0, 1.5), .7)
    return b


# ---------------------------------------------------------------- Archery Range, BPAC
@design("BPAC", "Archery Range", 5, 4)
def archery_range():
    """A small dark house with one long roof and a porch on two blue ringed posts, a shooting lane with targets on its wall."""
    b = Building("ArcheryRange")
    x, y = (-1.2, 4.0), (-1.9, 3.1)
    b.box("marble", (-1.5, 4.9), (-2.4, 3.4), (0, .3), "base", top=.1)
    b.box("dark", x, y, (.3, 3.9))
    for z in np.arange(.75, 3.9, .45):  # logs
        for a, c in (((x[0] - .02, y[0] - .06), (x[1] + .02, y[0] - .06)), ((x[0] - .06, y[1]), (x[0] - .06, y[0])), ((x[1], y[1] + .06), (x[0], y[1] + .06)), ((x[1] + .06, y[0]), (x[1] + .06, y[1]))):
            b.beam("timber", (*a, z), (*c, z), .34, .16, across=UP, phase="trim")
    b.gabled("shingle", (x[0], x[1] + .7), y, 3.9, 6.9, "y", .5, .22, "timber", "planks", .3)
    b.chimney(-.2, 1.8, 4.6, 6.3, .8)
    b.door((4.0, .5, .3), (1, 0, 0), 1.3, 2.2)
    for yy in (-1.0, 2.2):
        b.window((4.06, yy, 1.4), (1, 0, 0), .6, .9)
    for xx in (.4, 2.6):
        b.window((xx, -1.98, 1.7), (0, -1, 0), .75, 1.1)
    b.window((1.3, 3.18, 1.7), (0, 1, 0), .75, 1.1)
    for yy in (-1.95, 3.0):
        c = (4.65, yy, 0)
        b.turned("timber", c, [(.3, .17), (3.75, .15)], 8, "wall")
        for z in (.55, 2.75):
            b.turned("cloth", c, [(z, .23), (z + .6, .22)], 8, "trim", solid=False)
    # targets on legs before the front wall
    for k, xx in enumerate((-.6, .9, 2.4)):
        c = vec(xx, -2.75, 1.25)
        n = unit((-.0, -1, .18))
        b.turned("hay", c + n * -.12, [(0, .56), (.22, .56)], 12, "ware", axis=n, solid=False)
        s = vec(1, 0, 0)
        u = np.cross(n, s)
        b.picture("target", [c + n * .11 - s * .4 - u * .4, c + n * .11 + s * .4 - u * .4, c + n * .11 + s * .4 + u * .4, c + n * .11 - s * .4 + u * .4], "ware", .02)
        for e in (-1, 1):
            b.beam("fresh", c + (e * .3, .1, .2), (xx + e * .55, -2.95, 0), .08, phase="ware")
        b.beam("fresh", c + (0, .15, .2), (xx, -2.2, 0), .08, phase="ware")
    # the lane: two fences to the left, a bench
    b.fence([(-1.6, 2.9), (-4.8, 2.9)])
    b.fence([(-1.6, -3.4), (-4.8, -3.4)])
    b.box("planks", (-4.9, -4.2), (-3.0, -1.4), (.62, .74), "ware")
    for yy in (-2.8, -1.6):
        b.box("timber", (-4.8, -4.3), (yy - .08, yy + .08), (0, .62), "ware")
    for k in range(3):
        b.beam("fresh", (-4.9, -2.7 + .5 * k, .8), (-4.1, -2.6 + .5 * k, .8), .05, phase="ware")
    b.barrel(4.5, 3.6, 0, .36, .85); b.barrel(3.7, 3.65, 0, .34, .8)
    b.scaffolds = [(-1.2, 4.0, -1.9, 3.1, 3.8)]
    b.hull(x, y, (0, 3.9)); b.hull((-1.7, 5.2), (-2.4, 3.6), (3.6, 7.0), (3.2, .4)); b.hull((4.4, 4.9), (-2.2, -1.7), (0, 3.7)); b.hull((4.4, 4.9), (2.8, 3.3), (0, 3.7)); b.hull((-1.2, 3.0), (-3.0, -2.4), (0, 1.8))
    return b


# ---------------------------------------------------------------- Market, BPMA
@design("BPMA", "Market", 9, 7)
def market():
    """A brick hall with sharp swept roofs at the back, three long striped stalls, tents, a covered waggon, a pen, bales and pots."""
    b = Building("Market")
    # the hall: a long wing along the back, a cross wing to the front
    b.box("brick", (-1.0, 7.6), (3.0, 6.0), (0, 3.6))
    b.box("brick", (2.6, 6.2), (.6, 3.0), (0, 3.6))
    b.box("marble", (-1.15, 7.75), (2.85, 6.15), (0, .3), "base")
    def swept(ring, tips, mat="shingle"):
        """A slope whose lower part lies flatter: eave a, b, ridge b, a, in two bands."""
        a, c, d, e = (np.asarray(v, float) for v in ring)
        m = lambda p, q: p * .52 + q * .48 - UP * .42  # noqa: E731
        b.roof(mat, a, c, m(c, d), m(a, e), .18)
        b.roof(mat, m(a, e), m(c, d), d, e, .18)
        for p, q in ((a, m(a, e)), (m(a, e), e), (c, m(c, d)), (m(c, d), d)):
            b.beam("marble", p + UP * .04, q + UP * .04, .2, .2, phase="top")
        b.rafters(a, c, d, e, 5, sink=.8)
    z0, z1 = 3.6, 7.0
    swept([(-1.8, 2.2, z0), (8.4, 2.2, z0), (8.2, 4.5, z1), (-1.6, 4.5, z1)], 0)
    swept([(8.4, 6.8, z0), (-1.8, 6.8, z0), (-1.6, 4.5, z1), (8.2, 4.5, z1)], 0)
    b.beam("marble", (-1.7, 4.5, z1 + .05), (8.3, 4.5, z1 + .05), .3, .22, phase="top")
    b.gable("planks", (7.6, 3.0), (7.6, 6.0), 3.6, 6.0, .3)
    b.gable("planks", (-1.0, 6.0), (-1.0, 3.0), 3.6, 6.0, .3)
    swept([(6.9, -.2, z0), (6.9, 3.6, z0), (4.4, 4.5, z1 - .2), (4.4, -.1, z1 - .2)], 0)
    swept([(1.9, 3.6, z0), (1.9, -.2, z0), (4.4, -.1, z1 - .2), (4.4, 4.5, z1 - .2)], 0)
    b.gable("planks", (2.6, .6), (6.2, .6), 3.6, 6.2, .3)
    for p in ((-1.65, 4.5), (8.25, 4.5), (4.4, -.1)):  # upturned ends
        b.turned("marble", (*p, z1 - .1), [(0, .2), (.5, .1), (1.0, .02)], 6, "top", solid=False)
    for xx in (.6, 7.0):  # dormers
        b.dormer((xx, 2.75, 4.1), (0, -1, 0), 1.5, 1.6, 1.1, "marble")
    b.chimney(-.2, 5.4, 5.0, 7.6, .75); b.chimney(7.2, 5.3, 5.0, 7.4, .75)
    b.turned("iron", (2.4, 4.5, 7.05), [(0, .05), (1.5, .03)], 5, "top", solid=False)  # weather vane
    b.box("iron", (2.0, 2.9), (4.47, 4.53), (8.1, 8.35), "top"); b.beam("iron", (1.7, 4.5, 7.75), (3.1, 4.5, 7.75), .05, phase="top")
    for xx in (2.2, 6.6):
        b.turned("marble", (xx, .2, 0), [(0, .24), (3.5, .19)], 8, "wall")
    b.door((4.4, .6, 0), (0, -1, 0), 1.5, 2.5)
    for xx in (.6, 7.0):
        b.window((xx, 3.0, 1.4), (0, -1, 0), .8, 1.1)
    for xx in (.8, 3.4, 6.0):
        b.window((xx, 6.0, 1.4), (0, 1, 0), .8, 1.1)
    b.window((6.2, 1.8, 1.4), (1, 0, 0), .8, 1.1); b.window((7.6, 4.5, 1.4), (1, 0, 0), .8, 1.1)
    # striped stalls
    def stall(x, y, w, d, h=2.35, ridge=1.0, stripes=6):
        x0, x1, y0, y1 = x - w / 2, x + w / 2, y - d / 2, y + d / 2
        for i in range(stripes):
            a, c = x0 + w * i / stripes, x0 + w * (i + 1) / stripes
            mat = "cloth" if i % 2 == 0 else "canvas"
            for s in (-1, 1):
                ye = y + s * d / 2
                q = [(a, ye, h), (c, ye, h), (c, y, h + ridge), (a, y, h + ridge)]
                b.slab(mat, q if s < 0 else [q[1], q[0], q[3], q[2]], .06, "ware")
                v = [(a, ye + s * .06, h - .42), (c, ye + s * .06, h - .42), (c, ye, h), (a, ye, h)]
                b.slab(mat, v if s < 0 else [v[1], v[0], v[3], v[2]], .05, "ware")
        b.beam("timber", (x0 - .15, y, h + ridge - .08), (x1 + .15, y, h + ridge - .08), .1, phase="ware")
        for xx in (x0 + .1, x1 - .1):
            for yy in (y0 + .08, y1 - .08):
                b.beam("timber", (xx, yy, 0), (xx, yy, h), .11, phase="ware")
            b.beam("timber", (xx, y, 0), (xx, y, h + ridge), .11, phase="ware")
        b.box("planks", (x0 + .3, x1 - .3), (y - d * .22, y + d * .22), (.85, .97), "ware")
        for xx in (x0 + .6, x1 - .6):
            b.box("timber", (xx - .08, xx + .08), (y - d * .18, y + d * .18), (0, .85), "ware")
        for i in range(5):
            xx = x0 + .7 + (w - 1.4) * i / 4
            b.box(("hay", "canvas", "brick", "hay", "fresh")[i], (xx - .28, xx + .28), (y - .3, y + .3), (.97, 1.2 + .06 * (i % 3)), "ware", top=.05)
    stall(-4.9, 1.6, 5.4, 2.7)
    stall(-1.6, -1.6, 4.8, 2.4)
    stall(2.9, -3.2, 5.6, 2.6)
    # awning at the side of the hall
    for i in range(4):
        a, c = 3.2 + .7 * i, 3.2 + .7 * (i + 1)
        b.slab("cloth" if i % 2 == 0 else "canvas", [(8.9, a, 2.0), (8.9, c, 2.0), (7.6, c, 3.3), (7.6, a, 3.3)], .06, "ware")
    for yy in (3.25, 5.95):
        b.beam("timber", (8.85, yy, 0), (8.85, yy, 2.0), .1, phase="ware")
    # two tents
    for px, py, r, h in ((-6.9, -3.6, 1.45, 2.4), (-4.6, -4.9, 1.35, 2.3)):
        ring = [vec(px - r, py - r, 0), vec(px + r, py - r, 0), vec(px + r, py + r, 0), vec(px - r, py + r, 0)]
        b.cone("canvas", ring, (px, py, h), .05, None, 0, "ware", curve=-.22, rows=3)
        b.beam("timber", (px, py, 0), (px, py, h + .2), .09, phase="ware")
        b.slab("void", [(px - .35, py - r * .93 - .02, .03), (px + .35, py - r * .93 - .02, .03), (px, py - r * .42, 1.15)], .02, "ware")
    # covered waggon and a cart
    wx, wy = -5.6, 5.0
    b.box("planks", (wx - 1.6, wx + 1.6), (wy - .8, wy + .8), (.75, 1.35), "ware")
    arc = [(wy + math.cos(t) * .95, 1.35 + math.sin(t) * 1.35) for t in np.linspace(0, math.pi, 9)]
    b.loft("canvas", [(wx - 1.7, p, z) for p, z in arc], [(wx + 1.7, p, z) for p, z in arc], "ware", solid=False)
    b.on_wall("void", (wx - 1.72, wy, 1.4), (-1, 0, 0), 1.1, .95, "ware", .02, .03)
    for ax in (-1.1, 1.1):
        for s in (-1, 1):
            b.turned("timber", (wx + ax, wy + s * .9 - .06, .55), [(0, .55), (.12, .55)], 12, "ware", axis=(0, 1, 0), solid=False)
    b.beam("timber", (wx - 1.6, wy, .8), (wx - 3.1, wy, .25), .1, phase="ware")
    b.box("planks", (-8.6, -7.0), (2.9, 4.0), (.55, .67), "ware")
    for yy in (2.9, 4.0):
        b.box("planks", (-8.6, -7.0), (yy - .05, yy + .05), (.67, 1.1), "ware")
        b.turned("timber", (-7.8, yy - .06 + (.12 if yy > 3 else -.12), .48), [(0, .48), (.12, .48)], 12, "ware", axis=(0, 1, 0), solid=False)
    # pen, bales, pots, casks in rows
    b.fence([(-2.7, -4.2), (-2.7, -6.6), (1.1, -6.6), (1.1, -4.9), (-2.7, -4.9)], 1.0)
    for i in range(2):
        for j in range(2):
            b.box("hay", (6.3 + i * 1.12, 7.35 + i * 1.12), (-3.4 + j * 1.12, -2.35 + j * 1.12), (0, .95), "ware", top=.06)
    for i in range(3):
        for j in range(2):
            b.barrel(2.2 + i * .8, -5.4 - j * .8, 0, .33, .78, mat="hay")
    for i in range(4):
        for j in range(2):
            b.turned("fresh", (-8.4 + .45 * j, -1.6 + i * .8, .32), [(0, .3), (.7, .3)], 8, "ware", axis=(1, 0, 0), solid=False)
    for px, py in ((5.0, -5.6), (6.0, -5.0), (6.6, -.2), (-2.9, -3.2)):
        b.barrel(px, py, 0, .34, .8, mat="hay")
    b.scaffolds = [(-1.0, 7.6, 3.0, 6.0, 3.5)]
    b.hull((-1.1, 7.7), (2.9, 6.1), (0, 3.6)); b.hull((-1.8, 8.4), (2.2, 6.8), (3.6, 7.1), (.2, 2.1)); b.hull((1.9, 6.9), (-.2, 3), (0, 3.6)); b.hull((1.9, 6.9), (-.2, 3), (3.6, 6.8), (2.3, 0))
    for x, y, w, d in ((-4.9, 1.6, 5.4, 2.7), (-1.6, -1.6, 4.8, 2.4), (2.9, -3.2, 5.6, 2.6)):
        b.hull((x - w / 2, x + w / 2), (y - d / 2, y + d / 2), (0, 2.3)); b.hull((x - w / 2, x + w / 2), (y - d / 2, y + d / 2), (2.3, 3.4), (0, d / 2 - .1))
    b.hull((-8.3, -3.3), (-6.2, -2.2), (0, 2.2), 1.2); b.hull((-7.3, -3.9), (4.0, 6.0), (0, 2.7)); b.hull((6.3, 8.6), (-3.5, -1.2), (0, 1.0))
    return b


# ---------------------------------------------------------------- Cathedral, BPCA
@design("BPCA", "Cathedral", 7, 6)
def cathedral():
    """A grey nave with gilded ribs on its roof, tall stained windows, white buttresses, a tower over the front with a spire and lion banners."""
    b = Building("Cathedral")
    X, y0, y1, E, R = 4.3, -5.2, 5.4, 5.6, 9.6
    b.box("ashlar", (-X - .25, X + .25), (y0 - .25, y1 + .25), (0, .7), "base", top=.12)
    b.box("ashlar", (-X, X), (y0, y1), (.7, E))
    for z in (1.0, 1.5):
        for s in (-1, 1):
            b.box("gold", (s * X, s * (X + .1)), (y0, y1), (z, z + .16), "trim")
        for a, c in ((-X, -1.6), (1.6, X)):
            b.box("gold", (a, c), (y0 - .1, y0), (z, z + .16), "trim")
        b.box("gold", (-X, X), (y1, y1 + .1), (z, z + .16), "trim")
    b.gabled("shingle", (-X, X), (y0, y1), E, R, "y", .5, .25, "gold", "ashlar", .4, bar=.26)
    n = unit(vec(R - E, 0, X))
    for t in (.25, .5, .75):  # gilded ribs down both slopes
        y = y0 + (y1 - y0) * t
        for s in (-1, 1):
            k = n * (s, 1, 1)
            b.beam("gold", vec(s * (X + .45), y, E - .42) + k * .06, vec(0, y, R) + k * .06, .28, .16, phase="top")
    for y in (y0 - .45, y1 + .45):
        b.turned("gold", (0, y, R), [(0, .16), (.12, .12), (.2, .28), (.42, .33), (.62, .22), (.72, .08), (1.7, .02)], 8, "top", solid=False)
    for s in (-1, 1):
        for i, y in enumerate((-3.9, -1.3, 1.4, 4.0)):
            c = vec(s * X, y, 2.0)
            b.on_wall("glass", c, (s, 0, 0), 1.35, 2.2, stand=.08)
            q = vec(s * (X + .1), y, 4.2)
            f = [q + (0, -.68 * s, 0), q + (0, .68 * s, 0), q + (0, 0, 1.05)]
            b.slab("gold", f, .1, "trim")
        for y in (y0 + .1, -2.6, .05, 2.7, y1 - .1):
            b.buttress(s * X, y, (s, 0), 2.6, .7, 1.0, "marble")
            b.box("ashlar", (s * X, s * (X + .28)), (y - .22, y + .22), (2.2, E - .3), "wall", top=(.0, .0))
        b.buttress(s * (X - .4), y0, (0, -1), 2.6, .7, 1.0, "marble")
        b.buttress(s * (X - .4), y1, (0, 1), 2.6, .7, 1.0, "marble")
        b.on_wall("glass", (s * 2.95, y0, 1.95), (0, -1, 0), .8, 1.7, stand=.08)
        b.on_wall("glass", (s * 1.9, y1, 2.0), (0, 1, 0), .95, 2.2, stand=.08)
    b.door((0, y0 - .05, .1), (0, -1, 0), 2.4, 3.7, "gold", .3, arch=1.5)
    b.box("marble", (-1.8, 1.8), (y0 - 1.1, y0), (0, .25), "base")
    for x in (-.36, 0, .36):
        b.on_wall("glass", (x, y0, 5.3 + (.25 if x == 0 else 0)), (0, -1, 0), .32, 1.3, stand=.08)
    # tower astride the ridge
    T, cy, H = 1.75, -1.9, 12.6
    b.box("ashlar", (-T, T), (cy - T, cy + T), (6.4, H))
    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        b.box("gold", (i * T - .16, i * T + .16), (cy + j * T - .16, cy + j * T + .16), (6.6, H - .9), "top")
    b.box("gold", (-T - .15, T + .15), (cy - T - .15, cy + T + .15), (7.6, 7.85), "top")
    b.box("ashlar", (-T - .35, T + .35), (cy - T - .35, cy + T + .35), (H - .9, H + .2), "top")
    for k in range(4):
        a = k * math.pi / 2
        d, s = vec(math.sin(a), -math.cos(a), 0), vec(math.cos(a), math.sin(a), 0)
        c = vec(0, cy, 0)
        for e in (-.62, .62):
            b.on_wall("window", c + d * T + s * e + UP * 8.2, d, .55, 1.0, "top")
        b.picture("banner", [c + d * (T + .52) - s * 1.05 + UP * 9.9, c + d * (T + .52) + s * 1.05 + UP * 9.9, c + d * (T + .42) + s * 1.05 + UP * 12.2, c + d * (T + .42) - s * 1.05 + UP * 12.2], "ware", .05)
    lo = [vec(i * (T + .75), cy + j * (T + .75), H + .1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    mid = [vec(i * 1.15, cy + j * 1.15, H + 1.7) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4):
        b.slab("shingle", [lo[i], lo[(i + 1) % 4], mid[(i + 1) % 4], mid[i]], .2, "roof")
        b.beam("gold", lo[i], lo[(i + 1) % 4], .24, .24, phase="top")
        b.beam("gold", mid[i], mid[(i + 1) % 4], .2, .2, phase="top")
    b.cone("shingle", mid, (0, cy, 20.6), .12, None)
    b.turned("gold", (0, cy, 0), [(19.4, .3), (19.6, .34), (19.8, .2), (20.3, .28), (20.6, .24), (20.9, .1), (22.8, .015)], 8, "top", solid=False)
    b.scaffolds = [(-X, X, y0, y1, 5.4)]
    b.hull((-X - .3, X + .3), (y0 - .3, y1 + .3), (0, E)); b.hull((-X - .5, X + .5), (y0 - .5, y1 + .5), (E, R), (4.3, 0))
    b.hull((-T - .4, T + .4), (cy - T - .4, cy + T + .4), (6, H + .3)); b.hull((-T, T), (cy - T, cy + T), (H + .3, 20.6), 1.6)
    return b


# ---------------------------------------------------------------- Library, BPLI
@design("BPLI", "Library", 6, 4)
def library():
    """An eight sided hall under a gilded ribbed roof, two wings that come forward with eight sided ends, a pointed door under a lion banner."""
    b = Building("Library")
    E = 4.6
    def octagon(cx, cy, r, z, k=8, turn=math.pi / 8):
        return [vec(cx + math.sin(a + turn) * r, cy - math.cos(a + turn) * r, z) for a in np.arange(k) * math.tau / k]
    # hall
    hall = (0, 1.0)
    b.loft("ashlar", octagon(*hall, 3.35, 0), octagon(*hall, 2.95, 1.1), "base")
    b.loft("ashlar", octagon(*hall, 2.85, 1.1), octagon(*hall, 2.85, 5.9), "wall")
    b.cone("shingle", octagon(*hall, 3.35, 5.8), (*hall, 10.2), .2, "gold", .2)
    b.turned("gold", (*hall, 0), [(9.7, .42), (10.0, .5), (10.3, .3), (10.9, .36), (11.2, .3), (11.5, .12), (13.2, .015)], 8, "top", solid=False)
    # wings to both sides, a little forward, and their round ends
    for s in (-1, 1):
        a, c = vec(s * 1.2, .4, 0), vec(s * 4.1, -.9, 0)
        d = unit(c - a)
        n = np.cross(UP, d) * 1.55
        q = [a - n, c - n, c + n, a + n]
        q = q if polygon_up(q) > 0 else q[::-1]
        b.loft("ashlar", [p for p in q], [p + UP * E for p in q], "wall")
        e = (c[0], c[1])
        b.loft("ashlar", octagon(*e, 2.12, 0), octagon(*e, 1.78, 1.1), "base")
        b.loft("ashlar", octagon(*e, 1.72, 1.1), octagon(*e, 1.72, E), "wall")
        ring = octagon(*e, 2.1, E)
        tip = vec(*e, 6.9)
        b.cone("shingle", ring, tip, .18, None)
        for p, r in zip(ring, ring[1:] + ring[:1]):
            b.beam("gold", p, r, .18, .18, phase="top")
        for p in ring[::2]:
            b.beam("gold", p, tip, .16, .16, phase="top")
        b.turned("gold", tip, [(-.2, .14), (.05, .26), (.3, .28), (.5, .14), (.65, .05), (1.5, .012)], 8, "top", solid=False)
        for e0 in (-1, 1):  # roof of the wing
            m = np.cross(UP, d) * 1.95 * e0
            r = [a + m + UP * E, c + m + UP * E, c + UP * 6.9, a + UP * 6.9]
            r = r if polygon_up(r) > 0 else r[::-1]
            b.slab("shingle", r, .18, "roof")
            b.beam("gold", a + m + UP * E, c + m + UP * E, .18, .18, phase="top")
        b.beam("gold", a + UP * 6.93, c + UP * 6.93, .22, .18, phase="top")
        z = octagon(*e, 1.72, 0)
        for i in range(8):
            p, r = z[i], z[(i + 1) % 8]
            m = (p + r) / 2
            out = unit(m - vec(*e, 0))
            if out @ vec(-s, .45, 0) > .55:
                continue
            b.on_wall("window", m + UP * 2.5, out, .5, 1.25)
            b.on_wall("marble", m + UP * 1.35, out, .85, .75, stand=.05)
            b.beam("marble", p + UP * 1.1 + unit(p - vec(*e, 0)) * .02, p + UP * E + unit(p - vec(*e, 0)) * .02, .2, .2, phase="trim")
            b.beam("marble", p * (1, 1, 0) + UP * 2.25, r * (1, 1, 0) + UP * 2.25, .16, .2, across=UP, phase="trim")
    # the front between the wings: pointed door, banner
    b.box("ashlar", (-1.45, 1.45), (-2.35, 0), (0, 5.3), "wall")
    for s in (-1, 1):
        b.box("marble", (s * 1.25, s * 1.55), (-2.45, -2.15), (0, 5.4), "trim")
    b.box("gold", (-1.6, 1.6), (-2.5, 0), (5.3, 5.5), "top")
    b.roof("shingle", (-1.6, -2.5, 5.5), (1.6, -2.5, 5.5), (.9, -.6, 6.9), (-.9, -.6, 6.9), .16)
    b.door((0, -2.35, 0), (0, -1, 0), 1.7, 2.9, "gold", .18, arch=1.6)
    b.picture("banner", [(-.95, -2.62, 3.15), (.95, -2.62, 3.15), (.95, -2.52, 5.15), (-.95, -2.52, 5.15)], "ware", .05)
    for i, a in enumerate((90, 135, 180, 225, 270)):
        out = vec(math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)
        b.on_wall("window", vec(*hall, 2.6) + out * 2.85 * math.cos(math.pi / 8), out, .7, 1.6)
    for k in range(2):
        b.box("marble", (-1.2 + .15 * k, 1.2 - .15 * k), (-3.2 + .4 * k, -2.3), (.16 * k, .16 * (k + 1)), "base")
    b.scaffolds = [(-3.0, 3.0, -1.2, 3.6, 5.6)]
    b.hull((-2.7, 2.7), (-1.7, 3.7), (0, 5.9)); b.hull((-3, 3), (-2.0, 4.0), (5.9, 10.2), 2.7); b.hull((-1.5, 1.5), (-2.5, -1), (0, 5.4))
    for s in (-1, 1):
        b.hull((s * 4.1 - 1.8, s * 4.1 + 1.8), (-2.7, .9), (0, E)); b.hull((s * 4.1 - 2, s * 4.1 + 2), (-2.9, 1.1), (E, 6.9), 1.6)
    return b


# ---------------------------------------------------------------- Tower, BWTC
@design("BWTC", "Tower", 3, 3)
def tower():
    """A square stone tower on a leaning foot, a blue band, blue merlons, a gilded pointed roof on posts."""
    b = Building("Tower")
    W, F = 2.05, 2.85
    b.box("ashlar", (-F, F), (-F, F), (0, 3.2), "base", top=F - W - .1)
    b.box("blue", (-W - .2, W + .2), (-W - .2, W + .2), (3.2, 3.6), "trim")
    b.box("ashlar", (-W, W), (-W, W), (3.2, 11.2))
    b.box("marble", (-W - .1, W + .1), (-W - .1, W + .1), (6.5, 6.75), "trim")
    b.box("ashlar", (-W - .45, W + .45), (-W - .45, W + .45), (10.4, 11.9), "wall")
    b.box("ashlar", (-W - .25, W + .25), (-W - .25, W + .25), (10.0, 10.4), "trim")
    K = W + .35
    for k in range(4):
        a = k * math.pi / 2
        d, s = vec(math.sin(a), -math.cos(a), 0), vec(math.cos(a), math.sin(a), 0)
        p, q = d * K - s * (K + .2), d * K + s * (K + .2)
        b.merlons(p[:2], q[:2], 11.9, "blue", .72, .62, .5, "top")
        for e, z in ((-.95, 7.9), (.95, 7.4)):
            b.on_wall("window", d * W + s * e + UP * z, d, .5, 1.5)
            b.beam("marble", d * (W + .1) + s * (e - .45) + UP * (z + 1.6), d * (W + .1) + s * (e + .45) + UP * (z + 1.6), .16, .16, phase="trim")
        for e in (-1.85, 0, 1.85):
            b.beam("marble", d * (W + .03) + s * e + UP * 3.6, d * (W + .03) + s * e + UP * 10.0, .26, .16, across=s, phase="trim")
        for e in (-1, 1):  # blind arches
            q = [d * (W + .08) + s * (e * .93 + math.cos(t) * .8) + UP * (9.0 + math.sin(t) * .75) for t in np.linspace(0, math.pi, 6)]
            for u, v in zip(q, q[1:]):
                b.beam("marble", u, v, .16, .16, across=d, phase="trim")
    b.door((0, -W - .62, 0), (0, -1, 0), 1.2, 2.2)
    b.box("ashlar", (-1.0, 1.0), (-W - .6, -W + .3), (0, 2.7), "base")
    b.box("planks", (-W + .2, W - .2), (-W + .2, W - .2), (11.9, 12.0), "top")
    for i in (-1, 1):
        for j in (-1, 1):
            b.beam("timber", (i * 1.45, j * 1.45, 12), (i * 1.45, j * 1.45, 14.7), .42, phase="top")
        b.beam("timber", (i * 1.45, -1.6, 14.6), (i * 1.45, 1.6, 14.6), .3, phase="top")
        b.beam("timber", (-1.6, i * 1.45, 14.6), (1.6, i * 1.45, 14.6), .3, phase="top")
    ring = [vec(i * 2.45, j * 2.45, 14.2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    b.cone("shingle", ring, (0, 0, 19.4), .2, "gold", .28)
    b.turned("gold", (0, 0, 0), [(18.7, .34), (19.1, .46), (19.4, .3), (19.8, .42), (20.2, .32), (20.6, .14), (20.9, .16), (21.1, .06), (22.8, .012)], 8, "top", solid=False)
    b.scaffolds = [(-2.6, 2.6, -2.6, 2.6, 11.0)]
    b.hull((-F, F), (-F, F), (0, 3.2), .7); b.hull((-W, W), (-W, W), (3.2, 10)); b.hull((-W - .5, W + .5), (-W - .5, W + .5), (10, 14)); b.hull((-2.6, 2.6), (-2.6, 2.6), (14, 19.6), 2.4)
    return b
