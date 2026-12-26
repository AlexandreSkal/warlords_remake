"""Levels 2 and 3 of the Gold Mine as a Blender solid (T375), with their two stages (T391, T423).

    blender -b --factory-startup -P build_level.py -- <textures> <out_dir> <2|3|2-1|2-2|3-1|3-2> <pictures> [pixels] [samples] [dwarf glbs]

3-1 is the ruin of level 3, 3-2 the half restored one: stages_level.py takes the finished mine
apart, that of level 2 with stages_level_2.py.
pictures: a list of front, corner, rear (all at one scale), side-front, side-left,
side-back, side-right (the four sides, one frame for the three stages of a level) and game (the
scene, 28 m across as at level 1; 3:2, square at level 3). Sizes from scale/levels.py, parts
from wbc2-details.md. Feet, winding gear with its platform, trough, heap and carts run the
very code of build_mine.py with other places, so the levels cannot drift from the approved
one. Metres, front -Y, ground at 0.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
args = sys.argv[sys.argv.index("--") + 1:]
LEVEL, STAGE = (int(v) for v in (args[2] + "-3").split("-")[:2])
assert LEVEL in (2, 3) and STAGE in (1, 2, 3)
sys.argv = [*sys.argv[:sys.argv.index("--") + 1], *args[:2], str(STAGE), args[3].replace("side-", "side_"), *args[4:]]
SOURCE = (HERE / "build_mine.py").read_text()


def run(start, end, swap=()):
    """Run build_mine.py from `start` up to `end`, some of its numbers replaced."""
    text = SOURCE[SOURCE.index(start):]
    text = text[:text.index(end)]
    for old, new in swap:
        assert old in text, old
        text = text.replace(old, new)
    exec(compile(text, "build_mine.py", "exec"), globals())


run("import math", "HALF, FLOOR, DECK", [("Path(__file__).resolve().parent", "HERE")])
from solid import M  # noqa: E402
HALF, FLOOR, RUIN, AX = 2.2, .50, False, -.12
# lower decks: (top, half width); foot: middle of a corner post on the ground; chute: from, to.
# Of the stages: splice, where the two timbers of a post meet, inside a deck; breaks, where the ruin broke
# the lower one; slump: the heap in stages 1 and 2, its outer rim where it is; near: how far splinters fly;
# frame: metres of a side view and its middle (183 px a metre and the ground line of views/body); share: metres of a sheet view.
S = {
    2: dict(top=7.3, decks=[(3.7, 2.65)], foot=2.30, hole=1.25, bucket=4.55, chute=((-1.62, 7.86), (-4.95, 6.65)),
            heap=(-5.22, 4.7, 2.45), carts=[(-1.35, -4.55, -97), (1.05, -4.75, -72)], road=6.9, trodden=5.6,
            splice=3.5, breaks={"fl": .72, "fr": .40, "br": .82, "bl": .28}, slump={1: (-5.02, 2.9, 2.65), 2: (-5.12, 3.75, 2.55)},
            near=(-7.5, 3.9, -6.5, 4.4), frame=(13.3, (-1.8, -1.2, 4.8)), share=13.5,
            kegs=[(2.35, -3.35, 0), (2.98, -3.12, 1), (3.12, -1.45, 0), (3.25, -.75, 1), (3.12, 1.35, 1), (3.10, 2.02, 0)]),
    3: dict(top=10.1, decks=[(2.9, 3.0), (6.4, 2.6)], foot=2.60, hole=1.55, bucket=4.25, chute=((-2.05, 6.96), (-4.95, 6.12)),
            heap=(-5.18, 5.1, 2.7), carts=[(-2.45, -4.95, -108), (-.1, -5.15, -92), (2.2, -5.3, -72)], road=7.5, trodden=6.2,
            splice=6.15, breaks={"fl": .30, "fr": .50, "br": .47, "bl": .80}, slump={1: (-4.97, 3.2, 2.9), 2: (-5.07, 4.1, 2.8)},
            near=(-7.6, 4.3, -6.7, 5), frame=(15.4, (-1.8, -1.75, 5.85)), share=15,
            kegs=[(3.55, -3.55, 0), (3.9, -2.95, 1), (3.98, -.62, 1), (4.12, .06, 0), (3.6, 2.0, 1), (3.6, 2.68, 0)]),
}[LEVEL]
DECK = S["top"]
AXLE = DECK + 1.85


def at(x, y, z):
    """Place on the middle line of the corner post (sx, sy) at height z."""
    k = S["foot"] + (1.50 - S["foot"]) * z / (DECK - .25)
    return Vector((x * k, y * k, z))


SPLICE, BREAK = S["splice"], S["breaks"]


def two_timbers(name, a, b):
    """The corner post of a stage: the lower timber, broken in the ruin, and the upper one, `<group>-up`."""
    state, m = random.getstate(), at(*CORNERS[name], SPLICE)
    broken("oak", a, m, .44, .44, BREAK[name]) if STAGE == 1 else beam("oak", a, m, .44, .44)
    group(f"post-{name}-up")
    beam("oak", m, b, .44, .44)
    random.setstate(state)  # so the boards that follow are those of the finished mine
    random.random(), random.random()


run("CORNERS = {", 'group("patch")', [("if RUIN:", "if STAGE < 3:"), ('broken("oak", a, b, .44, .44, CUT[name])', "two_timbers(name, a, b)")])
run("def planks(", "L = 1.78")


def deck(n, z, half, hole, gaps):
    """A wider deck below the platform: as the platform, `gaps` in the railing by side."""
    planks(f"deck{n}", z, half - .05, hole, round(half * 5))
    for s in (-1, 1):
        group(f"rim{n}-" + "fb"[s > 0])
        box("oak", (-half - .06, half + .06), sorted((s * (half - .22), s * (half + .04))), (z - .36, z - .10))
        group(f"rim{n}-" + "lr"[s > 0])
        box("oak", sorted((s * (half - .22), s * (half + .04))), (-half + .22, half - .22), (z - .36, z - .10))
        group(f"joist{n}-" + "lr"[s > 0])
        box("oak", sorted((s * (hole + .01), s * (hole + .21))), (-half + .2, half - .2), (z - .34, z - .10))
        group(f"joist{n}-" + "fb"[s > 0])
        box("oak", (-hole - .01, hole + .01), sorted((s * (hole + .01), s * (hole + .21))), (z - .34, z - .10))
    fence(f"rail{n}", z, half - .04, .74, (.38, .80), gaps)
    for name, (sx, sy) in CORNERS.items():  # struts, as below the platform
        group(f"strut{n}-{name}")
        for axis in (0, 1):
            for way in (-1, 1):
                p, q = at(sx, sy, z - .93), at(sx, sy, z - .32)
                sign = (sx, sy)[axis]
                q[axis] += sign * way * (.47 if way > 0 else .72)
                out = Vector((0, 0, 0))
                out[1 - axis] = (sx, sy)[1 - axis] * .13
                beam("oak", p + out, q + out, .13, .17, (0, 1, 0) if axis == 0 else (1, 0, 0), .015, .015)


def fence(name, z, r, height, boards, gaps):
    """Railing round a floor; gaps: {side: (from, to)}, measured along x or y."""
    for side, a, b in (("f", (-r, -r), (r, -r)), ("r", (r, -r), (r, r)), ("b", (r, r), (-r, r)), ("l", (-r, r), (-r, -r))):
        runs = [(a, b, side in "fb", side in "fb")]
        if side in gaps:
            axis = 0 if side in "fb" else 1
            lo, hi = gaps[side] if a[axis] < b[axis] else gaps[side][::-1]
            cut = lambda v: (v, a[1]) if axis == 0 else (a[0], v)
            runs = [(a, cut(lo), side in "fb", True), (cut(hi), b, True, side in "fb")]
        for i, (p, q, first, last) in enumerate(runs):
            long = math.dist(p, q)
            rail(f"{name}-{side}{i}", p, q, z, height, max(0, round(long / 1.45) - 1), boards, (first, last))


# ---------------------------------------------------------------- ground floor and shaft
W, L = S["hole"], S["foot"] - .20
group("shaft")
box("void", (-W, W), (-W, W), (.0, .012), bevel=0, uneven=0)
for s in (-1, 1):
    box("tar", (-W - .23, W + .23), sorted((s * (W - .01), s * (W + .23))), (0, .33))
    box("tar", sorted((s * (W - .01), s * (W + .23))), (-W, W), (0, .33))
planks("floor", FLOOR, L + .06, W, round(L * 5.6))
group("sill")
for s in (-1, 1):
    box("oak", (-L + .06, L - .06), sorted((s * (L - .16), s * (L + .08))), (.16, .405))
    box("oak", sorted((s * (L - .16), s * (L + .08))), (-L + .16, L - .16), (.16, .405))
fence("low", FLOOR, L, .66, (.38, .82), {"f": (-.75, .75), **({"r": (-.35, .85)} if LEVEL == 2 else {})})

# ---------------------------------------------------------------- decks, platform, X braces
for n, (z, half) in enumerate(S["decks"]):
    gaps = {0: {"r": (.38, 1.38)}, 1: {"l": (-.5, .5)}}[n] if LEVEL == 3 else {}
    deck(n, z, half, 1.12, gaps)
run('planks("deck"', "# ---------------------------------------------------------------- winding gear")
if LEVEL == 3:  # the trough leaves the deck below, so the platform is closed on the left
    drop("top-l1-b0", "top-l1-p1", "top-l2-b0", "top-l2-p0")
    rail("top-l", (-R, R), (-R, -R), DECK, H, 2, (.38, .80), (False, False))

storeys = [(FLOOR + .36, S["decks"][0][0] - .50)] + [(a + .36, b - .50) for (a, _), (b, _) in zip(S["decks"], [*S["decks"][1:], (DECK, 0)])]
for n, (lo, hi) in enumerate(storeys):
    if LEVEL == 3 and n == 0:
        continue  # the ground storey is open
    for name, y in ((f"x{n}f", -1), (f"x{n}b", 1)):
        face = lambda sx, z, e=.02: Vector((sx * (at(1, 1, z).x - .02), y * (at(1, 1, z).y + e), z))
        group(name + "1")
        beam("oak", face(-1, lo), face(1, hi), .27, .13, (0, 0, 1))
        group(name + "2")
        beam("oak", face(1, lo, .15), face(-1, hi, .15), .27, .13, (0, 0, 1))
        a, b = at(1, 1, lo).x, at(1, 1, hi).x
        m = Vector((0, y * (at(1, 1, lo + (hi - lo) * a / (a + b)).y + .22), lo + (hi - lo) * a / (a + b)))
        lathe("iron", m, (0, y, .13), [(0, .26), (.012, .275), (.045, .27), (.05, .25)], 8)
        for k in range(4):
            q = math.pi / 4 + math.pi / 2 * k
            stud("worn", m + Vector((.15 * math.cos(q), y * .05, .15 * math.sin(q))), (0, y, .1), .035)

# ---------------------------------------------------------------- the parts of level 1
low = S["bucket"]
run('for name, y, face in (("gate-f"', "# ---------------------------------------------------------------- trough, heap", [("AXLE - 2.62", f"AXLE - {low + 1.34}"), ("RY, 1.28)", f"RY, {low})")])
(ax, az), (ex, ez) = S["chute"]
hx, high, wide = S["heap"]
SLUMP = {**S["slump"], 3: S["heap"]}
run('group("trough")', "# ---------------------------------------------------------------- cart, gold", [
    ("Vector((-1.62, 0, DECK + .56))", f"Vector(({ax}, 0, {az}))"), ("Vector((-3.52, 0, DECK + .02))", f"Vector(({ex}, 0, {ez}))"),
    ("HX, HY = -3.74, 0", f"HX, HY = {SLUMP[STAGE][0]}, 0"), ("1: (2.05, 2.02), 2: (2.62, 1.94)", f"1: {SLUMP[1][1:]}, 2: {SLUMP[2][1:]}"), ("1.05 * k * k", f"{ez - high + .33:.2f} * k * k"), ("range(330)", f"range({round(330 * (ez - high + .33))})"),
    ("3: (3.30, 1.86)", f"3: ({high}, {wide})"), ("< 1500", f"< {round(1500 * (wide / 1.86) ** 2)}"), ("< 46", f"< {round(46 * (wide / 1.86) ** 2)}")])
for number, (x, y, turn) in enumerate(S["carts"], 1):  # `i` is used by the code of the cart
    run('CART, TURN = ', "KEGS = {", [("CART, TURN = Vector((-.95, -3.25, 0)), -28", f"CART, TURN = Vector(({x}, {y}, 0)), {turn}")])
    for o in scene.objects:
        if o.get("group") in ("cart", "gold"):
            o["group"] += str(number)
for i, (x, y, big) in enumerate(S["kegs"]):
    group(f"keg{i + 1}")
    barrel((x, y, 0), *((.325, .86) if big else (.245, .60)))


def ladder(name, foot, head, wide, every=.34, skip=()):
    """Two poles and round rungs, light wood."""
    group(name)
    a, b = Vector(foot), Vector(head)
    t = (b - a).normalized()
    side = Vector((0, 1, 0)) - t * t.y
    side.normalize()
    for s in (-1, 1):
        beam("fresh", a + side * s * wide - t * random.uniform(0, .05), b + side * s * wide + t * random.uniform(0, .18), .085, .11, tuple(side), .015, .02)
    n = int((b - a).length / every)
    for k in range(1, n):
        if k not in skip:
            c = a.lerp(b, k / n)
            rod("fresh", c - side * (wide + .07), c + side * (wide + .07), .042, segs=12)


if LEVEL == 3:
    ladder("ladder", (4.02, .88, .02), (3.02, .88, 3.72), .33)
    ladder("spare1", (3.80, -1.80, .02), (3.10, -1.62, 2.86), .29, .33)
    ladder("spare2", (4.02, -1.42, .02), (3.20, -1.72, 2.52), .29, .33, (2,))

if STAGE < 3:
    run("def scatter(", "if STAGE < 3:", [("-5.5 < x < 4.2 and abs(y) < 4.2", "{} < x < {} and {} < y < {}".format(*S["near"])), ("its five cells", "its place")])
    import stages_level
    stages_level.take_apart(STAGE, globals())

# ---------------------------------------------------------------- picture
run("# ---------------------------------------------------------------- picture", "for view in VIEWS:")
VIEWS = [v.replace("side_", "side-") for v in VIEWS]
TURNS.update({f"side-{v}": TURNS[v] for v in ("front", "left", "back", "right")})
points = [o.matrix_world @ v.co for o in mine for v in o.evaluated_get(deps).data.vertices]


def frame(views):
    """Middle of each view, and one width and height that hold them all."""
    middles, size = {}, [0, 0]
    for v in views:
        turn = spot(*TURNS[v]).to_track_quat("Z", "Y")
        axes = [turn @ Vector(e) for e in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
        ends = [(min(q), max(q)) for q in ([p.dot(e) for p in points] for e in axes[:2])]
        middles[v] = sum((e * (lo + hi) / 2 for e, (lo, hi) in zip(axes, ends)), Vector((0, 0, 0)))
        size = [max(s, hi - lo) for s, (lo, hi) in zip(size, ends)]
    return middles, [s * 1.06 for s in size]


for view in VIEWS:
    if view == "game":
        import ground
        ground.TRODDEN, ground.ROAD = S["trodden"], S["road"]
        ground.FAR, ground.SIDE = (46, 220) if LEVEL == 2 else (80, 260)
        ground.SEEN = lambda right, up: up > -16 and abs(right) < 17 + .62 * max(0, up)
        ground.SPOTS = {2: [(-8.6, -2.2, 40), (-6.9, -4.6, 75), (-3.2, -7.0, -20), (1.6, -6.6, 200), (5.0, -4.6, 130), (6.8, -1.8, -60), (8.4, 1.2, 250), (-10.6, .8, 100)],
                        3: [(-9.4, -2.6, 40), (-7.9, -5.2, 75), (-4.0, -7.9, -20), (2.3, -7.6, 200), (6.0, -5.2, 130), (7.8, -2.2, -60), (9.4, 1.2, 250), (-11.6, .6, 100)]}[LEVEL]
        ground.make(TEX, DWARVES, STAGE)
        next(n for n in M["void"].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Specular IOR Level"].default_value = 0  # no shine in the shaft
        cam.type, cam.angle = "PERSP", math.radians(54)
        a, up = math.radians(45), {2: 1.8, 3: 2.3}[LEVEL]
        look((-up * math.sin(a), up * math.cos(a), 1.2), view, 14 / math.tan(math.radians(27)))
        scene.render.film_transparent = False
        scene.render.resolution_x, scene.render.resolution_y = PIXELS, PIXELS if LEVEL == 3 else round(PIXELS * 2 / 3)
        light(45, True)
    elif view.startswith("side-"):  # the 2048 px for 11.2 m of views/body, its 1.85 m under the ground line
        cam.type, cam.ortho_scale = "ORTHO", S["frame"][0]
        look(S["frame"][1], view, 60)
        scene.render.film_transparent = True
        scene.render.resolution_x = scene.render.resolution_y = round(PIXELS * S["frame"][0] / 11.2)
        light(TURNS[view][1], False)
    else:
        middles, (w, h) = frame(("front", "corner", "rear") if view in ("front", "corner", "rear") else ("front", "left", "back", "right"))
        cam.type, cam.ortho_scale = "ORTHO", max(w, h)
        look(middles[view], view, 60)
        scene.render.film_transparent = True
        k = PIXELS / (max(w, h) if STAGE == 3 else S["share"])  # the stages share one scale
        scene.render.resolution_x, scene.render.resolution_y = (round(k * v) for v in (w, h))
        light(TURNS[view][1], False)
    scene.render.filepath = f"{OUT}/{view}.png"
    bpy.ops.render.render(write_still=True)
