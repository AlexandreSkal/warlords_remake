"""Scale guide of the Crystal Mine, level 1: plain blocks seen by the game camera (T336).

    blender -b --factory-startup -P blockout.py -- <dwarf.glb> <out_dir>

Metres, front -Y (the side with the rune and the cart), right +X, ground at 0. Measured on
the WBC2 sprite BRC0.RLE, which looks at the front right corner, in the scale of the Gold
Mine: one pixel of a mine sprite is 6.3 cm, the same cart in both. Dwarves are 1.40 m.
Game camera: pitch 38, horizontal FOV 54 (T143), 28 m of ground across the middle.
Writes guide-game.png, guide-game-back.png, check-sprite.png (the angle of the
sprite, to compare) and, on white, view-*.png, joined with:
    magick view-front.png view-high-front.png view-high-back.png -background white -alpha remove +append guide-sheet.png
"""
import math
import sys

import bmesh
import bpy
from mathutils import Vector

DWARF, OUT = sys.argv[-2:]
HEIGHT, GROUND = 1.40, 28.0
MID = (.85, -1.9)  # middle of the ground it takes, 8 x 9 m; the stone stands at 0, 0
SPOTS = [(-7.4, -2.6), (-6.0, -4.8), (-1.6, -5.4), (1.4, -5.2), (4.4, -4.0), (6.2, -1.6), (7.4, 1.6), (-8.0, .6)]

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
    "post": (.30, .12, .04), "plank": (.42, .17, .05), "wheel": (.07, .055, .05), "blue": (.03, .11, .4), "iron": (.2, .19, .18),
    "stone": (.17, .12, .09), "foot": (.30, .15, .08), "rock": (.19, .14, .11), "crystal": (.16, .14, .62), "barrel": (.30, .14, .04),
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


# The standing stone: a drop that hangs point down on a faceted foot. (z, radius); it leans to the right rear.
STONE = [(2.15, .10), (2.7, .72), (3.5, 1.00), (4.4, 1.10), (6.2, .97), (8.0, .74), (9.0, .46), (9.4, .12)]


def lean(z):
    """How far the axis of the stone goes to the right of the sprite at height z."""
    t = .45 * max(0, z - 2.7) / 6.7
    return Vector((t * .707, t * .707, 0))


def radius(z):
    for (z0, r0), (z1, r1) in zip(STONE, STONE[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)


for (z0, r0), (z1, r1) in zip(STONE, STONE[1:]):
    rod("stone", lean(z0) + Vector((0, 0, z0)), lean(z1) + Vector((0, 0, z1)), r0, r1, 10)
rod("foot", (0, 0, .3), (0, 0, 2.75), 1.30, .55, 7)

# The rune and its two dots, on the front of the stone, 16 degrees towards its right side.
RUNE = [(-.36, 6.62), (-.05, 6.52), (.22, 6.36), (.38, 6.08), (.24, 5.86), (.02, 5.72), (-.06, 5.40), (-.14, 5.02),
        (-.24, 5.40), (-.22, 5.86), (-.44, 6.30), (-.20, 6.18), (-.12, 6.32)]
DOTS = [(-.02, 7.12, .20), (.06, 7.72, .15)]


def in_rune(u, z):
    if any((u - x) ** 2 + (z - y) ** 2 < r * r for x, y, r in DOTS):
        return True
    inside = False
    for (x0, y0), (x1, y1) in zip(RUNE, RUNE[1:] + RUNE[:1]):
        if (y0 > z) != (y1 > z) and u < x0 + (z - y0) * (x1 - x0) / (y1 - y0):
            inside = not inside
    return inside


verts, faces, step = [], [], .03
for i in range(-17, 17):
    for j in range(166, 266):
        if in_rune((i + .5) * step, (j + .5) * step):
            n = len(verts)
            for p, q in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                z, r = q * step, radius(q * step) + .03
                turn = math.radians(16) + p * step / r
                verts.append(lean(z) + Vector((r * math.sin(turn), -r * math.cos(turn), z)))
            faces.append((n, n + 1, n + 2, n + 3))
mesh = bpy.data.meshes.new("rune")
mesh.from_pydata(verts, [], faces)
mesh.materials.append(M["blue"])
rune = bpy.data.objects.new("rune", mesh)
bpy.context.collection.objects.link(rune)
parts.append(rune)


def rock(x, y, r, h=1.0, mat="rock"):
    """A lump of rock on the ground: radius r, centre at r * h * .5."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r, location=(x, y, r * h * .5))
    o = bpy.context.object
    o.scale.z = h
    o.rotation_euler.z = x * 7 + y * 3
    return done(mat)


# Rubble heap round the foot, then the loose rocks: in WBC2 three groups and some single ones.
for x, y, r, h in ((-.9, -.9, .85, 1), (.3, -1.5, .85, .9), (1.3, -1.0, .85, 1), (1.7, .1, .95, 1.1), (1.2, 1.3, 1.0, 1.2),
                   (-.1, 1.5, .85, 1), (-1.2, .7, .8, 1), (1.2, -1.95, .60, .9), (2.2, -.75, .60, 1), (.9, -2.5, .42, .8),
                   (2.45, .95, .5, 1), (-1.45, -.2, .6, 1), (1.95, -1.45, .5, .9)):
    rock(x, y, r, h)
for x, y, r in ((-2.45, .30, .48), (-2.75, -.35, .36), (-2.35, -1.20, .50), (-1.85, -.95, .36), (-2.15, -2.45, .27),
                (3.05, -.10, .55), (3.40, .45, .34), (3.30, -.70, .36), (3.55, 1.10, .27), (2.45, -2.05, .50), (2.75, -1.60, .34),
                (3.15, -2.10, .30), (-.85, -2.45, .30)):
    rock(x, y, r)

# The crystals: one group of three long ones and two buds, in front of the heap, behind the cart.
for tip, r in (((.10, -2.05, 2.45), .27), ((-1.05, -2.45, 1.45), .27), ((1.05, -1.90, 1.65), .22), ((-.35, -2.85, .62), .24), ((.45, -2.90, .45), .24)):
    foot, top = Vector((-.05, -2.25, .1)), Vector(tip)
    mid = foot + (top - foot) * .62
    rod("crystal", foot, mid, r * .55, r, 6)
    rod("crystal", mid, top, r, .02, 6)

# Cart full of crystals, its back end at the crystal group, its tongue forwards; barrels.
cart = len(parts)
box("post", (-1.05, 1.05), (-.55, .55), (.42, .48))
for s in (-1, 1):
    box("post", (-1.05, 1.05), sorted((s * .52, s * .60)), (.42, 1.02))
    box("post", sorted((s * 1.05, s * 1.13)), (-.60, .60), (.42, 1.02))
    box("blue", (-1.16, 1.16), sorted((s * .50, s * .64)), (1.02, 1.10))
    box("blue", sorted((s * 1.02, s * 1.16)), (-.64, .64), (1.02, 1.10))
    for x in (-.66, .66):
        rod("wheel", (x, s * .62, .28), (x, s * .76, .28), .28)
for i in range(26):
    x, y = -.85 + 1.7 * ((i * .618) % 1), -.36 + .72 * ((i * .414) % 1)
    top = Vector((x + .22 * math.sin(i * 2.4), y + .16 * math.cos(i * 1.7), 1.12 + .22 * ((i * .73) % 1)))
    rod("crystal", (x, y, .75), top, .13, .03, 6)
rod("plank", (1.13, 0, .5), (1.75, 0, .30), .06)
box("iron", (1.68, 1.80), (-.17, .17), (.22, .36))
holder = bpy.data.objects.new("cart", None)
bpy.context.collection.objects.link(holder)
for o in parts[cart:]:
    o.parent = holder
holder.location = (.30, -4.40, 0)
holder.rotation_euler.z = math.radians(-92)
for x, y, r in ((3.75, -1.20, .24), (4.05, -.72, .31)):
    rod("barrel", (x, y, 0), (x, y, r * 1.25), r * .82, r)
    rod("barrel", (x, y, r * 1.25), (x, y, r * 2.5), r, r * .82)

# Nothing goes under the ground: the views on white would show it.
bpy.context.view_layer.update()
for o in parts:
    bm = bmesh.new()
    bm.from_mesh(o.data)
    to_local = o.matrix_world.inverted()
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=to_local @ Vector((0, 0, 0)),
                           plane_no=(o.matrix_world.transposed().to_3x3() @ Vector((0, 0, 1))), clear_inner=True)
    bm.to_mesh(o.data)
    bm.free()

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
    mine.rotation_euler.z = a = math.radians(-turn)
    mine.location = (-(MID[0] * math.cos(a) - MID[1] * math.sin(a)), -(MID[0] * math.sin(a) + MID[1] * math.cos(a)), 0)
    for o in dwarves:
        o.hide_render = turn > 180  # they stand for the front
    shot(name, 38, 0, (0, 1.6, 2.2), far, (1536, 864))
mine.rotation_euler.z = 0
mine.location = (0, 0, 0)

for o in dwarves + [ground]:
    o.hide_render = True
s.render.film_transparent = True
cam.type, cam.ortho_scale = "ORTHO", 11.4
for name, pitch, turn, x in (("view-front", 0, 0, .8), ("view-high-front", 38, 45, .8), ("view-high-back", 38, 225, .8), ("check-sprite", 45, 45, .8)):
    so.rotation_euler = (math.radians(40), 0, math.radians(turn - 20))
    shot(name, pitch, turn, (x, -1.5, 3.8), 40, (800, 900))
