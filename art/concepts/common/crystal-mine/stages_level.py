"""The ruin and the half restored Crystal Mine of level 3 (T400) or 2 (T445), out of the pieces of its solid.

    blender -b <level.blend of build_level.py> -P stages_level.py -- <1|2|3> <stage.blend>

Runs stages.py, the stages of level 1, with some of its text replaced: the stone breaks, falls and stands
again in the same way, over the same violet crystals and their cart. Here is only what a larger level
has more: the orange crystals and their cart, and at level 3 the red ones. A file without a third cart is
level 2. 3 only prints the sizes. build_level.py renders them.
"""
from pathlib import Path

SOURCE = (Path(__file__).resolve().parent / "stages.py").read_text()


def run(start, end, swap=()):
    """Run stages.py from `start` up to `end`, some of its text replaced."""
    text = SOURCE[SOURCE.index(start):]
    text = text[:text.index(end)] if end else text
    for old, new in swap:
        assert old in text, old
        text = text.replace(old, new)
    exec(compile(text, "stages.py", "exec"), globals())


def group(colour):
    """The crystals of one colour that grow in the ground, in the order build_level.py made them."""
    name = {"violet": "crystal"}.get(colour, "crystal-" + colour)
    return [o for o in D if o.name.startswith("crystal") and o.parent == mine and o.data.materials[0].name == name]


def wagon(colour):
    """Holder, boards, wheels and load of a cart; the board under the load goes, it would show."""
    holder = D[{"orange": "cart.001", "red": "cart.002"}[colour]]
    load = [o for o in holder.children if o.name.startswith("crystal")]
    assert load[0].data.materials[0].name == "crystal-" + colour
    boards = [o for o in holder.children if o.type == "MESH" and o not in load]
    D.remove(boards.pop(next(i for i, o in enumerate(boards) if abs(o.location.z - .90) < .001 and o.dimensions.y > .9)))
    return holder, boards, [o for o in holder.children if o.name.startswith("wheel")], load


def on_ground(holder, parts):
    """Lower or raise a cart until its lowest part touches the ground."""
    bpy.context.view_layer.update()
    holder.location.z -= points([*parts, *(c for o in parts for c in o.children)])[:, 2].min()
    bpy.context.view_layer.update()


def broken(crystals, how):
    """Snap each crystal and lay its point down. how: share that stays, tilt of the break, x, y, turn."""
    for o, (share, tilt, x, y, turn) in zip(crystals, how, strict=True):
        drop(snap(o, share, tilt), x, y, turn)


def spill(load, x, y, long, wide, turn, high):
    """Pour a load out: a flat heap round x, y, `turn` degrees is its long way."""
    a = math.radians(turn)
    for o in load:
        d, t = min(1.25, abs(rnd.gauss(0, .62))), rnd.uniform(0, math.tau)
        u, v = long * d * math.cos(t), wide * d * math.sin(t)
        drop(o, x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a), rnd.uniform(0, 360), max(-.03, high * (1 - d) * rnd.uniform(.2, 1)))


run("import math", "# ---------- the two stages", [("-3.2 < x < 4.3 and -6.6 < y < 2.6", "-4.9 < x < 5.7 and -6.9 < y < 2.6")])
LEVEL = 3 if "cart.002" in D else 2
run("big = [", "if STAGE == 1:", [('big = [o for o in D if o.name.startswith("crystal") and o.parent == mine]', 'big = group("violet")')])

if STAGE == 1:
    run("if STAGE == 1:", "if STAGE == 2:", [
        ("(1.75, -1.75, 1.95, -1.55, 1.45, 2.3, -2.2), (-3.75, -3.35, -4.75, -4.1, -4.2, -3.35, -2.9)", "(1.75, -1.45, 1.85, -1.35, 1.45, 1.75, -1.5), (-3.55, -4.35, -4.75, -5.1, -4.2, -3.0, -5.6)"),
        ("(1.95, -5.25, .09, 86, 0)", "(1.35, -6.35, .09, 86, 0)"),
        ("drop(kegs[0], 3.05, -1.95, 25)", "drop(kegs[0], 4.75, -2.15, 25)"),
    ])
    # The orange cart was thrown on its side, away from the stone: its load lies before its mouth.
    holder, boards, wheels, load = wagon("orange")
    holder.location = (3.05, -4.55, 0)
    holder.rotation_euler = (math.radians(-101), 0, holder.rotation_euler.z)
    on_ground(holder, [*boards, *wheels])
    spill(load, 4.45, -3.75, 1.05, .62, -60, .34)
    if LEVEL == 3:
        # The red one lost its front wheels: the nose is on the ground, the load ran out over it.
        holder, boards, wheels, load = wagon("red")
        holder.location = (-2.95, -3.55, 0)
        front = [w for w in wheels if w.location.x > 0]
        tongue = [o for o in boards if o.location.x > 1.2]
        body = [o for o in boards if o not in tongue]
        holder.rotation_euler = (0, math.radians(13), holder.rotation_euler.z)
        on_ground(holder, [*body, *(w for w in wheels if w not in front)])
        for o, (x, y, z, tilt, turn) in zip(front, ((-4.30, -3.60, .09, 90, 30), (-2.35, -5.35, .09, 87, 0))):
            o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(tilt), 4, "X")
        for o, (x, y, turn) in zip(tongue, ((-4.45, -4.55, 215), (-4.75, -4.05, 120))):
            drop(o, x, y, turn)
        for o in load[:60]:  # some stay on the floor, in the lower end
            o.location.z -= .42
        spill(load[60:], -3.20, -4.90, .80, .66, -117, .32)
    # The groups broke like the violet one; the points lie away from the stone.
    broken(group("orange"), ((.34, (.3, .1, 0), 4.15, -.65, 20), (.45, (.2, -.3, 0), 2.45, -2.35, 200), (.42, (-.3, .2, 0), 4.75, -.15, -35), (.5, (.2, .2, 0), 4.0, -1.35, 75),
                             (.45, (-.2, .1, 0), 4.1, -2.15, 130), (.6, (.2, 0, 0), 3.35, -1.75, 0), (.6, (0, .3, 0), 3.0, -2.2, 80), (.6, (.1, -.2, 0), 3.7, -.3, 50)))
    if LEVEL == 3:
        broken(group("red"), ((.27, (.3, -.2, 0), -4.05, -1.35, 235), (.42, (.2, .3, 0), -3.7, -.35, 160), (.40, (-.3, .1, 0), -2.75, -1.95, 200),
                              (.6, (.2, .2, 0), -3.35, -2.1, 40), (.6, (-.2, .1, 0), -2.0, -2.0, 100), (.5, (.3, 0, 0), -3.6, .35, 70), (.5, (0, .3, 0), -4.5, -.35, 20)))
    chips(90 if LEVEL == 3 else 50, ((3.3, -3.0, .7), (-3.4, -2.6, .7), (3.0, -5.5, .6), (-2.6, -5.9, .5))[::1 if LEVEL == 3 else 2], SKIN, (.06, .08, .1, .16, .22))

if STAGE == 2:
    # The piece with the first sign waits at the left, where it hides no crystals from the camera of the
    # game; the tip lies before it. At level 3 the red cart will stand there, so that cart is not there yet.
    MIDDLE = (-4.10, -1.95, 1.0) if LEVEL == 3 else (-4.32, -1.90, 1.0)  # level 2 has loose rocks there
    run("if STAGE == 2:", "bpy.context.view_layer.update()\nfor o in [o for", [
        ("lay(middle, (-.20, .22, 1), -4, (2.95, -2.75, 1.0), -.10)", f"lay(middle, (-.12, .16, 1), 14, {MIDDLE}, -.10)"),
        ("lay(tip, (-.25, -1, .02), 60, (-2.35, -3.0, .6), -.10)", "lay(tip, (-.30, -1, .02), 60, (-2.20, -4.05, .6), -.10)"),
        ("(3.95, -.95, 0)", "(4.55, -1.72, 0)"), ("(4.12, -.30, 0)", "(5.02, -1.25, 0)"),
        ("(1.7, -2.9, .7)", "(1.6, -3.2, .5)"),
    ])
    if LEVEL == 3:
        holder, boards, wheels, load = wagon("red")
        for o in [*boards, *(c for w in wheels for c in w.children), *wheels, *load, holder]:
            D.remove(o)
    holder, boards, wheels, load = wagon("orange")  # on its wheels, its first pieces on the floor
    for o in load[34:]:
        D.remove(o)
    for o in load[:34]:
        o.location.z -= .42
    for colour, foot, wide, high in (("orange", (2.60, -.85, 0), .58, .50), ("red", (-2.55, -.60, 0), .55, .42))[:LEVEL - 1]:
        for o in group(colour):
            moved(o, Matrix.Translation(foot) @ Matrix.Diagonal((wide, wide, high, 1)) @ Matrix.Translation(-Vector(foot)))
    chips(40, ((3.2, -2.6, .7), (-3.3, -2.9, .7), (3.0, -5.4, .6)), SKIN, (.06, .08, .1, .16))

run("bpy.context.view_layer.update()\nfor o in [o for", None)
