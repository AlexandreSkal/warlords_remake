"""The building site of the Orcs (T667) for `art/models/humans/buildings/work.py`: same hours, same crane that turns, but everything raw.
Crooked poles tied with rope, split boards, ladders, boulders in a net, stacked logs and rolled hides. No iron, no squared timber, no cut stone."""
import math

import numpy as np

from kit import UP, Building, Face, rnd, tube, unit, vec

LIFT, OUT = 2.3, .95
GOODS = "hides"                         # what lies beside stones and logs: rolled hides, or horns (`b.goods` of the design)


def pole(b, p, q, r, ropes=(), n=5, mat="darklog", over=.0):
    """A thin crooked trunk; over: how far it runs past both ends."""
    p, q = np.asarray(p, float), np.asarray(q, float)
    d = unit(q - p) * over
    return b.log(p - d, q + d, r, 0, ropes, mat=mat, n=n, wobble=.12, thin=.8, cap="b")


def knot(b, p, d, r=.17):
    """A few turns of rope where two poles cross."""
    return b.put("rope", b.rope(p, d, r, 3, .10, 5))


def scaffold(runs, plan, when=None, leave=(.86, .93)):
    """[(piece, from, to)]: runs of scaffold (x0, y0, x1, y1, foot, heights of the decks, ladder), foot a height or a function of the place, the building at their left hand. The boards
    reach .73 m towards the building and the cross poles .85: a run stands that far from the outermost post or roof. The ladders stand outside."""
    b, hours = Building("scaffold"), []
    leave = getattr(plan, "leave", None) or leave
    for e, (x0, y0, x1, y1, ground, decks, ladder) in enumerate(runs):
        a, c = np.array((x0, y0), float), np.array((x1, y1), float)
        d, long = unit(c - a), np.linalg.norm(c - a)
        inward = np.array((-d[1], d[0]))
        n = max(1, round(long / 4.2))
        goes_on = lambda z: e + 1 < len(runs) and np.allclose(runs[e + 1][:2], (x1, y1)) and z in runs[e + 1][5]  # noqa: E731  the next run brings the last pole, if it has this deck
        level = ground if callable(ground) else lambda x, y: h0  # noqa: E731
        h0 = 0 if callable(ground) else ground
        for k, z in enumerate(decks):
            under = lambda p: decks[k - 1] if k else level(*p)  # noqa: E731
            t0 = max(.09, plan.wall(z - 1.4) - .03) if when is None else when[0] + (when[1] - when[0]) * k / len(decks)
            t1 = leave[1] - (leave[1] - leave[0]) * k / max(1, len(decks))
            if when is None and getattr(plan, "decks", None):
                t0 = plan.decks[k]
            first, g = len(b.pieces), rnd(*a, *c, z)
            last = k == len(decks) - 1
            for j in range(n + (not goes_on(z))):
                p = a + d * long * j / n
                pole(b, (*p, under(p) - .05), (*(p - inward * g.uniform(0, .10)), z + (g.uniform(.95, 1.3) if last else .1)), .15, ((z - under(p) - .12, 3),))
                pole(b, (*(p - inward * .35), z - .22), (*(p + inward * .85), z - .20), .10, n=4)
            for off in (.10, .52):             # split boards of different length, loose ends over the cross poles
                m = max(1, round(long / 5))
                for j in range(m):
                    p, q = a + inward * off + d * long * j / m, a + inward * off + d * long * (j + 1) / m
                    o = g.uniform(.05, .45, 2)
                    b.beam("board", (*(p - d * o[0]), z - .07 + .05 * (j % 2)), (*(q + d * o[1]), z - .05 + g.uniform(-.03, .05) + .05 * (j % 2)), g.uniform(.34, .42), .07, across=(*inward, 0))
            if last:
                pole(b, (*a, z + .78), (*c, z + .84), .08, n=4, over=.3)
            j = (e + k) % n
            foot = a - inward * .2 + d * long * j / n
            pole(b, (*foot, under(foot) + .1), (*(a - inward * .2 + d * long * (j + 1) / n), z - .15), .09, n=4, over=.2)
            if ladder:                         # one from the ground to every deck, side by side
                foot = a + d * (.65 + k * 1.15) - inward * (.55 + .16 * (z - h0))
                head = a + d * (.65 + k * 1.15) - inward * .22
                for s in (-.28, .28):
                    pole(b, (*(foot + d * s), h0 - .05), (*(head + d * s), z + .65), .07, n=4)
                m = round((z + .5 - h0) / .5)
                for s in range(m):
                    t = (s + .7) / (m + .4)
                    p = np.array((*(foot + (head - foot) * t), h0 + (z + .65 - h0) * t))
                    pole(b, p - np.array((*d, 0)) * .42, p + np.array((*d, 0)) * .42, .05, n=3)
            new = b.pieces[first:]
            hours += [(p, t0 + .03 * i / len(new), t1 + .02 * (1 - i / len(new))) for i, p in enumerate(new)]
    return hours


def sheaf(b, p, d, long=1.5):
    """A bundle of straw tied twice: loose stalks that stand out ragged at both ends, no cut face, which would read as a log (T689)."""
    d, g = unit(d), rnd(*p)
    x = unit(np.cross(d, vec(.13, .21, 1)))
    y, n, faces, k = np.cross(d, x), 9, [], g.uniform(.94, 1.08)
    at = lambda t, a, r: p + d * long * t + (x * math.cos(a) + y * math.sin(a)) * r * k  # noqa: E731
    band = lambda t: .20 + .95 * t  # noqa: E731  one tier of the picture, without its frayed line

    def both(q, uv, no, tint):
        f = Face(q, uv, [no] * 3, "straw", tint)
        if f.normal() @ no < 0:
            f = Face(q[::-1], f.uv[::-1], [no] * 3, "straw", tint)
        faces.extend((f, Face(f.co[::-1], f.uv[::-1], [-no] * 3, "straw", tint * .7)))
    rows = [(.12, .30), (.26, .235), (.5, .31), (.74, .235), (.88, .30)]
    for i in range(n):
        a0, a1 = i * math.tau / n, (i + 1) * math.tau / n
        way = [x * math.cos(a) + y * math.sin(a) for a in (a0, a1)]
        tint = g.uniform(1.1, 1.45)
        for (t0, r0), (t1, r1) in zip(rows, rows[1:]):
            f = Face([at(t0, a0, r0), at(t0, a1, r0), at(t1, a1, r1), at(t1, a0, r1)], [(i * .2, band(t0)), (i * .2 + .2, band(t0)), (i * .2 + .2, band(t1)), (i * .2, band(t1))],
                     [way[0], way[1], way[1], way[0]], "straw", tint)
            faces.append(f if f.normal() @ way[0] > 0 else Face(f.co[::-1], f.uv[::-1], f.no[::-1], "straw", tint))
        for t, r, e in ((.12, .30, .2), (.88, .30, .8)):         # hollow and dark between the stalks
            f = Face([at(t, a0, r), at(t, a1, r), at(e, 0, 0)], [(0, .3), (.2, .3), (.1, .6)], None, "straw", .5)
            faces.append(f if f.normal() @ d * (t - .5) > 0 else Face(f.co[::-1], f.uv[::-1], None, "straw", .5))
    for end, s in ((.12, -1), (.88, 1)):
        for i in range(30):
            a, r = i * 2.4 + g.uniform(-.2, .2), .30 * math.sqrt((i + .6) / 30)
            w, u = g.uniform(.03, .065), g.uniform(0, 5)
            tip = at(end + s * g.uniform(.10, .24), a + g.uniform(-.2, .2), r * g.uniform(1.15, 1.75) + .02)
            side = y * math.cos(a) - x * math.sin(a)
            root = at(end - s * .06, a, r * .96)
            both([root - side * w, root + side * w, tip], [(u, .9), (u + w * 2, .9), (u + w, .3)], unit(x * math.cos(a) + y * math.sin(a) + UP * .3), g.uniform(.9, 1.6))
    for i in range(16):                          # stalks that came loose on the bundle
        a, t, l = g.uniform(0, math.tau), g.uniform(.28, .72), g.uniform(.18, .34) * (1 if i % 2 else -1)
        o = x * math.cos(a) + y * math.sin(a)
        side = y * math.cos(a) - x * math.sin(a)
        r = np.interp([t, t + l], *zip(*rows))
        root, u = at(t, a, r[0] + .01), g.uniform(0, 5)
        both([root - side * .035, root + side * .035, at(t + l, a + g.uniform(-.2, .2), r[1] + .07)], [(u, .9), (u + .07, .9), (u + .03, .3)], o, g.uniform(1.0, 1.7))
    for t in (.26, .74):
        faces += b.rope(p + d * long * t, d, .245 * k, 2, .07, 7)
    return b.put("straw", faces)


def crane_pieces(C, up=.045, down=.845):
    """(piece, start, end, kind, path, leaves) of the crane: a mast of one trunk, a jib tied to it, a wheel to walk in."""
    from work import KINDS
    b, out = Building("crane"), []
    down, sling = getattr(C, "down", None) or down, getattr(C, "sling", None) or 1.4      # when it goes; how high over the foot of its load the hook hangs (T691)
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
    rope = b.beam("bone", h + UP * (L + sling - .05), h + UP * (H + .15), .07)
    for f in rope.faces:
        f.uv = f.uv * .05  # one stretch from end to end: its two ends move on their own
    take(mid, up + .045, down - .005, (0, 0, 0), False)
    def goods(cargo):
        if callable(cargo):                     # a load of the building's own, (building, place of its foot, height of the hook) (T691)
            return cargo(b, h + UP * L, sling)
        if cargo == "logs":                     # a bundle of short logs in two slings (T686)
            for e in (-.55, .55):
                b.beam("hay", h + vec(e, -.42, L + .3), h + UP * (L + 1.4), .055)
                b.beam("hay", h + vec(e, .42, L + .3), h + UP * (L + 1.4), .055)
            for i, (y, z) in enumerate(((-.36, .2), (0, .2), (.36, .2), (-.18, .5), (.18, .5))):
                g = rnd(i, 5)
                b.log(h + vec(-1.0 + g.uniform(-.1, .1), y, L + z), h + vec(1.0 + g.uniform(-.1, .1), y, L + z), .18, 0, ((.45, 1), (1.55, 1)), n=6)
            return
        if cargo == "straw":                    # three sheaves in two slings (T689)
            for e in (-.42, .42):
                for y in (-.45, .45):
                    b.beam("hay", h + vec(e, y, L + .3), h + UP * (L + 1.4), .055)
            for y, z in ((-.33, .32), (.33, .32), (0, .84)):
                sheaf(b, h + vec(-.75, y, L + z), vec(1, 0, 0))
            return
        for i in range(4):                      # boulders, or bricks, in a sling of ropes, on two poles
            a = i * math.pi / 2 + .5
            if cargo == "bricks":               # up at the corners of the pile, then to the hook (T690)
                q = vec(.92 if i in (0, 3) else -.92, .36 if i < 2 else -.36, 0)
                b.beam("hay", h + q + UP * (L + .04), h + q + UP * (L + .88), .055)
                b.beam("hay", h + q + UP * (L + .86), h + UP * (L + 1.4), .055)
                continue
            b.beam("hay", h + vec(math.cos(a) * .62, math.sin(a) * .5, L + .12), h + UP * (L + 1.4), .055)
        for y in (-.28, .28):
            pole(b, h + vec(-.85, y, L + .06), h + vec(.85, y, L + .06), .10, n=5)
        for i in range(5 if cargo == "bricks" else 0):     # (T687)
            x, z = (-.44 if i % 2 else .44) if i < 4 else .05, .16 + .34 * (i // 2)
            b.box("mud", (h[0] + x - .40, h[0] + x + .40), (h[1] - .30, h[1] + .30), (L + z, L + z + .345), solid=False)
        for x, y, s in () if cargo == "bricks" else ((-.34, -.05, .36), (.36, .08, .34), (.02, .02, .30)):
            if GOODS == "horns" and s < .31:
                b.horn(h + vec(-.75, .1, L + .62), h + vec(1.0, -.15, L + .78), .24, (0, 0, -.12), 7, 4, full=.6, root=True)
                continue
            b.stone(h + vec(x, y, L + (.14 if s > .31 else .48)), (s, s * .85, s * 1.3), n=5)
    cargo, since = getattr(C, "cargo", None), up + .045
    for what, until in [(cargo, down - .005)] if cargo is None or isinstance(cargo, str) or callable(cargo) else cargo:      # one kind, or [(kind, until this hour)]: changed on the ground
        goods(what)
        out.extend((p, since + .0006 * i, until, KINDS["load"], (0, 0, 0), False) for i, p in enumerate(b.pieces))
        b.pieces.clear()
        since = until
    return out


def stock(at, wall):
    """Boulders, raw logs and rolled hides laid out in front, each kind for itself; used up as the work goes on."""
    b, out = Building("stock"), []
    x, y = at
    for i in range(18 if wall == "loose bricks" else 0):       # raw mud bricks, `b.stock_of` of the design
        r, c = divmod(i, 6)
        g = rnd(i, x, y, 7)
        b.beam("clay", (x + .1 + c * .84 + g.uniform(-.04, .04), y - .35 + g.uniform(-.06, .06), .2 + r * .38), (x + .1 + c * .84 + g.uniform(-.06, .06), y + .45 + g.uniform(-.06, .06), .2 + r * .38), .70, .36, across=(1, 0, 0))
    for i in range(9 if wall != "loose bricks" else 0):
        r, c = divmod(i, 5)
        g = rnd(i, x, y)
        b.stone((x + .5 + c * 1.0 + r * .5, y + g.uniform(-.15, .15), r * .55), (.52, .45, .62), n=5)
    out += [(p, .03 + .002 * i, .16 + .34 * (len(b.pieces) - 1 - i) / len(b.pieces)) for i, p in enumerate(b.pieces)]
    b.pieces.clear()
    for r, m in enumerate((4, 3, 2)):
        for c in range(m):
            g = rnd(r, c, x)
            e = g.uniform(-.25, .25, 2)
            b.log((x + 6.4 + e[0], y - .5 + c * .46 + r * .23, .21 + r * .38), (x + 10.4 + e[1], y - .5 + c * .46 + r * .23, .21 + r * .38), .22, 0, (), mat="log", n=6)
    out += [(p, .04 + .002 * i, .30 + .28 * (8 - i) / 9) for i, p in enumerate(b.pieces)]
    b.pieces.clear()
    if GOODS == "horns":
        for i in range(6):
            p = vec(x + 11.9 + i * .78, y - 1.7, .30)
            b.horn(p, p + (.25, 3.1 - .3 * (i % 3), -.18), .34, (-.22, 0, 0), 8, 4, full=.6, root=True)
        return out + [(p, .05 + .002 * i, .64 + .17 * (5 - i) / 6) for i, p in enumerate(b.pieces)]
    for r, m in enumerate((3, 2)):
        for c in range(m):
            p = vec(x + 12.0 + c * .82 + r * .41, y - .85, .37 + r * .66)
            b.log(p, p + (0, 1.7, 0), .38, 0, ((.4, 2), (1.3, 2)), mat="hide", n=8, thin=1, cap="ab", wobble=.08)
    out += [(p, .05 + .002 * i, .66 + .15 * (4 - i) / 5) for i, p in enumerate(b.pieces)]
    return out
