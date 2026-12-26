"""Scale guide of the Catapult: plain blocks seen by the game camera (T484), after the battering ram's.

    blender -b --factory-startup -P blockout.py -- <dwarf.glb> <out_dir>

Front (the end of the counterweight, where the shot goes) -Y, ground at 0. All numbers are in wheel
diameters, measured on the WBC2 sprite Asca.rle; one wheel is 0.70 m (WHEEL). Dwarves are 1.40 m.
Game camera: pitch 38, horizontal FOV 54 (T143), 16 m of ground across the middle.
Writes guide-game.png, check-*.png (the angles of the sprite, to compare) and, on white,
view-front.png, view-high-front.png, view-high-back.png, joined with:
    magick view-front.png view-high-front.png view-high-back.png -background white -alpha remove +append guide-sheet.png
"""
import math
import sys

import bpy
from mathutils import Vector

DWARF, OUT = sys.argv[-2:]
WHEEL, HEIGHT, GROUND = 0.70, 1.40, 16.0
SPOTS = [(-2.9, 1.7), (3.3, 2.0), (-3.7, -2.0), (2.6, -2.1), (-5.3, 0.6), (5.0, 0.2)]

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
    "blue": (.03, .11, .4), "peg": (.55, .25, .09), "post": (.24, .1, .045), "log": (.22, .09, .04), "rope": (.6, .45, .2),
    "stone": (.5, .48, .45), "white": (.8, .8, .76), "hole": (.01, .008, .006), "ground": (.13, .15, .07)}.items()}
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


# Four drum wheels: steel tread, plank face, iron rim, hub with a cross pin.
for side in (-1, 1):
    for y in (-1.38, 1.38):
        inner, outer = side * 1.27, side * 1.82
        rod("steel", (inner, y, .5), (outer, y, .5), .5)
        rod("wood", (outer, y, .5), (outer + side * .012, y, .5), .40)
        box("dark", sorted((outer, outer + side * .02)), (y - .015, y + .015), (.12, .88))
        rod("iron", (outer, y, .5), (outer + side * .10, y, .5), .11)
        box("steel", sorted((outer + side * .05, outer + side * .10)), (y - .2, y + .2), (.47, .53))
        for i in range(12):
            a = math.pi / 6 * i
            c = (y + .45 * math.sin(a), .5 + .45 * math.cos(a))
            rod("steel", (outer, *c), (outer + side * .03, *c), .025)
        rod("dark", (0, y, .5), (inner, y, .5), .1)
    # Side beam, half-moon iron plate at the foot of the tower.
    box("wood", sorted((side * .72, side * 1.02)), (-1.88, 1.88), (.55, .85))
    moon = [(-.45 + .88 * math.cos(math.pi * i / 16), .62 + .72 * math.sin(math.pi * i / 16)) for i in range(17)]
    plate("iron", sorted((side * 1.02, side * 1.18)), [(.43, .42)] + moon[0:] + [(-1.33, .42)])
    # Emblem of four arcs round a boss.
    rod("steel", (side * 1.18, -.45, .92), (side * 1.23, -.45, .92), .06)
    for a in (45, 135, 225, 315):
        c = (-.45 + .22 * math.cos(math.radians(a)), .92 + .2 * math.sin(math.radians(a)))
        rod("steel", (side * 1.18, *c), (side * 1.22, *c), .07)
    # Tower: a broad post with two raking feet, two iron bands, cap in the team colour.
    X = sorted((side * .73, side * 1.0))
    plate("post", X, [(-.72, 3.25), (-.28, 3.25), (-.16, 2.05), (-.82, 2.05)])
    plate("post", X, [(-.82, 2.05), (-.66, 2.05), (-1.04, .8), (-1.28, .8)])
    plate("post", X, [(-.65, 2.05), (-.50, 2.05), (-.58, .8), (-.78, .8)])
    plate("post", X, [(-.48, 2.05), (-.33, 2.05), (-.08, .8), (-.30, .8)])
    plate("post", X, [(-.32, 2.05), (-.16, 2.05), (.42, .8), (.18, .8)])
    box("iron", sorted((side * .70, side * 1.03)), (-.85, -.13), (1.88, 1.96))
    box("iron", sorted((side * .70, side * 1.03)), (-.80, -.19), (2.42, 2.50))
    plate("blue", sorted((side * .69, side * 1.04)), [(-.80, 3.30), (-.72, 3.17), (-.28, 3.17), (-.20, 3.30), (-.28, 3.72), (-.72, 3.72)])
    for y, z in ((-.62, 3.32), (-.38, 3.32), (-.60, 3.57), (-.40, 3.57)):
        rod("steel", (side * 1.04, y, z), (side * 1.09, y, z), .045)
    # Ends of the main axle and of the winch.
    rod("iron", (side * 1.0, -.5, 2.98), (side * 1.24, -.5, 2.98), .25)
    rod("peg", (side * 1.24, -.5, 2.98), (side * 1.32, -.5, 2.98), .13)
    rod("iron", (side * 1.02, .68, 1.05), (side * 1.28, .68, 1.05), .22)
    rod("peg", (side * 1.28, .68, 1.05), (side * 1.38, .68, 1.05), .11)
    rod("wood", (side * .88, .68, 1.2), (side * .88, .68, 1.85), .04)
    rod("iron", (side * .88, .68, 1.8), (side * .88, .60, 1.92), .05)
    box("iron", sorted((side * .8, side * .96)), (.55, .81), (.8, 1.2))

# Main axle, winch roller with a gap in its middle.
rod("peg", (-1.0, -.5, 2.98), (1.0, -.5, 2.98), .12)
for x in (-.34, .34):
    rod("iron", (x - .07, -.5, 2.98), (x + .07, -.5, 2.98), .19)
rod("peg", (-.9, .68, 1.05), (.9, .68, 1.05), .11)
for x in (-.30, .30):
    rod("rope", (x - .27, .68, 1.05), (x + .27, .68, 1.05), .17)

# Cross beams, open between them; iron-clad ends with corner plates and rings.
for y in (-1.15, -.35, .30):
    box("wood", (-.72, .72), (y - .11, y + .11), (.6, .85))
for s in (-1, 1):
    box("peg", (-.72, .72), sorted((s * 1.54, s * 1.86)), (.75, 1.12))
    plate("iron", (-.74, .74), [(s * 1.78, 1.14), (s * 1.93, 1.14), (s * 2.00, .45), (s * 2.20, .30), (s * 2.14, .26), (s * 1.86, .42)])
    for side in (-1, 1):
        plate("iron", sorted((side * .70, side * 1.20)), [(s * 1.58, 1.22), (s * 1.98, 1.22), (s * 2.08, .45), (s * 2.28, .28), (s * 2.22, .22), (s * 1.83, .40), (s * 1.58, .5)])
        for z in (.55, .75, .95):
            for x in (.80, 1.1):
                rod("steel", (side * x, s * 1.98, z), (side * x, s * 2.09, z), .035)
        if s > 0 or side < 0:  # in front one ring only, on the left of the machine
            bpy.ops.mesh.primitive_torus_add(major_radius=.16, minor_radius=.04, location=(side * -.95 if s < 0 else side * .95, s * 2.04, .98), rotation=(math.pi / 2, 0, 0))
            done("steel")
    for z in (.55, .75, .95):
        for i in range(5):
            x = -.52 + .26 * i
            rod("steel", (x, s * 1.90, z), (x, s * 2.02, z), .03)

# Arm: wood, iron over the axle and at the tip; it slopes down a little to the back.
def arm(y):
    return 3.10 - .15 * (y + .5)
def beam(mat, y0, y1, w, h):
    plate(mat, (-w, w), [(y0, arm(y0) - h), (y1, arm(y1) - h), (y1, arm(y1) + h), (y0, arm(y0) + h)])
beam("wood", .3, 2.4, .085, .10)
beam("iron", -1.45, .75, .12, .13)
beam("iron", 2.2, 2.62, .12, .13)
plate("iron", (-.10, .10), [(2.35, arm(2.35) + .13), (2.62, arm(2.62) - .13), (2.75, arm(2.75) - .06), (2.45, arm(2.45) + .27)])

# Counterweight: a round-bellied box hung on two irons from the short end of the arm.
P = (-1.35, arm(-1.35))
rod("iron", (-.32, *P), (.32, *P), .15)
rod("peg", (-.40, *P), (.40, *P), .08)
C, W = Vector((-1.18, 2.56)), .58
belly = [(C.x + .66 * math.cos(a), C.y + .62 * math.sin(a)) for a in [math.pi + math.pi * i / 12 for i in range(13)]]
plate("wood", (-W, W), belly + [(-1.0, 2.90), (-1.36, 2.90)])
for side in (-1, 1):
    X = sorted((side * W, side * (W + .05)))
    plate("iron", X, [(C.x - .68, C.y - .05), (C.x + .68, C.y - .05), (C.x + .68, C.y + .06), (C.x - .68, C.y + .06)])
    plate("iron", X, [(C.x - .68, C.y), (C.x - .58, C.y), (-1.10, 2.90), (-1.10, 2.98), (-1.26, 2.98)])
    plate("iron", X, [(C.x + .68, C.y), (C.x + .58, C.y), (-1.26, 2.90), (-1.26, 2.98), (-1.10, 2.98)])
    rod("peg", (side * W, -1.18, 2.83), (side * (W + .09), -1.18, 2.83), .08)
    rod("iron", (side * .22, *P), (side * .22, -1.18, 2.88), .05)
# Its open front: grey stones in an iron frame.
a, b = Vector((0, -1.90, 2.54)), Vector((0, -1.28, 2.98))
d = (b - a).normalized()
n = Vector((0, -d.z, d.y))
def slab(mat, x, lo, hi, out):
    q = [a + d * lo, a + d * hi, a + d * hi + n * out, a + d * lo + n * out]
    plate(mat, x, [(p.y, p.z) for p in q])
slab("iron", (-.62, .62), -.02, .75, .04)
slab("stone", (-.42, .42), .12, .62, .07)

# Sling: a teardrop pouch of tan leather on a cord, open at the back, with an iron ball in it.
tip = (2.72, arm(2.72) - .06)
rod("dark", (0, *tip), (0, tip[0], tip[1] - .52), .03)
top = tip[1] - .48
for z0, z1, r0, r1 in ((0, .4, .05, .18), (.4, .8, .18, .29), (.8, 1.2, .29, .33), (1.2, 1.42, .33, .22)):
    rod("rope", (0, tip[0], top - z0), (0, tip[0], top - z1), r0, r1)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.27, location=(0, tip[0] + .13, top - 1.05))
done("steel")

machine = bpy.data.objects.new("catapult", None)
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
cam.type, cam.ortho_scale = "ORTHO", 4.7
sun.energy = 4
views = [("view-front", 0, 0), ("view-high-front", 38, 35), ("view-high-back", 38, 215)]
views += [(f"check-{t:03}", 38, t) for t in (0, 45, 90, 135, 180, 225, 270, 315)]
for name, pitch, turn in views:
    so.rotation_euler = (math.radians(40), 0, math.radians(turn - 20))
    shot(name, pitch, turn, (0, .15, 1.25), 30, (768, 768))
