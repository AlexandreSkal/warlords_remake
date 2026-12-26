"""Levels 2 and 3 of the Quarry as a Blender solid (T432, T393), out of the very code of level 1.

    blender -b --factory-startup -t 16 -P build_level.py -- build <level-3.blend> <checkout with unreal SourceArt> <warlords-media>
    blender -b <level-3.blend> -t 8 -P build_level.py -- <view as in character.py> <out.png> <checkout> <warlords-media> [scale of the picture, 1]

`--level 2` straight after the `--` makes level 2; without it the script makes level 3.

Rock, wood, cart, sign, ladder, kegs, boulders, meadow and dwarves run from character.py itself; only
what the larger quarry changes is written here. Numbers in brackets are the parts of "Level 3" in
wbc2-details.md; "Level 2" there says which of them level 2 has. Coordinates as in character.py: metres, front -Y, right +X, ground 0.
render_level.sh runs it all; stages_level.py makes the ruin and the half restored stage (T399).
"""
import math
import sys
from pathlib import Path

SOURCE = (Path(__file__).resolve().parent / "character.py").read_text()

# [4] centre and heading of the tongue, in degrees: a fan before the cut
CARTS = [(-.40, -2.70, -116), (-2.17, -1.69, -136), (-3.42, -.22, -153)]
# [3] a point on the ground before the rock, the way the ladder looks, how high it reaches, rungs
LADDERS = [((-.34, .60), (0, 1), 3.05, 7), ((-3.1, 1.15), (.80, .60), 2.75, 6), ((4.10, -1.45), (-.50, .866), 2.75, 9)]
# [5] place, turn in degrees; the third stands on the large boulder
SIGNS = [(1.89, -2.57, 0), (3.72, -2.12, 50), (-3.02, 2.95, -48)]
# [6] kegs: x, y, radius, height, turn
KEGS = [(-1.30, 1.02, .30, .82, .4), (-.90, .64, .21, .57, 1.9), (2.76, -2.14, .21, .57, .9), (3.14, -1.92, .26, .72, 2.2),
        (4.80, -.86, .30, .82, 1.2), (5.10, -.34, .23, .63, .2)]
LEVEL = 3
if "--level" in sys.argv:
    at = sys.argv.index("--level")
    LEVEL = int(sys.argv[at + 1])
    del sys.argv[at:at + 2]
assert LEVEL in (2, 3), LEVEL
if LEVEL == 2:  # the first cart, the ladder in the cut and the first sign stand as at level 1
    CARTS = [(-1.20, -1.62, -120), (-3.12, -.42, -147)]
    LADDERS = [((-.34, .60), (0, 1), 2.55, 6), ((4.10, -1.45), (-.50, .866), 2.35, 9)]
    SIGNS = SIGNS[:2]
    KEGS = [(-1.20, .86, .30, .82, .4), (-.78, .50, .21, .57, 1.9), (2.72, -2.18, .21, .57, .9), (3.16, -1.94, .26, .72, 2.2)] + KEGS[4:]
KEEP_OUT = []  # x, y, radius: no larger loose stone here
CLEAR = 1.25 if LEVEL == 2 else .8  # how much of a stone's radius stays off them


def free(x, y, r):
    if r < .11:
        return True
    for cx, cy, turn in CARTS:
        a = math.radians(turn)
        u = (x - cx) * math.cos(a) + (y - cy) * math.sin(a)
        v = -(x - cx) * math.sin(a) + (y - cy) * math.cos(a)
        if abs(u) < 1.25 + r * .7 and abs(v) < .80 + r * .7:
            return False
    return all(math.hypot(x - a, y - b) > c + r * CLEAR for a, b, c in KEEP_OUT + [k[:3] for k in KEGS])


def surface(*names):
    """What stands of these objects, to lean on."""
    from mathutils.bvhtree import BVHTree
    verts, faces = [], []
    for o in bpy.data.objects:
        if o.name.split(".")[0] in names:
            n = len(verts)
            verts += [v.co.copy() for v in o.data.vertices]
            faces += [tuple(n + i for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(verts, faces)


def lean(rock, start, look, high, rungs):
    """A ladder whose head touches the rock and that nowhere runs into it."""
    look = Vector((*look, 0)).normalized()
    side = Vector((-look.y, look.x, 0)) * .24
    start = Vector((*start, 0))

    def room(z):  # from the start to the rock at this height
        hits = [rock.ray_cast(start + side * s + Vector((0, 0, z)), look, 8)[3] for s in (-1, 0, 1)]
        return min(h if h is not None else 8 for h in hits) - .07

    levels = [high * (i + 1) / 24 for i in range(24)]
    head = min(room(z) for z in levels[-3:])
    assert head < 5, "the ladder finds no rock at its head"
    foot = head - high * .26
    for z in levels[:-3]:
        foot = min(foot, (room(z) - head * z / high) / (1 - z / high))
    a, b = start + look * foot, start + look * head + Vector((0, 0, high))
    print("ladder: foot", [round(v, 2) for v in a], "head", [round(v, 2) for v in b])
    KEEP_OUT.append((a.x, a.y, .30))
    side.normalize()
    end = b + (b - a).normalized() * .22
    for s in (-1, 1):
        pole(LADDER, a + side * .24 * s, end + side * .24 * s + Vector((0, 0, rnd.uniform(-.05, .05))), .085, .085)
    for i in range(rungs):
        c = a + (b - a) * (.09 + .87 * i / (rungs - 1)) - look * .045
        pole(LADDER, c - side * .307 + Vector((0, 0, rnd.uniform(-.012, .012))), c + side * .307, .06, .07)


def made(name, part):
    """Run a part; the new objects, its pieces called `name`, so that a later stage finds them."""
    before = set(bpy.data.objects)
    part()
    new = set(bpy.data.objects) - before
    for o in new:
        if o.parent == mine and o.type == "MESH":
            o.name = name
    return new


def build_level():
    global sign_foot
    hill()
    floor()
    rock = surface("hill")
    for i, spec in enumerate(LADDERS):
        made(f"ladder-{i + 1}", lambda: lean(rock, *spec))
    loose_stone()
    top = surface("boulder")
    for i, (x, y, turn) in enumerate(SIGNS):
        hit = top.ray_cast(Vector((x, y, 9)), Vector((0, 0, -1)))[0]
        z = hit.z - .32 if hit else 0  # the post stands in a crack of the boulder
        place = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Translation((-1.89, 2.57, 0))
        for o in made(f"sign-{i + 1}", sign):
            o.matrix_basis = place @ o.matrix_basis
    for i, (x, y, turn) in enumerate(CARTS):
        for o in made(f"cart-{i + 1}", cart):
            if o.parent == mine and o.type == "EMPTY":
                o.name = f"cart-{i + 1}"
                o.location, o.rotation_euler.z = (x, y, 0), math.radians(turn)
    for keg in KEGS:
        barrel(*keg)
    hill(1)  # hidden: the hills of the ruin and of the half restored quarry, for stages_level.py
    hill(2)


def swap(old, new):
    global SOURCE
    assert SOURCE.count(old) == 1, (SOURCE.count(old), old)
    SOURCE = SOURCE.replace(old, new)


def pick(two, three):
    return two if LEVEL == 2 else three


# [1] the hill: the same foot, 3.9 or 5 m high instead of 3.2, steeper at the left, with a lower second top there
swap("MIDDLE = 1.0 ", pick("MIDDLE = .6 ", "MIDDLE = .2 "))
swap("(.55, 2.45), 3.2\n", pick("(.58, 2.62), 3.9\n", "(.60, 2.80), 5.0\n"))
swap("BITE, BITE_R = (-.35, .25), 1.52", pick("BITE, BITE_R = (-.35, .32), 1.53", "BITE, BITE_R = (-.35, .40), 1.55"))
swap("whole = HEIGHT * (1 - np.minimum(k, 1.2) ** 1.75)",
     pick("whole = HEIGHT * (1 - np.minimum(k, 1.2) ** (1.85 + 1.5 * smooth(.3, -1.3, x)))\n"
     "    whole = whole + .20 * np.exp(-((x + .80) / .46) ** 2 - ((y - 2.75) / .6) ** 2) - .24 * np.exp(-((x + .15) / .24) ** 2 - ((y - 2.75) / .9) ** 2)",
     "whole = HEIGHT * (1 - np.minimum(k, 1.2) ** (2.0 + 2.6 * smooth(.3, -1.3, x)))\n"
     "    whole = whole + .36 * np.exp(-((x + .80) / .46) ** 2 - ((y - 2.95) / .6) ** 2) - .30 * np.exp(-((x + .10) / .24) ** 2 - ((y - 2.95) / .9) ** 2)"))
# ruin and half restored: the brow comes down from higher, so more of it lies in the cut
swap("((2.12, .42, 3.2, 1.90, .70), (2.62, .14, 6.5, 1.40, .74))", pick("((2.45, .44, 3.3, 2.20, .75), (3.15, .15, 6.5, 1.58, .78))", "((2.95, .46, 3.4, 2.55, .80), (3.95, .16, 6.5, 1.80, .82))"))
swap("smooth(1.6, 2.0, v[:, 2])", pick("smooth(1.9, 2.35, v[:, 2])", "smooth(2.3, 2.8, v[:, 2])"))
# [2] cut and scar reach up the higher wall
swap("smooth(2.5, 2.2, np.hypot", pick("smooth(2.7, 2.4, np.hypot", "smooth(2.9, 2.55, np.hypot"))
swap("lip = smooth(2.45, 2.05,", pick("lip = smooth(2.6, 2.2,", "lip = smooth(2.75, 2.35,"))
# loose stone keeps clear of carts, kegs and ladders
swap("    size = np.array([rnd.uniform(.95, 1.2)", "    if not free(x, y, r):\n        return\n    size = np.array([rnd.uniform(.95, 1.2)")
swap("            s = rnd.uniform(.20, .30)\n", "            s = rnd.uniform(.20, .30)\n            if not free(x + inward.x * .42, y + inward.y * .42, s):\n                continue\n")
# the higher hill swells at its foot: the skirt lies further out, the mouth gets blocks of its own [7]
swap("x, y = x - inward.x * .13, y - inward.y * .13", pick("x, y = x - inward.x * .24, y - inward.y * .24", "x, y = x - inward.x * .34, y - inward.y * .34"))
swap("(.18, -.72, .22), (.62, 1.05, .22)", pick("(.18, -.72, .22), (.62, 1.05, .22), (.62, -1.02, .29), (.98, -1.38, .28), (.40, -.10, .26), (.15, .78, .24), (1.48, -1.92, .30), (2.04, -1.96, .30), (2.46, -1.80, .27), (3.30, -1.46, .27), (4.30, -1.26, .24)",
     "(.18, -.72, .22), (.62, 1.05, .22), (.62, -1.02, .31), (.28, -1.12, .23), (.98, -1.38, .28), (.40, -.10, .26), (-2.02, .92, .30), (-1.72, 1.28, .33), (-2.0, 1.62, .27), (.15, .78, .30), (.02, .22, .26), (.22, -.38, .31), (1.02, -1.78, .34), (1.48, -1.98, .30), (2.04, -2.02, .33), (2.46, -1.84, .27), (3.30, -1.50, .27), (4.30, -1.30, .24), (-.45, .35, .09)"))
swap("-.45 + d * np.cos(t) * 1.05, .25 + d * np.sin(t) * 1.15", "-.45 + d * np.cos(t) * 1.15, .35 + d * np.sin(t) * 1.25")
start = SOURCE.index("    hill()\n    floor()\n")
SOURCE = SOURCE[:start] + "    build_level()\n" + SOURCE[SOURCE.index("    bpy.ops.wm.save_as_mainfile"):]
# the pictures: the pixels per metre of level 1 on a larger sheet; the camera of `game` is that of level 1
swap("np.array([-2.0, -4.2])", "np.array([-2.6, -3.8])")
swap("smooth(6.6, 3.8,", "smooth(7.4, 4.6,")
swap("0, side, 2.6, (2048, 2048)", "0, side, 3.3, (2309, 2309)")
swap('(0, 0, 1.5, (1536, 614))', pick('(0, 0, 2.05, (1731, 740))', '(0, 0, 2.55, (1731, 890))'))
swap('(38, 0, .9, (1536, 1010))', pick('(38, 0, .95, (1731, 1130))', '(38, 0, 1.25, (1731, 1270))'))
swap('(38, 180, .9, (1536, 1010))', pick('(38, 180, .75, (1731, 1130))', '(38, 180, .75, (1731, 1270))'))
swap('"ORTHO", 11.0', '"ORTHO", 12.4')
exec(compile(SOURCE, "character.py", "exec"), globals())
