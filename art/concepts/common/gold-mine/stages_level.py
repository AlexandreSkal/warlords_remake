"""The two stages before the finished Gold Mine of level 3 (T391): 1 the ruin, 2 half restored.
Those of level 2 are in stages_level_2.py, with the helpers of this file.

build_level.py builds the finished mine, its posts in two timbers, and calls take_apart(). As at
level 1 a stage hides groups or lays them down (`lay`), so all stages are made of the same pieces
and the return can move them. A mine comes back by itself and neutral: no builders, scaffolding or
crane, and the parts for the colour of the owner are grey. Metres, front -Y.
"""
import math

from mathutils import Euler, Vector

from solid import drop, group, lay, lumps, rope

G = None  # the names of build_level.py
UP = "post-{}-up".format


def every(prefix, but=()):
    """Names of the groups that begin so."""
    names = {o["group"] for o in G["scene"].objects if o.type == "MESH" and o.get("group", "").startswith(prefix)}
    return sorted(names - set(but))


def flat(names, to, turn, rest=0.0, slope=0):
    """Lay an upright timber down, its foot at the back at turn 0 and at the right at turn -90; the lean of a post is undone."""
    names = [names] if isinstance(names, str) else names
    way = Euler([math.radians(v) for v in (90 - slope, 0, turn)]).to_matrix() @ Vector((0, 0, 1))
    sx, sy = G["CORNERS"].get(names[0][5:7], (0, 0))
    up = (G["at"](sx, sy, 5) - G["at"](sx, sy, 0)).normalized()
    turned = up.rotation_difference(way).to_euler()
    lay(names, middle(names), tuple(math.degrees(v) for v in turned), (*to, 3), rest)


def middle(names):
    points = [o.matrix_world @ v.co for o in G["pieces"](*names) if not o.name.startswith("LIGHT.") for v in o.data.vertices]  # not the light twins of make_mine.py
    return tuple((min(p[i] for p in points) + max(p[i] for p in points)) / 2 for i in range(3))


def cart(i, roll, turn, to, rest=0.0):
    """Tip cart i (degrees round its own length), turn it and put it at `to`."""
    x, y, was = G["S"]["carts"][i - 1]
    names, c = [f"cart{i}"], (x, y, 0)
    lay(names, c, (0, 0, -was), c)
    lay(names, c, (roll, 0, 0), c)
    lay(names, c, (0, 0, turn), (*to, 1), rest)


def board(name, to, turn, rest=0.0, tilt=0):
    lay(name, middle([name]), (0, tilt, turn), (*to, 1), rest)


# ---------------------------------------------------------------- stage 1
def ruin():
    """Feet, shaft and four stumps stand, with the back of the lowest deck between two of them. All above has come
    down: the lowest and the middle deck hang to the left, the other half of the middle one leans at the right."""
    top, axle, ax, foot = G["DECK"], G["AXLE"], G["AX"], .50
    drop(*every("low-f"), "low-r0-b1", "low-r0-b2", "low-r0-p2", "low-b0-b0", "low-b0-p1", "floor-r2", "floor-l5", "floor-r9", "floor-r1", "floor-l11")

    # Lowest deck: its back third is still up, the front left hangs from it, the front right is gone.
    drop(*[f"deck0-r{i}" for i in range(9) if i not in (2, 5, 7)], "deck0-l3", "rim0-f", "joist0-r", "joist0-f", *every("rail0-f"), *every("rail0-r"),
         "rail0-b0-b1", "rail0-b0-b2", "rail0-b0-p2", "rail0-l0-b2", "strut0-fl", "strut0-fr", "deck0-l12")
    lay([*(f"deck0-l{i}" for i in range(9) if i != 3), "rim0-l", "joist0-l", *every("rail0-l")], (0, 2.9, 2.75), (23, 0, 0), (0, 2.9, 2.62))
    lay("rim0-r", (2.9, 2.9, 2.75), (26, 0, -5), (2.8, 2.9, 2.62))

    # Middle deck: the left half slid down along the highest stump, the right half leans at the right side.
    drop("deck1-l2", "deck1-r3", "deck1-r7", "deck1-r8", "deck1-r12", "rim1-f", "rim1-b", "joist1-f", "joist1-b",
         *every("rail1-f"), *every("rail1-b"), "rail1-l1-b0", "rail1-r0-b1", "rail1-r0-p1", "strut1-fl", "strut1-fr", "strut1-br", "strut1-bl")
    lay([*every("deck1-l"), "rim1-l", "joist1-l", *every("rail1-l")], (-2.6, 2.6, 6.1), (33, -5, 4), (-2.45, 2.55, 4.55))
    lay([*every("deck1-r"), "rim1-r", "joist1-r", *every("rail1-r")], (2.6, 0, 6.1), (0, 52, 4), (3.55, .35, 1), 0)

    # Platform: the left half leans at the back, some boards of the other lie about.
    kept = {"deck-r1": ((1.1, -4.0), 24), "deck-r4": ((3.2, -3.5), 75), "deck-r6": ((-1.2, 3.55), 10), "deck-r9": ((-3.0, -3.3), -35)}
    drop(*every("deck-r", kept), "deck-l4", "deck-l8", "rim-f", "rim-b", "rim-r", "joist-r", "joist-f", "joist-b", *every("top-f"), *every("top-r"), *every("top-b"),
         "top-l-b1", *every("strut-"))
    lay([*every("deck-l"), "rim-l", "joist-l", *every("top-l")], (-2.2, 0, top - .3), (0, -48, -84), (1.9, 3.95, 1), 0)
    for name, (to, turn) in kept.items():
        board(name, to, turn, tilt=2)

    # Timbers of the posts and the braces.
    flat("post-fl-top", (-.9, -3.55), 97)
    flat("post-fr-top", (3.5, -1.5), 8)
    flat(["post-br-top", "strut0-br"], (3.35, 3.05), -28)
    flat("post-bl-top", (-3.3, 3.9), 40)
    flat(UP("bl"), (-1.4, 3.75), 82)
    flat(UP("br"), (.1, .55), 72, 3.05, 8)
    flat(UP("fr"), (1.35, -2.35), 158, 0, 34)
    drop(UP("fl"), "x1f1", "x1b1", "x1b2", "x2f1", "x2b1", "x2b2")
    lay("x1f2", middle(["x1f2"]), (70, 30, 35), (-3.2, -2.7, 1), .02)
    lay("x2f2", middle(["x2f2"]), (90, 42, -18), (1.0, -1.1, 1), 1.0)

    # Winding gear: one drum against the front right stump, one flat on what is left of the deck.
    def drum(name, y, to, turn, back, rest=0.0):
        c = (ax, y, axle)
        lay(name, c, (-back, 0, 0), c)
        lay(name, c, (0, 0, turn), to, rest)
    drum("drum-f", -.76, (2.35, -3.55, 1), 28, 24)
    drum("drum-b", .76, (1.35, 1.55, 1), -30, 74, 2.93)
    lay(["axle", "coil"], (ax, 0, axle), (0, 0, -12), (3.5, -4.55, 1), 0)
    lay(["gate-f-postl", "gate-f-postr", "gate-f-beam"], (ax, -1.3, top), (-52, 0, 10), (-.6, -3.9, 1), 0)
    lay(["gate-b-postl", "gate-b-postr", "gate-b-beam"], (ax, 1.3, top), (-87, 0, 14), (-1.9, 3.05, 1), 0)
    lay("bucket", middle(["bucket"]), (0, 84, 25), (-1.35, -5.75, 1), 0)
    group("line")
    rope("rope", [(3.6 - .42 * k + .1 * math.sin(k), -5.75 - .30 * math.sin(k * .9), .06) for k in range(8)], .055)

    # Trough, ladders, carts and barrels.
    (x0, z0), (x1, z1) = G["S"]["chute"]
    level = -math.degrees(math.atan2(z0 - z1, x0 - x1))
    c = ((x0 + x1) / 2, 0, (z0 + z1) / 2)
    lay("trough", c, (0, -level, 0), c)
    lay("trough", c, (0, 0, 40), (-4.7, -3.1, 1), 0)
    flat("prop", (-4.9, 3.6), 80)
    lay("ladder", middle(["ladder"]), (0, 72, 0), (0, 0, 9))
    lay("ladder", middle(["ladder"]), (0, 0, 98), (3.8, -.6, 1), 0)
    drop("spare1")
    lay("spare2", middle(["spare2"]), (0, 74, -20), (-.6, 1.2, 1), 3.05)
    cart(1, 98, -8, (-3.0, -5.0))
    cart(2, 6, -62, (.2, -5.15), -.05)
    cart(3, 180, -78, (2.0, -5.25))
    group("gold")
    r = G["rnd"]
    lumps("gold", [((x + r.gauss(0, .5), y + r.gauss(0, .2), .07), r.uniform(.09, .17)) for x, y, n in ((-2.7, -6.15, 22), (1.15, -6.45, 12)) for _ in range(n)], .13, 1, .012)
    for i, (turn, to) in enumerate((((0, 90, 35), (-3.6, -4.0)), ((0, 0, 0), (4.05, -2.35)), ((90, 0, 70), (4.0, 2.1)), ((0, 0, 0), (3.95, 3.1)), ((90, 0, 20), (-1.55, -4.0)), ((0, 90, 60), (-5.2, -4.1)))):
        name = [f"keg{i + 1}"]
        lay(name, middle(name), turn, (*to, 1), 0)
    G["scatter"](520, ((0, 0, 1.6), (1.2, -3.6, 1.0), (3.4, 0, .8), (0, 3.8, 1.0), (-2.8, -3.2, .8), (.5, -5.6, 1.0)), 2)


# ---------------------------------------------------------------- stage 2
def half_restored():
    """Two storeys stand, the middle deck half laid; at the back the third one begins. Drums and coil wait as one spool
    where the third cart will be, the front posts at the right, frames and beams of the platform behind."""
    top, axle, ax = G["DECK"], G["AXLE"], G["AX"]
    drop("flow", "line", "cart3", "gold3", "x2f1", "x2f2", "x2b2", *every("strut-"), "rim-f", "rim-b", "joist-l", "joist-r", "joist-f", "joist-b", *every("top-"), "spare1", "spare2",
         *(f"deck1-r{i}" for i in range(8)), "deck1-l0", "deck1-l1", "deck1-l2", *every("rail1-f"), "rail1-r0-b0", "rail1-r0-b1", "rail1-r0-p0", "rail1-r0-p1", "rail1-l1-b0", "rail1-l1-p1",
         "rail0-f0-b1", "low-f1-b0", "low-r0-b2")
    lay(["drum-f", "drum-b", "axle", "coil"], (ax, 0, axle), (0, 12, 68), (2.55, -5.15, 1), 0)
    flat(UP("fl"), (3.45, -1.25), 0)
    flat(UP("fr"), (3.98, -1.20), 180)
    for i, name in enumerate(("f", "b")):
        lay([f"gate-{name}-postl", f"gate-{name}-postr", f"gate-{name}-beam"], (ax, (-1.3, 1.3)[i], top), (-90, 0, 0), (-1.65 + 3.4 * i, 3.3, 1), 0)
    boards = [*every("deck-l"), *every("deck-r")]
    for k, name in enumerate(boards[:12]):  # stacked on the lowest deck, three side by side
        board(name, (.1, -2.35 + .43 * (k % 3)), 0, 2.93 + .10 * (k // 3))
    drop(*boards[12:])
    for i, name in enumerate(("rim-l", "rim-r")):
        lay(name, middle([name]), (0, 0, 90), (0, 1.55 + .36 * i, 1), 2.93)
    lay("bucket", middle(["bucket"]), (0, 0, 20), (-.2, -3.6, 1), 0)
    for name, to in (("keg3", (4.12, 3.2)), ("keg4", (3.75, 3.65))):
        lay(name, middle([name]), (0, 0, 0), (*to, 1), 0)
    G["scatter"](150, ((0, -3.6, 1.2), (3.4, 0, .8), (0, 3.6, 1.0)), 4)


def take_apart(stage, names):
    global G
    import solid
    G = {**names, "pieces": solid.pieces}
    if stage == 1:
        drop("flow", "line")
    if G["LEVEL"] == 2:
        import stages_level_2 as level_2
        (level_2.ruin if stage == 1 else level_2.half_restored)(G)
    else:
        (ruin if stage == 1 else half_restored)()
