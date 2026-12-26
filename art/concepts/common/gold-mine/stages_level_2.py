"""The ruin and the half restored stage of the Gold Mine of level 2 (T423), called by stages_level.take_apart().

The rules are those of stages_level.py: the pieces of the finished mine, hidden, broken or laid
down, no builders, grey where the owner's colour will be. G: the names of build_level.py.
"""
import math

from solid import drop, group, lay, lumps, rope
from stages_level import UP, board, cart, every, flat, middle


def ruin(G):
    """Feet, shaft and four stumps stand. The lower deck broke in two: its left half hangs from the front left stump, the
    right half from the back right one. The platform lies behind and across the shaft, the drums before and at the right."""
    top, axle, ax = G["DECK"], G["AXLE"], G["AX"]
    drop(*every("low-f"), "low-r1-b0", "low-r1-p0", "low-b0-b1", "floor-r2", "floor-l4", "floor-r8", "floor-r9")

    # Lower deck: two halves that slope opposite ways.
    drop("deck0-l5", "deck0-l11", "deck0-r3", "deck0-r8", "rim0-f", "rim0-b", "joist0-f", "joist0-b", *every("rail0-f"), *every("rail0-b"),
         "rail0-l0-b2", "rail0-r0-b0", "rail0-r0-p1", "strut0-fr", "strut0-bl")
    lay([*every("deck0-l"), "rim0-l", "joist0-l", *every("rail0-l")], (-2, -1.96, 3.34), (-17, 0, 0), (-2, -1.96, 2.72))
    lay([*every("deck0-r"), "rim0-r", "joist0-r", *every("rail0-r")], (2, 1.96, 3.34), (16, 0, 0), (2, 1.96, 2.98))

    # Platform: the left half leans at the back, some boards of the other half lie about.
    kept = {"deck-r1": ((-1.0, -3.3), 14), "deck-r9": ((-2.9, -3.2), -40)}
    drop(*every("deck-r", kept), "deck-l3", "deck-l8", "rim-f", "rim-b", "rim-r", "joist-r", "joist-f", "joist-b", *every("top-f"), *every("top-r"), *every("top-b"),
         "top-l2-b0", *every("strut-"))
    lay([*every("deck-l"), "rim-l", "joist-l", *every("top-l")], (-2.2, 0, top - .3), (0, -50, -96), (-.6, 3.75, 1), 0)
    for name, (to, turn) in kept.items():
        board(name, to, turn, tilt=2)

    # Timbers of the posts and the braces.
    flat("post-fl-top", (-1.2, -2.75), 100)
    flat("post-fr-top", (3.45, -1.9), 12)
    flat("post-br-top", (2.9, 3.35), 60)
    flat("post-bl-top", (-3.0, 2.9), 35)
    flat(UP("fl"), (0, 0), -48, 2.84, -4)  # across the shaft, from one half of the deck to the other
    flat(UP("br"), (3.7, 2.95), -14)
    drop(UP("fr"), UP("bl"), "x0f1", "x0b2", "x0b1", "x1f1", "x1f2", "x1b1", "x1b2")
    lay("x0f2", middle(["x0f2"]), (68, 24, 25), (.4, -2.6, 1), 0)

    # Winding gear: one drum against the front right stump, one against the edge of the deck at the right.
    def drum(name, y, to, turn, back):
        c = (ax, y, axle)
        lay(name, c, (-back, 0, 0), c)
        lay(name, c, (0, 0, turn), to, 0)
    drum("drum-f", -.76, (2.0, -3.35, 1), 14, 26)
    drum("drum-b", .76, (3.45, .5, 1), 84, 24)
    lay(["axle", "coil"], (ax, 0, axle), (0, 0, -62), (2.2, -4.75, 1), 0)
    lay(["gate-f-postl", "gate-f-postr", "gate-f-beam"], (ax, -1.3, top), (-58, 0, 8), (-1.5, -3.6, 1), 0)
    lay(["gate-b-postl", "gate-b-postr", "gate-b-beam"], (ax, 1.3, top), (-87, 0, -14), (1.6, 2.35, 1), 0)
    lay("bucket", middle(["bucket"]), (0, 84, 25), (-1.45, -6.1, 1), 0)
    group("line")
    rope("rope", [(1.5 - .30 * k + .1 * math.sin(k), -5.55 - .24 * math.sin(k * .9), .06) for k in range(8)], .055)

    # Trough, carts and barrels.
    (x0, z0), (x1, z1) = G["S"]["chute"]
    level = -math.degrees(math.atan2(z0 - z1, x0 - x1))
    c = ((x0 + x1) / 2, 0, (z0 + z1) / 2)
    lay("trough", c, (0, -level, 0), c)
    lay("trough", c, (0, 0, 48), (-4.6, -2.9, 1), 0)
    flat("prop", (-4.3, 3.2), 74)
    cart(1, 98, -14, (-2.7, -4.8))
    cart(2, 180, -80, (-.35, -5.15))
    group("gold")
    r = G["rnd"]
    lumps("gold", [((x + r.gauss(0, .45), y + r.gauss(0, .18), .07), r.uniform(.09, .17)) for x, y, n in ((-2.4, -5.9, 20), (.5, -6.1, 10)) for _ in range(n)], .13, 1, .012)
    for i, (turn, to) in enumerate((((0, 90, 35), (-3.9, -3.9)), ((0, 0, 0), (3.35, -3.1)), ((90, 0, 70), (3.2, -4.95)), ((0, 0, 0), (2.35, -5.75)), ((0, 90, 20), (-4.6, -4.2)), ((90, 0, 60), (3.0, -5.75)))):
        name = [f"keg{i + 1}"]
        lay(name, middle(name), turn, (*to, 1), 0)
    G["scatter"](430, ((0, 0, 1.5), (1.0, -3.3, .9), (3.0, 0, .7), (0, 3.3, .9), (-2.6, -3.0, .7), (0, -5.0, .8)), 2)


def half_restored(G):
    """The lower storey stands, its deck half laid; the back posts of the upper one are up with their brace and the back
    beam of the platform on their heads. The trough waits on the deck; drums and coil as one spool where the second cart will be."""
    top, axle, ax = G["DECK"], G["AXLE"], G["AX"]
    drop("flow", "line", "cart2", "gold2", "x1f1", "x1f2", "x1b2", *every("strut-"), "rim-f", "rim-l", "rim-r", "joist-l", "joist-r", "joist-f", "joist-b", *every("top-"),
         *(f"deck0-r{i}" for i in range(4, 9)), "deck0-l0", "deck0-l1", *every("rail0-f"), "rail0-r0-b0", "rail0-r0-b1", "rail0-r0-p1", "rail0-l0-b0", "low-f1-b0", "low-r1-b0")
    lay(["drum-f", "drum-b", "axle", "coil"], (ax, 0, axle), (0, 12, 68), (1.25, -4.55, 1), 0)
    flat(UP("fl"), (3.15, -.75), 0)
    flat(UP("fr"), (3.68, -.70), 180)
    for i, name in enumerate(("f", "b")):
        lay([f"gate-{name}-postl", f"gate-{name}-postr", f"gate-{name}-beam"], (ax, (-1.3, 1.3)[i], top), (-90, 0, 0), (-1.65 + 3.4 * i, 2.95, 1), 0)
    boards = [*every("deck-l"), *every("deck-r")]
    for k, name in enumerate(boards[:12]):  # stacked at the back of the deck, three side by side
        board(name, (.1, 1.45 + .43 * (k % 3)), 0, 3.73 + .10 * (k // 3))
    drop(*boards[12:])
    lay("rim-b", middle(["rim-b"]), (0, 0, 0), (0, G["at"](1, 1, 6.96).y, 1), 6.95)  # on the heads of the back posts
    (x0, z0), (x1, z1) = G["S"]["chute"]
    level = -math.degrees(math.atan2(z0 - z1, x0 - x1))
    c = ((x0 + x1) / 2, 0, (z0 + z1) / 2)
    lay("trough", c, (0, -level, 0), c)
    lay("trough", c, (0, 0, 3), (-.3, -1.75, 1), 3.72)
    flat("prop", (-1.4, -3.06), 90)
    lay("bucket", middle(["bucket"]), (0, 0, 20), (2.0, .2, 1), .51)
    for name, to in (("keg3", (3.2, 1.42)), ("keg4", (3.2, 2.1)), ("keg5", (3.82, 1.5)), ("keg6", (3.74, 2.12))):
        lay(name, middle([name]), (0, 0, 0), (*to, 1), 0)
    G["scatter"](130, ((0, -3.2, 1.1), (3.0, 0, .7), (0, 3.2, .9)), 4)
