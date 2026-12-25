"""Scale guide of the Dwarf Ballista: plain blocks seen by the game camera (T299).

    blender -b --factory-startup -P blockout.py -- <dwarf.glb> <out_dir>

Front -Y, ground at 0. All numbers are in wheel diameters, measured on the WBC2
sprite Adnx.rle; one wheel is 0.75 m (WHEEL). Dwarves are 1.40 m. Game camera:
pitch 38, horizontal FOV 54 (T143), 16 m of ground across the middle.
Writes guide-game.png, guide-front.png (the final front, alone and square), check-side.png (the angle of the sprite, to compare) and,
on white, view-front.png, view-high-front.png, view-high-back.png, joined with:
    magick view-front.png view-high-front.png view-high-back.png -background white -alpha remove +append guide-sheet.png
"""
import math
import sys

import bpy
from mathutils import Vector

DWARF, OUT = sys.argv[-2:]
WHEEL, HEIGHT, GROUND = 0.75, 1.40, 16.0
SPOTS = [(-1.9, 1.3), (1.9, 1.5), (-3.2, -1.6), (3.0, -2.2), (-5.0, 0.8), (5.0, 0.6)]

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
    "wood": (.36, .15, .07), "dark": (.17, .07, .035), "iron": (.13, .13, .145), "steel": (.24, .235, .23),
    "blue": (.03, .11, .4), "peg": (.62, .42, .22), "hole": (.01, .008, .006), "ground": (.13, .15, .07)}.items()}
parts = []


def done(mat):
    o = bpy.context.object
    o.data.materials.clear()
    o.data.materials.append(M[mat])
    parts.append(o)
    return o


def box(mat, x, y, z):
    """A box from three (low, high) ranges."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=[sum(r) / 2 for r in (x, y, z)])
    bpy.context.object.scale = [r[1] - r[0] for r in (x, y, z)]
    return done(mat)


def rod(mat, a, b, r, r2=None):
    a, b = Vector(a), Vector(b)
    bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=r, radius2=r if r2 is None else r2, depth=(b - a).length, location=(a + b) / 2)
    bpy.context.object.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    return done(mat)


def plate(mat, x, outline):
    """A flat plate across x, its outline in (y, z)."""
    n = len(outline)
    mesh = bpy.data.meshes.new("plate")
    mesh.from_pydata([(s, y, z) for s in x for y, z in outline], [],
                     [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)])
    o = bpy.data.objects.new("plate", mesh)
    bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    return done(mat)


# Wheels: wide iron tread, recessed wooden disc, one plank across, hub.
for side in (-1, 1):
    for y in (-1.12, 1.13):
        inner, outer = side * .80, side * 1.30
        rod("steel", (inner, y, .5), (outer, y, .5), .5)
        rod("wood", (outer, y, .5), (outer + side * .012, y, .5), .47)
        rod("dark", (outer, y, .5), (outer + side * .02, y, .5), .36)
        o = box("wood", (outer - .03, outer + .03), (y - .07, y + .07), (.16, .84))
        rod("iron", (outer, y, .5), (outer + side * .10, y, .5), .10)
        for i in range(8):
            a = math.pi / 8 + math.pi / 4 * i
            c = (y + .28 * math.sin(a), .5 + .28 * math.cos(a))
            rod("iron", (outer, *c), (outer + side * .035, *c), .025)
    # Side beam with iron straps and the round wooden peg.
    beam = sorted((side * .62, side * .78))
    box("wood", beam, (-1.62, 1.70), (.60, 1.10))
    for y, w in ((-1.55, .14), (-.62, .28), (.18, .16), (.55, .16), (1.62, .14)):
        box("iron", (beam[0] - .02, beam[1] + .02), (y - w / 2, y + w / 2), (.57, 1.13))
    rod("peg", (side * .78, -.94, 1.02), (side * .88, -.94, 1.02), .065)
    # Cheeks that carry the stock: iron strap on the sloping front edge, round hole.
    cheek = sorted((side * .34, side * .50))
    plate("wood", cheek, [(-1.25, .9), (-.80, 1.62), (-.45, 1.62), (.12, 1.2), (.12, .9)])
    plate("steel", (cheek[0] - .03, cheek[1] + .03), [(-1.33, .9), (-.83, 1.70), (-.42, 1.70), (-.45, 1.62), (-.80, 1.62), (-1.22, .9)])
    rod("hole", (cheek[0] - .01, -.52, 1.36), (cheek[1] + .01, -.52, 1.36), .12)

# Front wall of planks with four iron straps, floor beams at the rear.
box("wood", (-.78, .78), (-1.66, -1.50), (.38, 1.10))
for x in (-.71, -.24, .24, .71):
    box("iron", (x - .09, x + .09), (-1.70, -1.46), (.35, 1.13))
box("dark", (-.62, .62), (.42, .60), (.66, .84))
for y in (.85, 1.18, 1.62):
    box("wood", (-.62, .62), (y - .09, y + .09), (.78, .94))

# Roller of the winch across the rear, in the team colour, a crank at each end.
rod("steel", (-.86, 1.42, 1.12), (.86, 1.42, 1.12), .05)
rod("blue", (-.50, 1.42, 1.12), (.50, 1.42, 1.12), .10)
for side in (-1, 1):
    rod("iron", (side * .86, 1.42, 1.12), (side * .86, 1.62, 1.20), .035)

# Stock: a trough that rises to the front, a deep wedge below its front end.
slope = Vector((0, -2.2, 1.15)).normalized()
rear = Vector((0, .45, 1.24))
plate("wood", (-.13, .13), [(.45, 1.16), (.45, 1.24), (-1.75, 2.39), (-1.74, 2.05), (-1.15, 1.48), (-.35, 1.32)])
box("iron", (-.17, .17), (.38, .60), (1.08, 1.34))
rod("wood", (0, .50, .80), (0, .50, 1.10), .07)
for side in (-1, 1):
    rod("iron", (side * .10, .55, 1.30), (side * .20, .78, 1.42), .035)

# Bow: two limbs curved to the rear, blue binding beside the stock.
for side in (-1, 1):
    pts = [Vector((side * x, y, z)) for x, y, z in ((.10, -1.64, 2.30), (.46, -1.56, 2.27), (.76, -1.32, 2.16), (.94, -1.08, 2.04), (1.06, -.92, 1.96))]
    rod("blue", pts[0], pts[1], .105, .095)
    for a, b, r in zip(pts[1:], pts[2:], (.075, .062, .05)):
        rod("wood", a, b, r, r * .85)
    rod("steel", pts[-1], rear + slope * .35 + Vector((0, 0, .06)), .012)

# Bolt with its long iron head, well past the front.
up = Vector((0, 0, .05))
rod("wood", rear + up, rear + slope * 3.05 + up, .035)
tip = rear + slope * 3.0 + up
bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=.17, radius2=0, depth=.62, location=tip + slope * .25)
bpy.context.object.rotation_euler = slope.to_track_quat("Z", "Y").to_euler()
done("iron")

machine = bpy.data.objects.new("ballista", None)
bpy.context.collection.objects.link(machine)
for o in parts:
    o.parent = machine
machine.scale = (WHEEL,) * 3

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
    root.rotation_euler.z = math.radians(-35) + 0.3 * math.sin(i * 7)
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
    """turn: degrees around the machine, 0 = from the front, 180 = from behind."""
    p, t = math.radians(pitch), math.radians(turn)
    co.location = Vector(target) + dist * Vector((math.sin(t) * math.cos(p), -math.cos(t) * math.cos(p), math.sin(p)))
    co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
    s.render.resolution_x, s.render.resolution_y = size
    s.render.filepath = f"{OUT}/{name}.png"
    bpy.ops.render.render(write_still=True)


cam.angle = math.radians(54)
machine.rotation_euler.z = math.radians(-35)
shot("guide-game", 38, 0, (0, .3, .5), GROUND / 2 / math.tan(math.radians(27)), (1536, 864))
machine.rotation_euler.z = 0

for o in dwarves + [ground]:
    o.hide_render = True
s.render.film_transparent = True
cam.type, cam.ortho_scale = "ORTHO", 4.0
sun.energy = 2
so.rotation_euler = (math.radians(60), 0, math.radians(-12))
cam.ortho_scale = 2.35
shot("guide-front", 0, 0, (0, -.25, 1.05), 30, (1536, 1536))
cam.ortho_scale, sun.energy = 4.0, 4
for name, pitch, turn in (("view-front", 0, 0), ("view-high-front", 38, 35), ("view-high-back", 38, 215), ("check-side", 30, 90)):
    so.rotation_euler = (math.radians(40), 0, math.radians(turn - 20))
    shot(name, pitch, turn, (0, -.25, .95), 30, (768, 768))
