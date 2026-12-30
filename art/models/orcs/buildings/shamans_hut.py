"""The Shaman's Hut (BASM), T688. Metres of the model, twice those of the match: 14 x 10 m, 12 m high with its horn.

After the approved sheet (`content/art/orcs/shamans-hut/concept/character`): seen from the front the round hut stands at the left, the vat
behind it at the right, the kettle on its stand at the far right, the crank beyond it. Front is -Y."""
import math

import numpy as np

from kit import UP, Building, Face, halves, rnd, tube, unit, vec
from round import ring_tube, straw_dome, thatch
from shaped import across, cloth, drop, edge_of, flat_stone, loop, mix, open_turned, ring, shaped_wall

HUT = (-2.55, .25)
WALL = 4.45                                    # top of its wall
VAT, VAT_R, VAT_TOP = (1.55, 3.1), 2.05, 4.15
KETTLE = (5.50, 2.2)                           # clear of the vat: only the pipe joins them
ROWS = 7


DOOR = (0.0, 1.5, -.1, 3.2)                     # holes in the wall: the way it looks, half its width, from height, to height
WINDOWS = ((math.radians(78), .72, 1.45, 2.65), (math.radians(272), .58, 1.48, 2.62))
FIRES = ((.24, .42, 1.03, 1.87), (2.35, .42, 1.03, 1.87))


def hut(a, z, out=0.0):
    """A place on the wall of the hut: a, the way it looks (0: to the front, a quarter turn: to the right of who looks at it), z its height."""
    t = min(max(z / WALL, 0), 1.1)
    hx, hy = mix(4.2, 2.72, t ** .8), mix(3.6, 2.6, t ** .8)
    c, s = math.sin(a), -math.cos(a)
    n = 2.0 + 1.0 * (1 - t)                    # nearly square at the foot, round under the roof
    r = (abs(c / hx) ** n + abs(s / hy) ** n) ** (-1 / n)
    bump = .09 * math.sin(a * 5 + z * 1.3) * math.cos(z * 1.9 - a * 2) + .06 * math.sin(a * 11 + z * 3.1)
    return vec(HUT[0] + c * (r + bump + out), HUT[1] + s * (r + bump + out), z)


def vat(a, z, out=0.0):
    r = VAT_R + .10 * (1 - z / VAT_TOP) + .035 * math.sin(a * 6 + z * 2.3) + out
    return vec(VAT[0] + math.sin(a) * r, VAT[1] - math.cos(a) * r, z)


def tied(b, path, r, at, phase="top", mat="rope"):
    """A rope round something."""
    b.put(mat, ring_tube(np.array([*path, path[0]]), r, 5, mat), phase, at)


def the_hut(b):
    x, y = HUT
    foot = [hut(math.tau * i / 26, 0, .22 + .10 * math.sin(i * 2.7))[:2] for i in range(26)]
    b.heap(foot, .34, .42, rough=.05, hours=(.04, .08))                 # trodden earth, the wall stands in it
    posts = []
    for i in range(6):                                                  # posts inside, they carry the rafters during the work
        p = hut(math.tau * (i + .5) / 6, 2.0) * vec(1, 1, 0) - vec(x, y, 0)
        p = p * (2.08 / np.linalg.norm(p)) + vec(x, y, 0)
        posts.append(p)
        b.log(p, p + UP * (WALL + .15), .17, 0, ((WALL - .3, 3),), "frame", at=.09 + .015 * i, n=6)
    for i in range(6):                                                  # a ring of poles on the posts, the rafters lie on it
        p, q = posts[i], posts[(i + 1) % 6]
        b.log(p + UP * (WALL + .26) - unit(q - p) * .25, q + UP * (WALL + .26) + unit(q - p) * .25, .12, 0, ((.25, 3),), "frame", at=.44 + .005 * i, n=5, mat="pole")
    shaped_wall(b, hut, WALL, ROWS, 30, (.14, .66), turns=5, holes=(DOOR, *WINDOWS))
    l, r_ = (hut(edge_of(hut, 0, e)(3.36), 3.36) for e in (-1.8, 1.8))    # the log over the doorway
    b.log(l + vec(.08, .26, 0), r_ + vec(-.08, .26, 0), .13, phase="wall", at=.50, n=6, mat="darklog")
    for (a, half, _, z) in WINDOWS:
        l, r_ = (hut(v, z + .1) - across(hut, v, z + .1) * .24 for v in (edge_of(hut, a, e)(z) for e in (-half - .22, half + .22)))    # inside the wall
        b.log(l, r_, .09, phase="wall", at=.45, n=5, mat="darklog")
    n = 11
    for i in range(n):                                                  # the ends of the beams, out under the straw
        a = math.tau * (i + .32) / n
        o = unit(vec(math.sin(a), -math.cos(a), 0))
        g = rnd(i, 3)
        p = vec(x, y, WALL + .02 + g.uniform(-.05, .05))
        far = np.linalg.norm(hut(a, WALL)[:2] - np.array(HUT))
        b.log(p + o * (far - 1.1), p + o * (far + g.uniform(1.42, 1.66)) - UP * .10, .29, phase="wall", at=.665 + .004 * i, n=8, thin=1.0)
        q = vec(x, y, 7.2) + o * .55
        b.put("pole", tube([p + o * 2.45 + UP * .10, q], [.11, .09], 5, "pole", 2.9), "frame", .47 + .006 * i)
    tied(b, ring(HUT, .60, 7.16, 10, .04), .13, .538, "frame")
    top, r = 7.75, 3.55
    # the great horn, out of the top of the straw
    a, tip, bend = vec(x + .28, y, 6.7), vec(x - 1.45, y - .15, 11.5), vec(.50, 0, .2)
    at = lambda t: a * (1 - t) ** 2 + ((a + tip) / 2 + bend * 2) * 2 * t * (1 - t) + tip * t ** 2  # noqa: E731
    thick = lambda t: .84 * (1 - .74 * t)   # noqa: E731
    b.horn(a, tip, .84, bend, 12, 13, at=.86, sink=.16, blunt=.26)          # its worn tip is round
    # the straw: four tiers, and above them it closes round the foot of the horn, which stands beside the middle
    tiers = [(WALL + .02 + (top - WALL) * t, r * (1 - t) ** .72 + .10) for t in (0, .19, .38, .57, .76)]
    tier = lambda t: .67 + .145 * t                                      # noqa: E731
    straw_dome(b, HUT, tiers, n=30, at=lambda t: tier(t * .8), ropes=False, mat="thatch", tufts=False)
    root = at(.150)
    rows = [(*q, x, y) for q in tiers] + [(root[2] - .13, thick(.150) + .20, root[0], root[1]), (root[2] + .02, thick(.150) - .06, root[0], root[1])]
    way_ = [0, .19, .38, .57, .76, .97, 1]

    def roof(a, t, out=.12):
        z, q, cx, cy = (np.interp(t, way_, [v[i] for v in rows]) for i in range(4))
        return vec(cx + math.cos(a) * (q + out), cy + math.sin(a) * (q + out), z)
    collar, n = [], 30
    for lo, hi in ((.70, .87), (.87, .97), (.97, 1)):
        for i in range(n):
            e = [i * math.tau / n, (i + 1) * math.tau / n]
            co = [roof(e[0], lo), roof(e[1], lo), roof(e[1], hi), roof(e[0], hi)]
            no = [unit(vec(math.cos(v), math.sin(v), 1.1)) for v in (*e, *e[::-1])]
            collar += halves(Face(co, [(e[0] * 1.3, lo * 4), (e[1] * 1.3, lo * 4), (e[1] * 1.3, hi * 4), (e[0] * 1.3, hi * 4)], no, "thatch"))
    b.put("thatch", collar, "roof", tier(.86))

    def soot(a, t):                                                     # burnt and rotten in patches
        s_ = math.sin(a * 2 + 1.3 + t * 5) * math.sin(a * 5 - t * 7) + .5 * math.sin(a * 9 + t * 13)
        return 1 - .55 * min(max((s_ - .45) * 2.2, 0), 1)
    for p in b.pieces:
        if p.mat == "thatch":
            for f in p.faces:
                m = f.co.mean(0)
                f.tint = f.tint * soot(math.atan2(m[1] - y, m[0] - x), min(max((m[2] - WALL) / (root[2] - WALL), 0), 1))
    thatch(b, roof, 4.4, 950, 104, lambda t: tier(.12 + .88 * t), soot)
    for k in (1, 2, 3):                                                 # thin brown ropes round the straw, a little askew
        path = [roof(v, way_[k] + .02 + .02 * math.sin(v * 2 + k * 1.7), .21) for v in np.arange(30) * math.tau / 30]
        tied(b, path, .055, .835 + .006 * k, mat="brownrope")
    for t in (.165, .205):
        q = at(t)
        tied(b, ring(q, thick(t) + .09, q[2], 14, .02), .11, .885)
    d = unit(at(.86) - at(.80))
    faces = b.rope(at(.80), d, thick(.80), 3, .13, 9)
    b.put("rope", faces, "ware", .90)
    band = tube([at(.835), at(.85), at(.875), at(.89)], [thick(.835) * .98, thick(.835) + .07, thick(.88) + .07, thick(.89) * .98], 9, "cloth")
    b.put("cloth", band, "ware", .905)
    knot = at(.85) + vec(-.30, -.12, -.02)
    cloth(b, knot, knot + vec(-1.25, -.15, -4.4), 1.0, (.55, -.83), .32, 1, .92, loose=False)
    cloth(b, knot + vec(.05, .10, 0), knot + vec(-.42, .30, -3.5), .75, (.95, .35), .26, 2, .93, n=8, m=3, loose=False)
    # worn blue paint on the horn: patches that lie on it
    m = 36
    turn_ = np.arange(m + 1) * math.tau / m
    lo = .60 + .030 * np.sin(turn_ * 2 + .6) + .020 * np.sin(turn_ * 5 + 2) + .026 * np.abs(np.sin(turn_ * 8.5)) + .012 * np.sin(turn_ * 18 + 1)
    hi = .765 + .016 * np.sin(turn_ * 3 + 1) + .014 * np.sin(turn_ * 7) + .012 * np.sin(turn_ * 18)
    bare = np.clip((np.cos(turn_ - .6) - .55) * .5, 0, 1)                 # rubbed off on one side
    lo = lo + bare * .5
    first = unit(np.cross(d, UP))
    def on(t, q):
        e = unit(at(t + .01) - at(t - .01))
        s = unit(first - e * (first @ e))
        o = math.cos(q) * s + math.sin(q) * np.cross(e, s)
        return at(t) + o * (thick(t) + .016), o
    for i in range(m):
        if hi[i] - lo[i] < .01 or hi[i + 1] - lo[i + 1] < .01:
            continue
        q = [i * math.tau / m, (i + 1) * math.tau / m]
        for lo0, lo1, hi0, hi1 in [(lo[i], lo[i + 1], hi[i], hi[i + 1])]:
            c = [on(lo0, q[0]), on(lo1, q[1]), on(mix(lo1, hi1, .5), q[1]), on(hi1, q[1]), on(hi0, q[0]), on(mix(lo0, hi0, .5), q[0])]
            for j in ((0, 1, 2), (0, 2, 5), (5, 2, 3), (5, 3, 4)):
                f = Face([c[k][0] for k in j], [(q[k in (1, 2, 3)] * .3, (lo0, lo1, (lo1 + hi1) / 2, hi1, hi0, (lo0 + hi0) / 2)[k] * 4) for k in j], [c[k][1] for k in j], "paint")
                b.put("paint", [f if f.normal() @ c[0][1] > 0 else Face(f.co[::-1], f.uv[::-1], f.no[::-1], "paint")], "ware", .91)


def front(b):
    """Door, path, horns."""
    x, y = HUT
    wide, high = 3.0, 3.25
    lean = lambda s, z, o=0.0: np.array((x + s, min(hut(0, z)[1], hut(.25, z)[1]) - .10 - o, z))  # noqa: E731
    hole = [lean(e, z, -.52) for e, z in ((-1.6, 0), (1.6, 0), (1.6, 2.4), (1.15, 3.35), (-1.15, 3.35), (-1.6, 2.4))]    # inside the wall, which bends away above
    b.put("void", [Face([hole[0], hole[i], hole[i + 1]], np.full((3, 2), .5), None, "void") for i in range(1, 5)], "trim", .68)
    for e in (-1, 1):                                                   # brick behind the shoulders of the arch, where the hole of the wall is square
        spot = lambda s_, z: hut(edge_of(hut, 0, e * s_)(z), z, -.06)  # noqa: E731
        co = [spot(1.95, 2.0), spot(1.95, 3.5), spot(.80, 3.5), spot(1.25, 2.6)]
        for k in ((0, 1, 2), (0, 2, 3)):
            f = Face([co[i] for i in k], [((1.95, 1.95, .80, 1.25)[i] * e + 2, (2.0, 3.5, 3.5, 2.6)[i]) for i in k], None, "brick")
            b.put("brick", [f if f.normal()[1] < 0 else Face(f.co[::-1], f.uv[::-1], None, "brick")], "trim", .685)
    g = rnd(8, 1)
    n = 7
    for i in range(n):                                                  # crooked raw planks
        s = (i + .5) / n * wide - wide / 2
        up = high - .10 - max(0, abs(s) - wide * .34) * 1.6 + g.uniform(-.10, .06)
        b.beam("plank", lean(s, .10, -.20 + g.uniform(0, .04)), lean(s + g.uniform(-.03, .03), up, -.20 + g.uniform(0, .04)), wide / n - .05, .10, across=(1, 0, 0), phase="trim").at = .70 + .004 * i
    clay = [(-wide / 2 - .22, 0), (-wide / 2 - .25, 1.2), (-wide / 2 - .16, high * .72), (-wide * .38, high + .15), (0, high + .30), (wide * .38, high + .15), (wide / 2 + .16, high * .72), (wide / 2 + .25, 1.2), (wide / 2 + .22, 0)]
    b.put("brick", tube([lean(s, z, -.04) for s, z in clay], [.36, .33, .34, .38, .40, .38, .34, .33, .36], 8, "brick"), "trim", .69)
    for k, z in enumerate((1.05, 2.35)):                                # two bars of bone, tied at the ends
        a, c = lean(-wide / 2 - .16, z, .16), lean(wide / 2 + .16, z - .08, .16)
        b.put("bone", tube([a, mix(a, c, .12), mix(a, c, .5) + UP * .04, mix(a, c, .88), c], [.17, .10, .115, .10, .18], 6, "bone", cap="ab", cap_mat="bone") +
              b.rope(mix(a, c, .10), c - a, .11, 3, .09, 6) + b.rope(mix(a, c, .90), c - a, .11, 3, .09, 6), "ware", .90 + .006 * k)
    p = lean(.95, 2.22, .28)                                            # a charm of small bones on the upper bar
    b.put("bone", tube([p, p - UP * .16, p - UP * .30], [.05, .13, .06], 6, "bone", cap="ab", cap_mat="bone") + tube([p - UP * .36, p - UP * .52, p - UP * .66], [.04, .10, .02], 6, "bone"), "ware", .92)
    for i, (px, py, r) in enumerate(((-3.55, -4.05, .50), (-2.55, -3.95, .60), (-1.55, -4.0, .52), (-3.75, -4.75, .52), (-2.85, -4.80, .46), (-2.0, -4.68, .48), (-1.2, -4.72, .55),
                                     (-3.0, -5.42, .52), (-1.95, -5.45, .60), (-4.0, -5.62, .50), (-.98, -5.52, .50), (-2.5, -6.05, .46), (-1.35, -6.12, .60))):
        flat_stone(b, px, py, r, .02 + .004 * i)
    b.horn((-4.75, -4.35, -.15), (-4.12, -4.02, 3.35), .56, (-.14, -.10, 0), 10, 6, "ware", .935, .12)
    b.horn((-.30, -4.45, -.15), (-.58, -4.05, 3.15), .54, (.16, -.10, 0), 10, 6, "ware", .945, .12)
    b.horn((.10, -2.45, .50), (3.55, -4.95, .10), .58, (.25, .12, .38), 10, 7, "ware", .955, .10)      # lies with its root at the wall
    b.horn((-5.85, -1.25, 1.15), (-7.32, -2.15, .12), .46, (-.25, -.10, .28), 10, 6, "ware", .965)  # grows out of the wall


def window(b, a, z, wide, high, at):
    """A square hole behind plates and bars of iron, on the wall of the hut."""
    def q(i, j, k=0.0):                                                 # on the wall, whatever way it leans and turns there
        h = z + j * high / 2
        v = edge_of(hut, a, i * wide / 2)(h) if i else a
        return hut(v, h) + across(hut, v, h) * k
    u, s = unit(q(0, .5) - q(0, -.5)), unit(q(.5, 0) - q(-.5, 0))
    n = (-1.06, -.36, .36, 1.06)
    for i, k in zip(n, n[1:]):
        b.put("void", [Face([q(i, -1.06, -.30), q(k, -1.06, -.30), q(k, 1.06, -.30), q(i, 1.06, -.30)], [(0, 0), (.9, 0), (.9, .9), (0, .9)], None, "void")], "trim", at)
        for j in (1.08, -1.06):
            b.beam("iron", q(i * 1.2, j, .02), q(k * 1.2, j - .03 * k, .02), .24, .22, across=u, phase="trim").at = at
    for i in (-1.2, 1.2):
        b.beam("iron", q(i, -1.18, .05), q(i, 1.18, .05), .34, .22, across=s, phase="trim").at = at + .004
    for i, w, t in ((-.50, .13, .03), (.02, .30, -.03), (.55, .13, .02)):
        b.beam("iron", q(i, -1.05, .02), q(i + t, 1.05, .02), w, .08, across=s, phase="trim").at = at + .006


def fire(b, a, z, at):
    """The barred hole at the foot of the vat, with embers behind."""
    o = across(vat, a, z)
    p = vat(a, z) + o * .06
    s = unit(np.cross(UP, o))
    q = lambda i, j, k=0.0: p + s * i * .42 + UP * j * .42 + o * k  # noqa: E731
    b.put("ember", [Face([q(-1.1, -1.1, -.30), q(1.1, -1.1, -.30), q(1.1, 1.1, -.30), q(-1.1, 1.1, -.30)], [(0, 0), (.9, 0), (.9, .9), (0, .9)], None, "ember")], "ware", at)
    for i, j, k, l in ((-1.25, 1.05, 1.25, 1.05), (-1.25, -1.05, 1.25, -1.05), (-1.08, -1.2, -1.08, 1.2), (1.08, -1.2, 1.08, 1.2)):
        b.beam("iron", q(i, j, .02), q(k, l, .02), .16, .20, phase="trim").at = .50
    for i in (-.5, 0, .5):
        b.beam("iron", q(i, -1, .07), q(i, 1, .07), .08, .06, phase="trim").at = .505


def the_vat(b):
    x, y = VAT
    foot = [vat(math.tau * i / 16, 0, .16 + .08 * math.sin(i * 2.1))[:2] for i in range(16)]
    b.heap(foot, .26, .3, rough=.04, hours=(.05, .10))
    shaped_wall(b, vat, 3.75, 5, 24, (.20, .66), .34, 4, seed=1, turns=3, holes=FIRES)
    band = open_turned(b, "iron", (x, y, 0), [(2.98, VAT_R + .02), (3.02, VAT_R + .17), (3.12, VAT_R + .13), (3.62, VAT_R + .15), (3.72, VAT_R + .20), (3.78, VAT_R + .02)], 24, "trim", solid=False)
    band.at = .70
    # the rim: worn clay between, inside it falls to the brew
    path = ring(VAT, VAT_R - .06, 3.95, 24, .03)
    loop(b, "brick", path, .30, 8, "trim", .72)
    for i in range(9):                                                  # iron clamps over the rim
        a = math.tau * (i + .4) / 9
        o = vec(math.cos(a), math.sin(a), 0)
        c = vec(x, y, 3.95) + o * (VAT_R - .06)
        s = np.cross(UP, o)
        arc = [c + o * .34 * math.cos(v) + UP * .34 * math.sin(v) for v in np.linspace(-.5, math.pi + .3, 6)]
        w = .16
        faces = [Face([arc[k] + s * w, arc[k] - s * w, arc[k + 1] - s * w, arc[k + 1] + s * w][::-1], [(0, k * .2), (.3, k * .2), (.3, k * .2 + .2), (0, k * .2 + .2)][::-1], None, "iron") for k in range(5)]
        for f in faces:
            if f.normal() @ (f.co.mean(0) - c) < 0:
                f.co, f.uv = f.co[::-1], f.uv[::-1]
        b.put("iron", faces, "trim", .73)
    for i in range(14):                                                 # rivets
        a = math.tau * (i + .2) / 14
        o = vec(math.cos(a), math.sin(a), 0)
        open_turned(b, "iron", vec(x, y, 3.37) + o * (VAT_R + .12), [(0, .12), (.07, .085), (.10, .0)], 6, "trim", axis=o, solid=False).at = .735
    r, n = VAT_R - .20, 24
    faces = []
    for i in range(n):
        a = [math.tau * v / n for v in (i, i + 1)]
        co = [vec(x, y, 3.86)] + [vec(x + math.cos(v) * r, y + math.sin(v) * r, 3.86) for v in a]
        faces.append(Face(co, [(.5 + (p[0] - x) / r * .49, abs(p[1] - y) / r * .98) for p in co], None, "brew"))
    b.put("brew", faces, "ware", .90)
    g = rnd(4, 4)
    for i in range(24):                                                 # bubbles in heaps
        a, d = i * 2.4 + g.uniform(-.3, .3), r * .86 * math.sqrt((i + .5) / 24)
        s = g.uniform(.10, .27) * (1.25 if i % 5 == 0 else 1)
        d = min(d, r - s - .05)
        open_turned(b, "slime", (x + math.cos(a) * d, y + math.sin(a) * d, 3.84), [(0, s), (s * .45, s * .86), (s * .78, s * .45), (s * .9, 0)], 7, "ware", solid=False).at = .905 + .001 * i
    for i in range(5):                                                  # meat and roots in the brew
        a, d = i * 1.3 + .5, r * (.35 + .1 * i)
        b.stone((x + math.cos(a) * d, y + math.sin(a) * d, 3.78), (.22, .15, .20), "darklog", "ware", .90, n=5)
    for a in (-.10, .58, 1.98, 2.72, 3.35):
        o = vec(math.sin(a), -math.cos(a), 0)
        drop(b, "bone", vec(x, y, 3.14) + o * (VAT_R + .24), 1.15, .19, o, at=.925)
    for i, (a, _, z0, z1) in enumerate(FIRES):
        fire(b, a, (z0 + z1) / 2, .93 + .005 * i)


def the_kettle(b):
    x, y = KETTLE
    c = vec(x, y, 0)
    legs = []
    for i in range(4):                                                  # the stones it stands on, laid with the foundation
        a = math.pi / 4 + i * math.pi / 2
        flat_stone(b, x + math.cos(a) * 1.18, y + math.sin(a) * 1.18, .42, .07 + .005 * i, .10)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        o = vec(math.cos(a), math.sin(a), 0)
        p, q = c + o * 1.18, c + o * .74 + UP * 2.45
        legs.append((p, q))
        b.log(p - UP * .1, q, .19, 0, ((.92, 3), (1.98, 3)), "ware", at=.74 + .006 * i, n=6)
    for k, z in enumerate((.78, 1.84)):                                 # curved bones round the legs
        r = mix(1.18, .74, z / 2.45) + .17
        for i in range(4):
            a0, a1 = math.pi / 4 + i * math.pi / 2 - .16, math.pi / 4 + (i + 1) * math.pi / 2 + .16
            p = [c + vec(math.cos(a) * r * (1 + .10 * math.sin((a - a0) / (a1 - a0) * math.pi)), math.sin(a) * r * (1 + .10 * math.sin((a - a0) / (a1 - a0) * math.pi)), z + .05 * (i % 2)) for a in np.linspace(a0, a1, 5)]
            b.put("bone", tube(p, [.13, .105, .10, .105, .13], 5, "bone", cap="ab", cap_mat="bone"), "ware", .77 + .004 * i + .02 * k)
    open_turned(b, "clay", (x, y, 0), [(1.46, .0), (1.52, .26), (1.70, .42), (2.05, .47), (2.40, .50), (2.52, .66)], 14, "trim", solid=False).at = .785
    v = vec(*VAT, 1.98)
    d = unit(c + UP * 1.98 - v)                                         # the pipe from the vat, with its two iron flanges
    b.put("clay", tube([v + d * (VAT_R - .25), c + UP * 1.98 - d * .9, c + UP * 1.98 - d * .2], [.38, .35, .34], 10, "clay"), "trim", .79)
    for q, r in ((VAT_R + .10, .52), (VAT_R + .58, .47)):
        open_turned(b, "iron", v + d * q, [(-.09, r - .06), (-.07, r), (.07, r), (.09, r - .06)], 10, "trim", axis=d, solid=False).at = .80
    out = [(2.30, .30), (2.42, .62), (2.72, .98), (3.15, 1.20), (3.52, 1.25), (3.60, 1.33)]
    open_turned(b, "iron", (x, y, 0), out, 18, "trim", solid=False).at = .81
    open_turned(b, "paint", (x, y, 0), [(3.60, 1.33), (3.67, 1.36), (3.73, 1.28), (3.70, 1.13), (3.55, 1.08)], 18, "trim", solid=False).at = .82
    open_turned(b, "iron", (x, y, 0), [(3.62, 1.10), (3.10, 1.02), (2.66, .74), (2.44, .0)], 18, "trim", solid=False).at = .815
    # the crank, beyond it
    a = vec(x + .78, y - .15, 2.62)
    b.put("iron", tube([a, a + vec(.62, 0, 0)], [.10, .10], 6, "iron", cap="b", cap_mat="iron") + tube([a + vec(.55, 0, .16), a + vec(.55, 0, -.62)], [.10, .09], 6, "iron", cap="ab", cap_mat="iron")
          + tube([a + vec(.50, 0, -.52), a + vec(.90, 0, -.52)], [.07, .07], 6, "iron"), "ware", .84)
    e = a + vec(.85, 0, -.52)
    b.log(e, e + vec(.36, 0, .02), .15, phase="ware", at=.842, mat="pole", n=8, thin=1.15)


def make(level):
    b = Building("ShamansHut")
    b.smoke, b.smoke_colour = (VAT[0], VAT[1], 4.1), (.16, .26, .07)     # green steam over the brew
    the_hut(b)
    front(b)
    for i, (a, half, z0, z1) in enumerate(WINDOWS):
        window(b, a, (z0 + z1) / 2, half * 2, z1 - z0, .74 + .01 * i)
    the_vat(b)
    the_kettle(b)
    # runs of scaffold: the building at their left hand
    x, y = HUT
    b.scaffolds = [(x - 5.75, y + 3.6, x - 5.75, y - 2.6, 0, (2.3, 4.4), True), (x + 1.4, y + 5.55, x - 4.6, y + 5.55, 0, (2.3, 4.4), False)]
    b.hull((x - 3.7, x + 3.7), (y - 3.4, y + 3.3), (0, 4.4), .8)
    b.hull((x - 3.4, x + 3.4), (y - 3.3, y + 3.3), (4.4, 7.6), 2.5)
    b.hull((VAT[0] - 2.1, VAT[0] + 2.1), (VAT[1] - 2.1, VAT[1] + 2.1), (0, 4.2))
    b.hull((KETTLE[0] - 1.2, KETTLE[0] + 1.3), (KETTLE[1] - 1.2, KETTLE[1] + 1.2), (0, 3.7))
    b.lights = []
    b.stock_of, b.stock_at = "loose bricks", (-1.3, -8.9)                 # clear of the doorway
    return b


def broken(b, g, place, a, top, thick, mat="brick"):
    """A wall broken low: a are the ways it looks, top how high it still stands there; open between the last and the first."""
    faces, long = [], 0.0
    for a0, a1, h0, h1 in zip(a, a[1:], top, top[1:]):
        f = [place(a0, 0), place(a1, 0), place(a1, h1), place(a0, h0)]
        q = [place(a0, 0, -thick), place(a1, 0, -thick), place(a1, h1, -thick), place(a0, h0, -thick)]
        w = float(np.linalg.norm(f[1] - f[0]))
        uv = np.array([(long, 0), (long + w, 0), (long + w, h1), (long, h0)])
        t = float(g.choice([.85, 1.0, 1.1]))
        faces += [*halves(Face(f, uv, None, mat, t)), *halves(Face(q[::-1], uv[::-1], None, mat, .75)),
                  *halves(Face([f[3], f[2], q[2], q[3]], [(long, 0), (long + w, 0), (long + w, thick), (long, thick)], None, mat, 1.25))]
        long += w
    for e, h, turn in ((a[0], top[0], 1), (a[-1], top[-1], -1)):
        f = [place(e, 0), place(e, h), place(e, h, -thick), place(e, 0, -thick)][::turn]
        faces.append(Face(f, [(0, 0), (0, h), (thick, h), (thick, 0)][::turn], None, mat, 1.1))
    b.put(mat, faces, "wall")


def ruin(level):
    """What is left of a destroyed Shaman's Hut: both walls broken low, the straw fallen into the hut, the great horn across it, the brew run dry
    in its vat, the kettle on its side."""
    b, g = Building("ShamansHut"), np.random.default_rng(6880)
    x, y = HUT
    b.heap([hut(math.tau * i / 26, 0, .22 + .10 * math.sin(i * 2.7))[:2] for i in range(26)], .34, .42, rough=.05)
    b.heap([vat(math.tau * i / 16, 0, .16 + .08 * math.sin(i * 2.1))[:2] for i in range(16)], .26, .3, rough=.04)
    a = np.linspace(.42, math.tau - .42, 34)                    # open at the door
    top = np.clip(1.45 + .75 * np.sin(a * 2.2 + 2.2) + .35 * np.sin(a * 6.3) + g.uniform(-.28, .28, len(a)), .4, 2.7)
    top[[0, -1]] = 1.9, 1.1
    broken(b, g, hut, a, top, .55)
    a = np.linspace(.9, math.tau + .35, 24)                     # the vat burst open at its front
    top = np.clip(1.7 + .8 * np.sin(a * 1.4 - 1.2) + .3 * np.sin(a * 5.1) + g.uniform(-.25, .25, len(a)), .4, 2.7)
    broken(b, g, vat, a, top, .45)
    q = np.arange(16) * math.tau / 16                           # what the brew left on its floor, and before it
    q = np.stack([VAT[0] + np.cos(q) * 1.62, VAT[1] + np.sin(q) * 1.62, 0 * q + .42], 1)
    b.put("brew", [Face([vec(*VAT, .42), q[i], q[(i + 1) % 16]], [(.5, .5), *[(.5 + (v[0] - VAT[0]) * .28, abs(v[1] - VAT[1]) * .56) for v in (q[i], q[(i + 1) % 16])]], None, "brew") for i in range(16)], "ware")
    for i in range(9):
        t, d = i * 2.4, 1.3 * math.sqrt((i + .5) / 9)
        r = g.uniform(.12, .26)
        open_turned(b, "slime", (VAT[0] + math.cos(t) * d, VAT[1] + math.sin(t) * d, .40), [(0, r), (r * .45, r * .86), (r * .78, r * .45), (r * .9, 0)], 7, "ware", solid=False)
    q = np.arange(16) * math.tau / 16
    q = np.stack([x + np.cos(q) * 3.0, y + np.sin(q) * 2.8, 0 * q + .40], 1)
    b.put("earth", [Face(q, q[:, :2], None, "earth")], "base")
    k = len(b.pieces)                                           # what was the roof, a flat heap in the hut
    straw_dome(b, (x - .05, y + .1), [(.55, 2.55), (1.25, 2.05), (1.85, 1.30), (2.20, .5)], n=22, ropes=False, seed=4, mat="thatch", tufts=False)
    for p in b.pieces[k:]:
        for f in p.faces:
            f.tint = float(g.choice([.5, .75, 1.0]))
    heap = lambda e, t, out=.05: vec(x - .05 + math.cos(e) * (mix(2.6, .35, t) + out), y + .1 + math.sin(e) * (mix(2.6, .35, t) + out), mix(.6, 2.25, t ** .8) + .12 * math.sin(e * 3 + t * 4))  # noqa: E731
    thatch(b, heap, 2.8, 330, 40, lambda t: .7, lambda e, t: .7 + .35 * math.sin(e * 3 + t * 7))
    for px, py, z, turn, lean, long, r in ((-.4, .8, 1.75, 25, 22, 4.6, .11), (-1.2, -.6, 1.75, 150, 20, 4.2, .11), (.6, -.5, 1.5, 250, 24, 4.0, .11), (-1.4, 1.2, 1.5, 100, 20, 3.8, .11),
                                           (-.9, 2.0, 1.9, 200, 8, 5.0, .17), (1.9, -2.4, 1.1, 300, 21, 3.4, .27), (-3.1, -1.9, 1.3, 215, 26, 3.0, .27)):    # rafters, posts and ends of beams
        t, l = math.radians(turn), math.radians(lean)
        d, c = vec(math.cos(t) * math.cos(l), math.sin(t) * math.cos(l), -math.sin(l)), vec(x + px, y + py, z)
        b.log(c - d * long / 2, c + d * long / 2, r, 0, (), "top", mat="pole" if r < .15 else "log", n=6)
    # the great horn, fallen forward over the broken wall, its ropes and blue cloth still on it
    p, tip, bend = vec(x - .5, y + .9, 2.30), vec(x + 3.0, y - 4.3, .72), vec(.35, .25, .35)
    b.horn(p, tip, .80, bend, 12, 10, "top", None, .02, .62, True, .26)
    way = lambda t: p * (1 - t) ** 2 + ((p + tip) / 2 + bend * 2) * 2 * t * (1 - t) + tip * t ** 2  # noqa: E731
    d = unit(way(.84) - way(.78))
    b.put("rope", b.rope(way(.79), d, .80 * (1 - .74 * .79), 3, .13, 9), "ware")
    c = way(.84)
    cloth(b, c + vec(.1, 0, .22), vec(c[0] + 1.7, c[1] + .9, .12), .85, (.5, -.8), .16, 2, n=8, m=3, loose=False)
    for i, (px, py, r) in enumerate(((-3.55, -4.05, .50), (-2.55, -3.95, .60), (-3.75, -4.75, .52), (-2.85, -4.80, .46), (-2.0, -4.68, .48), (-3.0, -5.42, .52), (-1.95, -5.45, .60), (-1.35, -6.12, .60))):
        flat_stone(b, px, py, r)
    b.horn((-4.75, -4.35, -.15), (-4.12, -4.02, 3.35), .56, (-.14, -.10, 0), 10, 6, "ware", None, .12)     # one still stands at the door
    b.horn((-5.9, -2.1, .30), (-6.6, 1.2, .16), .48, (-.30, 0, .10), 10, 6, "ware", None, .10, .62, True)
    for i, (px, py, turn) in enumerate(((-2.9, -3.35, 12), (-2.2, -3.6, -9), (-3.5, -3.5, 31))):             # planks of the door
        d = vec(math.cos(math.radians(turn + 80)), math.sin(math.radians(turn + 80)), .03)
        c = vec(px, py, .44 + .10 * i)
        b.beam("plank", c - d * 1.3, c + d * 1.3, .42, .10, across=(-d[1], d[0], 0), phase="trim")
    # the kettle on its side, among the stones and legs of its stand
    kx, ky = KETTLE
    d = unit((.62, -.72, .10))
    c = vec(kx - .3, ky - .1, 1.20)
    line = lambda pts: [(h - 3.0, r) for h, r in pts]  # noqa: E731
    open_turned(b, "iron", c, line([(2.30, .30), (2.42, .62), (2.72, .98), (3.15, 1.20), (3.52, 1.25), (3.60, 1.33)]), 18, "trim", axis=d, solid=False)
    open_turned(b, "paint", c, line([(3.60, 1.33), (3.67, 1.36), (3.73, 1.28), (3.70, 1.13), (3.55, 1.08)]), 18, "trim", axis=d, solid=False)
    open_turned(b, "iron", c, line([(3.62, 1.10), (3.10, 1.02), (2.66, .74), (2.44, .0)]), 18, "trim", axis=d, solid=False)
    for i in range(4):
        t = math.pi / 4 + i * math.pi / 2
        flat_stone(b, kx + math.cos(t) * 1.18, ky + math.sin(t) * 1.18, .42, None, .10)
    for px, py, turn, z in ((.6, 1.1, 20, .30), (-1.0, .9, 115, .32), (1.3, -.5, 80, .28)):
        d = vec(math.cos(math.radians(turn)), math.sin(math.radians(turn)), 0)
        b.log(vec(kx + px, ky + py, z) - d * 1.1, vec(kx + px, ky + py, z) + d * 1.1, .19, 0, ((.4, 3),), "ware", n=6)
    for i in range(30):                                         # bricks thrown out
        t = g.uniform(0, math.tau)
        c = hut(t, 0, g.uniform(.5, 1.5)) if i < 20 else vat(t, 0, g.uniform(.4, 1.1))
        if abs(c[0] - x) < 1.5 and c[1] < y - 3:
            continue
        b.stone((c[0], c[1], .10), (g.uniform(.28, .5), g.uniform(.2, .32), .22), "brick", "base", n=5)
    return b
