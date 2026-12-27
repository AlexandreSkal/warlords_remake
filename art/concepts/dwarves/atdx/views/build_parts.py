"""Throne, standard, pole, hammer and shield of the Titan as solids, from four sides (T518).

    blender -b --factory-startup -P build_parts.py -- <textures> <out_dir> <pictures> [pixels] [samples]

`pictures`: a list like `throne:front,hammer:left,seat:corner`. PARTS are the pieces; `seat:` is
throne, standard and both poles together. Metres at the scale of VA02 (5.6 m from soles to tip),
front -Y, measured on character-front.png (324 px of 1932 = 1 m); depths come from the side of
sheet.png, whose heights do not agree with the front: the front wins.
Materials and shapes: ../../../common/solid.py. Lights and camera: ../../asca/build_machine.py.
"""
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "common"))
import solid as S  # noqa: E402
from solid import M, Nodes, box, finish, group, lathe, rod, stud, tube  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] + [None] * 2
TEX, OUT, VIEWS, PIXELS, SAMPLES = args[0], args[1], args[2], int(args[3] or 2048), int(args[4] or 40)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
random.seed(7)


# ---------------------------------------------------------------- materials
def cloth(name, colour, weave=170):
    n = Nodes(name)
    dark = tuple(v * .55 for v in colour) + (1,)
    c = n.mix(n.ramp(n.noise(5, 6), .3, .75), dark, (*colour, 1))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(26, 5), .62, .75), .25), c, tuple(min(1, v * 1.5 + .03) for v in colour) + (1,))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.crease(.05), .35, .95), .6), c, tuple(v * .2 for v in colour) + (1,))
    return n.finish(c, .92, 0, n.math("ADD", n.noise(weave, 2), n.math("MULTIPLY", n.noise(7, 3), 1.5)), .3, .006)


def plain(name, dark, light, rough, metal=0, scale=9):
    n = Nodes(name)
    c = n.mix(n.ramp(n.noise(scale, 6), .3, .72), (*dark, 1), (*light, 1))
    c = n.mix(n.math("MULTIPLY", n.edge(.012), .45), c, tuple(min(1, v * 1.7 + .04) for v in light) + (1,))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.crease(.04), .3, .95), .65), c, tuple(v * .25 for v in dark) + (1,))
    return n.finish(c, rough, metal, n.noise(scale * 2, 5), .25, .008)


S.materials(TEX, (.028, .115, .392, 1))
M.update({
    "orange": S.wood("orange", (.27, .070, .010, 1), (.68, .215, .036, 1), (.82, .38, .11, 1), .5, 0),
    "bright": S.wood("bright", (.32, .095, .015, 1), (.76, .270, .050, 1), (.86, .43, .14, 1), .5, 0),
    "red": S.wood("red", (.10, .014, .008, 1), (.32, .050, .022, 1), (.36, .11, .06, 1), .6, 0),
    "shieldwood": S.wood("shieldwood", (.055, .010, .007, 1), (.185, .034, .020, 1), (.30, .09, .05, 1), .9, 0),
    "haft": S.wood("haft", (.09, .035, .014, 1), (.27, .115, .05, 1), (.42, .22, .11, 1), 1.2, 0),
    "dark": plain("dark", (.075, .078, .084), (.17, .174, .182), .48, .75, 6),
    "steel": plain("steel", (.17, .174, .182), (.34, .345, .355), .58, .7, 7),
    "blue": cloth("blue", (.018, .078, .290)),
    "disc": plain("disc", (.010, .044, .165), (.020, .082, .290), .62),
    "purple": cloth("purple", (.070, .016, .105)),
    "bone": plain("bone", (.46, .44, .39), (.72, .70, .64), .7),
    "forged": plain("forged", (.10, .103, .108), (.25, .253, .26), .45, .75, 8),
    "slate": plain("slate", (.012, .018, .032), (.030, .042, .066), .55),
    "leather": plain("leather", (.030, .014, .008), (.095, .046, .024), .7, 0, 14),
})


# ---------------------------------------------------------------- shapes
def clip(outline, lo, hi):
    """The part of a convex (u, v) outline between two u."""
    for keep, at in ((lambda q: q[0] >= lo, lo), (lambda q: q[0] <= hi, hi)):
        out = []
        for a, b in zip(outline, outline[1:] + outline[:1]):
            if keep(a):
                out.append(a)
            if keep(a) != keep(b):
                f = (at - a[0]) / (b[0] - a[0])
                out.append((at, a[1] + f * (b[1] - a[1])))
        outline = out
    return outline


def slab(mat, outline, lo, hi, plane="xz", grain=(0, 0, 1), bevel=.010, uneven=.008):
    """A flat piece: outline in x and z between two y ("xz"), or in y and z between two x ("yz")."""
    n = len(outline)
    put = (lambda u, v, d: (u, d, v)) if plane == "xz" else (lambda u, v, d: (d, u, v))
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    return finish([put(u, v, d) for d in (lo, hi) for u, v in outline], faces, mat, grain, bevel=bevel, uneven=uneven)


def planks(mat, outline, cuts, lo, hi, plane="xz", gap=0):
    """Upright planks that fill an outline; their bevels make the joints, no light goes through."""
    for a, b in zip(cuts, cuts[1:]):
        d = random.uniform(-.004, .004)
        slab(mat, clip(outline, a + gap / 2, b - gap / 2), lo + d, hi + d, plane, bevel=.007, uneven=.006)


def mirror(points):
    return [(-x, z) for x, z in reversed(points)]


def spline(points, steps=9):
    p = [Vector(points[0])] + [Vector(q) for q in points] + [Vector(points[-1])]
    out = []
    for i in range(1, len(p) - 2):
        for k in range(steps):
            t = k / steps
            out.append(.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t
                             + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    return out + [p[-2]]


def horn(side, points, r, lean, y):
    """An iron claw through (x, z) points, in a round collar, thin to its tip."""
    n = len(points) - 1
    path = spline([(side * x, y + lean * (i / n) ** 1.5, z) for i, (x, z) in enumerate(points)])
    m = len(path) - 1
    tube("dark", path, [max(.004, r * (1 - (i / m) ** 1.35)) for i in range(m + 1)], 28)
    t = (path[2] - path[0]).normalized()
    lathe("dark", path[0] - t * .012, t, [(0, r * .9), (0, r * 1.28), (.028, r * 1.28), (.038, r * 1.05), (.038, r * .8)], 40)


def tee(mat, c, y, w, top, head, foot, shaft):
    """The T-shaped hammer of the banners and discs, through or on a face: y is its (low, high)."""
    box(mat, (c - w, c + w), y, (head, top), bevel=.006, uneven=.004)
    box(mat, (c - shaft, c + shaft), y, (foot, head + .002), bevel=.005, uneven=.003)
    box(mat, (c - shaft * .9, c + shaft * .9), y, (top - .002, top + .016), bevel=.004, uneven=0)


def crossed(at, size, y, head, haft):
    """One hammer crossed with one single-bladed axe, on a face; y is its (low, high)."""
    x0, z0 = at
    for lean, kind in ((1, "hammer"), (-1, "axe")):  # hammer head up left, axe up right, seen from -Y
        turn = Matrix.Rotation(math.radians(40 * lean), 2)
        spot = lambda u, v: tuple(Vector((x0, z0)) + turn @ Vector((u, v)) * size)
        lift = .004 if kind == "axe" else 0
        lo, hi = y[0] - lift, y[1]
        slab(haft, [spot(*p) for p in ((-.055, -.62), (.055, -.62), (.055, .60), (-.055, .60))], lo, hi, grain=(turn[0][1], 0, turn[1][1]), bevel=.004, uneven=0)
        if kind == "hammer":
            shape = [(-.29, .36), (.29, .36), (.29, .66), (-.29, .66)]
        else:  # the blade points outwards
            arc = [(.12 + .40 * math.cos(a), .46 + .40 * math.sin(a)) for a in (math.radians(d) for d in range(-68, 69, 8))]
            shape = [(-.13, .34), (.10, .36)] + arc + [(.10, .57), (-.13, .59)]
        slab(head, [spot(*p) for p in shape], lo - .006, hi, bevel=.005, uneven=0)


# ---------------------------------------------------------------- throne: back, seat, arms, platform, horns
F, D = 1.717, .714            # top of the platform; middle of the back, front to back
B = F - .032                  # foot of the throne, on the boards inside the rim
FRONT, REAR = D - .125, D + .125
group("throne")
# Platform: a square frame with a raised rim, boards inside
for y in ((-.88, -.76), (.76, .88)):
    box("bright", (-.69, .69), y, (1.48, F), bevel=.014, uneven=.010)
for x in ((-.69, -.57), (.57, .69)):
    box("bright", x, (-.757, .757), (1.483, F - .004), bevel=.014, uneven=.010)
for k in range(5):
    box("orange", (-.567 + k * .2268 + .003, -.567 + (k + 1) * .2268 - .003), (-.757, .757), (1.53, F - .028), bevel=.008, uneven=.005)
# Back: tall middle board between two lower side boards, in planks
middle = [(-.34, B), (.34, B), (.34, 3.475), (.139, 4.03), (-.139, 4.03), (-.34, 3.475)]
planks("orange", middle, [-.34, -.205, -.07, .07, .205, .34], FRONT, REAR)
wing = [(-.68, B), (-.340, B), (-.340, 3.49), (-.405, 3.728), (-.505, 3.475), (-.59, 2.87), (-.665, 2.0)]
for w, cuts in ((wing, [-.68, -.51, -.340]), (mirror(wing), [.340, .51, .68])):
    planks("orange", w, cuts, FRONT + .012, REAR - .012)
rows = [(.095, 3.96), (.135, 3.85), (.18, 3.72), (.23, 3.59), (.285, 3.45)]
rows += [(.435, 3.50), (.475, 3.26), (.505, 3.03), (.535, 2.80), (.56, 2.55), (.585, 2.30), (.605, 2.06), (.62, 1.82)]
for x, z in rows:
    for s in (-1, 1):
        inset = 0 if x < .33 else .012
        stud("dark", (s * x, FRONT + inset, z), (0, -1, 0), .022, .7)
        stud("dark", (s * x, REAR - inset, z), (0, 1, 0), .022, .7)
for s in (-1, 1):
    for pts, r in (([(.47, 3.45), (.555, 3.62), (.592, 3.80), (.565, 4.05)], .050),
                   ([(.525, 3.20), (.62, 3.39), (.675, 3.61), (.654, 3.885)], .054),
                   ([(.565, 2.94), (.672, 3.14), (.734, 3.38), (.72, 3.66)], .056)):
        horn(s, pts, r, .10, D)
    for pts in ([(.15, 3.95), (.215, 3.945), (.255, 3.995), (.262, 4.09)], [(.205, 3.79), (.28, 3.785), (.325, 3.835), (.333, 3.935)],
                [(.265, 3.63), (.325, 3.61), (.362, 3.65), (.37, 3.735)]):
        horn(s, pts, .030, .02, D)
# Purple cloth: pointed cushion, seat, inside of the arms
slab("purple", [(-.30, 2.10), (.30, 2.10), (.30, 3.02), (.19, 3.45), (.03, 3.83), (-.03, 3.83), (-.19, 3.45), (-.30, 3.02)], FRONT - .055, FRONT + .01, bevel=.026, uneven=.012)
box("purple", (-.428, .428), (-.25, FRONT), (F - .02, 2.0), bevel=.03, uneven=.012)
box("purple", (-.428, .428), (-.275, FRONT - .03), (1.99, 2.12), bevel=.045, uneven=.015)
arm = [(-.28, B), (FRONT + .01, B), (FRONT + .01, 2.86), (-.28, 2.27)]
for s in (-1, 1):
    side = lambda a, b: sorted((s * a, s * b))
    planks("orange", arm, [-.28 + k * (FRONT + .29) / 6 for k in range(7)], *side(.455, .635), "yz")
    slab("purple", [(-.20, 2.05), (FRONT, 2.05), (FRONT, 2.72), (-.20, 2.22)], *side(.425, .458), "yz", bevel=.010, uneven=.006)
    # Frame of the arm: front post, sloping cap, rear post
    slab("bright", [(-.30, B), (-.18, B), (-.18, 2.315), (-.30, 2.258)], *side(.432, .662), "yz", bevel=.013)
    slab("bright", [(-.31, 2.245), (FRONT, 2.838), (FRONT, 2.945), (-.31, 2.352)], *side(.428, .666), "yz", (0, .83, .55), bevel=.015)
    slab("bright", [(FRONT - .10, B), (FRONT, B), (FRONT, 2.84), (FRONT - .10, 2.785)], *side(.62, .655), "yz", bevel=.008, uneven=.005)
    for y, z in ((-.24, 1.80), (-.24, 2.14), (FRONT - .05, 1.80), (FRONT - .05, 2.14), (FRONT - .05, 2.48)):
        stud("dark", (s * .660 if y < 0 else s * .653, y, z), (s, 0, 0), .021, .7)
    for k in range(5):
        y = -.22 + k * .185
        stud("dark", (s * .664, y, 2.298 + (y + .31) * .66), (s, 0, 0), .021, .7)
    for z in (1.79, 1.96, 2.14):
        stud("dark", (s * .547, -.30, z), (0, -1, 0), .021, .7)
    # Disc in the team colour, pale hammer
    lathe("disc", (s * .630, .14, 2.03), (s, 0, 0), [(0, .20), (0, .232), (.045, .235), (.054, .228), (.054, .001)], 96)
    lathe("disc", (s * .630, .14, 2.03), (s, 0, 0), [(0, .235), (.050, .240), (.058, .236), (.058, .219), (.050, .217)], 96, open_=True)
    for k in range(8):
        a = math.radians(45 * k + 22.5)
        stud("dark", (s * .683, .14 + .195 * math.cos(a), 2.03 + .195 * math.sin(a)), (s, 0, 0), .012, .7)
    x = side(.680, .700)
    slab("bone", [(.14 - .112, 2.075), (.14 + .112, 2.075), (.14 + .112, 2.135), (.14 - .112, 2.135)], *x, "yz", (0, 1, 0), bevel=.006, uneven=.003)
    slab("bone", [(.14 - .032, 1.905), (.14 + .032, 1.905), (.14 + .032, 2.077), (.14 - .032, 2.077)], *x, "yz", bevel=.006, uneven=.003)
    slab("bone", [(.14 - .028, 2.133), (.14 + .028, 2.133), (.14 + .028, 2.150), (.14 - .028, 2.150)], *x, "yz", bevel=.004, uneven=0)
# Great disc behind
c = Vector((0, REAR - .005, 2.635))
lathe("disc", c, (0, 1, 0), [(0, .36), (0, .390), (.040, .392), (.048, .385), (.048, .001)], 128)
lathe("disc", c, (0, 1, 0), [(0, .392), (.044, .398), (.053, .394), (.053, .374), (.044, .371)], 128, open_=True)
for k in range(12):
    a = math.radians(30 * k)
    stud("dark", c + Vector((.345 * math.sin(a), .047, .345 * math.cos(a))), (0, 1, 0), .014, .7)
tee("bone", 0, (REAR + .038, REAR + .064), .114, 2.690, 2.614, 2.436, .030)
for x, z in ((0, 2.835), (.10, 2.805), (-.10, 2.805), (.174, 2.745), (-.174, 2.745)):
    stud("bone", (x, REAR + .043, z), (0, 1, 0), .026, .8)

# ---------------------------------------------------------------- standard: cone, pole, bar, banners, anvil
group("standard")
lathe("dark", (0, D, 3.985), (0, 0, 1), [(0, .11), (0, .166), (.05, .166), (.095, .150), (.105, .138), (.28, .108), (.30, .102), (.49, .074), (.505, .070), (.505, .05)], 72)
for z, r in ((4.06, .157), (4.21, .120), (4.42, .085)):
    for a in range(4):
        n = Vector((math.sin(a * math.pi / 2), -math.cos(a * math.pi / 2), 0))
        stud("steel", Vector((0, D, z)) + n * r, n, .024, .7)
rod("red", (0, D, 4.46), (0, D, 5.34), .058)
rod("red", (-.58, D, 5.254), (.58, D, 5.254), .046)
for n in (-1, 1):  # iron boss where pole and bar cross
    lathe("dark", (0, D + n * .040, 5.300), (0, n, 0), [(0, .072), (.012, .072), (.036, .055), (.046, .028), (.048, .001)], 40)
rod("red", (0, D, 5.50), (0, D, 5.594), .044, .040)
top = [(-.24, 5.306), (.24, 5.306), (.355, 5.470), (.355, 5.540), (-.355, 5.540), (-.355, 5.470)]
slab("dark", top, D - .085, D + .085, grain=(1, 0, 0), bevel=.012, uneven=.010)
for s in (-1, 1):
    at = Vector((s * .565, D, 5.254))
    t = Vector((s, 0, 0))
    lathe("dark", at, t, [(0, .05), (0, .088), (.008, .099), (.030, .099), (.038, .088), (.038, .05)], 56)
    lathe("dark", at + t * .034, t, [(0, .040), (0, .050), (.030, .056), (.034, .074), (.080, .070), (.088, .052), (.264, .003)], 6)
    # Banner: cloth with a swallow tail and soft folds, a sewn hem
    lo, hi = .154, .533
    fold = lambda u, z: D + .016 * math.sin(u * 8.5 + 1.1) * min(1, (5.21 - z) * 1.6)
    nu, nv, verts = 32, 60, []
    for i in range(nu + 1):
        u = i / nu
        low = 4.03 + .28 * (1 - abs(2 * u - 1))
        for j in range(nv + 1):
            z = 5.213 + (low - 5.213) * j / nv
            verts.append((s * (lo + (hi - lo) * u * (1 - .03 * j / nv) + .006 * j / nv), fold(u, z), z))
    o = finish(verts, [(i * (nv + 1) + j, i * (nv + 1) + j + 1, (i + 1) * (nv + 1) + j + 1, (i + 1) * (nv + 1) + j) for i in range(nu) for j in range(nv)], "blue")
    m = o.modifiers.new("t", "SOLIDIFY")
    m.thickness, m.offset = .018, 0
    line = lambda i, j: Vector(verts[i * (nv + 1) + j])
    edge = [line(0, j) for j in range(nv + 1)] + [line(i, nv) for i in range(1, nu)] + [line(nu, j) for j in range(nv, -1, -1)]
    tube("blue", edge, .0125, 10)
    tube("blue", [line(i, 0) + Vector((0, 0, .012)) for i in range(nu + 1)], .020, 12)
    c = s * .348
    tee("bone", c, (D - .034, D + .034), .0925, 4.736, 4.681, 4.505, .019)
    for x, z in ((0, 4.89), (.068, 4.866), (-.068, 4.866), (.123, 4.823), (-.123, 4.823)):
        for n in (-1, 1):
            stud("bone", (c + x, D + n * .010, z), (0, n, 0), .022, 1.1)

# ---------------------------------------------------------------- one carrying pole; the other is the same
for name, x in (("pole", -.65), ("pole-2", .65)):
    group(name)
    z = 1.420
    rod("red", (x, -1.075, z), (x, 1.415, z), .058, segs=48)
    for y in (-1.133, 1.477):
        steps = [math.pi * k / 32 for k in range(33)]
        tube("dark", [(x, y - .092 * math.cos(f), z) for f in steps], [max(.0008, .092 * math.sin(f)) for f in steps], 56, (0, 1, 0))
    lathe("dark", (x, -1.200, z), (0, -1, 0), [(0, .03), (0, .050), (.022, .050), (.028, .044), (.576, .003)], 40)

# ---------------------------------------------------------------- hammer, upright, its emblem to the front
group("hammer")
Z = 3.0
box("forged", (-.165, .165), (-.124, .124), (Z, Z + .24), bevel=.016, uneven=.008)
for s in (-1, 1):
    box("slate", (-.140, .140), sorted((s * .110, s * .126)), (Z + .028, Z + .212), bevel=.004, uneven=0)
    for x, z in (((-.156, .156), (Z + .008, Z + .030)), ((-.156, .156), (Z + .210, Z + .232)), ((-.156, -.132), (Z + .02, Z + .22)), ((.132, .156), (Z + .02, Z + .22))):
        box("steel", x, sorted((s * .112, s * .140)), z, bevel=.007, uneven=0)
before = set(scene.objects)
crossed((0, Z + .112), .145, (-.138, -.124), "gold", "gold")
bpy.context.view_layer.update()
for o in set(scene.objects) - before:  # the same emblem on the other face
    twin = o.copy()
    scene.collection.objects.link(twin)
    twin.matrix_world = Matrix.Rotation(math.pi, 4, "Z") @ o.matrix_world
box("gold", (-.056, .056), (-.056, .056), (Z - .085, Z - .004), bevel=.012, uneven=.004)
rod("leather", (0, 0, Z - .56), (0, 0, Z - .07), .040, .004)
for z in (Z - .115, Z - .505):
    lathe("dark", (0, 0, z), (0, 0, 1), [(-.014, .036), (-.014, .046), (.014, .046), (.014, .036)], 40, open_=True)
for k in range(9):  # turns of the leather grip
    z = Z - .465 + k * .038
    tube("leather", [(.0405 * math.cos(a), .0405 * math.sin(a), z + .038 * a / 2 / math.pi) for a in (2 * math.pi * i / 32 for i in range(33))], .0045, 8)
steps = [math.pi * k / 24 for k in range(25)]
tube("gold", [(0, 0, Z - .60 + .062 * math.cos(f)) for f in steps], [max(.0008, .062 * math.sin(f)) for f in steps], 48, (0, 0, -1))

# ---------------------------------------------------------------- shield, its face to the front
group("shield")
R, C = .345, Vector((0, 0, 3.0))
dome = lambda x, z: -.050 * (1 - (x * x + z * z) / R ** 2)
cuts = [-R, -.225, -.112, 0, .112, .225, R]
for a, b in zip(cuts, cuts[1:]):
    a, b, nu, nv, v = a, b, 6, 28, []
    for back in (0, .024):
        for i in range(nu + 1):
            x = a + (b - a) * i / nu
            h = math.sqrt(max(R * R - x * x, 1e-5))
            v += [C + Vector((x, dome(x, z) + back, z)) for z in (-h + 2 * h * j / nv for j in range(nv + 1))]
    k, w = (nu + 1) * (nv + 1), nv + 1
    f = [(i * w + j, (i + 1) * w + j, (i + 1) * w + j + 1, i * w + j + 1) for i in range(nu) for j in range(nv)]
    f += [tuple(q + k for q in reversed(p)) for p in f]
    ring = [j for j in range(w)] + [i * w + nv for i in range(1, nu + 1)] + [nu * w + j for j in range(nv - 1, -1, -1)] + [i * w for i in range(nu - 1, 0, -1)]
    f += [(p, q, q + k, p + k) for p, q in zip(ring, ring[1:] + ring[:1])]
    finish(v, f, "shieldwood", (0, 0, 1), bevel=.003)
lathe("steel", C, (0, 1, 0), [(-.022, .318), (-.030, .326), (-.026, .366), (-.012, .376), (.024, .376), (.036, .366), (.036, .326), (.028, .318)], 128, open_=True)
for k in range(16):
    a = math.radians(22.5 * k + 11.25)
    for y, n in ((-.027, -1), (.035, 1)):
        stud("steel", C + Vector((.347 * math.cos(a), y, .347 * math.sin(a))), (0, n, 0), .011, .8)
crossed((0, 2.985), .285, (-.064, -.030), "steel", "haft")
# Behind: two boards across, a leather strap for the forearm and a grip (ours: never seen in WBC2)
for z in (-.16, .16):
    box("shieldwood", (-.27, .27), (.004, .040), (3.0 + z - .030, 3.0 + z + .030), bevel=.008, uneven=.004)
    for x in (-.22, 0, .22):
        stud("dark", (x, .040, 3.0 + z), (0, 1, 0), .012, .8)
for z, r, high in ((.16, .024, .066), (-.16, .017, .052)):
    pts = [(-.075, 0), (-.06, .5), (-.035, .9), (0, 1), (.035, .9), (.06, .5), (.075, 0)]
    path = spline([(x, .036 + high * y, 3.0 + z) for x, y in pts], 5)
    t = [(p.x, p.y) for p in path]
    for dz in (-1, 0, 1):
        tube("leather", [(x, y, 3.0 + z + dz * r * .75) for x, y in t], r * .55, 12)

# ---------------------------------------------------------------- picture
world = bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value, bg.inputs[1].default_value = (.84, .84, .85, 1), .72

PARTS = {"seat": ("throne", "standard", "pole", "pole-2")}
TURNS = {"front": (0, 0), "left": (0, 90), "back": (0, 180), "right": (0, 270), "corner": (38, 35), "rear": (38, 215)}
lights = []
for angle, high, size in ((-.75, .85, 4), (.8, .5, 5), (0, .05, 6)):
    light = bpy.data.lights.new("soft", "AREA")
    light.size = size
    o = bpy.data.objects.new("soft", light)
    scene.collection.objects.link(o)
    lights.append((o, angle, high))
cam = bpy.data.cameras.new("cam")
cam.type = "ORTHO"
eye = bpy.data.objects.new("cam", cam)
scene.collection.objects.link(eye)
scene.camera = eye


def aim(part, view):
    """Show one part and put camera and lights round it; one size for all its sides."""
    names = PARTS.get(part, (part,))
    shown = [o for o in scene.objects if o.type == "MESH" and o["group"] in names]
    for o in scene.objects:
        if o.type == "MESH":
            o.hide_render = o not in shown
    deps = bpy.context.evaluated_depsgraph_get()
    pts = [o.matrix_world @ Vector(c) for o in shown for c in o.evaluated_get(deps).bound_box]
    lo, hi = (Vector([f(p[i] for p in pts) for i in range(3)]) for f in (min, max))
    middle, ortho = (lo + hi) / 2, max(hi - lo) / .88
    print("SIZE", part, [round(v, 3) for v in hi - lo])
    if view in ("corner", "rear"):
        ortho = (hi - lo).length / .92
    pitch, turn = (math.radians(a) for a in TURNS[view])

    def place(o, angle, high, dist):
        a = turn + angle
        spot = Vector((math.sin(a) * math.cos(high), -math.cos(a) * math.cos(high), math.sin(high)))
        o.matrix_world = Matrix.LocRotScale(middle + spot * dist, (-spot).to_track_quat("-Z", "Y"), None)

    for (o, angle, high), power in zip(lights, (300, 170, 130)):
        o.data.energy = power
        place(o, angle, high, 7)
    place(eye, 0, pitch, 20)
    cam.ortho_scale = ortho


scene.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
for kind in ("OPTIX", "HIP", "CUDA"):
    try:
        prefs.compute_device_type = kind
        prefs.get_devices()
        if any(d.type == kind for d in prefs.devices):
            for d in prefs.devices:
                d.use = d.type == kind
            scene.cycles.device = "GPU"
            break
    except TypeError:
        continue
print("DEVICE", scene.cycles.device)
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
scene.render.film_transparent = True
scene.render.resolution_x = scene.render.resolution_y = PIXELS
scene.view_settings.view_transform = "Standard"
for picture in VIEWS.split(","):
    part, view = picture.split(":")
    aim(part, view)
    scene.render.filepath = f"{OUT}/{part}-{view}.png"
    bpy.ops.render.render(write_still=True)
