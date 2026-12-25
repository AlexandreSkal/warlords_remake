"""Scale guide of the Battering Ram: plain blocks seen by the game camera (T320), after the ballista's.

    blender -b --factory-startup -P blockout.py -- <dwarf.glb> <out_dir>

Front -Y, ground at 0. All numbers are in wheel diameters, measured on the WBC2
sprite Asba.rle; one wheel is 0.68 m (WHEEL). Dwarves are 1.40 m. Game camera:
pitch 38, horizontal FOV 54 (T143), 16 m of ground across the middle.
Writes guide-game.png, check-side.png (the angle of the sprite, to compare) and,
on white, view-front.png, view-high-front.png, view-high-back.png, joined with:
    magick view-front.png view-high-front.png view-high-back.png -background white -alpha remove +append guide-sheet.png
"""
import math
import sys

import bpy
from mathutils import Vector

DWARF, OUT = sys.argv[-2:]
WHEEL, HEIGHT, GROUND = 0.68, 1.40, 16.0
SPOTS = [(-2.4, 1.6), (2.6, 2.3), (-3.6, -2.0), (2.6, -1.9), (-5.2, 0.8), (5.0, 0.6)]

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
    "blue": (.03, .11, .4), "peg": (.62, .42, .22), "post": (.42, .2, .08), "log": (.22, .09, .04), "rope": (.6, .45, .2),
    "bronze": (.32, .06, .03), "white": (.8, .8, .76), "hole": (.01, .008, .006), "ground": (.13, .15, .07)}.items()}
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


# Six solid wooden wheels with an iron rim: one pair behind, two pairs close together in front.
for side in (-1, 1):
    for y in (-1.79, -.68, 1.51):
        inner, outer = side * .92, side * 1.20
        rod("steel", (inner, y, .5), (outer, y, .5), .5)
        rod("wood", (outer, y, .5), (outer + side * .012, y, .5), .42)
        for z in (.32, .68):
            box("dark", sorted((outer, outer + side * .02)), (y - .36, y + .36), (z - .015, z + .015))
        rod("peg", (outer, y, .5), (outer + side * .17, y, .5), .10)
        rod("iron", (outer, y, .5), (outer + side * .06, y, .5), .13)
        for i in range(8):
            a = math.pi / 8 + math.pi / 4 * i
            c = (y + .30 * math.sin(a), .5 + .30 * math.cos(a))
            rod("iron", (outer, *c), (outer + side * .035, *c), .025)
    # Long beam on top of the wheels, square iron blocks at both ends and behind the middle.
    beam = sorted((side * .70, side * .95))
    box("wood", beam, (-2.18, 2.18), (.80, 1.03))
    for y in (-2.05, .30, 2.05):
        box("iron", sorted((side * .66, side * 1.00)), (y - .16, y + .16), (.74, 1.09))
    # Three frames: two broad posts leaning together under the ridge pole, a round shield on each.
    for y in (-1.65, -.16, 1.74):
        foot, head = Vector((side * .97, y, .86)), Vector((side * .10, y, 2.50))
        d = (head - foot).normalized()
        o = box("post", (-.07, .07), (-.14, .14), (-.5 * (head - foot).length, .5 * (head - foot).length))
        o.location = (foot + head) / 2
        o.rotation_euler.y = math.atan2(d.x, d.z)
        n = Vector((side * d.z, 0, abs(d.x)))
        for k in (.06, .90):
            p = foot + (head - foot) * k
            rod("iron", p, p + n * .11, .045)
        p = foot + (head - foot) * .47
        rod("iron", p + n * .06, p + n * .13, .26)
        rod("white", p + n * .13, p + n * .145, .225)
        # the front half in the team colour
        half = [(p + n * .15) + d * (.225 * math.cos(a)) - Vector((0, .225 * math.sin(a), 0)) for a in [math.pi * i / 16 for i in range(17)]]
        mesh = bpy.data.meshes.new("half")
        mesh.from_pydata(half, [], [tuple(range(17))])
        o = bpy.data.objects.new("half", mesh)
        bpy.context.collection.objects.link(o)
        bpy.context.view_layer.objects.active = o
        done("blue")

# Cross beams, open between them.
for y in (-2.05, -.68, .30, 1.45, 2.05):
    box("wood", (-.75, .75), (y - .13, y + .13), (.80, 1.0))

# Six spikes on the front beam, three on each side of the ram, blue band at the root.
box("iron", (-.95, .95), (-2.26, -2.17), (.82, 1.02))
for x in (-.82, -.52, -.22, .22, .52, .82):
    rod("iron", (x, -2.2, .92), (x, -2.33, .92), .085)
    rod("blue", (x, -2.33, .92), (x, -2.58, .92), .08)
    rod("steel", (x, -2.58, .92), (x, -2.70, .92), .085)
    rod("steel", (x, -2.70, .92), (x, -3.05, .92), .07, .008)

# Ridge pole with an iron claw at each end.
rod("post", (0, -2.24, 2.57), (0, 2.10, 2.57), .125)
for s in (-1, 1):
    y = -2.24 if s < 0 else 2.10
    rod("iron", (0, y - s * .05, 2.57), (0, y + s * .2, 2.57), .16)
    for dx, dz in ((.16, .10), (-.16, .10), (0, -.18)):
        rod("iron", (dx * .6, y + s * .15, 2.57 + dz * .6), (dx * 1.5, y + s * .30, 2.57 + dz * 1.5), .05, .04)
        rod("iron", (dx * 1.5, y + s * .30, 2.57 + dz * 1.5), (dx * .9, y + s * .45, 2.57 + dz * 1.2), .04, .01)

# The ram: a bark log hanging in two rope slings, blue band between two iron rings behind.
L = 1.40
rod("log", (0, 1.95, L), (0, -3.10, L), .27)
rod("wood", (0, 2.45, L), (0, 1.95, L), .17, .22)
rod("blue", (0, 1.95, L), (0, 1.60, L), .285)
for y in (2.0, 1.55):
    rod("iron", (0, y - .05, L), (0, y + .05, L), .31)
for y in (.98, -1.07):
    for k in (-.10, 0, .10):
        rod("rope", (0, y + k - .05, L), (0, y + k + .05, L), .305)
        rod("rope", (0, y + k - .05, 2.57), (0, y + k + .05, 2.57), .165)
    rod("rope", (0, y, L + .2), (0, y, 2.5), .075)

# Beast head of red bronze: neck, skull, long snout down, two great horns, two thin ones back.
rod("bronze", (0, -2.95, L), (0, -3.25, L + .03), .30, .34)
rod("bronze", (0, -3.20, L + .10), (0, -3.80, L - .42), .34, .17)
rod("bronze", (0, -3.18, L - .12), (0, -3.52, L - .58), .20, .09)
for side in (-1, 1):
    great = [(.22, -3.22, L + .12), (.60, -3.20, L + .20), (.86, -3.42, L + .20), (.90, -3.72, L + .16), (.72, -3.93, L + .14), (.55, -3.90, L + .16)]
    for a, b, r in zip(great, great[1:], (.12, .11, .09, .07, .045)):
        rod("bronze", (side * a[0], *a[1:]), (side * b[0], *b[1:]), r, r * .8)
    thin = [(.10, -3.22, L + .34), (.15, -3.18, L + .62), (.18, -3.00, L + .80), (.20, -2.78, L + .84)]
    for a, b, r in zip(thin, thin[1:], (.07, .055, .04)):
        rod("bronze", (side * a[0], *a[1:]), (side * b[0], *b[1:]), r, r * .7)

machine = bpy.data.objects.new("ram", None)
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
cam.type, cam.ortho_scale = "ORTHO", 4.9
sun.energy = 2
so.rotation_euler = (math.radians(60), 0, math.radians(-12))
sun.energy = 4
for name, pitch, turn in (("view-front", 0, 0), ("view-high-front", 38, 35), ("view-high-back", 38, 215), ("check-side", 41, 90)):
    so.rotation_euler = (math.radians(40), 0, math.radians(turn - 20))
    shot(name, pitch, turn, (0, -.35, .85), 30, (768, 768))
