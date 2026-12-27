"""Scale guide of the Harpy: plain shapes seen by the game camera (T519).

    blender -b --factory-startup -P blockout.py -- <dwarf.glb> <out_dir>

Metres, front -Y. Outline of the WBC2 portrait, size from the sprite AAHAf.RLE in the scale of
our Eagle: head to claws 1.55 m, 2.6 m across with half folded wings, beside a dwarf of 1.40 m.
Game camera: pitch 38, horizontal FOV 54 (T143), 16 m of ground across the middle.
make_guides.sh joins view-*.png as guide-sheet.png.
"""
import math
import sys

import bpy
from mathutils import Vector

DWARF, OUT = sys.argv[-2:]
HEIGHT, GROUND, FLIGHT = 1.40, 16.0, 2.0
SPOTS = [(-2.6, 1.9), (2.2, 2.2), (-3.4, -1.4), (3.0, -2.0), (-5.2, 0.9), (5.0, 0.6)]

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
    "dark": (.09, .035, .015), "orange": (.36, .14, .02), "flesh": (.55, .33, .15), "hair": (.42, .27, .07),
    "claw": (.25, .005, .015), "black": (.012, .01, .01),
    "blue": (.03, .11, .4), "ground": (.13, .15, .07)}.items()}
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

def skin(mat, rows):
    """A thin sheet through rows of points, both sides."""
    n = len(rows[0])
    mesh = bpy.data.meshes.new("skin")
    mesh.from_pydata([p for r in rows for p in r], [],
                     [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n - 1)])
    o = bpy.data.objects.new("skin", mesh)
    bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    o.modifiers.new("thick", "SOLIDIFY").thickness = .015
    return done(mat)

def ball(mat, at, size):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, location=at)
    bpy.context.object.scale = size
    return done(mat)

# Outline of the portrait in its pixels, 1 pixel = 1/64 m, claws at z 0: out from the middle, up.
PX = 1 / 64
TOP = [(9, 86), (16, 88), (22, 95), (28, 98), (36, 94), (45, 88), (56, 78), (66, 66), (76, 52), (84, 38)]
LOW = [(9, 64), (16, 60), (22, 57), (28, 54), (36, 49), (45, 45), (56, 42), (66, 40), (76, 38), (84, 37)]

def harpy(name, flying):
    """The figure upright. Flying, the arms reach out and the legs trail; the caller tips it forward."""
    del parts[:]
    for side in (-1, 1):
        def p(x, y, z):
            return (side * x * PX, y * PX, z * PX)
        back = [6 + x * .12 for x, _ in TOP]
        middle = [(x, t + (l - t) * .48) for (x, t), (_, l) in zip(TOP, LOW)]
        skin("dark", [[p(x, y, t), p(m[0], y, m[1])] for (x, t), m, y in zip(TOP, middle, back)])
        skin("orange", [[p(m[0], y, m[1]), p(x, y, l)] for m, (x, l), y in zip(middle, LOW, back)])
        for (x, t), (u, v), y, w in zip(TOP, TOP[1:], back, back[1:]):
            rod("dark", p(x, y, t), p(u, w, v), .025, .022)
        # Arm: shoulder, elbow, wrist, then a black hand with four crimson claws.
        elbow, wrist, tip = ((15, -10, 86), (15, -24, 84), (15, -31, 86)) if flying else ((17, -1, 63), (22, -7, 48), (25, -10, 42))
        rod("flesh", p(11, 0, 80), p(*elbow), .058, .042)
        rod("flesh", p(*elbow), p(*wrist), .045, .03)
        ball("black", p(*wrist), (.045, .045, .045))
        for i in (-1.5, -.5, .5, 1.5):
            rod("claw", p(*wrist), p(tip[0] + i * 3, tip[1], tip[2]), .017, .004)
        # Leg of a bird: thick thigh, knee in front, heel behind and high, thin shank, four claws.
        knee, heel, foot = ((7, -5, 30), (8, 7, 24), (8, 11, 8)) if flying else ((7, -8, 27), (8, 6, 30), (8, 2, 6))
        rod("flesh", p(5, 0, 46), p(*knee), .105, .06)
        rod("flesh", p(*knee), p(*heel), .058, .035)
        low = tuple((h + 2 * f) / 3 for h, f in zip(heel, foot))
        rod("flesh", p(*heel), p(*low), .034, .028)
        rod("black", p(*low), p(*foot), .03, .032)
        ball("black", p(*foot), (.045, .05, .04))
        ends = [(8 + i * 3.4, foot[1] - 7, foot[2] - 6) for i in (-1, 0, 1)] + [(8, foot[1] + 6, foot[2] - 6)]
        for e in ends:
            rod("claw", p(*foot), p(*e), .021, .005)
        rod("blue", p(5, -6.5, 70), p(7, -1, 84), .026)
        rod("blue", p(7, -1, 84), p(5, 5, 68), .026)
    ball("flesh", (0, 0, 74 * PX), (.17, .105, .19))
    rod("blue", (0, -.01, 55 * PX), (0, -.01, 77 * PX), .12, .172)
    rod("blue", (0, 0, 42 * PX), (0, 0, 55 * PX), .165, .12)
    rod("flesh", (0, 0, 82 * PX), (0, -.01, 90 * PX), .045)
    ball("flesh", (0, -.045, 91 * PX), (.07, .085, .10))
    ball("hair", (0, .02, 93 * PX), (.165, .125, .115))
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    for o in parts:
        o.parent = root
    return root

upright, flyer = harpy("upright", False), harpy("flyer", True)
upright_parts, flyer_parts = list(upright.children), list(flyer.children)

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
    """turn: degrees around it, 0 = from the front, 180 = from behind."""
    p, t = math.radians(pitch), math.radians(turn)
    co.location = Vector(target) + dist * Vector((math.sin(t) * math.cos(p), -math.cos(t) * math.cos(p), math.sin(p)))
    co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
    s.render.resolution_x, s.render.resolution_y = size
    s.render.filepath = f"{OUT}/{name}.png"
    bpy.ops.render.render(write_still=True)

cam.angle = math.radians(54)
for o in upright_parts:
    o.hide_render = True
flyer.rotation_mode = "XYZ"
flyer.rotation_euler = (math.radians(72), 0, math.radians(-35))
flyer.location = (-.3, .8, 1.9)
shot("guide-game", 38, 0, (0, .3, .5), GROUND / 2 / math.tan(math.radians(27)), (1536, 864))
for o in upright_parts:
    o.hide_render = False
for o in flyer_parts:
    o.hide_render = True

for o in dwarves + [ground]:
    o.hide_render = True
world.color = (1, 1, 1)
s.render.film_transparent = True
cam.type, cam.ortho_scale = "ORTHO", 2.9
sun.energy = 2
so.rotation_euler = (math.radians(30), 0, math.radians(-12))
for name, pitch, turn in (("front", 0, 0), ("side", 0, 90), ("high-front", 38, 0), ("high-back", 38, 180)):
    shot(f"view-{name}", pitch, turn, (0, 0, .78), 10, (1024, 768))
