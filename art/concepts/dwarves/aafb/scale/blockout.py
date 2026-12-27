"""Scale guide of the Firebat: plain shapes seen by the game camera (T516).

    blender -b --factory-startup -P blockout.py -- <dwarf.glb> <out_dir>

Metres, front -Y. Proportions measured on the WBC2 sprite AAFB.RLE, in the scale of our
Eagle: span 2.6 m beside a dwarf of 1.40 m. Game camera: pitch 38, horizontal FOV 54
(T143), 16 m of ground across the middle. make_guides.sh joins view-*.png as guide-sheet.png.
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
    "red": (.55, .02, .015), "flank": (.30, .012, .01), "skin": (.42, .02, .015), "black": (.012, .01, .01),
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

# Wing: x, front edge y, rear edge y, z. The finger stands at the wrist, x = .72.
WING = [(.10, -.02, .10, 0), (.26, .00, .20, .02), (.34, .01, .34, .03), (.46, .02, .31, .04), (.60, .03, .36, .05), (.72, .04, .50, .06),
        (.82, .05, .35, .06), (.94, .07, .30, .05), (1.02, .08, .33, .05), (1.08, .10, .23, .04), (1.20, .13, .16, .03)]
for side in (-1, 1):
    skin("skin", [[(side * x, a, z), (side * x, b, z)] for x, a, b, z in WING])
    edge = [(side * x, a, z) for x, a, b, z in WING] + [(side * 1.30, .16, .02)]
    for a, b in zip(edge, edge[1:]):
        rod("black", a, b, .024 if abs(b[0]) < 1.1 else .014)
    rod("black", (side * .72, .04, .065), (side * .72, .50, .065), .02, .01)
    rod("red", (side * .72, .03, .06), (side * .70, -.07, .04), .016, .006)
    rod("red", (side * .06, -.20, .05), (side * .15, -.24, .19), .042, .004)

# Body: an egg; the stripes lie on it.
C, R = Vector((0, .30, -.01)), Vector((.18, .34, .16))
ball("red", C, R)
def on(turn, along, out=1.0):
    r = math.sqrt(1 - along * along) * out
    return (C.x + R.x * r * math.sin(turn), C.y + R.y * along * out, C.z + R.z * r * math.cos(turn))
def stripe(mat, turn, width, out):
    n = 24
    skin(mat, [[on(turn - width * w, a, out), on(turn, a, out), on(turn + width * w, a, out)]
               for a, w in ((-.93 + 1.86 * i / n, max(.05, math.sin(math.pi * i / n)) ** .5) for i in range(n + 1))])
stripe("blue", 0, .20, 1.02)
for side in (-1, 1):
    stripe("black", side * .85, .12, 1.02)
    stripe("flank", side * 1.45, .42, 1.02)
rod("black", (0, .63, 0), (0, .67, 0), .02, .005)
rod("flank", (0, .02, .0), (0, -.14, .01), .085, .07)
ball("flank", (0, -.19, .015), (.085, .10, .075))
rod("red", (0, -.24, .005), (0, -.36, -.02), .06, .032)

bat = bpy.data.objects.new("bat", None)
bpy.context.collection.objects.link(bat)
for o in parts:
    o.parent = bat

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
bat.location.z, bat.rotation_euler.z = FLIGHT, math.radians(-35)
shot("guide-game", 38, 0, (0, .3, .5), GROUND / 2 / math.tan(math.radians(27)), (1536, 864))
bat.location.z = bat.rotation_euler.z = 0

for o in dwarves + [ground]:
    o.hide_render = True
world.color = (1, 1, 1)
s.render.film_transparent = True
cam.type, cam.ortho_scale = "ORTHO", 2.85
sun.energy = 2
so.rotation_euler = (math.radians(30), 0, math.radians(-12))
for name, pitch, turn in (("front", 0, 0), ("side", 0, 90), ("high-front", 38, 0), ("high-back", 38, 180)):
    shot(f"view-{name}", pitch, turn, (0, .15, 0), 10, (1024, 768))
