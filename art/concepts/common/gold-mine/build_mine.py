"""The Gold Mine (VC02) as a Blender solid, finished and in its two stages (T342).

    blender -b --factory-startup -P build_mine.py -- <textures> <out_dir> <stage> <pictures> [pixels] [samples] [dwarf glbs]

stage: 1 the ruin, 2 half restored, 3 finished. pictures: a list of front, left, back,
right (straight, without perspective), corner, rear (game pitch, front right and back left
corner) and game (the scene, 16:9). Left is the mine's own left: its front points to the
left of the picture, as units do; the heap stands at its own right.

Metres, front -Y, ground at 0; sizes from scale/blockout.py, parts from the list in
character-prompt.txt (the numbers in the comments). A stage is made of the same pieces as
the finished mine, hidden, broken or laid down: footprint and materials are the same.
A mine comes back by itself and neutral: no builders, scaffolding or crane, and the parts
for the colour of the owner are grey in stages 1 and 2.
"""
import math
import random
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent)]
from solid import (barrel, beam, box, broken, disc, drop, finish, group, hexa, lathe, lay, lumps, materials,  # noqa: E402
                   mound, rod, rope, stud, tube, winding)

args = sys.argv[sys.argv.index("--") + 1:]
TEX, OUT, STAGE, VIEWS = args[0], args[1], int(args[2]), args[3].split(",")
PIXELS, SAMPLES, DWARVES = int((args + [2048])[4]), int((args + [0, 40])[5]) if len(args) > 5 else 40, args[6:]
random.seed(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
materials(TEX, (.026, .098, .33, 1) if STAGE == 3 else (.125, .122, .116, 1))

HALF, FLOOR, DECK = 2.2, .50, 4.05
AX, AXLE = -.12, DECK + 1.85
RUIN = STAGE == 1


def at(x, y, z):
    """Place on the middle line of the corner post (sx, sy) at height z."""
    k = 2.02 + (1.50 - 2.02) * z / 3.8
    return Vector((x * k, y * k, z))


# ---------------------------------------------------------------- tower
CORNERS = {"fl": (-1, -1), "fr": (1, -1), "br": (1, 1), "bl": (-1, 1)}
CUT = {"fl": .36, "fr": .74, "br": .22, "bl": .78}  # where the ruin broke
for name, (sx, sy) in CORNERS.items():
    group("feet")  # 11 stone feet
    c = at(sx, sy, 0) * 1.03
    for k, (z0, z1, r0, r1) in enumerate(((-.02, .25, .48, .455), (.25, .48, .45, .42), (.48, .66, .415, .385))):
        cuts = ([-1, -.30, .36, 1], [-1, .08, 1])[k % 2]
        for i in range(len(cuts) - 1):
            for j, (y0, y1) in enumerate(((-1, .05), (.05, 1))):
                g = .012
                ring = lambda r, z: [(c.x + r * u + e, c.y + r * v + f, z) for u, v, e, f in (
                    (cuts[i], y0, g, g), (cuts[i + 1], y0, -g, g), (cuts[i + 1], y1, -g, -g), (cuts[i], y1, g, -g))]
                q = random.uniform(-.018, .018)
                hexa("stone", ring(r0 + q, z0 + .008), ring(r1 + q, z1 - .008), bevel=.03, uneven=.035)
    group("post-" + name)
    a, b = at(sx, sy, .60), at(sx, sy, DECK - .34)
    if RUIN:
        broken("oak", a, b, .44, .44, CUT[name])
    else:
        beam("oak", a, b, .44, .44)
    group("strut-" + name)  # 7 slanted struts, two on each face of the corner
    for axis in (0, 1):
        for way in (-1, 1):
            p, q = at(sx, sy, DECK - .93), at(sx, sy, DECK - .32)
            s = (sx, sy)[axis]
            q[axis] += s * way * (.47 if way > 0 else .72)
            out = Vector((0, 0, 0))
            out[1 - axis] = (sx, sy)[1 - axis] * .13
            beam("oak", p + out, q + out, .13, .17, (0, 1, 0) if axis == 0 else (1, 0, 0), .015, .015)

group("patch")  # 12 repair boards on the front right post, rope round them
d = (at(1, -1, 3) - at(1, -1, 0)).normalized()
diag, side = Vector((1, -1, 0)).normalized(), Vector((1, 1, 0)).normalized()
for shift, z0, z1, dy in ((-.125, 1.15, 2.62, .345), (.125, .98, 2.42, .335)):
    p, q = at(1, -1, z0) + diag * dy + side * shift, at(1, -1, z1) + diag * dy + side * shift
    n = 6
    ends = []
    for base, sign in ((p, -1), (q, 1)):
        ends.append([base + side * .118 * (2 * i / n - 1) + d * sign * random.uniform(0, .17) for i in range(n + 1)])
    face = ends[0] + ends[1][::-1]
    k = len(face)
    finish([v + diag * .035 for v in face] + [v - diag * .035 for v in face],
           [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)], "fresh", tuple(d), bevel=.008)
for i in range(4):
    c = at(1, -1, 1.68 + .062 * i)
    ring = []
    for k in range(49):
        a = 2 * math.pi * k / 48
        u, v = math.cos(a), math.sin(a)
        r = .30 / max(abs(u), abs(v)) ** .8
        ring.append(c + Vector((u * r, v * r, .02 * math.sin(a + i))) + diag * (.10 if (u * diag.x + v * diag.y) > .7 else 0))
    rope("rope", ring, .036)

for name, y in (("xf", -1), ("xb", 1)):  # 13 X brace, front and back
    face = lambda x, z: Vector((x, y * (at(1, 1, z).y + .02), z))
    group(name + "1")
    beam("oak", face(-1.86, .86), face(1.52, 3.50), .27, .13, (0, 0, 1))
    group(name + "2")
    beam("oak", face(1.86, .86) + Vector((0, y * .13, 0)), face(-1.52, 3.50) + Vector((0, y * .13, 0)), .27, .13, (0, 0, 1))
    m = face(0, 2.30) + Vector((0, y * .20, 0))
    lathe("iron", m, (0, y, .13), [(0, .26), (.012, .275), (.045, .27), (.05, .25)], 8)
    for k in range(4):
        a = math.pi / 4 + math.pi / 2 * k
        stud("worn", m + Vector((.15 * math.cos(a), y * .05, .15 * math.sin(a))), (0, y, .1), .035)

# ---------------------------------------------------------------- floors and railings
group("shaft")  # 14 black shaft and its heavy collar
box("void", (-.93, .93), (-.93, .93), (.0, .012), bevel=0, uneven=0)
for s in (-1, 1):
    box("tar", (-1.16, 1.16), sorted((s * .92, s * 1.16)), (0, .33))
    box("tar", sorted((s * .92, s * 1.16)), (-.92, .92), (0, .33))


def planks(name, z, half, hole, count, thick=.09):
    """Boards along x with a square hole; the group says side and row."""
    w = 2 * half / count
    for i in range(count):
        y0, y1 = -half + w * i + .010, -half + w * (i + 1) - .010
        zz = z + random.uniform(-.012, .012)
        if y1 > -hole and y0 < hole:
            y0, y1 = (y0, min(y1, -hole)) if y0 < -hole else (max(y0, hole), y1) if y1 > hole else (y0, y1)
            whole = y1 <= -hole or y0 >= hole
        else:
            whole = True
        if whole:
            mid = random.uniform(-.5, .5)
            parts = (("l", (-half, mid - .006)), ("r", (mid + .006, half)))
        else:
            parts = (("l", (-half, -hole + random.uniform(-.02, .03))), ("r", (hole + random.uniform(-.03, .02), half)))
        for s, x in parts:
            group(f"{name}-{s}{i}")
            if y1 - y0 > .05:
                box("plank", x, (y0, y1), (zz - thick, zz), (1, 0, 0), .012, .012)


def rail(name, a, b, z, height, mids, boards, end=(True, True), size=.13):
    """Posts and two broad boards from a to b."""
    a, b = Vector((*a, z)), Vector((*b, z))
    t = (b - a).normalized()
    inward = Vector((-t.y, t.x, 0))
    n = mids + 1
    for i in range(n + 1):
        if (i == 0 and not end[0]) or (i == n and not end[1]):
            continue
        group(f"{name}-p{i}")
        big = size * (1.3 if i in (0, n) else 1)
        p = a.lerp(b, i / n)
        beam("oak", p - Vector((0, 0, .10)), p + Vector((0, 0, height + (.07 if i in (0, n) else .03))), big, big, tuple(t), .018, .012)
    for i in range(n):
        group(f"{name}-b{i}")
        for f in boards:
            p, q = a.lerp(b, i / n) + inward * .03, a.lerp(b, (i + 1) / n) + inward * .03
            up = Vector((0, 0, height * f + random.uniform(-.015, .015)))
            beam("oak", p + up, q + up, .20, .06, (0, 0, 1), .012, .014)


L = 1.78
planks("floor", FLOOR, 1.84, .93, 10)
group("sill")
for s in (-1, 1):
    box("oak", (-1.72, 1.72), sorted((s * 1.62, s * 1.86)), (.16, .405))
    box("oak", sorted((s * 1.62, s * 1.86)), (-1.62, 1.62), (.16, .405))
    box("tar", sorted((s * .94, s * 1.14)), (-1.62, 1.62), (.33, .405))
rail("low-l", (-L, L), (-L, -L), FLOOR, .66, 2, (.38, .82), (False, False))  # 15
rail("low-r", (L, -L), (L, L), FLOOR, .66, 2, (.38, .82), (False, False))
rail("low-b", (L, L), (-L, L), FLOOR, .66, 2, (.38, .82), (False, False))
rail("low-f1", (-L, -L), (-.62, -L), FLOOR, .66, 0, (.38, .82), (False, True))
rail("low-f2", (.62, -L), (L, -L), FLOOR, .66, 0, (.38, .82), (True, False))

planks("deck", DECK, HALF - .05, .95, 11)  # 7 platform
for s in (-1, 1):
    group("rim-" + "fb"[s > 0])
    box("oak", (-HALF - .06, HALF + .06), sorted((s * (HALF - .22), s * (HALF + .04))), (DECK - .36, DECK - .10))
    group("rim-" + "lr"[s > 0])
    box("oak", sorted((s * (HALF - .22), s * (HALF + .04))), (-HALF + .22, HALF - .22), (DECK - .36, DECK - .10))
for s in (-1, 1):
    group("joist-" + "lr"[s > 0])
    box("oak", sorted((s * .96, s * 1.16)), (-HALF + .2, HALF - .2), (DECK - .34, DECK - .10))
    group("joist-" + "fb"[s > 0])
    box("oak", (-.96, .96), sorted((s * .96, s * 1.16)), (DECK - .34, DECK - .10))
R, H = HALF - .04, .74  # 8 railing
rail("top-f", (-R, -R), (R, -R), DECK, H, 2, (.38, .80), (True, True))
rail("top-r", (R, -R), (R, R), DECK, H, 2, (.38, .80), (False, True))
rail("top-b", (R, R), (-R, R), DECK, H, 2, (.38, .80), (False, True))
rail("top-l1", (-R, R), (-R, .50), DECK, H, 0, (.38, .80), (False, True))
rail("top-l2", (-R, -.50), (-R, -R), DECK, H, 0, (.38, .80), (True, False))

# ---------------------------------------------------------------- winding gear
for name, y, face in (("gate-f", -1.30, -1), ("gate-b", 1.30, 1)):  # 4 winding frames
    for sx in (-1, 1):
        group(f"{name}-post{'lr'[sx > 0]}")
        foot, head = Vector((AX + sx * 1.42, y, DECK - .02)), Vector((AX + sx * 1.22, y, AXLE - .20))
        beam("tar", foot, head, .46, .46)
        # 5 shoe: the V dips at the corners seen from the front right and the back left
        f = foot.lerp(head, .1)
        r = .335
        ring = [(-r, -r), (r, -r), (r, r), (-r, r)]
        tops = [.86, .42, .86, .42]
        lean = (head - foot) / (head - foot).length
        sleeve = [(f.x + u * k + lean.x * h * e, y + v * k, DECK + h * e) for k in (1, .80) for e in (0, 1) for (u, v), h in zip(ring, tops)]
        faces = [g for i in range(4) for j in [(i + 1) % 4] for g in ((i, j, 4 + j, 4 + i), (8 + j, 8 + i, 12 + i, 12 + j), (4 + i, 4 + j, 12 + j, 12 + i), (j, i, 8 + i, 8 + j))]
        finish(sleeve, faces, "team", (0, 0, 1), bevel=.016)
        group(f"{name}-beam")  # riveted plate at the joint
        x = AX + sx * 1.245
        for s in (-1, 1):
            box("iron", (x - .23, x + .23), sorted((y + s * .235, y + s * .275)), (AXLE - .72, AXLE - .14), (0, 0, 1), .012, .006)
            for dx in (-.14, .14):
                for dz in (-.62, -.43, -.25):
                    stud("worn", (x + dx, y + s * .275, AXLE + dz), (0, s, 0), .036)
    group(f"{name}-beam")
    box("tar", (AX - 1.58, AX + 1.58), (y - .25, y + .25), (AXLE - .23, AXLE + .23))
    lathe("iron", (AX, y + face * .24, AXLE), (0, face, 0), [(0, .27), (.05, .27), (.06, .255), (.10, .235), (.11, .22)], 40)

group("axle")  # 3
rod("worn", (AX, -1.86, AXLE), (AX, 1.86, AXLE), .145, .03)
for name, y in (("drum-f", -.76), ("drum-b", .76)):  # 1 drums: rims, groove, eight holes
    group(name)
    w, rr = .20, 1.30
    lathe("cast", (AX, y, AXLE), (0, 1, 0), [(-w + .04, 1.09), (-w, rr - .165), (-w, rr - .02), (-w + .02, rr), (-.075, rr), (-.055, rr - .02), (-.05, rr - .13),
          (.05, rr - .13), (.055, rr - .02), (.075, rr), (w - .02, rr), (w, rr - .02), (w, rr - .165), (w - .04, 1.09)], 96, open_=True)
    disc("cast", (AX, y, AXLE), 1.13, .30, [(.80 * math.sin(math.pi / 4 * k), .80 * math.cos(math.pi / 4 * k), .16) for k in range(8)])
    for s in (-1, 1):
        lathe("cast", (AX, y + s * (w - .04), AXLE), (0, s, 0), [(0, .31), (.05, .31), (.065, .295), (.065, .2)], 48)
        # the rope rubs the rims bright
        for q in (rr - .03,):
            lathe("worn", (AX, y + s * (w - .002), AXLE), (0, s, 0), [(-.02, q), (.008, q), (.012, q - .012), (.012, q - .045), (0, q - .05)], 96, open_=True)
group("coil")  # 2
rod("tar", (AX, -.55, AXLE), (AX, .55, AXLE), .42)
winding("rope", (AX, -.50, AXLE), (AX, .50, AXLE), .41, .050, 10)
RX, RY = AX + .50, .40  # at the back end of the coil, where the front drum does not hide it
group("line")  # 6 rope and bucket
rope("rope", [(RX, RY, AXLE)] + [(RX, RY, AXLE - (AXLE - 2.62) * k / 30) for k in range(1, 31)], .055)
group("bucket")
B = Vector((RX, RY, 1.28))
barrel(B, .40, .74, bulge=0, staves=12, lid=False, wood_="oak", hoops=(.10, .90), taper=.18)
rod("earth", B + Vector((0, 0, .3)), B + Vector((0, 0, .60)), .37, .02)
lumps("clod", [(B + Vector((random.uniform(-.25, .25), random.uniform(-.25, .25), .60)), random.uniform(.06, .13)) for _ in range(16)])
tube("iron", [B + Vector((0, .455 * math.cos(math.pi * k / 24), .62 + .62 * math.sin(math.pi * k / 24))) for k in range(25)], .030, 12)
for s in (-1, 1):
    rod("iron", B + Vector((0, s * .42, .62)), B + Vector((0, s * .50, .62)), .06)
tube("iron", [B + Vector((0, .06 * math.cos(math.pi * k / 10), 1.30 + .07 * math.sin(math.pi * k / 10))) for k in range(21)], .022, 10)

# ---------------------------------------------------------------- trough, heap
group("trough")  # 9
A, E = Vector((-1.62, 0, DECK + .56)), Vector((-3.52, 0, DECK + .02))
t = (E - A).normalized()
up = Vector((-t.z, 0, t.x)) * -1
up = up if up.z > 0 else -up
beam("plank", A, E, .62, .07, (0, 1, 0), .01, .01)
beam("iron", A + up * .045, E + up * .045, .60, .025, (0, 1, 0), .004, 0)
for s in (-1, 1):
    y = Vector((0, s * .33, 0))
    beam("plank", A + y + up * .12, E + y + up * .12, .34, .07, tuple(up), .01, .01)
    beam("iron", A + y + up * .30 - t * .02, E + y + up * .30 + t * .04, .11, .10, (0, 1, 0), .01, .004)
group("prop")
p = A.lerp(E, .60)
beam("oak", (p.x, 0, 0), (p.x, 0, p.z - .10), .24, .24)
box("oak", (p.x - .10, p.x + .10), (-.42, .42), (p.z - .26, p.z - .06), (0, 1, 0))
group("flow")
lumps("clod", [(A.lerp(E, random.random()) + Vector((0, random.uniform(-.24, .24), 0)) + up * .07, random.uniform(.04, .10)) for _ in range(120)])
HX, HY = -3.74, 0
if STAGE == 3:
    fall = []
    for _ in range(330):
        k = random.random()
        fall.append((E + Vector((-.05 - .30 * k + random.gauss(0, .05 + .05 * k), random.gauss(0, .14 + .05 * k), .08 - 1.05 * k * k)), random.uniform(.022, .066)))
    lumps("clod", fall)

group("heap")  # 10
height, radius = {1: (2.05, 2.02), 2: (2.62, 1.94), 3: (3.30, 1.86)}[STAGE]
top = mound("earth", (HX, HY), radius, height, 3, sharp={1: 1.25, 2: 1.1, 3: 1.0}[STAGE])
small, grey = [], []
rnd = random.Random(5)
while len(small) < 1500:
    a, r = rnd.uniform(0, 6.283), radius * math.sqrt(rnd.random()) * 1.03
    x, y = HX + r * math.cos(a), HY + r * math.sin(a)
    s = rnd.choice((.035, .05, .05, .07, .10)) * (.7 + .5 * r / radius)
    small.append(((x, y, max(top(x, y), 0) + s * .15), s))
while len(grey) < 46:
    a, r = rnd.uniform(0, 6.283), radius * rnd.uniform(.25, 1.0)
    x, y = HX + r * math.cos(a), HY + r * math.sin(a)
    s = rnd.uniform(.08, .20)
    grey.append(((x, y, max(top(x, y), 0) + s * .2), s))
lumps("clod", small)
lumps("rock", grey, .22, 2)

# ---------------------------------------------------------------- cart, gold, barrels
CART, TURN = Vector((-.95, -3.25, 0)), -28
group("cart")  # 16
X0, X1, Y0, Y1, Z0, Z1 = .92, 1.12, .46, .62, .42, 1.04
wall = lambda f: (X0 + (X1 - X0) * f, Y0 + (Y1 - Y0) * f, Z0 + (Z1 - Z0) * f)
box("tar", (-X0, X0), (-Y0, Y0), (Z0 - .02, Z0 + .06))
for k in range(3):
    (ax, ay, az), (bx, by, bz) = wall(k / 3 + .01), wall((k + 1) / 3 - .01)
    for s in (-1, 1):
        hexa("barrel", [(-ax, s * ay, az), (ax, s * ay, az), (ax, s * (ay - .07), az), (-ax, s * (ay - .07), az)],
             [(-bx, s * by, bz), (bx, s * by, bz), (bx, s * (by - .07), bz), (-bx, s * (by - .07), bz)], (1, 0, 0), .012, .012)
        hexa("barrel", [(s * ax, -ay, az), (s * ax, ay, az), (s * (ax - .07), ay, az), (s * (ax - .07), -ay, az)],
             [(s * bx, -by, bz), (s * bx, by, bz), (s * (bx - .07), by, bz), (s * (bx - .07), -by, bz)], (0, 1, 0), .012, .012)
lo, hi = wall(-.02), wall(1)
for sx in (-1, 1):
    for sy in (-1, 1):
        beam("iron", (sx * (lo[0] - .02), sy * (lo[1] - .02), lo[2]), (sx * (hi[0] - .02), sy * (hi[1] - .02), hi[2]), .13, .13, (1, 0, 0), .012, .004)
for s in (-1, 1):
    box("iron", (-X0 - .03, X0 + .03), sorted((s * (Y0 - .05), s * (Y0 + .03))), (Z0 - .06, Z0 + .05), None, .01, .004)
    box("iron", sorted((s * (X0 - .05), s * (X0 + .03))), (-Y0, Y0), (Z0 - .06, Z0 + .05), None, .01, .004)
    box("team", (-X1 - .05, X1 + .05), sorted((s * (Y1 - .09), s * (Y1 + .05))), (Z1 - .045, Z1 + .10), None, .015, .006)
    box("team", sorted((s * (X1 - .09), s * (X1 + .05))), (-Y1 + .09, Y1 - .09), (Z1 - .045, Z1 + .10), None, .015, .006)
    for k in range(7):
        stud("iron", (-1.02 + .34 * k, s * (Y1 + .05), Z1 + .025), (0, s, 0), .026)
    for k in range(4):
        stud("iron", (s * (X1 + .05), -.48 + .32 * k, Z1 + .025), (s, 0, 0), .026)
for x in (-.58, .58):
    box("tar", (x - .08, x + .08), (-.44, .44), (.24, .40), (0, 1, 0))
    rod("iron", (x, -.70, .30), (x, .70, .30), .05)
    for s in (-1, 1):
        lathe("cast", (x, s * .54, .30), (0, s, 0), [(0, .28), (.015, .30), (.10, .30), (.115, .285), (.115, .235), (.095, .22), (.095, .10), (.13, .09), (.13, .02)], 40)
beam("barrel", (.90, 0, .36), (1.78, 0, .20), .15, .11, (0, 1, 0))  # tongue
rod("iron", (1.74, -.27, .20), (1.74, .27, .20), .065)
box("iron", (1.66, 1.82), (-.09, .09), (.12, .28), None, .012, .004)
group("gold")  # 17
nuggets, full = [], {1: 0, 2: .55, 3: 1}[STAGE]
if full:
    box("gold", (-.84, .84), (-.38, .38), (.5, .50 + .42 * full), None, .02, 0)
    for i in range(8):
        for j in range(4):
            for layer in range(3):
                x, y = -.74 + .21 * i + rnd.uniform(-.06, .06), -.27 + .18 * j + rnd.uniform(-.05, .05)
                h = max(0, 1 - (x / 1.05) ** 2) * max(0, 1 - (y / .62) ** 2)
                if layer and layer * .5 > h * 1.25:
                    continue
                nuggets.append(((x * (1 - .16 * layer), y * (1 - .16 * layer), .50 + .46 * full + .20 * h * layer * full), rnd.uniform(.11, .185)))
    lumps("gold", nuggets, .13, 1, .018)
lay(["cart", "gold"] if full else ["cart"], (0, 0, 0), (0, 0, TURN), CART)
KEGS = {"keg1": ((.74, -2.92), .245, .60), "keg2": ((1.30, -2.68), .325, .86), "keg3": ((2.62, 1.02), .245, .60), "keg4": ((2.72, 1.68), .325, .86)}
for name, ((x, y), r, h) in KEGS.items():  # 18
    group(name)
    barrel((x, y, 0), r, h)

# ---------------------------------------------------------------- the two stages before
def scatter(count, spots, seed):
    """Clods and splinters where the tower fell."""
    r = random.Random(seed)
    group("debris")
    near = [(r.gauss(x, d), r.gauss(y, d)) for x, y, d in (r.choice(spots) for _ in range(count))]
    near = [(x, y) for x, y in near if -5.5 < x < 4.2 and abs(y) < 4.2]  # inside its five cells
    lumps("clod", [((x, y, .02), r.uniform(.03, .10)) for x, y in near])
    for x, y in near[:count // 7]:
        a, k = r.uniform(0, 6.28), r.uniform(.18, .45)
        beam(r.choice(("fresh", "oak", "oak")), (x, y, .05), (x + k * math.cos(a), y + k * math.sin(a), r.uniform(.04, .12)), .10, .05, (0, 0, 1), .008, 0)


def lean_drum(name, y, to, turn, back):
    """Stand a drum on its edge, its face turned by `turn`, its top leaning `back` degrees."""
    c = (AX, y, AXLE)
    lay(name, c, (-back, 0, 0), c)
    lay(name, c, (0, 0, turn), to, 0)


if STAGE < 3:
    drop("flow", "line")
if STAGE == 2:
    # Half restored: posts and lower floor stand, the platform is half laid and the back
    # frame is up; drums, coil and the front beam still wait beside the tower.
    drop("xb2", "low-f1-b0", "low-f1-p1", "low-r-b2", "low-r-p2", "deck-l0", "deck-l1", "top-l2-b0", "top-l2-p0", "top-l2-p1",
         *[f"deck-r{i}" for i in range(7)], *[f"top-f-{k}" for k in ("b0", "b1", "b2", "p0", "p1", "p2", "p3")], "top-r-b0", "top-r-b1", "top-r-p1", "top-r-p2")
    lay(["drum-f", "drum-b", "axle", "coil"], (AX, 0, AXLE), (0, 12, 0), (3.28, -.55, 1), 0)  # one great spool on its rims
    lay("gate-f-beam", (AX, -1.30, AXLE), (90, 0, 5), (.2, 3.05, 1), 0)
    lay("bucket", B, (0, 0, 20), (-1.38, -.75, 1), FLOOR)
    scatter(110, ((0, -2.4, .9), (2.6, 0, .8), (0, 2.6, .8)), 4)
if RUIN:
    drop("xb1", "xb2", "xf1", "xf2", "gate-f-postr", "strut-fl", "gate-f-postl", "gate-f-beam", "rim-f", "joist-r", "joist-f", "joist-b", "floor-r5", "floor-l3", "floor-r8", "floor-r1",
         *[f"low-f{k}" for k in ("1-b0", "1-p1", "2-b0", "2-p0")], "low-r-b1", "low-r-b2", "low-r-p2", "low-b-b0", "low-b-p1",
         *[f"deck-r{i}" for i in (1, 3, 4, 6, 7, 9)], *[f"top-{k}" for k in ("f-b0", "f-b1", "f-b2", "f-p0", "f-p1", "f-p2", "f-p3", "r-b0", "r-p1", "r-p3", "r-b1", "r-b2", "r-p2",
         "b-b0", "b-b1", "b-b2", "b-p1", "b-p2", "b-p3", "l2-b0", "l2-p0")])
    # The left half of the platform hangs from its two stumps down to the floor.
    lay([*[f"deck-l{i}" for i in range(11)], "rim-l", "joist-l", "top-l1-b0", "top-l1-p1", "top-l2-p1"], (-1.62, 0, DECK - .36), (21, 36, 0), (-1.62, 0, 2.38))
    lay("post-fl-top", at(-1, -1, 2.7), (88, 0, 62), (.1, -1.25, 1), FLOOR)
    lay(["post-fr-top", "strut-fr"], at(1, -1, 3), (84, 0, 48), (2.85, -2.45, 1), 0)
    lay(["post-br-top", "strut-br"], at(1, 1, 2.6), (86, 0, -48), (2.55, 1.15, 1), 0)
    lay(["post-bl-top", "strut-bl"], at(-1, 1, 3.4), (84, 0, -40), (2.0, 2.35, 1), 0)
    lay(["gate-b-postl", "gate-b-postr", "gate-b-beam"], (AX, 1.3, DECK), (-87, 0, 6), (-.75, 2.35, .3), 0)
    lay("rim-r", (HALF, 0, DECK - .2), (27, 0, -10), (2.42, .3, 1), 0)
    lay("rim-b", (0, HALF, DECK - .2), (0, 24, -34), (.9, .9, 1), FLOOR)
    lean_drum("drum-f", -.76, (1.15, -3.0, 1), 8, 30)
    lean_drum("drum-b", .76, (.80, .35, 1), -40, 66)
    lay("drum-b", (0, 0, 0), (0, 0, 0), (0, 0, 0), FLOOR - .05)
    lay(["axle", "coil"], (AX, 0, AXLE), (0, 0, -24), (3.05, -.85, 1), 0)
    lay("bucket", B, (0, 84, 25), (-1.1, -1.15, 1), FLOOR)
    lay("trough", tuple(A.lerp(E, .5)), (0, -15.9, 0), (0, 0, 0))
    lay("trough", (0, 0, 0), (0, 0, 52), (-3.7, -2.45, 1), 0)
    lay("prop", (p.x, 0, 1.8), (88, 0, -64), (-3.2, 2.5, 1), 0)
    for turn in ((0, 0, -TURN), (104, 0, 0), (0, 0, TURN)):
        lay("cart", CART, turn, CART, 0)
    lay("cart", CART, (0, 0, 6), (-1.45, -2.75, 1), 0)
    for i, (x, y, a) in zip((0, 2, 5, 8, 10), ((2.75, 1.9, 64), (1.9, 2.75, 15), (3.0, -.5, 100), (2.2, -2.7, -38), (-.5, -2.45, 8))):
        lay(f"deck-r{i}", (1.4, -2 + .4 * i, DECK), (0, 3, a), (x, y, 1), 0)
    lay("floor-r4", (1.4, 0, FLOOR), (0, -34, 0), (1.2, 0, .30))
    lay("keg1", (.74, -2.92, 0), (0, 90, 35), (-3.0, -3.5, 1), 0)
    lay("keg2", (1.30, -2.68, 0), (0, 0, 0), (-2.75, -2.65, 0))
    lay("keg3", (2.62, 1.02, 0), (90, 0, 70), (3.8, .1, 1), 0)
    group("line")
    rope("rope", [(3.2 - .35 * k + .1 * math.sin(k), -2.0 - .28 * math.sin(k * .9), .06) for k in range(9)], .05)
    group("gold")
    lumps("gold", [((-1.0 + rnd.gauss(0, .5), -4.15 + rnd.gauss(0, .22), .07), rnd.uniform(.09, .17)) for _ in range(15)], .13, 1, .012)
    scatter(330, ((0, 0, 1.3), (1, -2.5, .8), (2.8, 0, .8), (0, 2.7, .8), (-2.4, -2.2, .6)), 2)
# STAGES-END

# ---------------------------------------------------------------- picture
mine = [o for o in scene.objects if o.type == "MESH"]
deps = bpy.context.evaluated_depsgraph_get()
for label, some in (("feet", [o for o in mine if o["group"] == "feet"]), ("shaft", [o for o in mine if o["group"] == "shaft"]), ("all", mine)):
    pts = [o.matrix_world @ v.co for o in some for v in o.evaluated_get(deps).data.vertices]
    print(f"SIZE {label} " + " ".join(f"{f(q[i] for q in pts):.2f}" for i in range(3) for f in (min, max)))
print(f"BUILT {time.process_time():.0f} s")
print("PIECES", len(mine))
world = bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = True
tree = world.node_tree
tree.nodes.clear()
bg, outw = tree.nodes.new("ShaderNodeBackground"), tree.nodes.new("ShaderNodeOutputWorld")
co, sep, ramp = (tree.nodes.new(n) for n in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeValToRGB"))
ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = .25, .95
half = tree.nodes.new("ShaderNodeMapRange")
half.inputs[1].default_value = -1
for a, b in ((co.outputs["Generated"], sep.inputs[0]), (sep.outputs[2], half.inputs[0]), (half.outputs[0], ramp.inputs[0]), (ramp.outputs[0], bg.inputs[0]), (bg.outputs[0], outw.inputs[0])):
    tree.links.new(a, b)
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
scene.collection.objects.link(sun)
eye = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
scene.collection.objects.link(eye)
scene.camera = eye
cam = eye.data

scene.render.engine = "CYCLES"
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
scene.cycles.use_adaptive_sampling, scene.cycles.adaptive_threshold, scene.cycles.adaptive_min_samples = True, .06, 6
scene.cycles.max_bounces = 3
scene.view_settings.view_transform = "Standard"
TURNS = {"front": (0, 0), "left": (0, 90), "back": (0, 180), "right": (0, 270), "corner": (38, 45), "rear": (38, 225), "game": (38, 45)}
# One size and one ground line for the four sides of every stage.
SIDE = {"front": (-.6, 0), "back": (-.6, 0), "left": (0, 0), "right": (0, 0), "corner": (-.8, -.3), "rear": (-.8, -.3)}


def spot(pitch, turn):
    p, a = math.radians(pitch), math.radians(turn)
    return Vector((math.sin(a) * math.cos(p), -math.cos(a) * math.cos(p), math.sin(p)))


def light(turn, scene_):
    """Flat and even for the modeller, an overcast day with a low sun for the game."""
    lo, hi, power = ((.10, .11, .12, 1), (.55, .60, .66, 1), .75) if scene_ else ((.60, .59, .58, 1), (1, 1, 1, 1), .80)
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = lo, hi
    bg.inputs[1].default_value = power
    sun.data.energy, sun.data.angle = (3.9, .10) if scene_ else (1.9, .6)
    sun.data.color = (1, .93, .83) if scene_ else (1, 1, 1)
    way = spot(48, turn - 62) if scene_ else spot(48, turn - 32)
    sun.rotation_euler = way.to_track_quat("Z", "Y").to_euler()


def look(middle, view, dist):
    way = spot(*TURNS[view])
    eye.location = Vector(middle) + way * dist
    eye.rotation_euler = way.to_track_quat("Z", "Y").to_euler()


for view in VIEWS:
    if view == "game":
        import ground
        ground.make(TEX, DWARVES, STAGE)
        cam.type, cam.angle = "PERSP", math.radians(54)
        dist = 14 / math.tan(math.radians(27))
        a = math.radians(45)
        look((-.4 * math.sin(a), .4 * math.cos(a), 1.2), view, dist)
        scene.render.film_transparent = False
        scene.render.resolution_x, scene.render.resolution_y = PIXELS, round(PIXELS * 9 / 16)
        light(45, True)
    else:
        cam.type, cam.ortho_scale = "ORTHO", 11.2 if TURNS[view][0] == 0 else 11.2
        look((*SIDE[view], 3.75 if TURNS[view][0] == 0 else 3.0), view, 40)
        scene.render.film_transparent = True
        scene.render.resolution_x = scene.render.resolution_y = PIXELS
        light(TURNS[view][1], False)
    scene.render.filepath = f"{OUT}/{view}.png"
    bpy.ops.render.render(write_still=True)
