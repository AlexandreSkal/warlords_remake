"""Scale guide of the Ore Mine, level 1: plain blocks seen by the game camera (T335).

    blender -b --factory-startup -P blockout.py -- <dwarf.glb> <out_dir>

Front -Y (the side with the tunnel and the cart), right +X, ground at 0. Measured on the
WBC2 sprite Brm0.rle, which looks at the front right corner from 45 degrees, at the scale
of the Gold Mine sprite (T328); then all of it is made K times smaller so that what stands
fits in the 10 m of a level 1 mine. Numbers below are before K. Dwarves are 1.40 m.
Game camera: pitch 38, horizontal FOV 54 (T143), 28 m of ground across the middle.
Writes guide-game.png, guide-game-back.png, check-sprite.png (the angle of the
sprite, to compare) and, on white, view-*.png, joined with:
    magick view-front.png view-high-front.png view-high-back.png -background white -alpha remove +append guide-sheet.png
"""
import math
import sys

import bpy
from mathutils import Vector

DWARF, OUT = sys.argv[-2:]
HEIGHT, GROUND, K = 1.40, 28.0, .82
SPOTS = [(-7.6, -.8), (-6.6, -4.4), (-2.4, -6.6), (1.4, -5.9), (4.6, -4.6), (6.8, -2.2), (8.4, 1.2), (-6.0, 2.6)]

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
    "brick": (.50, .20, .09), "light": (.62, .33, .17), "cap": (.20, .19, .18), "jamb": (.17, .15, .15), "vat": (.13, .15, .11),
    "iron": (.12, .10, .09), "wood": (.45, .17, .04), "tube": (.07, .06, .045), "blue": (.03, .11, .4), "ore": (.10, .075, .075),
    "copper": (.50, .20, .07), "rock": (.17, .15, .13), "hot": (1, .30, .02), "hole": (.004, .003, .003),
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


def frustum(mat, center, z, low, high, shift=(0, 0)):
    """A cut pyramid: half sizes low and high, the top moved by shift."""
    (cx, cy), v = center, []
    for h, (a, b), (dx, dy) in ((z[0], low, (0, 0)), (z[1], high, shift)):
        v += [(cx + dx + sx * a, cy + dy + sy * b, h) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    mesh = bpy.data.meshes.new(mat)
    mesh.from_pydata(v, [], [(3, 2, 1, 0), (4, 5, 6, 7), *((i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4))])
    o = bpy.data.objects.new(mat, mesh)
    bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    return done(mat)


def ring(mat, x, y, z, r, inside, r_top=None):
    """A round wall, open above, with its floor sunk to 60 percent of the height."""
    n, top, v, f = 48, r if r_top is None else r_top, [], []
    low = z[0] + (z[1] - z[0]) * .6
    for i in range(n):
        c, s = math.cos(math.tau * i / n), math.sin(math.tau * i / n)
        v += [(x + r * c, y + r * s, z[0]), (x + top * c, y + top * s, z[1]), (x + inside * c, y + inside * s, z[1]), (x + inside * c, y + inside * s, low)]
        a, b = 4 * i, 4 * ((i + 1) % n)
        f += [(a + k, b + k, b + k + 1, a + k + 1) for k in range(3)]
    mesh = bpy.data.meshes.new(mat)
    mesh.from_pydata(v, [], f)
    o = bpy.data.objects.new(mat, mesh)
    bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    done(mat)


def rocks(spots):
    for i, (x, y, r) in enumerate(spots):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r, location=(x, y, r * .5), rotation=(i, i * 2, i * 3))
        done("rock")


# The furnace: a brick pyramid with a flat grey stone cap.
W, D, TOP, CAP = 3.6, 3.0, 5.9, 5.4
half = lambda z: (W - (W - 1.1) * z / TOP, D - (D - .76) * z / TOP)
frustum("brick", (0, 0), (0, CAP), half(0), half(CAP))
frustum("cap", (0, 0), (CAP, TOP), [v + .03 for v in half(CAP)], half(TOP))
for i in range(1, 11):  # brick courses
    z = CAP * i / 11
    frustum("jamb", (0, 0), (z - .02, z + .02), [v + .012 for v in half(z - .02)], [v + .012 for v in half(z + .02)])

# Tunnel in the middle of the front: two stone jambs that lean together, three blue stones above.
face = lambda z, out=0: -half(z)[1] - out
mesh = bpy.data.meshes.new("hole")
mesh.from_pydata([(-1.45, face(0, .04), 0), (1.45, face(0, .04), 0), (.8, face(2.3, .04), 2.3), (-.8, face(2.3, .04), 2.3)], [], [(0, 1, 2, 3)])
hole = bpy.data.objects.new("hole", mesh)
bpy.context.collection.objects.link(hole)
bpy.context.view_layer.objects.active = hole
done("hole")
for s in (-1, 1):
    bar("jamb", (s * 1.5, face(0, .12), 0), (s * .88, face(2.35, .12), 2.35), .30, .62)
for x, low, high in ((-.5, 1.95, 2.65), (0, 2.05, 3.05), (.5, 1.95, 2.65)):
    bar("blue", (x, face(low, .16), low), (x, face(high, .16), high), .47, .42)

# On the right and on the left side: two buttresses with a stack of black tubes between them.
for s in (-1, 1):
    for y in (-1.45, .95):
        frustum("brick", (s * 3.60, y), (0, 1.2), (.75, .36), (.36, .27), (-s * .22, 0))
        frustum("light", (s * 3.38, y), (1.2, 1.26), (.36, .27), (.36, .27))
    for row in range(4):
        for i in range(5 - row % 2):
            y = -.89 + .32 * i + .16 * (row % 2)
            z = .17 + .28 * row
            rod("tube", (s * 2.6, y, z), (s * (4.15 - .22 * row), y, z), .16, sides=12)
            rod("hole", (s * (4.15 - .22 * row), y, z), (s * (4.16 - .22 * row), y, z), .10, sides=12)

# Behind: the round vat with the four-legged hoist over it, roller from left to right.
VAT, RIM, AXLE = 4.0, 2.8, 6.3
ring("vat", 0, VAT, (0, RIM), 1.77, 1.27)
rod("hole", (0, VAT, 1.60), (0, VAT, 1.72), 1.27)
for sx in (-1, 1):
    for sy in (-1, 1):
        knee = (sx * 1.27, VAT + sy * 1.27, RIM + .05)
        rod("iron", (sx * .55, VAT + sy * .08, AXLE), knee, .13)
        rod("iron", knee, (sx * 1.30, VAT + sy * 1.30, 0), .13)
for sy in (-1, 1):
    for t in (.42, .80):
        x, y, z = .55 + .72 * t, VAT + sy * (.08 + 1.19 * t), AXLE - (AXLE - RIM) * t
        rod("iron", (-x, y, z), (x, y, z), .055)
rod("iron", (-.80, VAT, AXLE), (.80, VAT, AXLE), .16)
rod("copper", (-.25, VAT, AXLE), (.25, VAT, AXLE), .25)
for s in (-1, 1):
    rod("iron", (s * .25, VAT, AXLE), (s * .42, VAT, AXLE), .36)
rod("copper", (.05, VAT - .22, AXLE), (.05, VAT - .22, 1.7), .055)

# Behind at the right: the low crucible full of molten metal, with rocks at its foot.
ring("light", 2.4, 5.5, (0, 1.15), 1.25, .68, 1.0)
rod("hot", (2.4, 5.5, .90), (2.4, 5.5, 1.02), .68)
rocks([(2.2, 3.6, .42), (2.75, 3.75, .40), (3.0, 3.3, .30), (3.3, 4.2, .25), (3.7, 4.6, .22), (3.95, 5.1, .2), (4.0, 5.7, .28), (3.8, 6.3, .3),
       (3.75, 2.6, .28), (3.9, 2.2, .24), (4.45, 1.5, .26), (-3.3, 3.2, .3), (-2.7, 3.5, .36)])

# Track out of the tunnel, the cart with ore on it, one barrel at each side of the tunnel.
for i in range(9):
    y = -6.35 + .56 * i
    box("wood", (-1.0, 1.0), (y - .13, y + .13), (0, .12))
for s in (-1, 1):
    box("tube", (s * .72 - .09, s * .72 + .09), (-6.65, -2.2), (.12, .30))
    rod("wood", (s * 1.78, -3.5, 0), (s * 1.78, -3.5, .45), .24, .30)
    rod("wood", (s * 1.78, -3.5, .45), (s * 1.78, -3.5, .85), .30, .22)
CART = -4.35
frustum("wood", (0, CART), (.62, 1.25), (.50, 1.10), (.62, 1.22))
for s in (-1, 1):
    box("blue", sorted((s * .54, s * .68)), (CART - 1.30, CART + 1.30), (1.25, 1.35))
    box("blue", (-.68, .68), sorted((CART + s * 1.16, CART + s * 1.30)), (1.25, 1.35))
    for y in (-.62, .62):
        rod("iron", (s * .66, CART + y, .63), (s * .78, CART + y, .63), .33)
for i in range(16):
    x, y, r = .36 * math.sin(i * 2.4), CART - .95 + 1.9 * i / 15, .24 + .07 * math.sin(i * 5)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r, location=(x, y, 1.32), rotation=(i, i, i))
    done("ore")

mine = bpy.data.objects.new("mine", None)
bpy.context.collection.objects.link(mine)
for o in parts:
    if o.parent is None:
        o.parent = mine
mine.scale = (K, K, K)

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
for name, turn in (("guide-game", 45), ("guide-game-back", 225)):
    mine.rotation_euler.z = math.radians(-turn)
    for o in dwarves:
        o.hide_render = turn > 180  # they stand for the front
    shot(name, 38, 0, (0, .4, 1.2), far, (1536, 864))
mine.rotation_euler.z = 0

for o in dwarves + [ground]:
    o.hide_render = True
s.render.film_transparent = True
cam.type, cam.ortho_scale = "ORTHO", 11.0
for name, pitch, turn in (("view-front", 0, 0), ("view-high-front", 38, 45), ("view-high-back", 38, 225), ("check-sprite", 45, 45)):
    so.rotation_euler = (math.radians(40), 0, math.radians(turn - 20))
    side = .6 if turn else 0
    shot(name, pitch, turn, (side, side, 2.3), 40, (900, 760))
