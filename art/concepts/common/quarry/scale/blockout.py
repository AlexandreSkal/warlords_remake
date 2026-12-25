"""Scale guide of the Quarry, level 1: plain blocks seen by the game camera (T334).

    blender -b --factory-startup -P blockout.py -- <dwarf.glb> <out_dir>

Metres, front -Y (the side of the cut, the cart and the sign), right +X, ground at 0.
Measured on the WBC2 sprite Brs0.rle, which looks straight at the front, at 15.8 px
per metre, the scale of the Gold Mine. Dwarves are 1.40 m.
Game camera: pitch 38, horizontal FOV 54 (T143), 28 m of ground across the middle.
Writes guide-game.png, guide-game-back.png, check-sprite.png (the angle of the
sprite, to compare) and, on white, view-*.png, joined with:
    magick \( view-front.png -gravity center -background white -extent 2000x560 \) \( view-high-front.png view-high-back.png +append \) -background white -alpha remove -append guide-sheet.png
"""
import math
import random
import sys

import bpy
from mathutils import Vector

DWARF, OUT = sys.argv[-2:]
HEIGHT, GROUND = 1.40, 28.0
MIDDLE = 1.0        # depth of the middle of the footprint, which stands on the origin in the game
SPOTS = [(-6.6, -1.6), (-5.0, -3.8), (-2.4, -5.2), (.8, -5.4), (3.6, -4.8), (5.9, -3.0), (7.2, -.2), (-7.4, 1.2)]
random.seed(4)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()


def material(name, color):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    n.inputs["Base Color"].default_value = (*color, 1)
    n.inputs["Roughness"].default_value = 0.85
    return m


M = {k: material(k, c) for k, c in {
    "hill": (.20, .155, .12), "rock": (.25, .20, .165), "stone": (.33, .29, .26), "plank": (.24, .10, .035), "ladder": (.55, .22, .04),
    "wheel": (.07, .055, .05), "blue": (.03, .11, .4), "iron": (.2, .19, .18), "barrel": (.38, .17, .03),
    "ground": (.13, .15, .07)}.items()}
parts = []


def done(mat):
    o = bpy.context.object
    o.data.materials.clear()
    o.data.materials.append(M[mat])
    parts.append(o)
    return o


def box(mat, x, y, z):
    bpy.ops.mesh.primitive_cube_add(size=1, location=[sum(r) / 2 for r in (x, y, z)])
    bpy.context.object.scale = [r[1] - r[0] for r in (x, y, z)]
    return done(mat)


def rod(mat, a, b, r, r2=None, sides=32):
    a, b = Vector(a), Vector(b)
    bpy.ops.mesh.primitive_cone_add(vertices=sides, radius1=r, radius2=r if r2 is None else r2, depth=(b - a).length, location=(a + b) / 2)
    bpy.context.object.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    return done(mat)


def bar(mat, a, b, w, t):
    """A squared beam from a to b."""
    a, b = Vector(a), Vector(b)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(a + b) / 2)
    o = bpy.context.object
    o.scale = (w, t, (b - a).length)
    o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    return done(mat)


def rock(mat, x, y, z, r, tall=1.0, jag=.16):
    """A rough angular boulder; z is its middle."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=(x, y, z))
    o = bpy.context.object
    for v in o.data.vertices:
        v.co *= 1 + random.uniform(-jag, jag)
        v.co.z *= tall
    o.rotation_euler.z = random.uniform(0, 6)
    return done(mat)


# The hill: a mound on an oval foot, its top behind the middle, with a round bite taken
# out of the front left. What is left is a horseshoe with a short left and a long right arm.
FOOT, RADII, TOP, HEIGHT_HILL = (1.3, 1.45), (3.35, 2.95), (.55, 2.45), 3.2
BITE, BITE_R = (-.35, .25), 1.40


def hill(x, y):
    dx, dy = x - TOP[0], y - TOP[1]
    if abs(dx) + abs(dy) < 1e-6:
        return HEIGHT_HILL
    # share of the way from the top to the foot along this ray
    ex, ey = (TOP[0] - FOOT[0]) / RADII[0], (TOP[1] - FOOT[1]) / RADII[1]
    ux, uy = dx / RADII[0], dy / RADII[1]
    a, b, c = ux * ux + uy * uy, 2 * (ex * ux + ey * uy), ex * ex + ey * ey - 1
    k = 2 * a / (-b + math.sqrt(b * b - 4 * a * c))
    if k >= 1:
        return 0
    h = HEIGHT_HILL * (1 - k ** 1.75)
    d = math.hypot(x - BITE[0], y - BITE[1]) - BITE_R + .12 * math.sin(5 * math.atan2(y - BITE[1], x - BITE[0]))
    if y < BITE[1] and x < BITE[0] + 1.0:
        d = -1  # open towards the front
    return max(0, min(h, d * 4.5))


N = 120
verts, faces = [], []
for j in range(N + 1):
    for i in range(N + 1):
        x, y = -2.4 + 7.4 * i / N, -1.8 + 6.5 * j / N
        z = hill(x, y)
        verts.append((x, y, z + random.uniform(-.03, .03) if z else -.05))
for j in range(N):
    for i in range(N):
        a = j * (N + 1) + i
        if max(verts[k][2] for k in (a, a + 1, a + N + 1, a + N + 2)) > 0:
            faces.append((a, a + 1, a + N + 2, a + N + 1))
mesh = bpy.data.meshes.new("hill")
mesh.from_pydata(verts, [], faces)
o = bpy.data.objects.new("hill", mesh)
bpy.context.collection.objects.link(o)
bpy.context.view_layer.objects.active = o
done("hill")

# Broken blocks along the foot of the right arm and round its tip; a few at the left arm.
for x, y, r in ((.55, -.05, .30), (.80, .35, .27), (.35, .45, .24), (.30, -.75, .27), (.75, -.70, .30), (1.05, -1.05, .30), (1.0, -.45, .26), (1.55, -1.30, .30),
                (2.05, -1.50, .27), (2.50, -1.45, .32), (3.00, -1.20, .30), (3.45, -.95, .36), (3.95, -.55, .32), (4.35, -.05, .36), (4.55, .55, .33),
                (-2.10, 1.95, .32), (-2.00, 1.30, .36), (-1.75, .85, .32), (-1.2, 1.55, .28), (.1, 1.55, .26), (-.6, 1.85, .27), (.5, 1.25, .24)):
    rock("rock", x, y, r * .7, r)
rock("rock", 4.62, 1.40, .32, .33)          # the stray block at the far right
rock("rock", 1.10, -1.95, .28, .32)         # the stray block at the front
# The big round boulder with a pointed top at the left, and the split one before it; a wedge at each.
rock("rock", -3.0, 3.05, .80, 1.05, .95, .10)
rod("rock", (-3.0, 3.1, 1.30), (-2.95, 3.1, 2.10), .85, .10, 7)
rod("rock", (-3.7, 2.95, 1.05), (-4.35, 2.9, 1.25), .38, .08, 5)
rock("rock", -3.55, 1.75, .48, .60, 1.1, .1)
rock("rock", -3.05, 1.70, .42, .50, 1.0, .1)
rod("rock", (-3.8, 1.8, .75), (-4.6, 1.8, 1.0), .42, .08, 5)

# Ladder against the wall of the cut, two barrels beside it.
foot, head = Vector((-.32, .75, 0)), Vector((-.32, 1.70, 2.10))
for s in (-1, 1):
    bar("ladder", foot + Vector((s * .24, 0, 0)), head + Vector((s * .24, 0, 0)), .08, .08)
for i in range(5):
    c = foot + (head - foot) * (.12 + .185 * i)
    bar("ladder", c - Vector((.24, 0, 0)), c + Vector((.24, 0, 0)), .06, .06)
for x, y, r in ((-1.32, .95, .30), (-.92, .62, .21)):
    rod("barrel", (x, y, 0), (x, y, r * 1.35), r * .82, r)
    rod("barrel", (x, y, r * 1.35), (x, y, r * 2.7), r, r * .82)

# Sign post at the front right.
box("ladder", (1.83, 1.95), (-2.62, -2.52), (0, 1.62))
box("ladder", (1.45, 2.33), (-2.68, -2.62), (.92, 1.50))
box("blue", (1.55, 2.23), (-2.70, -2.68), (1.00, 1.42))

# Cart full of broken stone, its tongue forwards and to the left.
cart = len(parts)
box("plank", (-1.05, 1.05), (-.55, .55), (.42, .48))
for s in (-1, 1):
    box("plank", (-1.05, 1.05), sorted((s * .52, s * .60)), (.42, 1.02))
    box("plank", sorted((s * 1.05, s * 1.13)), (-.60, .60), (.42, 1.02))
    box("blue", (-1.16, 1.16), sorted((s * .50, s * .64)), (1.02, 1.10))
    box("blue", sorted((s * 1.02, s * 1.16)), (-.64, .64), (1.02, 1.10))
    for x in (-.66, .66):
        rod("wheel", (x, s * .62, .28), (x, s * .76, .28), .28)
for x, y, r in ((-.62, .05, .42), (-.1, .2, .38), (-.05, -.24, .34), (.45, .1, .38), (.75, -.2, .30), (.2, 0, .42), (-.75, -.25, .28)):
    rock("stone", x, y, .92, r, .9, .2)
rod("ladder", (1.13, 0, .5), (1.75, 0, .30), .06)
box("iron", (1.68, 1.80), (-.17, .17), (.22, .36))
holder = bpy.data.objects.new("cart", None)
bpy.context.collection.objects.link(holder)
for o in parts[cart:]:
    o.parent = holder
holder.location = (-1.2, -1.60, 0)
holder.rotation_euler.z = math.radians(-120)

mine = bpy.data.objects.new("mine", None)
bpy.context.collection.objects.link(mine)
for o in parts:
    if o.parent is None:
        o.parent = mine
holder.parent = mine

bpy.ops.mesh.primitive_plane_add(size=300)
ground = bpy.context.object
ground.data.materials.append(M["ground"])

dwarves = []
for i, (x, y) in enumerate(SPOTS):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=DWARF)
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
    low, high = min(p.z for p in pts), max(p.z for p in pts)
    k = HEIGHT / (high - low)
    root = bpy.data.objects.new(f"dwarf{i}", None)
    bpy.context.collection.objects.link(root)
    for o in new:
        if o.parent is None:
            o.parent = root
    root.scale = (k, k, k)
    root.location = (x, y, -low * k)
    root.rotation_euler.z = 0.6 * math.sin(i * 7)
    dwarves += new

sun = bpy.data.lights.new("sun", "SUN")
sun.energy = 4
so = bpy.data.objects.new("sun", sun)
so.rotation_euler = (math.radians(45), 0, math.radians(-50))
bpy.context.collection.objects.link(so)
world = bpy.data.worlds.new("w")
bpy.context.scene.world = world
world.color = (.35, .35, .38)
cam = bpy.data.cameras.new("cam")
co = bpy.data.objects.new("cam", cam)
bpy.context.collection.objects.link(co)
s = bpy.context.scene
s.camera = co
try:
    s.render.engine = "BLENDER_EEVEE"
except TypeError:
    s.render.engine = "BLENDER_EEVEE_NEXT"
s.eevee.taa_render_samples = 16
s.view_settings.view_transform = "Standard"


def shot(name, pitch, turn, target, dist, size):
    """turn: degrees around the mine, 0 = from the front, 45 = the front right corner."""
    p, t = math.radians(pitch), math.radians(turn)
    co.location = Vector(target) + dist * Vector((math.sin(t) * math.cos(p), -math.cos(t) * math.cos(p), math.sin(p)))
    co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
    s.render.resolution_x, s.render.resolution_y = size
    s.render.filepath = f"{OUT}/{name}.png"
    bpy.ops.render.render(write_still=True)


cam.angle = math.radians(54)
far = GROUND / 2 / math.tan(math.radians(27))
for name, turn in (("guide-game", 0), ("guide-game-back", 180)):
    mine.rotation_euler.z = math.radians(-turn)
    mine.location.y = -MIDDLE if turn == 0 else MIDDLE
    for o in dwarves:
        o.hide_render = turn > 0  # they stand for the front
    shot(name, 38, 0, (0, -.4, .6), far, (1536, 864))
mine.rotation_euler.z = mine.location.y = 0

for o in dwarves + [ground]:
    o.hide_render = True
s.render.film_transparent = True
cam.type, cam.ortho_scale = "ORTHO", 11.0
for name, pitch, turn, target, size in (("view-front", 0, 0, (0, 1, 1.5), (1000, 400)), ("view-high-front", 38, 0, (0, 1, .9), (1000, 720)),
                                        ("view-high-back", 38, 180, (0, 1, .9), (1000, 720)), ("check-sprite", 45, 0, (0, 1, .9), (1000, 720))):
    so.rotation_euler = (math.radians(40), 0, math.radians(turn - 20))
    shot(name, pitch, turn, target, 40, size)
