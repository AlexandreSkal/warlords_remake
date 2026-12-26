"""The ruin and the half restored Quarry of level 3 (T399) or 2 (T438), from the pieces of the finished one.

    blender -b <level-3.blend or level-2.blend of build_level.py> -P stages_level.py -- <1|2|3> <stage.blend>

The tools and the last clean-up are those of level 1 (stages.py); only where the pieces lie is
written here; a file without a third cart is level 2. Boulders, skirt and loose stone round the hill never move. 3 only prints the sizes.
render_level_sides.sh runs it all.
"""
from pathlib import Path

SOURCE = (Path(__file__).resolve().parent / "stages.py").read_text()


def swap(old, new):
    global SOURCE
    assert SOURCE.count(old) == 1, (SOURCE.count(old), old)
    SOURCE = SOURCE.replace(old, new)


swap('mine, cart = D["mine"], D["cart"]', 'mine, carts = D["mine"], [D[n] for n in ("cart-1", "cart-2", "cart-3") if n in D]')
swap("load = [o for o in cart.children if o.name.startswith(\"block\")]\nslabs, bits = load[:11], load[11:]", "load = blocks_of(carts[0])")
swap("def tree(o):", "def number(o):\n    return int((o.name.split('.') + ['0'])[1])\n\n\n"
     "def blocks_of(cart):\n    return sorted((o for o in cart.children if o.name.startswith('block')), key=number)\n\n\ndef tree(o):")
swap("if STAGE == 2 and abs(x + .32) < .75 and y > .3:  # the ladder stands there",
     "if STAGE == 2 and (abs(x + .34) < .55 and y > .5 or math.hypot(x + 1.1, y - .85) < .75):  # ladder and kegs stand there")
start, end = SOURCE.index("ladder, sign = named"), SOURCE.index("bpy.context.view_layer.update()\nkept = set(still)")
FINISH = SOURCE[end:]
exec(compile(SOURCE[:start], "stages.py", "exec"), globals())

LEVEL = len(carts)
ladders = [named(f"ladder-{i + 1}") for i in range(LEVEL)]
signs = [named(f"sign-{i + 1}") for i in range(LEVEL)]
kegs = sorted(named("barrel"), key=number)  # in the order of KEGS in build_level.py
SIGNS = [(1.89, -2.57, 0), (3.72, -2.12, 50), (-3.02, 2.95, -48)]


def rails(ladder):
    return sorted(ladder, key=lambda o: -max(o.dimensions))[:2]


def rungs(ladder):
    return sorted((o for o in ladder if o not in rails(ladder)), key=lambda o: o.matrix_world.translation.z)


def frame(along, side):
    along = along.normalized()
    side = (side - along * side.dot(along)).normalized()
    return Matrix((along, side, along.cross(side))).transposed()


def ladder_at(ladder, heading, to, lift=0.0, low=.01, without=()):
    """Lay a ladder, its middle over `to`, its head looking along `heading`, `lift` degrees up."""
    a, b = rails(ladder)
    along = (a.matrix_world.to_3x3() @ Vector((1, 0, 0)))
    now = frame(along if along.z > 0 else -along, b.matrix_world.translation - a.matrix_world.translation)
    h, u = math.radians(heading), math.radians(lift)
    then = frame(Vector((math.cos(h) * math.cos(u), math.sin(h) * math.cos(u), math.sin(u))), Vector((-math.sin(h), math.cos(h), 0)))
    lay([o for o in ladder if o not in without], (then @ now.transposed()).to_4x4(), to, low)


def tip(cart, roll, pitch, heading, to, low=0.0):
    cart.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()
    lay([cart], turned(roll, pitch, heading), to, low)


def sign_at(i, turn, to=(0, 0, 0), spin=0):
    """Turn a sign about the foot of its post, in its own directions (x < 0 falls on its back), and move it by `to`."""
    x, y, heading = SIGNS[i]
    z = points(signs[i])[:, 2].min()
    foot = Vector((x, y, z))
    moved(signs[i], Matrix.Translation(foot + Vector(to)) @ turned(z=heading + spin) @ turned(*turn) @ turned(z=-heading) @ Matrix.Translation(-foot))


def wheel_of(cart, x, y):
    return next(o for o in cart.children if o.name.startswith("wheel") and o.location.x * x > 0 and o.location.y * y > 0)


def spill(stones, places):
    for o, (x, y) in zip(stones, places):
        lay([o], turned(rnd.uniform(-20, 20), rnd.uniform(-20, 20), rnd.uniform(0, 360)), (x, y), -.03)


def third_cart():
    """Both stages: the cart by the boulders still stands crooked, the two wheels of its outer side off."""
    cart = carts[2]
    off = [wheel_of(cart, 1, 1), wheel_of(cart, -1, 1)]
    for o in off:
        loose(o, True)
    tip(cart, -15, 3, -153, (-3.50, -.38))
    lay([off[0]], turned(90, 0, 20), (-4.05, -1.65))
    lay([off[1]], turned(72, 0, 50), (-2.55, -1.10) if STAGE == 1 else (-3.0, -1.75))


def upside_down(cart, to, heading, wheel_to, board_to):
    """On what it carried, one wheel and one board off."""
    planks = sorted((o for o in cart.children if o.type == "MESH" and o.data.materials[0].name == "plank" and o.dimensions.x > 2.2), key=number)
    wheel, board = wheel_of(cart, 1, 1), planks[-2]
    for o in (wheel, board):
        loose(o, True)
    tip(cart, 172, 4, heading, to, .02)
    lay([wheel], turned(90, 0, 30), wheel_to)
    lay([board], turned(88, 0, 12), board_to)


def three_wheels(cart, wheel_to):
    """The corner without a wheel stands on the ground."""
    wheel = wheel_of(cart, -1, 1)
    loose(wheel, True)
    lay([wheel], turned(90, 0, 10), wheel_to)
    cart.rotation_euler = (math.radians(-7), math.radians(-4), cart.rotation_euler.z)
    bpy.context.view_layer.update()
    moved([cart], Matrix.Translation((0, 0, -points(tree(cart))[:, 2].min())))


if LEVEL == 2 and STAGE == 1:
    fan(19, (.78, 1.0, 1.22), 2.85, True)
    fan(39, (.35, .47, .62), 3.15, True)
    fan(120, (.10, .16, .24), 3.3, False)
    first, second = (blocks_of(c) for c in carts)
    for o in first + second:
        loose(o)
    # first cart upside down on what it carried, second on its side, its stone poured out before it
    upside_down(carts[0], (.02, -2.80), -165, (-1.95, -3.85), (-.20, -4.08))
    spill(first[:11], ((.95, -2.00), (-1.05, -2.05), (1.40, -2.85), (-2.65, -3.60), (-.10, -1.75), (-.55, -3.70), (.25, -1.40),
                       (-1.00, -3.35), (1.45, -3.60), (.60, -1.65), (-.50, -1.60)))
    tip(carts[1], -94, 0, -144, (-2.85, -1.20))
    spill(second[:11], ((-2.05, -1.75), (-2.45, -2.20), (-1.75, -2.30), (-2.95, -2.60), (-1.60, -1.35), (-2.25, -2.85), (-1.35, -.85),
                        (-3.30, -3.05), (-1.60, -2.85), (-1.00, -1.20), (-1.80, -.75)))
    for o in first[11:] + second[11:]:
        lay([o], turned(z=rnd.uniform(0, 360)), (rnd.gauss(-1.3, 1.2), max(-3.8, rnd.gauss(-2.4, .7))), -.02)
    # ladders: the one of the cut on the ground before the sign, a rung out of it; the other down the right slope
    r = rungs(ladders[0])
    ladder_at(ladders[0], 12, (2.70, -3.50), without=(r[3],))
    lay([r[3]], turned(z=60), (4.25, -3.05))
    ladder_at(ladders[1], 58, (4.95, -.55), 6, .03)
    # kegs rolled away
    for o, (x, y, z) in zip(kegs, ((-4.15, -2.15, 55), (-4.55, -1.45, -20), (2.35, -2.75, 70), (3.12, -2.80, 80), (5.30, 1.85, 100), (5.35, -1.30, 35))):
        lay([o], turned(90, 0, z), (x, y), -.01)
    sign_at(0, (-58, 0, -14), (.30, .10, .02))
    sign_at(1, (-80, 0, 0), (.20, -.20, .02), -145)

if LEVEL == 2 and STAGE == 2:
    fan(9, (.62, .78, .95), 2.4, True)
    fan(21, (.30, .41, .52), 2.55, True)
    fan(55, (.10, .15, .22), 2.7, False)
    first, second = (blocks_of(c) for c in carts)
    for o in first[7:11] + second[3:]:  # carried back to the hill
        D.remove(o)
    three_wheels(carts[1], (-2.55, -1.95))
    # the ladder in the cut is up without two rungs, the other whole
    r = rungs(ladders[0])
    for o, x, y, z in zip((r[2], r[4]), (.55, .90), (-2.05, -2.40), (15, 50)):
        lay([o], turned(z=z), (x, y))
    lay([kegs[1]], turned(90, 0, -35), (-1.18, .20), -.01)
    lay([kegs[3]], turned(90, 0, 15), (3.30, -2.95), -.01)
    sign_at(0, (-4, 6, -5))
    sign_at(1, (3, -7, 4))

if LEVEL == 3 and STAGE == 1:
    fan(22, (.80, 1.05, 1.30), 3.0, True)
    fan(44, (.35, .50, .65), 3.3, True)
    fan(130, (.10, .16, .24), 3.4, False)
    first, second, third = (blocks_of(c) for c in carts)
    for o in first + second + third[7:]:
        loose(o)
    # first cart upside down on what it carried
    upside_down(carts[0], (.18, -2.88), -163, (3.95, -4.02), (-.55, -4.08))
    spill(first[:11], ((.95, -2.00), (-.95, -2.15), (1.35, -2.95), (.55, -3.85), (-.05, -1.85), (-1.60, -3.55), (.20, -1.45),
                       (-1.05, -4.10), (1.05, -4.05), (.55, -1.70), (-.45, -1.70)))
    # second cart on its side, its stone poured out before it
    tip(carts[1], -94, 0, -136, (-2.12, -2.12))
    spill(second[:11], ((-1.50, -2.35), (-1.85, -2.75), (-1.20, -2.75), (-2.30, -3.10), (-1.35, -1.75), (-1.95, -3.50), (-.95, -1.55),
                        (-2.70, -3.60), (-1.55, -3.05), (-.85, -1.10), (-1.45, -1.25)))
    third_cart()
    spill(third[7:11], ((-3.35, -1.55), (-3.70, -2.10), (-4.60, -1.25), (-3.05, -2.40)))
    for o in first[11:] + second[11:] + third[11:]:
        lay([o], turned(z=rnd.uniform(0, 360)), (rnd.gauss(-1.4, 1.3), rnd.gauss(-2.6, .7)), -.02)
    # ladders: one before the cut, one on the fallen rock, one down the right slope
    r = rungs(ladders[0])
    ladder_at(ladders[0], 14, (2.75, -3.62), without=(r[2], r[5]))
    lay([r[2]], turned(z=60), (3.72, -2.98))
    lay([r[5]], turned(z=-25), (4.60, -3.30))
    ladder_at(ladders[1], 80, (.05, .25), 38, .62)
    ladder_at(ladders[2], 58, (4.95, -.55), 6, .03)
    # kegs rolled away
    for o, (x, y, z) in zip(kegs, ((-4.15, -2.65, 55), (-4.75, -2.05, -20), (2.35, -2.75, 70), (3.12, -2.80, 80), (5.30, 1.85, 100), (5.35, -1.30, 35))):
        lay([o], turned(90, 0, z), (x, y), -.01)
    sign_at(0, (-58, 0, -14), (.30, .10, .02))
    sign_at(1, (-80, 0, 0), (.20, -.20, .02), -145)
    sign_at(2, (-112, 0, 0), (0, -.45, .10), 205)

if LEVEL == 3 and STAGE == 2:
    fan(10, (.65, .80, 1.0), 2.5, True)
    fan(24, (.30, .42, .55), 2.7, True)
    fan(60, (.10, .15, .22), 2.8, False)
    first, second, third = (blocks_of(c) for c in carts)
    for o in first[7:11] + second[3:] + third:  # carried back to the hill
        D.remove(o)
    three_wheels(carts[1], (-1.35, -.75))
    third_cart()
    # the ladder in the cut is up without two rungs, the others whole
    r = rungs(ladders[0])
    for o, x, y, z in zip((r[2], r[5]), (.75, 1.10), (-2.62, -2.95), (15, 50)):
        lay([o], turned(z=z), (x, y))
    lay([kegs[1]], turned(90, 0, -35), (-1.25, -.05), -.01)
    lay([kegs[3]], turned(90, 0, 15), (3.30, -2.95), -.01)
    sign_at(0, (-4, 6, -5))
    sign_at(1, (3, -7, 4))
    sign_at(2, (-112, 0, 0), (0, -.45, .10), 205)

exec(compile(FINISH, "stages.py", "exec"), globals())
