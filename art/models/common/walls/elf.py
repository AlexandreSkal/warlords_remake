"""The stone wall in the look of the High Elves (T704), after the approved `high-elves/walls`: every piece, size and rule of `kit.py`, with pale stone, golden battlements with balls under
the edge of the blocks, pointed niches with a crescent, and a band of worn blue between golden lines."""
import math

import kit
from kit import Placed, low_bar, move, part, solid

BLUE = (.022, .070, .235, 1)
STONE, SHADE = ((.370, .275, .170, 1), (.760, .635, .455, 1)), ((.265, .195, .122, 1), (.610, .495, .345, 1))


def gold(name="gold"):
    """Old soft gold with dark corners and dark places."""
    n = solid.Nodes(name)
    broad, fine = n.noise(1.7, 6), n.noise(9, 6)
    c = n.mix(n.ramp(broad, .3, .7), (.270, .130, .022, 1), (.560, .315, .062, 1))
    c = n.mix(n.math("MULTIPLY", n.ramp(fine, .60, .74), .55), c, (.055, .034, .016, 1))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.crease(.10), .3, .95), .75), c, (.050, .028, .012, 1))
    c = n.mix(n.math("MULTIPLY", n.edge(.03), .5), c, (.780, .520, .170, 1))
    return n.finish(c, .42, .72, fine, .5, .03)


def blue(name="team"):
    """Paint on stone, flaked: what shows under it is pale stone and old gold."""
    n = solid.Nodes(name)
    c = n.mix(n.noise(3, 6), tuple(v * .72 for v in BLUE[:3]) + (1,), tuple(v * 1.25 for v in BLUE[:3]) + (1,))
    c = n.mix(n.ramp(n.noise(4.5, 9), .55, .61), c, (.330, .250, .145, 1))
    c = n.mix(n.math("MULTIPLY", n.edge(.03), .8), c, (.400, .315, .200, 1))
    return n.finish(c, .72, 0, n.noise(8, 6), .5, .03)


def foot(name="foot"):
    """The lowest course: wet, brown and with moss."""
    n = solid.Nodes(name)
    c = n.mix(n.ramp(n.noise(5, 8), .3, .7), (.130, .100, .066, 1), (.420, .345, .240, 1))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(2.6, 8), .46, .62), .8), c, (.070, .078, .022, 1))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.crease(.10), .3, .9), .7), c, (.028, .024, .012, 1))
    return n.finish(c, .95, 0, n.noise(12, 8), .8, .03)


def ring_stones(cx, cz, r, out, n=8):
    """A pointed arch in place of the round one; the stones of each side lie on a circle round a point beyond the middle."""
    cz = 2.12
    high, tall, out = 3.42 - cz, 3.93 - cz, out + .02
    def curve(w, h):
        c = (h * h - w * w) / (2 * w)
        end = math.atan2(h, c)
        return lambda t: ((w + c) * math.cos(t * end) - c, (w + c) * math.sin(t * end))
    a, b = curve(r, high), curve(out, tall)
    for s in (-1, 1):
        for i in range(n // 2):
            t0, t1 = (i + .02) / (n / 2), (i + .98) / (n / 2)
            ring = [a(t0), b(t0), b(t1), a(t1)]
            ring = [(cx + s * x, cz + z) for x, z in (ring if s > 0 else ring[::-1])]
            solid.hexa("stone", [(x, .30, z) for x, z in ring], [(x, -.05, z) for x, z in ring], bevel=.03, uneven=.03)


def crescent(name, size=1.0):
    """In place of the shield: a golden moon. It stands before the face, the niche behind it is only a picture there."""
    front = -.125
    big, small, off = .47 * size, .37 * size, .19 * size
    drop = .24 if size > 1 else 0                               # on the gate, clear of its battlements
    turn = math.radians(32)                                     # it leans a little back
    cut = math.acos((big * big + off * off - small * small) / (2 * big * off))

    def outline(n):
        outer = [(big * math.cos(t), big * math.sin(t)) for t in (cut + (math.tau - 2 * cut) * i / n for i in range(n + 1))]
        a0 = math.atan2(outer[0][1], outer[0][0] - off)
        inner = [(off + small * math.cos(t), small * math.sin(t)) for t in (a0 + (math.tau - 2 * a0) * i / n for i in range(n + 1))]
        go = lambda p: (p[0] * math.cos(turn) - p[1] * math.sin(turn), p[0] * math.sin(turn) + p[1] * math.cos(turn) - drop)  # noqa: E731
        return [go(p) for p in outer], [go(p) for p in inner]

    def make():
        n = 30
        o, i = outline(n)
        rows = []
        for (ax, az), (bx, bz) in zip(o, i):
            m, h = ((ax + bx) / 2, (az + bz) / 2), min(1, math.hypot(ax - bx, az - bz) / (.16 * size))
            rows.append([(ax, front + .02, az), (m[0] * .5 + ax * .5, front - .09 * h, m[1] * .5 + az * .5), (m[0], front - .13 * h, m[1]), (m[0] * .5 + bx * .5, front - .09 * h, m[1] * .5 + bz * .5), (bx, front + .02, bz)])
        verts = [v for q in rows for v in q]
        solid.finish(verts, [(5 * k + j, 5 * k + j + 1, 5 * k + j + 6, 5 * k + j + 5) for k in range(n) for j in range(4)], "gold")
    o, i = outline(8)
    y = front - .10
    low = []
    for k in range(8):
        a, b, c, d = o[k], o[k + 1], i[k + 1], i[k]
        mid = lambda p, q: ((p[0] + q[0]) / 2, y, (p[1] + q[1]) / 2)  # noqa: E731
        low += [((a[0], front, a[1]), (b[0], front, b[1]), mid(b, c), mid(a, d)), (mid(a, d), mid(b, c), (c[0], front, c[1]), (d[0], front, d[1]))]
    # A face at a tip has no breadth there: three corners.
    low = [tuple(p for j, p in enumerate(f) if all(math.dist(p, q) > 1e-3 for q in f[:j])) for f in low]
    return part(name, [f if _front(f) else f[::-1] for f in low if len(f) > 2], make)


def _front(f):
    """Does it look to -Y? The corners run against the clock seen from there."""
    (a, b, c) = (kit.Vector(p) for p in f[:3])
    return (b - a).cross(c - a).y < 0


def band(name, width, rivets, mat="team"):
    h, y, a = kit.BAND[1] - kit.BAND[0], -.09, width / 2

    def make():
        solid.box(mat, (-a, a), (y + .02, .1), (.04, h - .04), bevel=.01, uneven=.03)
        for z in (0, h - .06):
            solid.box("gold", (-a, a), (y - .01, .1), (z, z + .06), bevel=.012, uneven=.012)
    return part(name, [((-a, y, 0), (a, y, 0), (a, y, h), (-a, y, h)), ((-a, y, h), (a, y, h), (a, .02, h), (-a, .02, h)), ((-a, .02, 0), (a, .02, 0), (a, y, 0), (-a, y, 0))], make)


def under_lip():
    """Seven golden balls on each side of a block, a ball at each corner."""
    r = .155
    ball = part("ball", low_bar([((0, 0, -r), .02), ((0, 0, -r * .55), r * .86), ((0, 0, r * .30), r * .98), ((0, 0, r), r * .45)], 6, (False, False)),
                lambda: solid.lathe("gold", (0, 0, 0), kit.Z, [(-r + 2 * r * i / 14, max(r * math.sin(math.pi * i / 14), .001)) if i in (0, 14) else (-r * math.cos(math.pi * i / 14), r * math.sin(math.pi * i / 14)) for i in range(15)], 28), True)
    made = []
    for q in range(4):
        for i in range(7):
            made.append(Placed(ball, move(turn=90 * q) @ move(-kit.HALF - .05 + (2 * kit.HALF + .10) * i / 7, -kit.HALF - .07, 5.02, 40 * i)))
    return made


def dress():
    """Change what `kit.py` makes. Only for a run that makes this wall."""
    kit.TRIM.update(crown="gold", corner="stone", strap="gold", stud="gold", bowl="gold", foot="foot")
    kit.ring_stones, kit.shield, kit.band, kit.under_lip = ring_stones, crescent, band, under_lip
    solid.M.update({"gold": gold(), "team": blue(), "foot": foot(), "stone": solid.stone("stone", *STONE, 1.6), "rock": solid.stone("rock", *SHADE, 1.6),
                    "oak": solid.wood("oak", (.045, .021, .010, 1), (.190, .092, .042, 1), (.300, .165, .083, 1))})
