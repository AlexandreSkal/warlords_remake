"""Scale guide of the Titan (Dwarf): plain shapes seen by the game camera (T512).

    blender -b --factory-startup -P blockout.py -- <dwarf.glb> <out_dir>

Metres, front -Y. Measured on the WBC2 sprite ATDX.RLE, whose bearers are dwarves of 1.40 m
(44 px = 1 m): 5.6 m high with the standard, poles 2.9 m long, 2.2 m wide with the shields.
Game camera: pitch 38, horizontal FOV 54 (T143), 16 m of ground across the middle.
Writes guide-game.png and view-*.png; make_guides.sh joins those as guide-sheet.png.
"""
import math
import sys

import bpy
from mathutils import Vector

DWARF, OUT = sys.argv[-2:]
HEIGHT, GROUND = 1.40, 16.0
SPOTS = [(-3.0, 1.7), (2.7, 2.0), (-3.4, -1.4), (3.2, -1.8), (-5.4, 0.7), (5.3, 0.4)]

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
    "wood": (.42, .19, .05), "plank": (.27, .11, .03), "pole": (.22, .05, .025), "iron": (.07, .07, .075), "steel": (.42, .43, .45),
    "blue": (.03, .11, .4), "purple": (.10, .035, .14), "skin": (.62, .33, .2), "hide": (.40, .19, .09), "yellow": (.62, .3, .02),
    "hair": (.10, .045, .025), "black": (.02, .018, .016), "shield": (.17, .04, .02), "white": (.8, .8, .8), "ground": (.13, .15, .07)}.items()}
parts = []

def done(mat):
    o = bpy.context.object
    o.data.materials.clear()
    o.data.materials.append(M[mat])
    parts.append(o)
    return o

def rod(mat, a, b, r, r2=None):
    a, b = Vector(a), Vector(b)
    bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=r, radius2=r if r2 is None else r2, depth=(b - a).length, location=(a + b) / 2)
    bpy.context.object.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    return done(mat)

def ball(mat, at, size):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, location=at)
    bpy.context.object.scale = size
    return done(mat)

def box(mat, at, size, turn=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=at)
    bpy.context.object.scale = size
    bpy.context.object.rotation_euler = turn
    return done(mat)

def slab(mat, outline, y, thick):
    """A flat board across x and z, from y to y + thick."""
    n = len(outline)
    mesh = bpy.data.meshes.new("slab")
    mesh.from_pydata([(x, y + d, z) for d in (0, thick) for x, z in outline], [],
                     [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)])
    o = bpy.data.objects.new("slab", mesh)
    bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    return done(mat)

def side_board(mat, x, outline, thick):
    o = slab(mat, outline, 0, thick)
    o.rotation_euler.z = math.pi / 2
    o.location.x = x + thick / 2
    return o

def horn(at, side, size, r):
    """An iron horn: out to the side, then up to a point."""
    pts = [Vector(at) + size * Vector((side * a, 0, b)) for a, b in ((0, 0), (.45, .10), (.75, .40), (.88, .75), (.92, 1.15))]
    for i in range(4):
        rod("iron", pts[i], pts[i + 1], r * (1 - i / 4), r * (1 - (i + 1) / 4) + .002)

P = 1.12   # platform: on the shoulders of the bearers
F = P + .06
# Poles and platform
for s in (-1, 1):
    rod("pole", (s * .53, 1.19, P - .04), (s * .53, -1.19, P - .04), .05)
    ball("iron", (s * .53, 1.22, P - .04), (.11, .11, .11))
    ball("iron", (s * .53, -1.19, P - .04), (.10, .11, .10))
    rod("iron", (s * .53, -1.25, P - .04), (s * .53, -1.75, P - .04), .05, .004)
box("wood", (0, 0, P + .03), (1.26, .95, .09))
# Back: a tall pointed middle board between two lower pointed side boards
slab("wood", [(-.32, F), (.32, F), (.32, F + 1.75), (.10, F + 2.65), (-.10, F + 2.65), (-.32, F + 1.75)], .20, .16)
for s in (-1, 1):
    slab("wood", [(s * .30, F), (s * .46, F), (s * .46, F + 2.25), (s * .30, F + 1.85)], .21, .14)
    for z, size, r in ((1.30, .34, .055), (1.62, .42, .075), (1.95, .30, .05)):
        horn((s * .46, .28, F + z), s, size, r)
    for x, z in ((.27, 1.95), (.20, 2.22), (.13, 2.5)):
        horn((s * x, .28, F + z), s, .17, .035)
slab("purple", [(-.27, F + .4), (.27, F + .4), (.27, F + 1.45), (.03, F + 2.25), (-.03, F + 2.25), (-.27, F + 1.45)], .17, .04)
for z in (1.62, 1.95, 2.3):
    for s in (-1, 1):
        ball("iron", (s * (.285 if z < 1.8 else .285 - (z - 1.75) * .24), .19, F + z), (.02, .02, .02))
# Standard
rod("iron", (0, .28, F + 2.6), (0, .28, F + 3.2), .12, .04)
rod("pole", (0, .28, F + 3.1), (0, .28, F + 4.45), .035)
rod("pole", (-.62, .28, F + 4.15), (.62, .28, F + 4.15), .035)
for s in (-1, 1):
    rod("iron", (s * .58, .28, F + 4.15), (s * .84, .28, F + 4.15), .07, .004)
    slab("blue", [(s * a, F + b) for a, b in ((.18, 4.13), (.54, 4.13), (.51, 2.65), (.36, 2.95), (.21, 2.65))], .27, .02)
    for y in (.262, .295):
        box("white", (s * .36, y, F + 3.45), (.18, .006, .05))
        box("white", (s * .36, y, F + 3.33), (.045, .006, .22))
slab("iron", [(-.20, F + 4.2), (.20, F + 4.2), (.29, F + 4.42), (-.29, F + 4.42)], .22, .12)
# Seat, armrests and their discs, the great disc behind
box("plank", (0, -.10, F + .22), (.62, .56, .44))
box("purple", (0, -.08, F + .47), (.60, .50, .08))
for s in (-1, 1):
    side_board("plank", s * .39, [(-.40, F), (.25, F), (.25, F + .95), (-.40, F + .55)], .13)
    rod("blue", (s * .45, -.06, F + .33), (s * .475, -.06, F + .33), .145)
rod("blue", (0, .35, F + .72), (0, .39, F + .72), .34)
box("white", (0, .393, F + .72), (.16, .006, .04))
box("white", (0, .393, F + .62), (.04, .006, .18))

# The king, 1.9 m if he stood
S = F + .52
ball("yellow", (0, -.06, S + .32), (.25, .19, .36))
for s in (-1, 1):
    ball("hide", (s * .28, -.05, S + .60), (.22, .20, .17))
    rod("steel", (s * .37, -.08, S + .50), (s * .37, -.16, S + .30), .085)
    rod("skin", (s * .37, -.16, S + .30), (s * .14 , -.42, S + .20), .07, .05)
    rod("steel", (s * .13, -.05, S + .06), (s * .16, -.45, S + .06), .11, .09)
    ball("yellow", (s * .16, -.47, S + .05), (.07, .06, .07))
    rod("plank", (s * .16, -.46, S), (s * .17, -.42, F + .14), .075, .065)
    ball("steel", (s * .18, -.48, F + .08), (.10, .16, .08))
    ball("skin", (s * .18, -.61, F + .06), (.07, .06, .05))
    slab("hair", [(s * a, S + b) for a, b in ((.11, .98), (.17, .98), (.42, 1.22), (.25, 1.16), (.12, 1.10))], -.13, .03)
ball("skin", (0, -.14, S + .86), (.115, .12, .15))
ball("steel", (0, -.13, S + .97), (.135, .145, .12))
rod("yellow", (0, -.13, S + .92), (0, -.13, S + .96), .142)
box("hair", (0, -.26, S + .82), (.14, .03, .035))
rod("black", (-.14, -.45, S + .16), (.13, -.50, S + .36), .028)
box("black", (.20, -.51, S + .41), (.17, .17, .27), (0, math.radians(52), 0))
box("steel", (.20, -.51, S + .41), (.18, .13, .28), (0, math.radians(52), 0))

# Four bearers, 1.40 m, the pole on the inner shoulder, a round shield on the outer arm
for s in (-1, 1):
    for y in (.72, -.68):
        x = s * .72
        for leg in (-1, 1):
            rod("yellow", (x + leg * .09, y, .72), (x + leg * .11, y, .18), .095, .08)
            ball("black", (x + leg * .11, y - .05, .09), (.075, .14, .09))
        rod("black", (x, y, .68), (x, y, .76), .16)
        ball("steel", (x, y - .16, .72), (.05, .02, .04))
        ball("skin", (x, y, .94), (.21, .14, .25))
        ball("skin", (x, y, 1.25), (.085, .095, .13))
        ball("hair", (x, y + .02, 1.32), (.09, .10, .075))
        rod("black", (x, y, 1.27), (x, y, 1.30), .098)
        rod("hair", (x, y - .08, 1.20), (x, y - .15, .94), .075, .04)
        rod("hair", (x, y + .11, 1.24), (x, y + .16, .80), .025)
        rod("skin", (x + s * .20, y, 1.08), (x + s * .26, y - .02, .62), .065, .045)
        for z in (.74, .82):
            rod("steel", (x + s * .245, y - .01, z), (x + s * .24, y - .01, z + .02), .06)
        rod("skin", (x - s * .19, y, 1.02), (x - s * .10, y - .25, .92), .06)
        rod("skin", (x - s * .10, y - .25, .92), (x - s * .19, y - .24, 1.08), .05)
        rod("shield", (x + s * .31, y - .03, .62), (x + s * .35, y - .03, .62), .31)
        box("steel", (x + s * .355, y - .03, .68), (.02, .30, .07))
        box("steel", (x + s * .355, y - .03, .56), (.02, .05, .26))

titan = bpy.data.objects.new("titan", None)
bpy.context.collection.objects.link(titan)
for o in parts:
    o.parent = titan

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
titan.location.y, titan.rotation_euler.z = -1.7, math.radians(-35)
shot("guide-game", 38, 0, (0, .4, 1.0), GROUND / 2 / math.tan(math.radians(27)), (1536, 864))
titan.location.y = titan.rotation_euler.z = 0

for o in dwarves + [ground]:
    o.hide_render = True
world.color = (1, 1, 1)
s.render.film_transparent = True
cam.type, cam.ortho_scale = "ORTHO", 6.3
sun.energy = 2
so.rotation_euler = (math.radians(30), 0, math.radians(-12))
for name, pitch, turn, wide in (("front", 0, 0, 440), ("side", 0, 90, 560), ("high-front", 38, 0, 440), ("high-back", 38, 180, 440)):
    shot(f"view-{name}", pitch, turn, (0, -.2 if name == "side" else 0, 2.8), 12, (wide, 1024))
