"""The two stages before the finished Ore Mine of level 3 (T390) or 2 (T437): 1 the ruin, 2 half restored.

build_level.py builds the finished mine and calls take_apart(). Walls, hoist and gate break and come
back as at level 1, with the code of stages.py; here is what a larger level has more: chimney, two
hoods over two crucibles, carts, and at level 3 the bench and the cart on the track. Level 2 has low
hoods and an empty track. How the pieces fell is kept in ruin-level-<n>.json.
No fire is left in a stage, only the glow of the metal. Coordinates before K, front -Y.
"""
import math
from pathlib import Path

from mathutils import Matrix, Quaternion, Vector

import stages as S
from stages import crumbs, drop, lay, pieces, remove, rnd, shift, wave

FELL = "ruin-level-{}.json"
LIMITS = (5.75, -5.75, 5.85)  # metres; the place of a level 2 or 3 mine is 12 m
LEFT, RIGHT = -1, 1
C = None  # the names of build_level.py


def tub(side, *rings):
    """Blocks of one crucible; both have the same group names. rings: 0 the foot .. 3 the rim."""
    return [o for o in pieces(*(f"tub-{r}*" for r in rings)) if S.middle([o]).x * side > 0]


def hood(side):
    return pieces("hood-" + "lr"[side > 0])


def props(side):
    return pieces("prop-" + "lr"[side > 0] + "*")


def wagon(i):
    return pieces(f"cart-{i}", f"tongue-{i}")


def dent(side, angle, height, deep, wide=.55):
    """Beat the hood in at one place, bands and rivets with it. Before it is moved."""
    x, y = 2.55 * side, 5.55
    for o in hood(side):
        for v in o.data.vertices:
            dx, dy = v.co.x - x, v.co.y - y
            a = (math.atan2(dy, dx) - math.radians(angle) + math.pi) % math.tau - math.pi
            k = 1 - deep * math.exp(-(a / wide) ** 2 - ((v.co.z - height) / .75) ** 2)
            v.co.x, v.co.y = x + dx * k, y + dy * k


def heap(ore, x, y, r, high):
    """A flat heap of ore on the ground."""
    for o in ore:
        d, a = r * math.sqrt(rnd.random()), rnd.uniform(0, math.tau)
        lay([o], [rnd.uniform(0, 360) for _ in range(3)], (x + .75 * d * math.cos(a), y + d * math.sin(a)), max(0, high * (1 - d / r) + rnd.uniform(-.06, .04)))


def one_layer(i):
    """Ore only on the floor of cart i, as at level 1. The cart stands in its own place, so move along it."""
    ore = pieces(f"ore-{i}")
    for o in ore[:46]:
        o.matrix_basis = o.matrix_basis @ Matrix.Translation((0, -4.35, -.47)) @ Matrix.Diagonal((.92, .97, 1, 1)) @ Matrix.Translation((0, 4.35, 0))
    remove(ore[46:])


def broken_bench():
    """Its outer posts gave way, so it slopes to the ground; two boards slid off."""
    boards = pieces("bench-top")
    out, along = Vector((1, -1, 0)).normalized(), Vector((1, 1, 0)).normalized()
    start = Vector((2.55, 5.55, 0)) + out * 2.05
    hinge = start + out * .16 + Vector((0, 0, 1.18))
    slope = Matrix.Translation(hinge) @ Matrix.Rotation(math.radians(-27), 4, along) @ Matrix.Translation(-hinge)
    if (slope @ (hinge + out)).z > hinge.z:
        slope = slope.inverted()
    for o in pieces("bench-rail*") + boards[1:4]:
        o.matrix_basis = slope @ o.matrix_basis
    lay([boards[0]], (0, 0, 30), (4.4, 1.75), .02)
    lay([boards[4]], (0, 4, -62), (6.1, 3.7), .02)
    for n, turn, to in (("bench-leg-12", (88, 0, 15), (5.6, 1.7)), ("bench-leg12", (88, 0, -50), (6.2, 2.7)), ("bench-cross2", (0, 0, 70), (5.0, 1.3))):
        lay(pieces(n), turn, to)


# ---------------------------------------------------------------- stage 1
def ruin():
    """As level 1, and both hoods thrown down and beaten in, the bench broken, the carts tipped over."""
    whole, top = S.broken_walls()
    drop("chimney-*", "hood-fire-*", "tub-fire-*", "ore-fill-*", "metal")
    fall = []

    def let(name, place, turn=None):
        fall.append((pieces(name)[0] if isinstance(name, str) else name, place, turn or S.anyhow()))

    S.throw_blocks(whole, let)
    for n, place in (("cap-fa", (-3.0, -3.2, 6.2)), ("cap-fb", (3.2, -3.3, 6.2)), ("cap-ba", (-.6, .5, 9.0)), ("cap-bb", (.8, -.5, 10.2)), ("cap-l", (-4.3, -.4, 5.6)), ("cap-r", (1.5, -2.2, 8.0))):
        let(n, place, S.anyhow().slerp(Quaternion(), .7))
    S.throw_gate(let)

    # Right crucible: open to the front right, its metal ran out there. Left: only the rim is broken.
    for k, o in enumerate(tub(RIGHT, 2, 3) + tub(RIGHT, 1)[:2]):
        if k % 3 == 2:
            remove([o])
        else:
            a = rnd.uniform(-1.9, .5 if C.LEVEL == 3 else -.6)  # not onto the low hood
            let(o, (2.75 + 1.8 * math.cos(a), 5.1 + 1.9 * math.sin(a), 1.2 + .15 * k))
    for k, o in enumerate(tub(LEFT, 3)):
        if k % 2:
            let(o, (-3.1 - .25 * k, 3.5 + .1 * k, 1.0 + .2 * k))
        elif k % 4 == 0:
            remove([o])
    C.group("metal")
    C.lathe("molten", [(.62, .42), (.3, .47), (0, .48)], (2.55, 5.55, 0), wobble=.08)
    C.lathe("molten", [(1.42, -.02), (1.40, .06), (1.28, .12), (.8, .16), (0, .19)], (3.95, 4.55, 0), seg=96, shape=lambda a: 1 + .34 * wave(a, 1.6, 3) + .18 * wave(a, 4, 7))
    C.lathe("molten", [(.70, .74), (.3, .77), (0, .78)], (-2.55, 5.55, 0), wobble=.06)

    # The hoods lie on their sides, mouth outwards, with some of their props about them.
    if C.LEVEL == 3:
        dent(RIGHT, 200, 3.1, .42)
        dent(LEFT, 20, 2.6, .38)
        lay(hood(RIGHT), (0, 98.5, 14), (5.35, 5.85), .02)
        lay(hood(LEFT), (98.5, 0, -12), (-5.05, 4.7))
    else:  # low and wide: they rolled less far
        dent(RIGHT, 200, 2.5, .34)
        dent(LEFT, 20, 2.4, .32)
        lay(hood(RIGHT), (0, 95, 14), (5.1, 5.75), .02)
        lay(hood(LEFT), (95, 0, -28), (-5.0, 4.6))
    for side in (LEFT, RIGHT):
        some = props(side)
        remove(some[5:])
        for k, o in enumerate(some[:5]):
            let(o, (side * (4.3 + .25 * k), 2.9 + .3 * k, 1.2 + .2 * k), Quaternion((0, 0, 1), rnd.uniform(0, 3)) @ Quaternion((0, 1, 0), 1.4))

    if C.LEVEL == 3:
        broken_bench()

    # The carts: left on its side, right on its back, the ore before them; the one on the track is off the rails.
    right = len(C.S["carts"])
    lay(wagon(1), (0, 78, -18), (-4.0, -4.7))
    heap(pieces("ore-1"), -3.1, -5.0, 1.05, .34)
    if right == 3:
        lay(wagon(2), (9, -13, -17), (.25, -5.2), .12)
        drop("ore-2")
    lay(wagon(right), (172, 0, 58), (3.9, -4.9))
    ore = pieces(f"ore-{right}")
    remove(ore[::2])
    heap([o for o in ore[1::2]], 3.2, -5.9, .8, .25)
    lay(pieces("keg-l"), (90, 0, 40), (2.2, -4.0))
    lay(pieces("keg-r"), (0, 0, 20), (-2.35, -3.9))
    lay(pieces("rail-r"), (0, 1.2, 5), (1.0, -3.75), .10)
    for i, turn in ((1, 24), (3, -14), (6, 9)):
        lay(pieces(f"sleeper-{i}"), (0, 0, turn), (rnd.uniform(-.1, .5), -6.35 + .56 * i))

    # The hoist: front pair over the pyramid, back pair at the left.
    S.broken_hoist()
    lay(pieces("upper-b*", "bars-b"), (64, 0, 10), (-5.35, 1.0))
    lay(pieces("lower-br"), (84, 0, -20), (3.4, 2.4))
    lay(pieces("roller"), (0, 6, 34), (5.2, -2.9))

    S.rubble_about(top)
    crumbs("ore", 40, lambda: (-3.0 + rnd.gauss(0, .8), -5.2 + rnd.gauss(0, .5), 0), (.05, .11))
    S.settle(fall, fell=Path(__file__).with_name(FELL.format(C.LEVEL)), limits=LIMITS)


# ---------------------------------------------------------------- stage 2
def half_restored():
    """Walls and hoist as level 1; the left hood stands, cold; the right tub heats, its hood waits beside it."""
    row, top = S.half_walls()
    drop("chimney-*", "hood-fire-*", "tub-fire-*", "ore-fill-*", *(f"prop-r{i}" for i in range(8)))
    # The next blocks lie in low rows where the right cart will stand, the slabs of the chimney at the left.
    for k, o in enumerate(row):
        facing = 0 if S.middle([o]).y < 0 else 180
        lay([o], (0, 0, facing + rnd.uniform(-4, 4)), (3.5 + rnd.uniform(-.08, .08), -5.3 + .72 * (k % 3) + .1 * (k // 3)), .49 * (k // 3))
    right = len(C.S["carts"])
    drop(f"cart-{right}", f"tongue-{right}", f"ore-{right}")
    for n, turn, to, rest in (("cap-fa", 86, (-5.35, -1.7), 0), ("cap-fb", 94, (-5.95, -1.75), 0), ("cap-ba", 88, (-5.6, -1.7), .52), ("cap-l", 4, (-5.35, -.2), 0), ("cap-r", 176, (-5.4, -.15), .52)):
        lay(pieces(n), (0, 0, turn), to, rest)
    drop("cap-bb")

    drop("tube-r3*", "tube-l3*", "tube-r2*", "buttress-rf3", "buttress-lb3")
    lay(pieces("stone-m"), (113, 0, -30), (1.75, -6.4))
    lay(pieces("upper-f*", "bars-f"), (-68, 0, 4), (-5.4, 3.0))
    lay(pieces("roller"), (0, 0, 78), (5.3, -.45))

    remove(tub(RIGHT, 3))
    metal = pieces("metal")
    for o in metal:
        side = S.middle([o]).x
        shift([o], (0, 0, -.22 if side > 0 else 0))
    lay(hood(RIGHT), (0, 0, 20), (5.45, 5.9) if C.LEVEL == 3 else (5.3, 5.6))

    if C.LEVEL == 3:  # the bench has its frame and two boards; the others wait on the ground
        for k, o in enumerate(pieces("bench-top")[2:]):
            lay([o], (0, 0, rnd.uniform(-3, 3)), (5.5 + .06 * k, 1.95 - .29 * k), 0)
        drop("ore-1")
    one_layer(right - 1)  # at level 3 the cart on the track, at level 2 the left one
    S.little_rubble(top)


def take_apart(stage, names):
    global C
    C = S.C = names
    C.M["rubble"] = C.clay("rubble", (.085, .032, .016), (.215, .078, .034), (.30, .12, .06), True)
    (ruin if stage == 1 else half_restored)()
