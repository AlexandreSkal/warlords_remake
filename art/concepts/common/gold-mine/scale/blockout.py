"""Scale guide of the Gold Mine, level 1: plain blocks seen by the game camera (T328).

    blender -b --factory-startup -P blockout.py -- <dwarf.glb> <out_dir>

Metres, front -Y (the side with the cart), right +X, ground at 0. Measured on the
WBC2 sprite BRG0.RLE, which looks at the front right corner; the platform is 4.4 m
wide, the scale of the sprite against the Citadel (14 m). Dwarves are 1.40 m.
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
HEIGHT, GROUND = 1.40, 28.0
HALF = 2.2          # half of the platform
FLOOR, DECK = .50, 4.05  # top of the lower floor and of the platform
AXLE = DECK + 1.85
SPOTS = [(-6.2, -2.2), (-4.6, -4.2), (-1.6, -5.2), (1.4, -5.0), (4.4, -3.6), (6.2, -1.2), (7.4, 1.6), (-8.4, .6)]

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
    "post": (.17, .075, .04), "plank": (.42, .17, .05), "rail": (.13, .075, .05), "brace": (.27, .10, .05),
    "beam": (.045, .03, .022), "wheel": (.07, .055, .05), "rope": (.50, .27, .13), "blue": (.03, .11, .4), "iron": (.2, .19, .18),
    "earth": (.13, .07, .06), "barrel": (.30, .14, .04), "gold": (.85, .48, .04), "hole": (.004, .003, .003),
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


def floor(z, half, hole):
    """A plank floor with a square hole in the middle."""
    for s in (-1, 1):
        box("plank", (-half, half), sorted((s * hole, s * half)), (z - .16, z))
        box("plank", sorted((s * hole, s * half)), (-hole, hole), (z - .16, z))


def railing(z, half, height, posts):
    for s in (-1, 1):
        for k in range(4):
            h = z + height * (.22 + .24 * k)
            box("rail", (-half, half), (s * half - .03, s * half + .03), (h - .045, h + .045))
            box("rail", (s * half - .03, s * half + .03), (-half, half), (h - .045, h + .045))
        for i in range(posts):
            p = -half + 2 * half * i / (posts - 1)
            box("rail", (p - .05, p + .05), (s * half - .06, s * half + .06), (z, z + height))
            box("rail", (s * half - .06, s * half + .06), (p - .05, p + .05), (z, z + height))


# Two floors with the shaft in the middle; four heavy leaning corner posts between them.
floor(FLOOR, 1.85, .95)
box("hole", (-.95, .95), (-.95, .95), (0, .02))
railing(FLOOR, 1.78, .62, 6)
floor(DECK, HALF, 1.25)
railing(DECK, HALF - .08, .75, 6)
for x in (-1, 1):
    for y in (-1, 1):
        foot, head = Vector((x * 1.95, y * 1.95, 0)), Vector((x * 1.5, y * 1.5, DECK - .1))
        bar("post", foot, head, .40, .40)
        bar("post", foot, foot + (head - foot) * .30, .50, .50)
bar("plank", (2.14, -2.14, 0), (1.80, -1.80, 2.9), .34, .16).rotation_euler.rotate_axis("Z", math.radians(45))
# X brace on the front and on the back.
for y in (-1, 1):
    bar("brace", (-1.75, y * 1.78, .75), (1.5, y * 1.6, 3.2), .10, .34)
    bar("brace", (-1.35, y * 1.55, 3.6), (1.7, y * 1.83, .7), .10, .24)

# Winding frame: two portals across, blue shoes on the four posts, axle from front to back.
for y in (-1.25, 1.35):
    for x in (-1.22, 1.08):
        box("beam", (x - .27, x + .27), (y - .27, y + .27), (DECK, AXLE + .15))
        box("blue", (x - .34, x + .34), (y - .34, y + .34), (DECK, DECK + .75))
    box("beam", (-1.50, 1.36), (y - .28, y + .28), (AXLE, AXLE + .40))
rod("iron", (-.07, -1.75, AXLE), (-.07, 1.85, AXLE), .13)
for y in (-.75, .68):
    rod("wheel", (-.07, y - .19, AXLE), (-.07, y - .08, AXLE), 1.30)
    rod("wheel", (-.07, y - .08, AXLE), (-.07, y + .08, AXLE), 1.14)
    rod("wheel", (-.07, y + .08, AXLE), (-.07, y + .19, AXLE), 1.30)
    for i in range(8):
        a = math.pi / 4 * i
        c = (-.07 + .78 * math.cos(a), AXLE + .78 * math.sin(a))
        rod("hole", (c[0], y - .20, c[1]), (c[0], y + .20, c[1]), .15)
rod("rope", (-.07, -.56, AXLE), (-.07, .49, AXLE), .42)
rod("rope", (.35, 0, AXLE), (.35, 0, .1), .06)

# Spoil heap at the left and the trough that feeds it from the platform.
HEAP = (-4.0, -.6)
rod("earth", (*HEAP, 0), (*HEAP, 1.0), 1.95, 1.55, 48)
rod("earth", (*HEAP, 1.0), (*HEAP, 2.5), 1.55, .70, 48)
rod("earth", (*HEAP, 2.5), (*HEAP, 3.3), .70, .10, 48)
bar("iron", (-1.7, -.6, 4.28), (-3.35, -.6, 4.08), .62, .06)
for s in (-1, 1):
    bar("plank", (-1.7, -.6 + s * .33, 4.41), (-3.35, -.6 + s * .33, 4.21), .06, .36)

# Cart with gold, its tongue to the right and forward; barrels.
cart = len(parts)
box("post", (-1.05, 1.05), (-.55, .55), (.42, .48))
for s in (-1, 1):
    box("post", (-1.05, 1.05), sorted((s * .52, s * .60)), (.42, 1.02))
    box("post", sorted((s * 1.05, s * 1.13)), (-.60, .60), (.42, 1.02))
    box("blue", (-1.16, 1.16), sorted((s * .50, s * .64)), (1.02, 1.10))
    box("blue", sorted((s * 1.02, s * 1.16)), (-.64, .64), (1.02, 1.10))
    for x in (-.66, .66):
        rod("wheel", (x, s * .62, .28), (x, s * .76, .28), .28)
for x, y, r in ((-.55, 0, .44), (.05, .18, .36), (.10, -.22, .32), (.60, .05, .34), (.75, -.25, .22), (-.1, 0, .4)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r, location=(x, y, .90))
    done("gold")
rod("plank", (1.13, 0, .5), (1.75, 0, .30), .06)
box("iron", (1.68, 1.80), (-.17, .17), (.22, .36))
holder = bpy.data.objects.new("cart", None)
bpy.context.collection.objects.link(holder)
for o in parts[cart:]:
    o.parent = holder
holder.location = (-.85, -3.45, 0)
holder.rotation_euler.z = math.radians(-28)
for x, y, r in ((1.05, -2.55, .24), (1.50, -2.75, .31), (2.62, 1.05, .24), (2.70, 1.65, .31)):
    rod("barrel", (x, y, 0), (x, y, r * 1.25), r * .82, r)
    rod("barrel", (x, y, r * 1.25), (x, y, r * 2.5), r, r * .82)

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
for name, turn in (("guide-game", 45), ("guide-game-back", 225)):
    mine.rotation_euler.z = math.radians(-turn)
    for o in dwarves:
        o.hide_render = turn > 180  # they stand for the front
    shot(name, 38, 0, (0, .4, 1.2), far, (1536, 864))
mine.rotation_euler.z = 0

for o in dwarves + [ground]:
    o.hide_render = True
s.render.film_transparent = True
cam.type, cam.ortho_scale = "ORTHO", 10.6
for name, pitch, turn, x in (("view-front", 0, 0, -1.5), ("view-high-front", 38, 45, -1.2), ("view-high-back", 38, 225, -1.2), ("check-sprite", 45, 45, -1.2)):
    so.rotation_euler = (math.radians(40), 0, math.radians(turn - 20))
    shot(name, pitch, turn, (x, -.6, 3.2), 40, (800, 900))
