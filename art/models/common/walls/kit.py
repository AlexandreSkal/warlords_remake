"""The walls and their gates (VB03) as a kit of pieces, in high detail and light (T592).

Metres of the art (2 m a cell; the match shows them half as large), a wall runs along X, front -Y, ground 0.
A Part is one stone course, merlon, log ...: its detail is made with art/concepts/common/solid.py, its light twin is a
few faces that share one picture (light_set.Piece). A mesh is a list of Placed parts: `meshes(kind)`, kind stone or wood,
or bone, the wall of the evil races (T692), whose pieces are in bone.py; elf is stone in the look of the High Elves (T704, elf.py).

stone: post, section, aslant (a section of a line that goes aslant, longer by the root of 2), stub (its end inside a
post), steps (from a walkway up into a post, with the stones that close the end of the section), merlon (the middle one
of a side of a post that has no steps), gate, leaf, brazier.   wood: post, section, aslant, stub, gate, leaf.

Courses of a section begin a little to the left and to the right by turns, so that one section locks into the next.
`start` and `end` of a Placed part are the progress (0 to 1) between which it stands; `core` parts and scaffolding are only
there while the piece is built.
"""
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2] / "concepts" / "common"), str(HERE.parent)]
import light_set  # noqa: E402
import solid  # noqa: E402
from light_solid import rings  # noqa: E402

light_set.CELL = 11.0
STEP, ASLANT = 4.0, 4.0 * math.sqrt(2)
WALK, DEEP, LIP = 4.2, 1.5, .14          # height of the walkway, half its thickness, how far the parapet stands out
TOP, HALF = 5.5, 2.0                     # floor and half width of a post
ROW, TOOTH = .52, .24                    # height of a course, and how far it reaches into the next section
BAND = (.75, 1.15)
BLUE = (.026, .098, .33, 1)
Z = Vector((0, 0, 1))
TRIM = {"crown": "stone", "corner": "cast", "strap": "cast", "stud": "worn", "bowl": "cast", "foot": "stone"}  # materials that the wall of another people changes (elf.py)
STONE = ("stone", "elf")                 # the walls made of these pieces: archers on top, steps, doors


class Part:
    def __init__(self, name, low, soft=False):
        self.name, self.low, self.soft, self.piece, self.objects = name, low, soft, None, []


class Placed:
    def __init__(self, part, matrix=None, start=0.0, end=2.0):
        self.part, self.matrix, self.start, self.end = part, matrix or Matrix(), start, end


PARTS = {}


def part(name, low, make, soft=False):
    """low: [(points of a face)]; make: the detail, run once with shapes of solid.py."""
    if name in PARTS:
        return PARTS[name]
    random.seed(name)
    solid.group(name)
    before = set(bpy.data.objects)
    make()
    p = PARTS[name] = Part(name, low, soft)
    p.objects = [o for o in bpy.data.objects if o not in before]
    verts, faces, at = [], [], {}
    for f in low:
        face = []
        for v in f:
            k = tuple(round(c, 4) for c in v)
            if k not in at:
                at[k] = len(verts)
                verts.append(k)
            face.append(at[k])
        faces.append(tuple(face))
    p.piece = light_set.Piece(name, verts, faces, [(o, o.matrix_world.copy()) for o in p.objects], soft=soft)
    return p


def move(x=0, y=0, z=0, turn=0, lean=0):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(lean), 4, "X")


def low_box(x, y, z, sides="xXyYZ", taper=0):
    """Faces of a box, named by their axis: small letter the low side, capital the high one."""
    (a, b), (c, d), (e, f), t = x, y, z, taper
    lo = [(a, c, e), (b, c, e), (b, d, e), (a, d, e)]
    hi = [(a + t, c + t, f), (b - t, c + t, f), (b - t, d - t, f), (a + t, d - t, f)]
    every = {"y": (lo[0], lo[1], hi[1], hi[0]), "X": (lo[1], lo[2], hi[2], hi[1]), "Y": (lo[2], lo[3], hi[3], hi[2]),
             "x": (lo[3], lo[0], hi[0], hi[3]), "Z": tuple(hi), "z": tuple(reversed(lo))}
    return [every[s] for s in sides]


def low_bar(points, segs=7, caps=(True, True)):
    """points: (place, radius)."""
    rows = []
    for i, (p, r) in enumerate(points):
        a, b = points[max(i - 1, 0)][0], points[min(i + 1, len(points) - 1)][0]
        rows.append((p, Vector(b) - Vector(a), r))
    verts, faces = rings(rows, segs, caps)
    return [tuple(tuple(verts[i]) for i in f) for f in faces]


# ---------------------------------------------------------------- stone
def cut(low, high, wide=(.5, 1.35)):
    """Widths of the stones of one course."""
    at = [low]
    while high - at[-1] > wide[1] * 1.35:
        at.append(at[-1] + random.uniform(*wide))
    return at + [high]


def stone_box(x, y, z, mat="stone", bevel=.045, uneven=.07):
    g = .014
    out = random.uniform(-.05, .035)
    return solid.box(mat, (x[0] + g, x[1] - g), (y[0] + out, y[1]), (z[0] + g, z[1] - g), bevel=bevel, uneven=uneven)


def face(rows, holes=()):
    """Courses of a face that looks to -Y at y=0. rows: (x0, x1, z0, z1); holes: rectangles without stones."""
    for x0, x1, z0, z1 in rows:
        spans = [(x0, x1)]
        for a, b, c, d in holes:
            if z1 > c + .05 and z0 < d - .05:
                spans = [s for u, v in spans for s in ((u, min(v, a)), (max(u, b), v)) if s[1] - s[0] > .06]
        for u, v in spans:
            at = cut(u, v)
            for p, q in zip(at, at[1:]):
                stone_box((p, q), (0, .32), (z0, z1), TRIM["foot"] if z0 < .1 else "stone")
    lo, hi = min(r[2] for r in rows), max(r[3] for r in rows)
    solid.box("rock", (min(r[0] for r in rows), max(r[1] for r in rows)), (.07, .3), (lo, hi), bevel=0, uneven=0)


def courses(width, high, tooth):
    n = round(high / ROW)
    return [(-width / 2 + (tooth if i % 2 else -tooth), width / 2 + (tooth if i % 2 else -tooth), high * i / n, high * (i + 1) / n) for i in range(n)]


def quads(rows):
    return [((a, 0, c), (b, 0, c), (b, 0, d), (a, 0, d)) for a, b, c, d in rows]


def ring_stones(cx, cz, r, out, n=9):
    for i in range(n):
        a, b = math.pi * i / n + .012, math.pi * (i + 1) / n - .012
        ring = [(cx + q * math.cos(t), cz + q * math.sin(t)) for q, t in ((r, a), (out, a), (out, b), (r, b))]
        solid.hexa("stone", [(x, .30, z) for x, z in ring], [(x, -.05, z) for x, z in ring], bevel=.03, uneven=.04)


def shield_outline(w, h):
    return [(-w, h * .42), (-w * .5, h * .47), (0, h * .52), (w * .5, h * .47), (w, h * .42), (w * .96, -.02 * h), (w * .72, -.28 * h), (0, -h * .52), (-w * .72, -.28 * h), (-w * .96, -.02 * h)]


def shield(name, size=1.0):
    w, h = .50 * size, 1.22 * size

    def make():
        out = shield_outline(w, h)
        inner = [(x * .86, z * .86) for x, z in out]
        n = len(out)
        for ring, y0, y1, mat in ((out, .02, -.10, "worn"), (inner, .0, -.13, "iron")):
            verts = [(x, y0, z) for x, z in ring] + [(x, y1, z) for x, z in ring] + [(0, y1 - .05, .02)]
            solid.finish(verts, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n) for i in range(n)], mat, bevel=.012)
        k = size
        anvil = [(-.33, .17), (.20, .17), (.34, .12), (.20, .05), (.10, .02), (.09, -.10), (.22, -.17), (.22, -.23), (-.22, -.23), (-.22, -.17), (-.09, -.10), (-.10, .02), (-.24, .05), (-.24, .11), (-.33, .13)]
        verts = [(x * k, y, z * k + .05) for y in (-.14, -.235) for x, z in anvil]
        m = len(anvil)
        solid.finish(verts, [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)] + [tuple(range(m, 2 * m))], "tar", bevel=.012)
        for x, z in inner[::2]:
            solid.stud("worn", (x * .93, -.13, z * .93), (0, -1, 0), .035)
    out = shield_outline(w, h)
    low = [((x0, -.02, z0), (x1, -.02, z1), (x1, -.12, z1), (x0, -.12, z0)) for (x1, z1), (x0, z0) in zip(out, out[1:] + out[:1])]
    low += [((x0, -.12, z0), (x1, -.12, z1), (0, -.19, .02)) for (x1, z1), (x0, z0) in zip(out, out[1:] + out[:1])]
    return part(name, low, make)


NICHE = (-1.0, 1.0, 1.56, 3.64)


def side(name, width, tooth=TOOTH, niche=True, high=3.96):
    rows = courses(width, high, tooth)

    def make():
        face(rows, [NICHE] if niche else [])
        if niche:
            ring_stones(0, 2.62, .74, 1.0)
            for s in (-1, 1):
                for z0, z1 in ((1.62, 2.1), (2.1, 2.62)):
                    stone_box(sorted((s * .74, s * 1.0)), (-.04, .3), (z0, z1), uneven=.04)
            for s in (-1, 1):
                solid.box("stone", sorted((s * .70, s * 1.0)), (.035, .3), (3.2, 3.64), bevel=.02, uneven=.05)
            solid.box("rock", (-.76, .76), (.20, .3), (1.6, 3.4), bevel=0, uneven=.06)
            stone_box((-1.0, 1.0), (-.09, .3), (1.52, 1.70), uneven=.03)
    return part(name, quads(rows), make)


def lip(name, width, corbels=False, deep=.55, end=0.0):
    """The parapet stones along one side: under, front and top. `end`: at a post it runs round the corner."""
    a, b, y = -width / 2 - end, width / 2 + end, -LIP

    def make():
        at = cut(a, b, (.7, 1.2))
        for p, q in zip(at, at[1:]):
            stone_box((p, q), (y, deep), (0, .34), TRIM["crown"], bevel=.05, uneven=.06)
        if corbels and TRIM["crown"] == "stone":
            n = max(round(width / .8), 2)
            for i in range(n):
                x = a + end + width * (i + .5) / n
                solid.box("rock", (x - .13, x + .13), (y + .03, .2), (-.24, .01), bevel=.03, uneven=.04)
    low = [((a, y, 0), (b, y, 0), (b, y, .34), (a, y, .34)), ((a, y, .34), (b, y, .34), (b, deep, .34), (a, deep, .34)), ((a, .02, -.02 if not corbels else -.22), (b, .02, -.02 if not corbels else -.22), (b, y, 0), (a, y, 0))]
    return part(name, low, make)


def paving(name, width, deep):
    def make():
        n = max(round(deep / .75), 2)
        for i in range(n):
            y0, y1 = -deep / 2 + deep * i / n, -deep / 2 + deep * (i + 1) / n
            at = cut(-width / 2, width / 2, (.6, 1.1))
            for p, q in zip(at, at[1:]):
                solid.box("rock", (p + .015, q - .015), (y0 + .015, y1 - .015), (-.2, random.uniform(-.02, .02)), bevel=.03, uneven=.04)
        solid.box("clod", (-width / 2, width / 2), (-deep / 2, deep / 2), (-.3, -.05), bevel=0, uneven=0)
    a, d = width / 2, deep / 2
    return part(name, [((-a, -d, 0), (a, -d, 0), (a, d, 0), (-a, d, 0))], make)


def merlon(i, size=(1.02, .55, .82)):
    x, y, z = size
    return part(f"merlon-{i}", low_box((-x / 2, x / 2), (-y / 2, y / 2), (0, z), taper=.03),
                lambda: (solid.box(TRIM["crown"], (-x / 2, x / 2), (-y / 2, y / 2), (-.05, z), bevel=.07, uneven=.10), solid.box(TRIM["crown"], (-x / 2 - .02, x / 2 + .02), (-y / 2 - .02, y / 2 + .02), (z * .72, z + .01), bevel=.06, uneven=.06)))


def band(name, width, rivets, mat="team"):
    h, y = BAND[1] - BAND[0], -.09

    def make():
        solid.box(mat, (-width / 2, width / 2), (y, .1), (0, h), bevel=.02, uneven=.03)
        for i in range(rivets):
            solid.stud("cast", (-width / 2 + width * (i + .5) / rivets, y, h / 2), (0, -1, 0), .085)
    a = width / 2
    return part(name, [((-a, y, 0), (a, y, 0), (a, y, h), (-a, y, h)), ((-a, y, h), (a, y, h), (a, .02, h), (-a, .02, h)), ((-a, .02, 0), (a, .02, 0), (a, y, 0), (-a, y, 0))], make)


def core_block(i):
    """A rough stone of the inside, seen while the wall goes up; one unit long, stretched to its place."""
    return part(f"core-{i}", low_box((-.5, .5), (-.5, .5), (0, 1)), lambda: solid.box("rock" if i else "stone", (-.485, .485), (-.485, .485), (.015, .985), bevel=.05, uneven=.06))


def core(x, y, high, start=.02, end=.60, until=.86):
    """Blocks in courses that fill a box, laid one after the other."""
    made, n = [], max(round(high / .62), 1)
    rnd = random.Random(round((x[1] - x[0]) * 100 + high * 7))
    for r in range(n):
        nx, ny = max(round((x[1] - x[0]) / 1.05), 1), max(round((y[1] - y[0]) / 1.0), 1)
        w = (x[1] - x[0]) / nx
        at = [x[0] + w * i for i in range(nx + 1)] if r % 2 or nx == 1 else [x[0]] + [x[0] + w * (i + .5) for i in range(nx)] + [x[1]]  # joints by turns
        nx = len(at) - 1
        for j in range(ny):
            for i in range(nx):
                w, d, h = at[i + 1] - at[i], (y[1] - y[0]) / ny, high / n
                k = (r + (j * nx + i + rnd.random() * 1.5) / (nx * ny + 1.5)) / n
                m = Matrix.Translation((at[i] + w / 2, y[0] + d * (j + .5), h * r)) @ Matrix.Diagonal((w * .985, d * .985, h * .985, 1))
                made.append(Placed(core_block(rnd.randrange(3)), m, start + (end - start) * k, until + .001 * r))
    return made


def pole(name, long, r=.075):
    return part(name, low_bar([((0, 0, 0), r), ((0, 0, long), r * .85)], 5), lambda: solid.tube("oak", [(0, 0, 0), (.02, .01, long / 2), (0, 0, long)], [r, r * .95, r * .85], 14), True)


def scaffold(width, y, high):
    """Two posts, a ledger and a deck on one side of the piece, taken away before the end."""
    made, s = [], -1 if y < 0 else 1
    out = y + s * .95
    for x in (-width / 2 + .35, width / 2 - .35):
        made += [Placed(pole("pole", 5.2), move(x, out, 0), .20, .93)]
        made += [Placed(pole("ledger", 1.25, .06), move(x, y - s * .1, high - .08, 0, 90 if s > 0 else 90) @ Matrix.Rotation(math.pi if s > 0 else 0, 4, "Y"), .24, .91)]
    deck = part("plank", low_box((-.5, .5), (-.15, .15), (0, .07), "xXyYZz"), lambda: solid.box("plank", (-.5, .5), (-.15, .15), (0, .07), bevel=.01, uneven=.02))
    for i in range(3):
        made.append(Placed(deck, move(0, y + s * (.24 + .31 * i), high) @ Matrix.Diagonal((width - .1, 1, 1, 1)), .27 + .01 * i, .90 - .005 * i))
    return made


def shell(items, first=.86, last=.99):
    """The faces of the finished piece take the place of its core from below."""
    zs = [i.matrix.translation.z for i in items]
    lo, hi = min(zs), max(max(zs), min(zs) + .01)
    for i in items:
        if i.start == 0.0:
            i.start = first + (last - first) * (i.matrix.translation.z - lo) / (hi - lo) * .9
    return items


def section(width=STEP, tag=""):
    n = 2 if width == STEP else 3
    s = side(f"side{tag}", width)
    made = []
    for turn in (0, 180):
        k = move(turn=turn)
        made += [Placed(s, k @ move(0, -DEEP)), Placed(band(f"band{tag}", width, n * 2), k @ move(0, -DEEP, BAND[0])),
                 Placed(shield("shield"), k @ move(0, -DEEP + .12, 2.66)), Placed(lip(f"lip{tag}", width), k @ move(0, -DEEP, 3.92))]
        for i in range(n):
            made.append(Placed(merlon((i + turn // 180) % 3), k @ move(-width / 2 + width * (i + .5) / n, -DEEP + .17, 4.24)))
    made.append(Placed(paving(f"paving{tag}", width, 2.1), move(z=WALK + .05)))
    site = core((-width / 2, width / 2), (-DEEP + .08, DEEP - .08), 3.95) + scaffold(width, -DEEP, 2.5)
    return shell(made), site


def stub():
    """Half a section from the middle of a post (x = 0) out to where the aslant section begins."""
    long = ASLANT / 2
    n = round(3.96 / ROW)
    rows = [(0, long + (TOOTH if i % 2 == 0 else -TOOTH) * -1, 3.96 * i / n, 3.96 * (i + 1) / n) for i in range(n)]
    s = part("stub-side", quads(rows), lambda: face(rows))
    # Seen from behind the courses lock the other way round.
    rows2 = [(-(long + (TOOTH if i % 2 else -TOOTH) * -1), 0, r[2], r[3]) for i, r in enumerate(rows)]
    back = part("stub-back", quads(rows2), lambda: face(rows2))
    made = [Placed(s, move(0, -DEEP)), Placed(back, move(turn=180) @ move(0, -DEEP))]
    for turn, sign in ((0, 1), (180, -1)):
        k = move(turn=turn)
        made += [Placed(band("band-stub", long, 3), k @ move(sign * long / 2, -DEEP, BAND[0])), Placed(lip("lip-stub", long), k @ move(sign * long / 2, -DEEP, 3.92)),
                 Placed(merlon(1), k @ move(sign * (long - ASLANT / 6), -DEEP + .17, 4.24))]
    made.append(Placed(paving("paving-stub", long, 2.1), move(long / 2, 0, WALK + .05)))
    return shell(made), []


def steps():
    """At the end of a section that begins at x = 2: three steps, and stones behind its teeth."""
    made = []
    for i in range(3):
        a, z = 2.0 + .46 * (2 - i), .43 * (i + 1)
        step = part(f"step-{i}", low_box((a - 2.0, a + .46 - 2.0), (-1.0, 1.0), (0, z), "XyYZ"), lambda: [stone_box((0, a + .46 - 2.0), (y - .33, y + .33), (h, h + .43), uneven=.04) for y in (-.667, 0, .667) for h in [.43 * j for j in range(i + 1)]])
        made.append(Placed(step, move(2.0, 0, WALK)))
    fill = part("fill", low_box((0, .3), (-DEEP + .035, DEEP - .035), (0, WALK - .02), "yYZ"), lambda: [stone_box((0, .32), (-DEEP + .035, DEEP - .035), (i * .6, (i + 1) * .6), uneven=.03) for i in range(7)])
    made.append(Placed(fill, move(2.0)))
    return shell(made), []


DOOR = (-.75, .75, 0, 2.95)


def post_side(door):
    rows = [(-HALF, HALF, 5.2 * i / 10, 5.2 * (i + 1) / 10) for i in range(10)]

    def make():
        face(rows, [(-1.02, 1.02, 0, 3.3)] if door else [])
        if door:
            for s in (-1, 1):
                for i in range(5):
                    w = (.27, .18)[i % 2]
                    stone_box(sorted((s * .75, s * (.75 + w))), (-.05, .3), (.59 * i, .59 * (i + 1)), uneven=.03)
                    solid.box("stone", sorted((s * (.75 + w), s * 1.02)), (.0, .3), (.59 * i, .59 * (i + 1)), bevel=.02, uneven=.03)
            oak_door(-.75, .75, .02, 2.95, 5)
    return part("post-door" if door else "post-side", quads(rows), make)


def oak_door(a, b, y, high, planks, straps=(.45, 1.45, 2.45), wood_="oak"):
    for i in range(planks):
        x0, x1 = a + (b - a) * i / planks, a + (b - a) * (i + 1) / planks
        solid.box(wood_, (x0 + .012, x1 - .012), (y + random.uniform(-.012, .012), y + .16), (.03, high), grain=(0, 0, 1), bevel=.02, uneven=.03)
    for z in straps:
        solid.box(TRIM["strap"], (a + .03, b - .03), (y - .05, y + .05), (z - .085, z + .085), bevel=.015, uneven=.015)
        for i in range(planks):
            solid.stud(TRIM["stud"], (a + (b - a) * (i + .5) / planks, y - .05, z), (0, -1, 0), .045)


def corner_iron():
    w, o, h = .34, .06, 5.1
    low = [((-o, -o, 0), (w, -o, 0), (w, -o, h), (-o, -o, h)), ((-o, w, 0), (-o, -o, 0), (-o, -o, h), (-o, w, h)), ((w, -o, 0), (w, .02, 0), (w, .02, h), (w, -o, h)), ((-o, w, h), (.02, w, h), (.02, w, 0), (-o, w, 0))]

    def make():
        solid.box(TRIM["corner"], (-o, w), (-o, .03), (0, h), bevel=.02, uneven=.02)
        solid.box(TRIM["corner"], (-o, .03), (-o, w), (0, h), bevel=.02, uneven=.02)
        for i in range(9):
            for at, n in (((.17, -o), (0, -1, 0)), ((-o, .17), (-1, 0, 0))):
                solid.stud(TRIM["stud"], (*at, .35 + i * .55), n, .055)
    return part("corner-iron", low, make)


def under_lip():
    """What hangs under the edge of a block: nothing here, golden balls on the wall of the High Elves."""
    return []


def post():
    made = []
    for q in range(4):
        k = move(turn=90 * q)
        door = q % 2 == 0
        made += [Placed(post_side(door), k @ move(0, -HALF)), Placed(corner_iron(), k @ move(-HALF, -HALF)),
                 Placed(lip("lip-post", 2 * HALF, True, .75, LIP), k @ move(0, -HALF, 5.18 if door else 5.168)), Placed(part("merlon-corner", low_box((-.44, .44), (-.44, .44), (0, .88), taper=.03), lambda: (solid.box(TRIM["crown"], (-.44, .44), (-.44, .44), (-.05, .88), bevel=.07, uneven=.10), solid.box(TRIM["crown"], (-.46, .46), (-.46, .46), (.64, .89), bevel=.06, uneven=.06))), k @ move(-HALF + .33, -HALF + .33, 5.51))]
        if door:
            for s in (-1, 1):
                made.append(Placed(band("band-door", .72, 1), k @ move(s * 1.36, -HALF, BAND[0])))
            made.append(Placed(part("lintel", low_box((-1.15, 1.15), (-.14, .02), (0, .36), "xXyZz"), lambda: stone_box((-1.15, 1.15), (-.14, .2), (0, .36), uneven=.05)), k @ move(0, -HALF, 2.95)))
        else:
            made.append(Placed(band("band-post", 2 * HALF - .5, 3), k @ move(0, -HALF, BAND[0])))
    made += under_lip()
    made.append(Placed(paving("paving-post", 3.0, 3.0), move(z=TOP)))
    site = core((-HALF + .08, HALF - .08), (-HALF + .08, HALF - .08), 5.2) + scaffold(4.0, -HALF, 3.2)
    return shell(made), site


def post_merlon():
    return shell([Placed(merlon(2), move(0, -HALF + .16, 5.51))]), []


OPEN, UNDER, OVER = 3.4, 4.8, 6.0  # half the opening of the gate, its height, its floor


def gate():
    made = []
    rows = [(-4, 4, UNDER + 1.04 * i / 2, UNDER + 1.04 * (i + 1) / 2) for i in range(2)]
    front = part("gate-front", quads(rows), lambda: face(rows))
    under = part("gate-under", [((-OPEN, 1.5, 0), (OPEN, 1.5, 0), (OPEN, -1.5, 0), (-OPEN, -1.5, 0))], lambda: [solid.box("oak", (-OPEN, OPEN), (-1.5 + .5 * i + .02, -1 + .5 * i - .02), (0, .3), bevel=.03) for i in range(6)])
    jr = [(-.3, .3, UNDER * i / 9, UNDER * (i + 1) / 9) for i in range(9)]
    jamb = part("jamb", quads(jr), lambda: face(jr))
    ir = [(-1.5, 1.5, UNDER * i / 9, UNDER * (i + 1) / 9) for i in range(9)]
    inside = part("jamb-inside", quads(ir), lambda: face(ir))
    made.append(Placed(under, move(z=UNDER)))
    for turn in (0, 180):
        k = move(turn=turn)
        made += [Placed(front, k @ move(0, -DEEP)), Placed(lip("lip-gate", 8.0, True), k @ move(0, -DEEP, 5.80)), Placed(shield("shield-gate", 1.35), k @ move(0, -DEEP - .10, 5.55))]
        made += [Placed(merlon((i + turn // 90) % 3), k @ move(-3 + 2 * i, -DEEP + .17, 6.13)) for i in range(4)]
        made += [Placed(jamb, k @ move(s * 3.7, -DEEP)) for s in (-1, 1)]
        made.append(Placed(inside, move(-OPEN if turn else OPEN) @ move(turn=90 if turn else -90)))
    er = [(-1.5, 1.5, 5.4 + .36 * i, 5.4 + .36 * (i + 1)) for i in range(2)]
    end = part("gate-end", quads(er), lambda: face(er))  # seen over the floor of the block beside it
    made += [Placed(end, move(s * 4.0) @ move(turn=90 * s)) for s in (-1, 1)]
    made.append(Placed(paving("paving-gate", 8.0, 2.1), move(z=OVER + .06)))
    site = []
    for s in (-1, 1):
        site += core(tuple(sorted((s * 3.45, s * 3.98))), (-DEEP + .08, DEEP - .08), UNDER, .02, .45)
    top = core((-3.98, 3.98), (-DEEP + .08, DEEP - .08), 1.1, .55, .80)
    for t in top:
        t.matrix = Matrix.Translation((0, 0, UNDER + .02)) @ t.matrix
    # The frame that carries the lintel until it is closed.
    beam = part("beam", low_box((-.5, .5), (-.14, .14), (0, .28), "xXyYZz"), lambda: solid.box("oak", (-.5, .5), (-.14, .14), (0, .28), bevel=.02, uneven=.02))
    for y in (-.9, .9):
        site.append(Placed(beam, move(0, y, UNDER - .3) @ Matrix.Diagonal((6.7, 1, 1, 1)), .47, .93))
        site += [Placed(pole("prop", 4.5, .12), move(x, y), .45, .94) for x in (-2.2, 0, 2.2)]
    return shell(made), site + top


def leaf():
    """The left leaf, its hinge at the origin, closed along +X; the right one is the same, turned round."""
    w, h, t = OPEN - .02, UNDER - .08, .14
    straps = (.8, 2.3, 3.9)

    def make():
        oak_door(.02, w, -t, h, 8, straps)
        solid.box(TRIM["strap"], (w - .10, w), (-t - .03, 0), (.05, h), bevel=.015)
        solid.box(TRIM["strap"], (0, .12), (-t - .03, 0), (.05, h), bevel=.015)
    f = part("leaf", [((0, -t, .03), (w, -t, .03), (w, -t, h), (0, -t, h))], make)
    edge = part("leaf-edge", low_box((0, w), (-t, t), (.03, h), "XZ"), lambda: solid.box("oak", (0, w), (-t, t), (.03, h), bevel=.01))
    back = part("leaf-back", [((-w, -t, .03), (0, -t, .03), (0, -t, h), (-w, -t, h))], lambda: (oak_door(-w, -.02, -t, h, 8, straps)))
    return shell([Placed(f), Placed(back, move(turn=180)), Placed(edge)], .94, .96), []


def brazier():
    def bowl():
        solid.lathe(TRIM["bowl"], (0, 0, 0), Z, [(0, .06), (.02, .32), (.10, .36), (.16, .12), (.45, .10), (.55, .34), (.62, .56), (.70, .60)], 24)
        solid.tube(TRIM["bowl"], [(.62 * math.cos(a / 24 * 2 * math.pi), .62 * math.sin(a / 24 * 2 * math.pi), 1.02) for a in range(25)], .045, 8)
        for i in range(8):
            a = i / 8 * 2 * math.pi
            solid.tube(TRIM["bowl"], [(.55 * math.cos(a), .55 * math.sin(a), .6), (.63 * math.cos(a), .63 * math.sin(a), 1.02)], .035, 8)
        solid.lumps("clod", [((random.uniform(-.35, .35), random.uniform(-.35, .35), .78 + random.uniform(0, .12)), .17) for _ in range(16)])
    low = low_bar([((0, 0, 0), .34), ((0, 0, .12), .3), ((0, 0, .2), .11), ((0, 0, .45), .11), ((0, 0, .66), .58), ((0, 0, 1.05), .66)], 8, (False, False))
    k = [(.62 * math.cos(i / 8 * 2 * math.pi), .62 * math.sin(i / 8 * 2 * math.pi), .92) for i in range(8)]
    return shell([Placed(part("brazier", low + [tuple(k)], bowl, True), move(z=TOP))]), []


# ---------------------------------------------------------------- wood
LOG = .23


def log(name, long, mat="log", r=LOG, segs=7):
    def make():
        n, off = 9, [random.uniform(0, 6) for _ in range(3)]
        pts = [(-long / 2 + long * i / (n - 1), .02 * math.sin(i * 1.3 + off[0]), .02 * math.sin(i * 1.7 + off[1])) for i in range(n)]
        solid.tube(mat, pts, [r * (1 + .05 * math.sin(i * 2.1 + off[2])) for i in range(n)], 28)
        for s in (-1, 1):
            solid.tube("cutwood", [(s * (long / 2 - .02), 0, 0), (s * (long / 2 + .012), 0, 0)], [r * .93, r * .88], 28)
        for _ in range(int(long * 1.2)):  # knots
            a, x = random.uniform(0, 6.28), random.uniform(-long / 2 + .3, long / 2 - .3)
            solid.stud(mat, (x, r * .97 * math.cos(a), r * .97 * math.sin(a)), (0, math.cos(a), math.sin(a)), .06, .3)
    return part(name, low_bar([((-long / 2, 0, 0), r), ((long / 2, 0, 0), r)], segs), make, True)


def stake(i, long=1.9, r=.19):
    long += (0, .16, -.12, .08)[i]

    def make():
        tip = long - .62
        solid.tube("log", [(0, 0, 0), (.015, 0, tip / 2), (0, .01, tip)], [r, r * 1.03, r * .97], 20)
        solid.tube("fresh", [(0, .01, tip - .02), (.01, 0, tip + .3), (0, 0, long)], [r * .98, r * .60, .015], 9, smooth=False)
    return part(f"stake-{i}", low_bar([((0, 0, 0), r), ((0, 0, long - .62), r), ((0, 0, long), .015)], 6, (False, False)), make, True)


def upright(name="upright", long=3.55):
    return part(name, low_bar([((0, 0, 0), .2), ((0, 0, long), .19)], 7, (False, True)), lambda: (solid.tube("log", [(0, 0, 0), (.02, 0, long * .5), (0, 0, long - .01)], [.2, .205, .19], 24), solid.tube("cutwood", [(0, 0, long - .03), (0, 0, long + .01)], [.18, .17], 24)), True)


def lashing():
    def make():
        for i in range(4):
            a = .30 + .012 * i
            solid.tube("rope", [(a * math.cos(t / 20 * 2 * math.pi) * .85, a * 1.45 * math.sin(t / 20 * 2 * math.pi), -.12 + .08 * i) for t in range(21)], .045, 8)
    ring = [(.29 * math.cos(i / 8 * 2 * math.pi), .48 * math.sin(i / 8 * 2 * math.pi)) for i in range(8)]
    low = [((*ring[i], -.17), (*ring[(i + 1) % 8], -.17), (*ring[(i + 1) % 8], .17), (*ring[i], .17)) for i in range(8)]
    return part("lashing", low, make, True)


def log_wall(width, tag, ends=True, x0=0.0):
    """Lying logs in two rows with stakes between, held by pairs of uprights at both ends."""
    made, n = [], 7
    logs = [log(f"log{tag}-{i}", width) for i in range(3)] + [log(f"log{tag}-blue", width, "team")]
    for i in range(n):
        for s in (-1, 1):
            made.append(Placed(logs[3] if i == 1 else logs[(i + (s > 0)) % 3], move(x0, s * .27, LOG + i * .435, 180 if s > 0 else 0), .10 + .45 * i / n + (.03 if s > 0 else 0)))
    count = round(width / .44)
    for i in range(count):
        made.append(Placed(stake((i * 3 + i // 4) % 4), move(x0 - width / 2 + width * (i + .5) / count, .05 * (-1) ** i, 2.45, 40 * i), .60 + .25 * i / count))
    for x in ((width / 2,) if ends is True else ends):  # the next section or a post has the other end
        for s in (-1, 1):
            made.append(Placed(upright(), move(x0 + x, s * .62), .03 + (.03 if x > 0 else 0)))
        made.append(Placed(lashing(), move(x0 + x, 0, 3.18), .90))
    return made


def shingles(name, corners, rows=7):
    """A slope of old shingles: corners from the eaves to the ridge, seen from above in order."""
    a, b, c, d = (Vector(p) for p in corners)

    def make():
        normal = (b - a).cross(d - a).normalized()
        for i in range(rows):
            lo0, lo1, hi0, hi1 = a.lerp(d, i / rows), b.lerp(c, i / rows), a.lerp(d, min((i + 1.5) / rows, 1)), b.lerp(c, min((i + 1.5) / rows, 1))
            n = max(round((lo1 - lo0).length / .30), 1)
            for j in range(-1, n):
                p, q = (max((j + e + .5 * (i % 2)) / n, 0) for e in (.05, .95))
                p, q = min(p, 1), min(q, 1)
                if q - p < .15 / n:
                    continue
                low = [lo0.lerp(lo1, p), lo0.lerp(lo1, q), hi0.lerp(hi1, q), hi0.lerp(hi1, p)]
                k = random.uniform(.05, .10)
                low = [low[0] + (low[0] - low[3]) * random.uniform(-.12, .05), low[1] + (low[1] - low[2]) * random.uniform(-.12, .05), low[2], low[3]]
                solid.hexa("shingle", [low[0], low[1], low[2] - normal * .06, low[3] - normal * .06], [low[0] + normal * k, low[1] + normal * k, low[2] - normal * .02, low[3] - normal * .02], grain=tuple((d - a).normalized()), bevel=.012, uneven=.02)
        solid.finish([a - normal * .05, b - normal * .05, c - normal * .05, d - normal * .05], [(0, 1, 2, 3)], "tar", uvs=[(0, 0)] * 4)
    up = (b - a).cross(d - a).normalized() * .05
    pts = [tuple(p + up) for p in (a, b, c, d)]
    if (c - d).length < .1:
        pts = pts[:3]
    return part(name, [tuple(pts)], make)


def wood_section(width=STEP, tag=""):
    return log_wall(width, tag), []


def wood_stub():
    long = ASLANT / 2
    return log_wall(long, "-stub", (), long / 2), []


def wood_post():
    made, n, long = [], 10, 4.5
    logs = [log(f"cabin-{i}", long) for i in range(3)] + [log("cabin-blue", long, "team")]
    for i in range(n):
        for s in (-1, 1):
            z = LOG + i * .43
            pick = logs[3] if i == 1 else logs[(i + (s > 0)) % 3]
            made.append(Placed(pick, move(0, s * 1.72, z, 180 if s > 0 else 0), .06 + .5 * i / n))
            made.append(Placed(logs[3] if i == 1 else logs[(i + 1 + (s > 0)) % 3], move(s * 1.72, 0, z + .215, 90 * s), .08 + .5 * i / n))
    eaves, apex = 1.72, 6.35
    roof = shingles("roof", [(-eaves, -eaves, 0), (eaves, -eaves, 0), (.03, -.03, 1.62), (-.03, -.03, 1.62)])
    hip = part("hip", low_bar([((0, 0, 0), .10), ((0, 0, 2.95), .09)], 5, (False, False)), lambda: solid.tube("log", [(0, 0, 0), (0, 0, 2.95)], [.1, .09], 16), True)
    for q in range(4):
        k = move(turn=90 * q)
        made.append(Placed(roof, k @ move(z=4.78), .70 + .03 * q))
        d = Vector((eaves, eaves, 1.62)).normalized()
        made.append(Placed(hip, k @ Matrix.Translation((-eaves, -eaves, 4.84)) @ Z.rotation_difference(d).to_matrix().to_4x4(), .84))
        for i in range(6):
            made.append(Placed(stake((i + q) % 4, 1.9), k @ move(-1.98 + 3.96 * i / 6, -1.98, 4.15, 50 * i), .86 + .015 * i))
        made.append(Placed(log("rail", 4.3, r=.13, segs=6), k @ move(0, -2.02, 4.62), .85))
    knob = part("knob", low_bar([((0, 0, 0), .2), ((0, 0, .22), .2)], 7, (False, True)), lambda: (solid.tube("log", [(0, 0, 0), (0, 0, .2)], .2, 24), solid.tube("cutwood", [(0, 0, .19), (0, 0, .23)], [.18, .17], 24)), True)
    made.append(Placed(knob, move(z=apex), .92))
    return made, []


WIDE, TALL = 3.72, 4.6


def wood_gate():
    made = []
    for x in (-3.86, 3.86):
        for y in (-.32, .32):
            made.append(Placed(upright("jambpost", 5.0), move(x, y), .10))
    beam = log("gatebeam", 8.0, r=.2)
    for y in (-.32, .32):
        made.append(Placed(beam, move(0, y, 5.0, 0 if y < 0 else 180), .40))
    slope = shingles("gateroof", [(-4, -.95, 0), (4, -.95, 0), (4, 0, .62), (-4, 0, .62)], 3)
    for turn in (0, 180):
        made.append(Placed(slope, move(turn=turn) @ move(z=5.12), .62))
    made.append(Placed(log("ridge", 8.1, r=.11, segs=6), move(z=5.78), .80))
    return made, []


def wood_leaf():
    w, h, t = WIDE - .02, TALL, .11

    def make(x0, x1):
        n = 9
        for i in range(n):
            a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
            solid.box("oak", (a + .012, b - .012), (-t + random.uniform(-.012, .012), 0), (.06, h + random.uniform(-.05, .02)), grain=(0, 0, 1), bevel=.02, uneven=.03)
            solid.box("team", (a + .014, b - .014), (-t - .022, -.02), (.10, 1.35 + random.uniform(-.25, .25)), grain=(0, 0, 1), bevel=.01, uneven=.02)
        for z in (.45, h - .4):
            solid.box("log", (x0 + .02, x1 - .02), (-t - .09, 0), (z - .13, z + .13), bevel=.02, uneven=.02)
        for p, q in (((x0 + .15, .6), (x1 - .15, h - .55)), ((x0 + .15, h - .55), (x1 - .15, .6))):
            solid.beam("log", (p[0], -t - .05, p[1]), (q[0], -t - .05, q[1]), .22, .09, across=(0, 0, 1))
        for x in (x0 + .12, x1 - .12, (x0 + x1) / 2):
            for z in (.45, h - .4):
                solid.stud("cast", (x, -t - .09, z), (0, -1, 0), .05)
    f = part("wood-leaf", [((0, -t, .06), (w, -t, .06), (w, -t, h), (0, -t, h))], lambda: make(.02, w))
    back = part("wood-leaf-back", [((-w, -t, .06), (0, -t, .06), (0, -t, h), (-w, -t, h))], lambda: make(-w, -.02))
    edge = part("wood-leaf-edge", low_box((0, w), (-t, t), (.06, h), "XZ"), lambda: solid.box("oak", (0, w), (-t, t), (.06, h), bevel=.01))
    return [Placed(f, None, .90), Placed(back, move(turn=180), .90), Placed(edge, None, .90)], []


def materials(textures, kind="stone"):
    solid.materials(textures, BLUE)
    solid.M.update({
        "log": solid.wood("log", (.060, .036, .021, 1), (.255, .155, .088, 1), (.38, .26, .16, 1), .5, .5),
        "cutwood": solid.wood("cutwood", (.16, .095, .05, 1), (.42, .28, .16, 1), (.5, .36, .22, 1), 1.2, .1),
        "shingle": solid.wood("shingle", (.050, .043, .036, 1), (.20, .175, .145, 1), (.33, .29, .24, 1), .6, 0),
        "stone": solid.stone("stone", (.110, .092, .070, 1), (.335, .288, .222, 1), 1.6),
        "rock": solid.stone("rock", (.075, .063, .050, 1), (.215, .185, .148, 1), 1.6),
    })
    if kind == "bone":
        import bone
        bone.materials()
    if kind == "elf":
        import elf
        elf.dress()


def meshes(kind):
    """{name: (finished parts, parts of the building site only)}"""
    if kind == "bone":
        import bone
        return bone.meshes()
    if kind in STONE:
        return {"Post": post(), "Section": section(), "Aslant": section(ASLANT, "-aslant"), "Stub": stub(), "Steps": steps(), "Merlon": post_merlon(),
                "Gate": gate(), "Leaf": leaf(), "Brazier": brazier()}
    return {"Post": wood_post(), "Section": wood_section(), "Aslant": wood_section(ASLANT, "-aslant"), "Stub": wood_stub(), "Gate": wood_gate(), "Leaf": wood_leaf()}


def scene(kind, closed=True, gate_line=True):
    """What stands where in one line with a gate, as in the concept: [(mesh, matrix)], art metres."""
    made = []
    for s in (-1, 1):
        made += [("Post", move(s * 6)), ("Section", move(s * 10)), ("Section", move(s * 14)), ("Post", move(s * 18))]
        if kind in STONE:
            made += [("Brazier", move(s * 6)), ("Steps", move(s * 6, turn=0 if s > 0 else 180)), ("Steps", move(s * 18, turn=180 if s > 0 else 0))]
            made += [("Merlon", move(s * 18, turn=q)) for q in (0, 180)] + [("Merlon", move(s * 6, turn=q)) for q in (0, 180)] + [("Merlon", move(s * 18, turn=90 * s))]
    made.append(("Gate", move()))
    w = WIDE if kind == "wood" else OPEN
    swing = 0 if closed else 82
    made += [("Leaf", move(-w, .35, turn=swing)), ("Leaf", move(w, .35, turn=180 - swing))]
    return made


def sheet(turn=0):
    """The three figures of a sheet of the bone wall: a block, a section, both joined; each turned on its own place, side by side."""
    k = math.radians(turn)
    side = Vector((math.cos(k), math.sin(k), 0))        # to the right in the picture
    return [(m, Matrix.Translation(side * x) @ move(at)) for x, m, at in ((-7.6, "Post", 0), (-.6, "Free", 0), (6.8, "Post", -2.0), (6.8, "FreeOne", 2.0))]


def sides():
    """Straight on, as the approved sides: block, wall, end of the wall, block from its side. The last two are turned to the eye."""
    return [("Post", move(-10.2)), ("Free", move(-3.2)), ("Free", move(3.4, turn=-90)), ("Post", move(10.2, turn=90))]


def yard(gate=False):
    """A bent wall as on the in-game picture of the approved concept of the bone wall; a block turns with its wall, as in the match."""
    if gate:
        w = OPEN
        return [("Post", move(-14)), ("Section", move(-10)), ("Post", move(-6)), ("Gate", move()), ("Leaf", move(-w, .35, turn=62)), ("Leaf", move(w, .35, turn=118)), ("Post", move(6)), ("Section", move(6, 4, turn=90)), ("Section", move(6, 8, turn=90)), ("Post", move(6, 12, turn=90))]
    made = [("Post", move(-10)), ("Post", move(6)), ("Post", move(6, 12, turn=90))]
    return made + [("Section", move(x)) for x in (-6, -2, 2)] + [("Section", move(6, y, turn=90)) for y in (4, 8)]
