"""The ruin and the half restored Quarry, from the pieces of the finished one (T358).

    blender -b <quarry.blend of character.py> -P stages.py -- <1|2|3> <stage.blend>

Boulders, skirt and all loose stone round the hill stay where they are, so the footprint cannot
move. The hill of each stage comes from character.py: the same mound and foot, its brow lower and
fallen into the cut. As in the damaged quarry of WBC2 (BRS0d) the cart lies upside down, the ladder
and the kegs lie on the ground and the sign has fallen over. A razed mine belongs to nobody: what
shows the colour of the owner is grey. 3 only prints the sizes. character.py renders them.
"""
import math
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

STAGE, OUT = int(sys.argv[-2]), sys.argv[-1]
GREY = (.150, .146, .138, 1)
rnd = random.Random(358)
D = bpy.data.objects
mine, cart = D["mine"], D["cart"]
bpy.context.view_layer.update()


def named(name):
    return [o for o in D if o.name.split(".")[0] == name and o.type == "MESH"]


def tree(o):
    return [o, *(q for c in o.children for q in tree(c))]


def points(objects):
    deps = bpy.context.evaluated_depsgraph_get()
    out = []
    for o in objects:
        if o.type == "MESH":
            e = o.evaluated_get(deps)
            m = e.to_mesh()
            v = np.empty(len(m.vertices) * 3)
            m.vertices.foreach_get("co", v)
            w = np.array(o.matrix_world)
            out.append(v.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3])
            e.to_mesh_clear()
    return np.concatenate(out)


def turned(x=0, y=0, z=0):
    return Matrix.Rotation(math.radians(z), 4, "Z") @ Matrix.Rotation(math.radians(y), 4, "Y") @ Matrix.Rotation(math.radians(x), 4, "X")


def moved(objects, m):
    """Move objects together by a world matrix (not the children of one another)."""
    for o in objects:
        o.matrix_world = m @ o.matrix_world
    bpy.context.view_layer.update()


def lay(objects, turn, to, low=0.0):
    """Turn pieces round their middle and put it at (x, y), the lowest point at the height `low`."""
    p = points([q for o in objects for q in tree(o)])
    mid = Vector((p.min(0) + p.max(0)) / 2)
    moved(objects, Matrix.Translation((*to, 0)) @ turn @ Matrix.Translation(-mid))
    p = points([q for o in objects for q in tree(o)])
    moved(objects, Matrix.Translation((0, 0, low - p[:, 2].min())))


def loose(o, straight=False):
    """Take a piece out of its parent, where it is; `straight`: with its own axes along those of the world."""
    at = o.matrix_world.copy()
    o.parent = mine
    o.matrix_world = Matrix.Translation(at.translation) if straight else at
    bpy.context.view_layer.update()


still = [o for o in D if o.type == "MESH" and o.parent == mine and o.name.split(".")[0] in ("block", "boulder", "floor")]
load = [o for o in cart.children if o.name.startswith("block")]
slabs, bits = load[:11], load[11:]
if STAGE < 3:
    D.remove(D["hill"])
    hill = D[f"hill {STAGE}"]
    hill.hide_render = hill.hide_viewport = False
    ramp = next(n for n in bpy.data.materials["paint"].node_tree.nodes if n.type == "VALTORGB")
    ramp.color_ramp.elements[1].color = GREY
    bpy.context.view_layer.update()
for o in [o for o in D if o.name.startswith("hill ") and o.hide_render]:
    D.remove(o)


def ground(x, y):
    """Height of the hill, or the ground beside it."""
    hit, at, *_ = hill.ray_cast((x, y, 9), (0, 0, -1))
    return max(0, at.z) if hit else 0


SHAPES = []
for o in load:  # the slabs of the cart are whole stones, closed all round: the fallen ones are made of them
    v = points([o])
    SHAPES.append((o.data, (v.min(0) + v.max(0)) / 2, np.ptp(v, 0).max(), np.array(o.matrix_world)))


def stone(x, y, r, sink=.25, big=True):
    """One fallen block, about r metres long, on whatever is under it."""
    data, _, size, _ = rnd.choice(SHAPES[:11] if big else SHAPES[11:])
    o = D.new("fallen", data)
    bpy.context.collection.objects.link(o)
    o.parent = mine
    v = np.empty(len(data.vertices) * 3)
    data.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)
    mid = (v.min(0) + v.max(0)) / 2
    k = r / size
    turn = Matrix([[rnd.gauss(0, 1) for _ in range(3)] for _ in range(3)]).to_quaternion().to_matrix().to_4x4()
    fat = Matrix.Diagonal((k, k, k * rnd.uniform(1.0, 1.9), 1))  # some thicker than slabs
    m = turn @ fat @ Matrix.Translation(-Vector(mid))
    w = v @ np.array(m)[:3, :3].T + np.array(m)[:3, 3]
    o.matrix_world = Matrix.Translation((x, y, ground(x, y) - w[:, 2].min() - np.ptp(w[:, 2]) * sink)) @ m


def fan(count, sizes, reach, big):
    """Stones on the fan of fallen rock: from under the brow out through the mouth of the cut."""
    while count:
        a, d = math.radians(rnd.gauss(-105, 32)), reach * rnd.random() ** .75
        x, y = .15 + d * math.cos(a), 1.75 + d * math.sin(a)
        if STAGE == 2 and abs(x + .32) < .75 and y > .3:  # the ladder stands there
            continue
        if -2.1 < x < 1.25 and y > -1.0:
            stone(x, y, rnd.choice(sizes) * rnd.uniform(.85, 1.2), rnd.uniform(.15, .4), big)
            count -= 1


ladder, sign = named("ladder"), [*named("sign"), *named("panel")]
kegs = sorted(named("barrel"), key=lambda o: o.location.x)  # large, small
wheels = [o for o in cart.children if o.name.startswith("wheel")]
planks = [o for o in cart.children if o.type == "MESH" and o.data.materials[0].name == "plank" and o.dimensions.x > 2.2]
rungs = sorted((o for o in ladder if o.dimensions.x < 1), key=lambda o: o.location.z)

if STAGE == 1:
    fan(16, (.75, .95, 1.15), 2.7, True)
    fan(34, (.35, .45, .6), 3.0, True)
    fan(110, (.10, .16, .24), 3.2, False)
    # the cart upside down on what it carried, one wheel and one board off
    for o in load:
        loose(o)
    wheel, off = wheels[0], planks[-2]
    for o in (wheel, off):
        loose(o, True)
    lay([cart], turned(172, 5, -128), (-1.30, -1.75), .02)
    lay([wheel], turned(90, 0, 30), (-2.95, -1.35))
    lay([off], turned(88, 0, 14), (-1.75, -3.05))
    for o, (x, y, z) in zip(slabs, ((-.05, -2.00, 20), (-2.45, -.85, 80), (-.02, -1.62, 140), (-2.50, -2.05, 0), (-.62, -2.86, 60), (-2.15, -.35, 30),
                                    (.10, -1.05, 200), (-2.45, -2.95, 100), (-.75, -.55, 10), (-3.1, -1.95, 50), (-2.95, -2.75, 75))):
        lay([o], turned(rnd.uniform(-18, 18), rnd.uniform(-18, 18), z), (x, y), -.03)
    for o in bits:
        lay([o], turned(z=rnd.uniform(0, 360)), (rnd.gauss(-1.2, 1.0), rnd.gauss(-2.2, .7)), -.02)
    # ladder on the ground, one rung out of it
    loose_rung = rungs[3]
    lie = Matrix.Rotation(-math.atan2(2.12, .90), 4, "X")  # from leaning to flat
    lay([o for o in ladder if o != loose_rung], turned(z=-62) @ lie, (.72, -2.88), .01)
    lay([loose_rung], turned(z=35), (1.62, -3.25))
    lay([kegs[0]], turned(90, 0, 55), (-2.35, .15), -.01)
    lay([kegs[1]], turned(90, 0, -20), (-3.05, -.70), -.01)
    # the sign fell back on the skirt, its face up
    foot = Vector((1.89, -2.57, 0))
    moved(sign, Matrix.Translation(foot + Vector((.42, .10, .02))) @ turned(-58, 0, -14) @ Matrix.Translation(-foot))

if STAGE == 2:
    fan(8, (.6, .75, .9), 2.3, True)
    fan(18, (.3, .4, .5), 2.4, True)
    fan(50, (.10, .15, .22), 2.6, False)
    for o in slabs[3:]:
        D.remove(o)
    # three wheels: the corner without one stands on the ground
    wheel = next(w for w in wheels if w.location.x < 0 and w.location.y > 0)
    loose(wheel, True)
    lay([wheel], turned(90, 0, 10), (-2.75, -1.10))
    cart.rotation_euler = (math.radians(-7), math.radians(-4), cart.rotation_euler.z)
    bpy.context.view_layer.update()
    p = points(tree(cart))
    moved([cart], Matrix.Translation((0, 0, -p[:, 2].min())))
    # ladder up again, two rungs still missing; small keg on its side; sign up, a little crooked
    for o, x, y, z in zip((rungs[2], rungs[4]), (.28, .50), (-1.62, -1.80), (15, 50)):
        lay([o], turned(z=z), (x, y))
    lay([kegs[1]], turned(90, 0, -35), (-1.75, .30), -.01)
    foot = Vector((1.89, -2.57, 0))
    moved(sign, Matrix.Translation(foot) @ turned(-4, 6, -5) @ Matrix.Translation(-foot))

bpy.context.view_layer.update()
kept = set(still)
for o in [o for o in D if o.type == "MESH" and o not in kept and not o.name.startswith("hill")] if STAGE < 3 else []:  # nothing shows under the ground
    v = np.empty(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get("co", v)
    w = np.array(o.matrix_world)
    at = v.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]
    if at[:, 2].min() < 0:
        at[:, 2] = np.maximum(at[:, 2], 0)
        if o.data.users > 1:
            o.data = o.data.copy()
        o.data.vertices.foreach_set("co", ((at - w[:3, 3]) @ np.linalg.inv(w[:3, :3]).T).ravel())
        o.data.update()
for label, some in (("still", still), ("all", [o for o in D if o.type == "MESH"])):
    p = points(some)
    print(f"SIZE {label} " + " ".join(f"{q:.2f}" for pair in zip(p.min(0), p.max(0)) for q in pair))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
