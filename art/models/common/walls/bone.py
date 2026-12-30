"""The wall of the evil races (BWE0, `orcs/bone-walls`, T692) as pieces of the same kit as the stone and the wooden one.

Red-brown earth and bones pressed into straight walls: sunken panels with a big skull between leg bones, a cornice of bones, a bed of small
skulls between two rows of horns, one worn blue band round the foot. Same grid, same places and the same names of the pieces as kit.py.
No steps, merlons and braziers: every block is whole on all its sides. The skulls come from make_wall_skull.py, their files stay in the
media folder (SKULLS).
"""
import math
import random
from pathlib import Path

import bpy
import kit
import numpy as np
from kit import ASLANT, OPEN, STEP, UNDER, Matrix, Placed, Vector, low_bar, low_box, move, part, pole, solid
from mathutils import noise

SKULLS = Path.home() / "Projects/warlords-media/art/orcs/bone-walls/work/skull"
LIGHT = np.load(Path(__file__).resolve().parent / "wall_skull.npz")
HALF, THICK = 2.0, 1.2                  # half the block, half the wall
FOOT, BAND, SUNK = .50, 1.22, .18       # top of the foot and of the blue band; how far a panel lies behind the band
LEDGE = .12
LOW, HIGH = 3.38, 4.02                  # where the cornice of a wall and of a block begins
CORNICE = .50
BED = LOW + CORNICE + LEDGE             # the ledge of a wall: with its skulls it is the 4.2 m on which shooters stand
TOP = HIGH + CORNICE + LEDGE


# ---------------------------------------------------------------- materials
def stain(n):
    return n.add("ShaderNodeAttribute", out=2, attribute_name="stain")


def old_bone(name, pale, tan, dark):
    n = solid.Nodes(name)
    c = n.mix(n.ramp(n.noise(2.6, 6), .36, .62), pale, tan)
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(5, 8), .50, .66), .72), c, dark)
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(24, 3), .64, .72), .7), c, (.045, .026, .015, 1))
    c = n.mix(n.math("MULTIPLY", stain(n), .92), c, dark)
    c = n.mix(n.math("MULTIPLY", n.ramp(n.crease(.10), .35, .95), .8), c, (.03, .017, .010, 1))
    return n.finish(c, .60, 0, n.math("ADD", n.noise(9, 6), n.math("MULTIPLY", n.noise(24, 3), .5)), .45, .02)


def mass():
    n = solid.Nodes("mass")
    fine, broad = n.noise(7, 10), n.noise(1.4, 5)
    c = n.mix(n.ramp(fine, .3, .7), (.036, .012, .008, 1), (.135, .044, .026, 1))
    c = n.mix(n.math("MULTIPLY", n.ramp(broad, .4, .7), .5), c, (.075, .034, .020, 1))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.crease(.12), .3, .9), .6), c, (.016, .008, .005, 1))
    return n.finish(c, .96, 0, n.math("ADD", fine, n.noise(20, 6)), 1, .05)


def worn_blue():
    n = solid.Nodes("wornblue")
    long = n.add("ShaderNodeTexNoise", {"Vector": n.add("ShaderNodeMapping", {"Vector": n.add("ShaderNodeNewGeometry"), "Scale": (1.6, 1.6, 16)}), "Scale": 1.0, "Detail": 5})     # scratches along the wall
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(2.2), .35, .7), .30), (.030, .082, .275, 1), (.018, .045, .150, 1))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(2.6, 10), .55, .64), .85), c, (.075, .040, .024, 1))
    c = n.mix(n.math("MULTIPLY", n.ramp(long, .66, .70), .45), c, (.26, .25, .26, 1))
    c = n.mix(n.math("MULTIPLY", n.edge(.05), .7), c, (.16, .10, .065, 1))
    return n.finish(c, .72, 0, n.noise(8, 6), .4, .02)


def materials():
    dark = (.105, .050, .024, 1)
    solid.M.update({
        "mass": mass(), "wornblue": worn_blue(),
        "bone": old_bone("bone", (.60, .475, .31, 1), (.34, .215, .11, 1), dark),
        "horn": old_bone("horn", (.66, .54, .36, 1), (.37, .235, .12, 1), (.085, .042, .022, 1)),
        "chip": old_bone("chip", (.50, .39, .25, 1), (.30, .19, .10, 1), dark),
        "grey": solid.stone("grey", (.16, .13, .105, 1), (.44, .38, .31, 1), 2.2),
        "ledge": solid.stone("ledge", (.040, .022, .015, 1), (.12, .070, .048, 1), 2.4),
        "oak": solid.wood("rawpole", (.060, .036, .021, 1), (.255, .155, .088, 1), (.38, .26, .16, 1), .5, .3),
    })
    solid.M["packed"] = solid.stone("packed", (.036, .013, .009, 1), (.150, .054, .032, 1), 3.4)


def lump(i):
    """A block of rammed earth with old bones in it, in place of the cut stones of kit.core_block: seen while the wall goes up."""
    def make():
        solid.box("packed" if i else "mass", (-.49, .49), (-.49, .49), (.01, .99), bevel=.13, uneven=.16)
        for y, turn in ((-.47, 0), (.47, 0), (-.47, 90), (.47, 90)):
            o = chips("chip", -.42, .42, .08, .92, y, 14, (.03, .10))
            o.data.transform(Matrix.Rotation(math.radians(turn), 4, "Z"))
        o = chips("chip", -.42, .42, -.42, .42, 0, 12, (.03, .09))
        o.data.transform(Matrix.Translation((0, 0, .95)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    return part(f"core-{i}", low_box((-.5, .5), (-.5, .5), (0, 1)), make)


def earth(x, y, high, start=.06, end=.56, until=.86):
    """The inside: lumps of earth in uneven courses. They run into each other, so that no light falls through the joints."""
    made, n, rnd = [], max(round(high / .62), 1), random.Random(round((x[1] - x[0]) * 100 + high * 7))

    def shares(low, high, wide):
        k = max(round((high - low) / wide), 1)
        at = [low + (high - low) * (i + (rnd.uniform(-.28, .28) if 0 < i < k else 0)) / k for i in range(k + 1)]
        return list(zip(at, at[1:]))
    for r in range(n):
        lumps = [(a, b) for b in shares(*y, 1.0) for a in shares(*x, rnd.uniform(.9, 1.4))]
        for i, ((x0, x1), (y0, y1)) in enumerate(lumps):
            h, k = high / n, (r + (i + rnd.random()) / (len(lumps) + 1)) / n
            m = Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, h * r - .02)) @ Matrix.Rotation(rnd.uniform(-.03, .03), 4, "Z")
            made.append(Placed(lump(rnd.randrange(3)), m @ Matrix.Diagonal((x1 - x0 + .06 + rnd.uniform(0, .04), y1 - y0 + .06 + rnd.uniform(0, .04), h + .05 + rnd.uniform(-.02, .03), 1)), start + (end - start) * k, until + .001 * r))
    return made


def binding():
    """Hemp round a joint of the scaffold."""
    def make():
        for i in range(4):
            solid.rope("rope", [(.115 * math.cos(q / 12 * math.tau), .115 * math.sin(q / 12 * math.tau), -.09 + .06 * i + .02 * math.sin(q / 12 * math.tau)) for q in range(13)], .036)
    return part("binding", low_bar([((0, 0, -.14), .14), ((0, 0, .14), .14)], 6), make, True)


def stage(width, high):
    """The scaffold before a face at y = 0: raw poles on both sides of the deck, bound with hemp at every joint."""
    made, deck = [], part("plank", low_box((-.5, .5), (-.15, .15), (0, .07), "xXyYZz"), lambda: solid.box("plank", (-.5, .5), (-.15, .15), (0, .07), bevel=.01, uneven=.02))
    for x in (-width / 2 + .35, width / 2 - .35):
        made += [Placed(pole("pole", 5.2), move(x, -1.12), .20, .93), Placed(pole("pole-short", 2.5), move(x, -.24) @ Matrix.Diagonal((1, 1, high / 2.5, 1)), .205, .92),
                 Placed(pole("ledger", 1.25, .06), move(x + .12, -.06, high - .10, 0, 90), .24, .91),
                 Placed(binding(), move(x + .03, -1.12, high - .10), .245, .912), Placed(binding(), move(x + .03, -.24, high - .10), .25, .911)]
    for i in range(3):
        made.append(Placed(deck, move(0, -.36 - .31 * i, high) @ Matrix.Diagonal((width - .1, 1, 1, 1)), .27 + .01 * i, .90 - .005 * i))
    return made


# ---------------------------------------------------------------- shapes of the detail
def stained(o, value):
    """`stain` of each point: 1 is dark."""
    o.data.attributes.new("stain", "FLOAT", "POINT").data.foreach_set("value", [value(v.co) for v in o.data.vertices])
    return o


def slab(mat, x0, x1, z0, z1, y=0.0, rough=.05, step=.07):
    """An uneven face that looks to -Y."""
    n, m = max(round((x1 - x0) / step), 1), max(round((z1 - z0) / step), 1)
    seed = Vector((random.uniform(0, 50), random.uniform(0, 50), 0))
    verts = [(x0 + (x1 - x0) * i / n, y - rough * (noise.noise(Vector((i * step * 1.6, 0, j * step * 1.6)) + seed) + .6 * noise.noise(Vector((i * step * 4.5, 3, j * step * 4.5)) + seed)), z0 + (z1 - z0) * j / m)
             for j in range(m + 1) for i in range(n + 1)]
    w = n + 1
    return solid.finish(verts, [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(m) for i in range(n)], mat, uvs=[(v[0], v[2]) for v in verts])


def chips(mat, x0, x1, z0, z1, y, count, size):
    """Bits of bone and stone, half sunk in a face."""
    return solid.lumps(mat, [((random.uniform(x0 + size[0], x1 - size[0]), y + random.uniform(-.01, .03), random.uniform(z0 + size[0], z1 - size[0])), random.uniform(*size)) for _ in range(count)], rough=.45, detail=1)


FILES = {}


def skull_at(kind, matrix):
    """The detailed skull of the media folder: 1 high, chin at 0, face to -Y."""
    if kind not in FILES:
        old = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(SKULLS / f"skull-{kind}.glb"))
        new = [o for o in bpy.data.objects if o not in old]
        o = next(o for o in new if o.type == "MESH")
        me = o.data
        me.transform(o.matrix_world)
        for i, m in enumerate(me.materials):                       # both files bring the same ones
            FILES.setdefault(("m", i), m)
            me.materials[i] = FILES["m", i]
        for q in new:
            bpy.data.objects.remove(q)
        FILES[kind] = me
    me = FILES[kind].copy()
    me.transform(matrix)
    o = bpy.data.objects.new("skull", me)
    bpy.context.scene.collection.objects.link(o)
    return o


def light_skull(kind, matrix):
    v, f = LIGHT[f"{kind}_v"], LIGHT[f"{kind}_f"]
    p = [tuple(matrix @ Vector(q)) for q in v]
    return [tuple(p[i] for i in t) for t in f]


def big_skull(name="skull-big", size=1.55, twin="big"):
    m = Matrix.Translation((0, .08 * size, 0)) @ Matrix.Scale(size, 4)
    return part(name, light_skull(twin, m), lambda: skull_at("big", m), True)


SMALL = .50


def small_skull():
    m = Matrix.Scale(SMALL, 4) @ Matrix.Translation((0, 0, -.55))
    return part("skull-small", light_skull("small", m), lambda: skull_at("small", m), True)


def leg(name, long, r=.15, segs=8, whole=False):
    """A leg bone that stands: a shaft, thicker at its ends, with two cheeks above and two below (knob() of kit/round.py)."""
    def width(k):
        return r * (.86 + .55 * abs(2 * k - 1) ** 4)

    def make():
        ks = [i / 22 for i in range(23)]
        stained(solid.tube("bone", [(.02 * math.sin(k * 5), 0, .10 + (long - .2) * k) for k in ks], [width(k) for k in ks], 22), lambda c: max(0, abs(2 * c.z / long - 1) - .72) * 1.6)
        for end, z in ((-1, .16), (1, long - .16)):
            for s in (-1, 1):
                prof = [(-.17, .02), (-.15, .10), (-.08, .165), (.02, .185), (.10, .15), (.16, .08), (.175, .01)]
                stained(solid.tube("bone", [(s * r * .92, -.01, z + end * h) for h, _ in prof], [q * r / .15 for _, q in prof], 18), lambda c: .25)
    rows = [((0, 0, .0), r * 1.25), ((0, 0, .12), r * 1.85), ((0, 0, .28), r * 1.80), ((0, 0, .46), r * 1.10), ((0, 0, long / 2), r * .88), ((0, 0, long - .46), r * 1.10), ((0, 0, long - .28), r * 1.80), ((0, 0, long - .12), r * 1.85), ((0, 0, long), r * 1.25)]
    low = [f for f in low_bar(rows, segs, (whole, True)) if whole or sum(q[1] for q in f) / len(f) < r * .75]     # what looks into the wall is not seen, but at a free end
    return part(name, [tuple((x, y * .82, z) for x, y, z in f) for f in low], make, True)


def horn(name, high, r, lean, bend, segs=6, k=5, whole=False):
    """An ivory horn on its rope, its root at 0; it leans to -Y and its point comes back up."""
    a, b = Vector((0, 0, -.05)), Vector((0, -lean, high))
    mid = (a + b) / 2 + Vector((0, -bend, -high * .06)) * 2

    def at(t):
        return a * (1 - t) ** 2 + mid * 2 * t * (1 - t) + b * t * t

    def wide(t):
        return max(r * (1 - t) ** .75 * (1 + .05 * math.cos(t * 9)), .008)

    def make():
        ts = [i / 26 for i in range(27)]
        stained(solid.tube("horn", [at(t) for t in ts], [wide(t) for t in ts], 24), lambda c: max(0, 1 - (c.z + .05) / (high * .55)) ** 1.4 * .9)
        for i in range(3):
            z = .06 + .062 * i
            solid.rope("rope", [Vector(at(z / high)) + Vector((math.cos(q / 16 * math.tau) * (r * 1.10 - .012 * i), math.sin(q / 16 * math.tau) * (r * 1.10 - .012 * i), .02 * math.sin(q + i))) for q in range(17)], .040)
    ts = [0, .16] + [.16 + .84 * i / (k - 1) for i in range(1, k)]
    return part(name, low_bar([(at(t), (1.22 * r if i < 2 else wide(t))) for i, t in enumerate(ts)], segs, (whole, False)), make, True)


# ---------------------------------------------------------------- faces of a wall, front at y = 0, x from a to b
def foot(name, a, b, corner=0.0):
    """`corner`: how far it leans in at its two ends, where it meets another one."""
    def make():
        slab("mass", a, b, 0, FOOT, -.02, .06)
        solid.box("mass", (a, b), (-.04, .3), (FOOT - .1, FOOT), bevel=.02, uneven=.02)
        n = max(round((b - a) / .30), 1)
        solid.lumps("grey", [((min(max(a + (b - a) * (i + random.uniform(.2, .8)) / n, a + .12), b - .12), .03, z + random.uniform(-.04, .04)), random.uniform(.10, .17)) for z in (.13, .36) for i in range(n)], rough=.22, detail=2)
        chips("chip", a, b, .02, FOOT, -.03, round((b - a) * 9), (.03, .07))
    return part(name, [((a, -.10, 0), (b, -.10, 0), (b - corner, -.05, FOOT), (a + corner, -.05, FOOT)), ((a + corner, -.05, FOOT), (b - corner, -.05, FOOT), (b - corner, .28, FOOT), (a + corner, .28, FOOT))], make)


def band(name, a, b):
    h = BAND - FOOT

    def make():
        slab("wornblue", a, b, 0, h, 0, .018)
        solid.box("wornblue", (a, b), (.02, .3), (h - .1, h), bevel=.03, uneven=.02)
        chips("mass", a, b, -.04, .05, .02, round((b - a) * 7), (.05, .10))
        chips("mass", a, b, h - .05, h + .04, .03, round((b - a) * 5), (.05, .09))
    return part(name, [((a, 0, 0), (b, 0, 0), (b, 0, h), (a, 0, h)), ((a, 0, h), (b, 0, h), (b, .28, h), (a, .28, h))], make)


def panel(name, a, b, top):
    h = top - BAND

    def make():
        slab("mass", a, b, 0, h, 0, .085, .055)
        chips("chip", a, b, 0, h, .0, round((b - a) * h * 9), (.025, .075))
        chips("mass", a, b, 0, h, .0, round((b - a) * h * 12), (.04, .10))
    return part(name, [((a, 0, 0), (b, 0, 0), (b, 0, h), (a, 0, h))], make)


LOWER = .008                             # one of two tops that cross at a corner, or they flicker
OUT = .08                                # the cornice stands out over the band


def cornice(name, a, b, corner=0.0):
    """Bones pressed together, and the flat dark ledge on them. `corner`: at a block it runs round its corners."""
    h, y = CORNICE, -OUT
    a, b = a - corner, b + corner

    def make():
        slab("mass", a, b, 0, h, y + .03, .05)
        n = max(round((b - a) / .62), 1)
        for i in range(n):
            size, x = random.uniform(.34, .44), a + (b - a) * (i + random.uniform(.35, .65)) / n
            skull_at("small", Matrix.Translation((x, y + .10, h / 2 - size * .54)) @ Matrix.Rotation(random.uniform(-.5, .5), 4, "Y") @ Matrix.Scale(size, 4))
        chips("bone", a, b, 0, h, y + .045, round((b - a) * 16), (.04, .10))
        chips("chip", a, b, 0, h, y + .03, round((b - a) * 34), (.025, .07))
        solid.box("ledge", (a, b), (y - .07, .5), (h, h + LEDGE), bevel=.03, uneven=.035)
    e = y - .07
    low = [((a, y, 0), (b, y, 0), (b, y, h), (a, y, h)), ((a, e, h), (b, e, h), (b, e, h + LEDGE), (a, e, h + LEDGE)), ((a, e, h + LEDGE), (b, e, h + LEDGE), (b, .5, h + LEDGE), (a, .5, h + LEDGE)),
           ((a, SUNK + .05, 0), (b, SUNK + .05, 0), (b, y, 0), (a, y, 0)), ((a, y, h), (b, y, h), (b, e, h), (a, e, h))]
    return part(name, low, make)


def rim(name, a, b):
    """Old bones that lie along the ledge between the horns."""
    def make():
        x = a
        while x < b - .05:
            long = min(random.uniform(.55, .95), b - x)
            n = 9
            stained(solid.tube("chip", [(x + long * i / n, .02 * math.sin(i + x), .11 + .02 * math.sin(i * 1.7)) for i in range(n + 1)], [.13 + .035 * abs(2 * i / n - 1) ** 2 - (.05 if i in (0, n) else 0) for i in range(n + 1)], 16), lambda c: .25)
            x += long
    low = [f for f in low_bar([((a, 0, .11), .15), ((b, 0, .11), .15)], 6, (False, False)) if sum(q[2] for q in f) / 4 > .05]
    return part(name, low, make, True)


def floor(name, a, b, half):
    def make():
        o = slab("mass", a, b, -half, half, 0, .06)
        o.data.transform(Matrix.Rotation(-math.pi / 2, 4, "X"))
        solid.lumps("chip", [((random.uniform(a, b), random.uniform(-half, half), 0), random.uniform(.04, .10)) for _ in range(round((b - a) * half * 30))], rough=.4)
    return part(name, [((a, -half, 0), (b, -half, 0), (b, half, 0), (a, half, 0))], make)


def bed(a, b, half, z, rise, seed, start, end, gap=.44):
    """Small skulls that lie close together and look up and outward; `rise`: how much higher they lie in the middle."""
    made, rnd, s = [], random.Random(seed), small_skull()
    rows, across = max(round(2 * half / (gap * .88)), 1), max(round((b - a) / gap), 1)
    for j in range(rows):
        for i in range(across):
            x = a + (b - a) * (i + .5 + (.25 if j % 2 else -.25) + rnd.uniform(-.22, .22)) / across
            y = -half + 2 * half * (j + .5) / rows + rnd.uniform(-.09, .09)
            x = min(max(x, a + .16), b - .16)
            r = max(abs(2 * (x - (a + b) / 2) / (b - a)) if rise > .2 else 0, abs(y) / half)
            h = z + .17 + rise * (1 - r * r) + rnd.uniform(-.03, .04)
            face = math.degrees(math.atan2(x if rise > .2 else 0, -y)) if abs(y) > .1 else rnd.choice((0, 180))
            m = Matrix.Translation((x, y, h)) @ Matrix.Rotation(math.radians(face + rnd.uniform(-75, 75)), 4, "Z") @ Matrix.Rotation(math.radians(rnd.uniform(-52, -18)), 4, "X") @ Matrix.Rotation(rnd.uniform(-.3, .3), 4, "Y") @ Matrix.Scale(rnd.uniform(.88, 1.12), 4)
            made.append(Placed(s, m, start + (end - start) * rnd.random()))
    return made


def big_horn():
    return horn("horn-big", 1.62, .30, .40, .26, 7, 6)


def mid_horn():
    return horn("horn-mid", .98, .20, .15, .12)


# hours of the work: the foot, the earth behind it, the band, the leg bones on it, the skin, the skulls, the cornice, bed and horns
EARTH, PAINT, LEGS, SKIN, FACES, SHELF, SKULLS_ON, HORNS = (.06, .56), .32, .40, .64, .74, .80, (.84, .90), .91


def section(width=STEP, tag=""):
    n = 2 if width == STEP else 3
    a, b, made = -width / 2, width / 2, []
    for turn in (0, 180):
        k, d = move(turn=turn), .004 * (turn > 0)
        made += [Placed(foot(f"foot{tag}", a, b), k @ move(0, -THICK), .05 + d), Placed(band(f"band{tag}", a, b), k @ move(0, -THICK, FOOT), PAINT + d),
                 Placed(panel(f"panel{tag}", a, b, LOW), k @ move(0, -THICK + SUNK, BAND), SKIN + .03 + d), Placed(cornice(f"cornice{tag}", a, b), k @ move(0, -THICK, LOW), SHELF + d),
                 Placed(rim(f"rim{tag}", a, b), k @ move(0, -THICK + .16, BED), SHELF + .03 + d)]
        for i in range(n + 1):                                      # those at the ends stand beside those of the next piece
            x = a + .24 if i == 0 else b - .24 if i == n else a + width * i / n
            made.append(Placed(leg("leg", LOW - BAND), k @ move(x, -THICK + SUNK - .02, BAND), LEGS + .02 * i + d))
        for i in range(n):
            x = a + width * (i + .5) / n + (.06 if i == 0 else -.06 if i == n - 1 else 0)
            made.append(Placed(big_skull(), k @ move(x, -THICK + SUNK, BAND + .32), FACES + .02 * i + d))
        for i in range(2 * n):
            made.append(Placed(mid_horn(), k @ move(a + width * (i + .5) / (2 * n), -THICK + .16, BED) @ Matrix.Rotation((-1) ** i * .07, 4, "Y") @ Matrix.Scale((1.06, .92)[(i + turn // 180) % 2], 4), HORNS + .05 * i / (2 * n) + d))
        made.append(Placed(cap(), move((b if turn == 0 else a) + (-.01 if turn == 0 else .01), 0, 0, 90 if turn == 0 else -90), .70))
    made.append(Placed(floor(f"floor{tag}", a, b, THICK - .1), move(z=BED + .02), SHELF + .02))
    made += bed(a, b, THICK - .30, BED - .05, .08, 692 + n, *SKULLS_ON)
    return made, earth((a, b), (-THICK + SUNK + .06, THICK - SUNK - .06), LOW + .3, *EARTH) + [Placed(p.part, move(0, -THICK) @ p.matrix, p.start, p.end) for p in stage(width, 2.5)]


def cap():
    """Closes the end of a wall: seen only while they work on the block beside it."""
    a, h = THICK - SUNK, LOW + CORNICE
    return part("cap", [((-a, 0, 0), (a, 0, 0), (a, 0, h), (-a, 0, h))], lambda: (slab("mass", -a, a, 0, h, 0, .06), chips("chip", -a, a, 0, h, 0, 60, (.03, .07))))


def free(both=True):
    """A section that ends in the open, as on the approved sheet; `both` ends, or only the right one. Only for pictures: in the game a block stands
    at every end."""
    a, w, made = THICK - SUNK, STEP / 2, []
    for p in section()[0]:
        name = p.part.name
        if name == "cap" and (both or p.matrix.translation.x > 0):
            continue
        q = {"foot": lambda: foot("foot-free", -w - .10, w + .10, .05), "panel": lambda: panel("panel-free", -w + SUNK, w - SUNK, LOW) if both else p.part, "cornice": lambda: cornice("cornice-free", -w, w, OUT)}.get(name)
        if name in ("leg", "skull-big") and (both or p.matrix.translation.x > 0):  # room for the bone round the corner
            x = p.matrix.translation.x
            if abs(x) > .5:
                q, x = (lambda: leg("leg-free", LOW - BAND, whole=True)) if name == "leg" else None, math.copysign(w - .40 if name == "leg" else .94, x)
            p = Placed(p.part, Matrix.Translation((x - p.matrix.translation.x, 0, 0)) @ p.matrix, p.start, p.end)
        made.append(Placed(q() if q else p.part, p.matrix, p.start, p.end))
    for s in (1, -1) if both else (1,):
        k = move(s * w, 0, 0, 90 * s)
        made += [Placed(foot("foot-end", -THICK - .10, THICK + .10, .05), k @ move(z=-LOWER), .05), Placed(band("band-end", -THICK, THICK), k @ move(z=FOOT - LOWER), PAINT), Placed(panel("panel-end", -a, a, LOW), k @ move(0, SUNK, BAND), SKIN + .03),
                 Placed(cornice("cornice-end", -THICK, THICK, OUT), k @ move(z=LOW - .003), SHELF), Placed(rim("rim-end", -.8, .8), k @ move(0, .18, BED), SHELF + .03), Placed(big_skull(), k @ move(0, SUNK, BAND + .32), FACES)]
        for t in (-1, 1):
            made += [Placed(leg("leg-free", LOW - BAND, whole=True), k @ move(t * (a - .34), SUNK - .02, BAND), LEGS), Placed(big_horn(), k @ move(t * (THICK - .16), .2, BED, 45 * t) @ Matrix.Scale(.9, 4), HORNS)]
    inner = -w + SUNK + .06 if both else -w
    return made, earth((inner, w - SUNK - .06), (-a + .06, a - .06), LOW + .3, *EARTH) + [Placed(p.part, move(0, -THICK) @ p.matrix, p.start, p.end) for p in stage(STEP, 2.5)]


def stub():
    """From the middle of a block out to where the aslant section begins; only what shows beside the corner."""
    long, made = ASLANT / 2, []
    for turn, a, b, tag in ((0, 1.2, long, "-stub"), (180, -long, -1.2, "-stub-back")):
        k = move(turn=turn)
        made += [Placed(foot(f"foot{tag}", a, b), k @ move(0, -THICK)), Placed(band(f"band{tag}", a, b), k @ move(0, -THICK, FOOT)), Placed(panel(f"panel{tag}", a, b, LOW), k @ move(0, -THICK + SUNK, BAND)),
                 Placed(cornice(f"cornice{tag}", a, b), k @ move(0, -THICK, LOW)), Placed(rim(f"rim{tag}", a, b), k @ move(0, -THICK + .16, BED)),
                 Placed(mid_horn(), k @ move((a + b) / 2 + (.35 if turn == 0 else -.35), -THICK + .16, BED))]
    made.append(Placed(floor("floor-stub", 1.2, long, THICK - .1), move(z=BED + .02)))
    return made, []


def post():
    made = []
    for q in range(4):
        k, d = move(turn=90 * q), .004 * q
        made += [Placed(foot("foot-post", -HALF - .10, HALF + .10, .05), k @ move(0, -HALF, -LOWER * (q % 2)), .05 + d), Placed(band("band-post", -HALF, HALF), k @ move(0, -HALF, FOOT - LOWER * (q % 2)), PAINT + d),
                 Placed(panel("panel-post", -HALF + SUNK - .04, HALF - SUNK + .04, HIGH), k @ move(0, -HALF + SUNK, BAND), SKIN + .03 + d), Placed(cornice("cornice-post", -HALF, HALF, OUT), k @ move(0, -HALF, HIGH - (.003 * (q % 2))), SHELF + d),
                 Placed(rim("rim-post", -HALF + .3, HALF - .3), k @ move(0, -HALF + .18, TOP), SHELF + .03 + d), Placed(big_skull("skull-post", 1.85), k @ move(0, -HALF + SUNK, BAND + .42), FACES + .01 * q)]
        for s in (-1, 1):
            made.append(Placed(leg("leg-post", HIGH - BAND, .17), k @ move(s * (HALF - SUNK - .30), -HALF + SUNK - .02, BAND), LEGS + .02 * q + .01 * s))
        made.append(Placed(big_horn(), k @ move(-HALF + .24, -HALF + .24, TOP, -45) @ Matrix.Rotation(.05, 4, "Y"), HORNS + .04 + d))
        for i, x in enumerate((-1.0, 0, 1.0)):
            made.append(Placed(mid_horn(), k @ move(x, -HALF + .18, TOP) @ Matrix.Rotation((-.06, .03, .07)[i], 4, "Y") @ Matrix.Scale((.95, 1.12, .9)[(i + q) % 3], 4), HORNS + .01 * i + d))
    made.append(Placed(floor("floor-post", -HALF + .1, HALF - .1, HALF - .1), move(z=TOP + .02), SHELF + .02))
    made += bed(-HALF + .36, HALF - .36, HALF - .36, TOP - .05, .42, 7, *SKULLS_ON, gap=.47)
    side = HALF - SUNK - .06
    return made, earth((-side, side), (-side, side), HIGH + .3, *EARTH) + [Placed(p.part, move(0, -HALF) @ p.matrix, p.start, p.end) for p in stage(4.0, 3.0)]


def gate():
    """Two pillars of the wall and a beam of pressed bones on them, with the great skull in its middle."""
    made, wide = [], 4 - OPEN
    for s in (-1, 1):
        for turn in (0, 180):
            k = move(turn=turn)
            a, b = -wide / 2, wide / 2
            c = k @ move(s * (OPEN + wide / 2), -THICK)
            d = .004 * (turn > 0) + .008 * (s > 0)
            made += [Placed(foot("foot-jamb", a - .10, b + .10, .05), c, .05 + d), Placed(band("band-jamb", a, b), c @ move(z=FOOT), PAINT + d), Placed(panel("panel-jamb", a, b, UNDER), c @ move(0, SUNK, BAND), SKIN + .03 + d),
                     Placed(leg("leg-jamb", UNDER - BAND, .20), c @ move(0, SUNK - .04, BAND), LEGS + .04 + d)]
        i = move(s * OPEN, 0, 0, -90 * s)                           # the side of the way through
        made += [Placed(foot("foot-way", -THICK - .10, THICK + .10, .05), i @ move(z=-LOWER), .06), Placed(band("band-way", -THICK, THICK), i @ move(z=FOOT - LOWER), PAINT), Placed(panel("panel-way", -THICK, THICK, UNDER), i @ move(z=BAND), SKIN + .04)]
        e = move(s * 4, 0, 0, 90 * s)                               # its end, over the block beside it
        made.append(Placed(cornice("cornice-over", -THICK, THICK), e @ move(0, .12, UNDER), SHELF + .01))
    top = UNDER + CORNICE + LEDGE
    for turn in (0, 180):
        k, d = move(turn=turn), .004 * (turn > 0)
        made += [Placed(cornice("cornice-gate", -4, 4), k @ move(0, -THICK, UNDER), SHELF + d), Placed(rim("rim-gate", -4, 4), k @ move(0, -THICK + .16, top), SHELF + .03 + d),
                 Placed(big_skull("skull-gate", 1.7, "whole"), k @ move(0, -THICK - .02, UNDER - .62), FACES + .10 + d)]
        for i in range(8):
            made.append(Placed(mid_horn(), k @ move(-3.5 + i, -THICK + .16, top) @ Matrix.Rotation((-1) ** i * .07, 4, "Y") @ Matrix.Scale((1.08, .9)[i % 2], 4), HORNS + .05 * i / 8 + d))
        for s in (-1, 1):
            made.append(Placed(big_horn(), k @ move(s * .95, -THICK + .10, top) @ Matrix.Rotation(s * .42, 4, "Y"), HORNS + .06))
    under = part("gate-under", [((-OPEN, THICK, 0), (OPEN, THICK, 0), (OPEN, -THICK, 0), (-OPEN, -THICK, 0))], lambda: [solid.box("oak", (-OPEN, OPEN), (-THICK + .4 * i + .02, -THICK + .4 * i + .38), (0, .3), bevel=.03) for i in range(6)])
    made += [Placed(under, move(z=UNDER), SHELF - .02), Placed(floor("floor-gate", -4, 4, THICK - .1), move(z=top + .02), SHELF + .02)]
    made += bed(-4, 4, THICK - .30, top - .05, .08, 9, *SKULLS_ON)
    site = []
    for s in (-1, 1):
        site += earth(tuple(sorted((s * (OPEN + .07), s * 3.98))), (-THICK + SUNK + .06, THICK - SUNK - .06), UNDER, .02, .45)
    beam = part("beam", low_box((-.5, .5), (-.14, .14), (0, .28), "xXyYZz"), lambda: solid.box("oak", (-.5, .5), (-.14, .14), (0, .28), bevel=.02, uneven=.02))
    for y in (-.7, .7):
        site.append(Placed(beam, move(0, y, UNDER - .3) @ Matrix.Diagonal((6.7, 1, 1, 1)), .47, .93))
        site += [Placed(pole("prop", 4.5, .12), move(x, y), .45, .94) for x in (-2.2, 0, 2.2)]
    fill = earth((-3.98, 3.98), (-THICK + .12, THICK - .12), CORNICE, .55, .76)
    for t in fill:
        t.matrix = Matrix.Translation((0, 0, UNDER + .02)) @ t.matrix
    return made, site + fill


def leaf_bone(long):
    """The bone across a leaf with its knobs and two ropes, in the middle of its length at 0. A solid of its own: painted on the planks it broke in two."""
    half = long / 2

    def make():
        ks = [i / 16 for i in range(17)]
        stained(solid.tube("bone", [(-half + .08 + (long - .16) * k, 0, 0) for k in ks], [.10 + .05 * abs(2 * k - 1) ** 5 for k in ks], 18), lambda c: .1)
        for e in (-1, 1):
            for s in (-1, 1):
                solid.lumps("bone", [((e * (half - .12), 0, s * .10), .125)], rough=.03, detail=3)
            for i in range(3):
                x = e * long * .18 + .062 * (i - 1)
                solid.tube("rope", [(x + .01 * math.sin(q), .125 * math.cos(q / 16 * math.tau), .125 * math.sin(q / 16 * math.tau)) for q in range(17)], .034, 8)
    rows = [((x, 0, 0), r) for x, r in ((-half, .10), (-half + .06, .20), (-half + .20, .20), (-half + .32, .125), (-.12 * long - .09, .115), (.12 * long + .09, .115), (half - .32, .125), (half - .20, .20), (half - .06, .20), (half, .10))]
    return part("leaf-bone", [tuple((x, y * (.7 if abs(x) > half - .3 else 1), z) for x, y, z in f) for f in low_bar(rows, 8, (True, True))], make, True)


def leaf():
    """Dark planks held by three long bones, the blue band across them; hinge and size of the leaf of the stone gate."""
    w, h, t = OPEN - .02, UNDER - .08, .14

    def make(x0, x1):
        n = 8
        for i in range(n):
            a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
            solid.box("tar" if i % 3 else "log", (a + .012, b - .012), (-t + random.uniform(-.012, .012), 0), (.03, h), grain=(0, 0, 1), bevel=.02, uneven=.03)
            solid.box("wornblue", (a + .013, b - .013), (-t - .02, -.02), (FOOT, BAND + random.uniform(-.04, .04)), grain=(0, 0, 1), bevel=.01, uneven=.02)
    f = part("bone-leaf", [((0, -t, .03), (w, -t, .03), (w, -t, h), (0, -t, h))], lambda: make(.02, w))
    back = part("bone-leaf-back", [((-w, -t, .03), (0, -t, .03), (0, -t, h), (-w, -t, h))], lambda: make(-w, -.02))
    edge = part("bone-leaf-edge", low_box((0, w), (-t, t), (.03, h), "XZ"), lambda: solid.box("tar", (0, w), (-t, t), (.03, h), bevel=.01))
    return [Placed(f, None, .94), Placed(back, move(turn=180), .945), Placed(edge, None, .95)] + [Placed(leaf_bone(w - .24), m @ move(w / 2, -t - .06, z), .96) for m in (move(), move(0, 0, 0, turn=180) @ move(-w)) for z in (.30, 2.35, h - .45)], []


def broken_band(name, a, b):
    """A piece of the band whose upper edge and ends broke away."""
    h, y = BAND - FOOT, SUNK + .05
    top = [(a + .10, h * .35), (a + (b - a) * .22, h), (a + (b - a) * .48, h), (a + (b - a) * .60, h * .62), (a + (b - a) * .78, h * .80), (b, h * .15)]
    low = [((a, 0, 0), (b, 0, 0), *((x, 0, z) for x, z in reversed(top)))] + [((p[0], 0, p[1]), (q[0], 0, q[1]), (q[0], y, q[1]), (p[0], y, p[1])) for p, q in zip(top, top[1:])]

    def make():
        slab("wornblue", a, b, 0, h, 0, .018)
        slab("mass", a, b, 0, h, y - .02, .03)
        chips("mass", a, b, -.04, .05, .02, round((b - a) * 7), (.05, .10))
    return part(name, low, make)


def ruin(half, sides, seed, clear=0.0):
    """What a destroyed piece leaves: its foot, stumps of earth of uneven height, and its bones, horns and skulls fallen among them.
    half: (x, y) of the piece; sides: its foot and band; clear: half the width of the way through, where only little lies."""
    rnd, made, (hx, hy) = random.Random(seed), list(sides), half

    def turned(x, y, z, tip=0.0, size=1.0):
        return Matrix.Translation((x, y, z)) @ Matrix.Rotation(rnd.uniform(0, math.tau), 4, "Z") @ Matrix.Rotation(tip, 4, "X") @ Matrix.Scale(size, 4)

    def high(x, y):                                                 # of the heap over the ground
        if abs(x) < clear:
            return .10
        k = max(0, 1 - max(abs(x) / (hx + .5), abs(y) / (hy + .5)) ** 3)
        return BAND + .35 * k

    nx, ny = max(round(2 * hx / 1.0), 1), max(round(2 * hy / 1.0), 1)
    rows = [(-(hx + clear) / 2, hx - clear), ((hx + clear) / 2, hx - clear)] if clear else [(-hx + 2 * hx * (i + .5) / nx, 2 * hx / nx) for i in range(nx)]
    for i, (x, wide) in enumerate(rows):
        for j in range(ny):                                         # what still stands
            inside = 0 < i < len(rows) - 1 and 0 < j < ny - 1       # there a gap shows no hollow wall
            if inside and rnd.random() < .22:
                continue
            for k in range(3 if not inside and rnd.random() < .4 else 2):
                m = Matrix.Translation((x, -hy + 2 * hy * (j + .5) / ny, .62 * k)) @ Matrix.Rotation(rnd.uniform(-.05, .05) * k, 4, "Y") @ Matrix.Rotation(rnd.uniform(-.08, .08) * k, 4, "Z")
                made.append(Placed(lump(rnd.randrange(3)), m @ Matrix.Diagonal((wide + .06, 2 * hy / ny + .06, .70, 1))))

    def places(count, out=.5, z=0.0):
        for _ in range(count):
            for _ in range(50):
                x, y = rnd.uniform(-hx - out, hx + out), rnd.uniform(-hy - out, hy + out)
                if abs(x) > clear or rnd.random() < .15:
                    break
            inside = abs(x) < hx and abs(y) < hy
            yield x, y, (high(x, y) if inside else 0) + z
    area = (hx - clear) * hy + (2.2 if clear else 0)
    for x, y, z in places(round(area * 3)):                         # clods
        a = rnd.uniform(.45, .85)
        made.append(Placed(lump(rnd.randrange(3)), turned(x, y, z - .12, rnd.uniform(-.35, .35)) @ Matrix.Diagonal((a, a * rnd.uniform(.7, 1), a * .7, 1))))
    long = LOW - BAND
    for x, y, z in places(round(area * 1.6), .7):                   # leg bones lie, one leans
        made.append(Placed(leg("leg-free", long, whole=True), turned(x, y, z + .14, math.pi / 2 - rnd.uniform(.02, .22), rnd.uniform(.85, 1)) @ Matrix.Translation((0, 0, -long / 2))))
    for x, y, z in places(round(area * 1.0), .4):
        made.append(Placed(big_skull("skull-fallen", twin="whole"), turned(x, y, z - .10, rnd.uniform(-1.0, -.4), rnd.uniform(.75, .95))))
    for x, y, z in places(round(area * 2.4), .8):
        made.append(Placed(horn("horn-fallen", .98, .20, .15, .12, whole=True), turned(x, y, z + .14, rnd.choice((-1, 1)) * rnd.uniform(1.2, 1.5), rnd.uniform(.9, 1.4))))
    for x, y, z in places(round(area * 11), 1.0):
        made.append(Placed(small_skull(), turned(x, y, z + .17, rnd.uniform(-1.2, .3), rnd.uniform(.85, 1.1))))
    return made, []


def post_ruin():
    sides = []
    for q in range(4):
        k = move(turn=90 * q)
        sides.append(Placed(foot("foot-post", -HALF - .10, HALF + .10, .05), k @ move(0, -HALF, -LOWER * (q % 2))))
        if q != 1:
            sides.append(Placed(broken_band("band-broken", -HALF, HALF) if q else broken_band("band-stump", -HALF, HALF * .5), k @ move(0, -HALF, FOOT - LOWER * (q % 2))))
    return ruin((HALF - SUNK - .06, HALF - SUNK - .06), sides, 11)


def gate_ruin():
    """Its two pillars, down to the band; the way between them is open."""
    sides = [p for p in gate()[0] if p.part.name in ("foot-jamb", "band-jamb", "foot-way", "band-way")]
    made, _ = ruin((3.95, THICK - SUNK - .06), sides, 23, OPEN)
    return [Placed(p.part, p.matrix) for p in made], []


def meshes():
    return {"Post": post(), "Section": section(), "Aslant": section(ASLANT, "-aslant"), "Stub": stub(), "Gate": gate(), "Leaf": leaf(), "PostRubble": post_ruin(), "GateRubble": gate_ruin(), "Free": free(), "FreeOne": free(False)}
