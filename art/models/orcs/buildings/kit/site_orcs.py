"""The building site of the Orcs (T667) for `art/models/humans/buildings/work.py`: same hours, same crane that turns, but everything raw.
Crooked poles tied with rope, split boards, ladders, boulders in a net, stacked logs and rolled hides. No iron, no squared timber, no cut stone."""
import math

import numpy as np

from kit import UP, Building, rnd, unit, vec

LIFT, OUT = 2.3, .95


def pole(b, p, q, r, ropes=(), n=5, mat="darklog", over=.0):
    """A thin crooked trunk; over: how far it runs past both ends."""
    p, q = np.asarray(p, float), np.asarray(q, float)
    d = unit(q - p) * over
    return b.log(p - d, q + d, r, 0, ropes, mat=mat, n=n, wobble=.12, thin=.8, cap="b")


def knot(b, p, d, r=.17):
    """A few turns of rope where two poles cross."""
    return b.put("rope", b.rope(p, d, r, 3, .10, 5))


def scaffold(areas, plan, when=None, leave=(.86, .93)):
    """[(piece, from, to)]: posts, cross poles, split boards and a ladder round each area (x0, x1, y0, y1, height)."""
    b, hours = Building("scaffold"), []
    for x0, x1, y0, y1, h in areas:
        decks = max(1, int(h / LIFT))
        ring = [(x0 - OUT, y0 - OUT), (x1 + OUT, y0 - OUT), (x1 + OUT, y1 + OUT), (x0 - OUT, y1 + OUT)]
        for i in range(4):
            a, c = np.array(ring[i]), np.array(ring[(i + 1) % 4])
            d, long = unit(c - a), np.linalg.norm(c - a)
            inward = np.array((-d[1], d[0]))
            n = max(2, round(long / 4.2))
            for k in range(decks):
                z = LIFT * (k + 1)
                t0 = max(.09, plan.wall(z - 1.4) - .03) if when is None else when[0] + (when[1] - when[0]) * k / decks
                t1 = leave[1] - (leave[1] - leave[0]) * k / max(1, decks)
                first, g = len(b.pieces), rnd(*a, *c, z)
                for j in range(n):
                    p = a + d * long * j / n
                    lean = g.uniform(-.10, .10, 2)
                    last = k == decks - 1
                    pole(b, (*p, z - LIFT - .05), (*(p + lean), z + (g.uniform(.7, 1.25) if last else .1)), .15, ((LIFT - .12, 3),))
                    pole(b, (*(p - inward * .35), z - .22), (*(p + inward * 1.05), z - .20), .10, n=4)
                for off in (.10, .52):             # split boards of different length, loose ends over the cross poles
                    m = max(1, round(long / 5))
                    for j in range(m):
                        p, q = a + inward * off + d * long * j / m, a + inward * off + d * long * (j + 1) / m
                        e = g.uniform(.05, .45, 2)
                        b.beam("board", (*(p - d * e[0]), z - .07 + .05 * (j % 2)), (*(q + d * e[1]), z - .05 + g.uniform(-.03, .05) + .05 * (j % 2)), g.uniform(.34, .42), .07, across=(*inward, 0))
                if k == decks - 1:
                    pole(b, (*a, z + .72), (*c, z + .80), .08, n=4, over=.4)
                j = (i + k) % n
                pole(b, (*(a + d * long * j / n), z - LIFT + .1), (*(a + d * long * (j + 1) / n), z - .15), .09, n=4, over=.25)
                if i == 0:                         # the ladder of this deck, in front
                    foot = a + d * (long * .30 + k * 1.2) - inward * .85
                    head = foot + inward * .72
                    for e in (-.28, .28):
                        pole(b, (*(foot + d * e), z - LIFT), (*(head + d * e), z + .65), .07, n=4)
                    for s in range(6):
                        p = np.array((*(foot + (head - foot) * (s + .6) / 7.6), z - LIFT + (LIFT + .65) * (s + .6) / 7.6))
                        pole(b, p - np.array((*d, 0)) * .42, p + np.array((*d, 0)) * .42, .05, n=3)
                new = b.pieces[first:]
                hours += [(p, t0 + .03 * e / len(new), t1 + .02 * (1 - e / len(new))) for e, p in enumerate(new)]
    return hours


def crane_pieces(C, up=.045, down=.845):
    """(piece, start, end, kind, path, leaves) of the crane: a mast of one trunk, a jib tied to it, a wheel to walk in."""
    from work import KINDS
    b, out = Building("crane"), []
    B, H, W = C.BASE, C.HEAD, C.WHEEL
    side = 1 if W[0] > B[0] else -1

    def take(kind, t, end, path=(0, 0, .6), leaves=True):
        out.extend((p, t + .0006 * i, end, kind, path, leaves) for i, p in enumerate(b.pieces))
        b.pieces.clear()
    b.log(B - UP * .2, B + UP * (H - .45), .34, 0, ((3.0, 4), (H * .5, 3), (H - 1.0, 3)), mat="log", n=7, thin=.75)
    for a in (vec(1, .3, 0), vec(-1, -.3, 0), vec(-.3, 1, 0), vec(.3, -1, 0)):
        pole(b, B + unit(a) * 1.7 - UP * .1, B + unit(a) * .25 + UP * 3.0, .17)
    for i in range(5):
        a = i * 2.5 + .6
        b.stone(B + vec(math.cos(a), math.sin(a), 0) * .95, (.42, .38, .5))
    for y in (-.66, .66):
        for e in (-1, 1):
            pole(b, (W[0] + e * 1.4, B[1] + y, -.1), (W[0] - e * .12, B[1] + y, W[2] + .35), .15)
        knot(b, vec(W[0], B[1] + y, W[2] + .1), (0, 0, 1), .24)
        pole(b, (B[0], B[1] + y, .5), (W[0] + side * 1.5, B[1] + y, .55), .13)
    b.log(vec(W[0], B[1] - .95, W[2]), vec(W[0], B[1] + .95, W[2]), .13, mat="log", n=6)
    take(0, up, down + .03)
    n, R = 10, 1.85
    for y in (-.45, .45):
        for i in range(n):
            p, q = (vec(W[0] + math.cos(v) * R, B[1] + y, W[2] + math.sin(v) * R) for v in (i * math.tau / n, (i + 1) * math.tau / n))
            pole(b, p, q, .09, n=4, over=.12)
        for i in range(4):
            a = i * math.pi / 4
            v = vec(math.cos(a) * R, 0, math.sin(a) * R)
            pole(b, vec(W[0], B[1] + y, W[2]) - v, vec(W[0], B[1] + y, W[2]) + v, .07, n=4)
    for i in range(20):
        a = i * math.tau / 20
        p = vec(W[0] + math.cos(a) * (R - .04), B[1], W[2] + math.sin(a) * (R - .04))
        b.beam("board", p - (0, .55, 0), p + (0, .5 + .1 * (i % 3), 0), .38, .06, across=(-math.sin(a), 0, math.cos(a)))
    take(KINDS["wheel"], up + .02, down + .01)
    d = unit(C.HOOK - B)
    reach = np.linalg.norm(C.HOOK - B)
    tip = B + d * reach + UP * (H + .35)
    b.log(B - d * 1.5 + UP * (H - .4), tip + d * .4, .22, 0, ((1.5, 5), (1.5 + reach - .15, 4)), mat="log", n=6, thin=.7)
    pole(b, B + UP * (H - 2.6), B + d * reach * .55 + UP * (H + .05), .13)
    pole(b, B + UP * (H - .6), B + UP * (H + 1.3), .16)
    top = B + UP * (H + 1.15)
    knot(b, top, UP, .19)
    b.beam("hay", top, tip, .07)
    b.beam("hay", top, B - d * 1.4 + UP * (H - .35), .07)
    take(KINDS["jib"], up + .03, down)
    h, L = C.HOOK, C.LOAD
    mid = lambda p: KINDS["jib"] if p[2] > H - .6 else KINDS["load"]  # noqa: E731
    rope = b.beam("hay", h + UP * (L + 1.35), h + UP * (H + .15), .07)
    for f in rope.faces:
        f.uv = f.uv * .05  # one stretch from end to end: its two ends move on their own
    take(mid, up + .045, down - .005, (0, 0, 0), False)
    for i in range(4):                      # boulders in a sling of ropes, on two poles
        a = i * math.pi / 2 + .5
        b.beam("hay", h + vec(math.cos(a) * .62, math.sin(a) * .5, L + .12), h + UP * (L + 1.4), .055)
    for y in (-.28, .28):
        pole(b, h + vec(-.85, y, L + .06), h + vec(.85, y, L + .06), .10, n=5)
    for x, y, s in ((-.34, -.05, .36), (.36, .08, .34), (.02, .02, .30)):
        b.stone(h + vec(x, y, L + (.14 if s > .31 else .48)), (s, s * .85, s * 1.3), n=5)
    take(KINDS["load"], up + .045, down - .005, (0, 0, 0), False)
    return out


def stock(at, wall):
    """Boulders, raw logs and rolled hides laid out in front, each kind for itself; used up as the work goes on."""
    b, out = Building("stock"), []
    x, y = at
    for i in range(9):
        r, c = divmod(i, 5)
        g = rnd(i, x, y)
        b.stone((x + .5 + c * 1.0 + r * .5, y + g.uniform(-.15, .15), r * .55), (.52, .45, .62), n=5)
    out += [(p, .03 + .002 * i, .16 + .34 * (8 - i) / 9) for i, p in enumerate(b.pieces)]
    b.pieces.clear()
    for r, m in enumerate((4, 3, 2)):
        for c in range(m):
            g = rnd(r, c, x)
            e = g.uniform(-.25, .25, 2)
            b.log((x + 6.4 + e[0], y - .5 + c * .46 + r * .23, .21 + r * .38), (x + 10.4 + e[1], y - .5 + c * .46 + r * .23, .21 + r * .38), .22, 0, (), mat="log", n=6)
    out += [(p, .04 + .002 * i, .30 + .28 * (8 - i) / 9) for i, p in enumerate(b.pieces)]
    b.pieces.clear()
    for r, m in enumerate((3, 2)):
        for c in range(m):
            p = vec(x + 12.0 + c * .82 + r * .41, y - .85, .37 + r * .66)
            b.log(p, p + (0, 1.7, 0), .38, 0, ((.4, 2), (1.3, 2)), mat="hide", n=8, thin=1, cap="ab", wobble=.08)
    out += [(p, .05 + .002 * i, .66 + .15 * (4 - i) / 5) for i, p in enumerate(b.pieces)]
    return out
