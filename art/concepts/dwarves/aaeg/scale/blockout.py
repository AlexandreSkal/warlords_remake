"""Scale guide of the Eagle: plain shapes seen by the game camera (T319).

    blender -b --factory-startup -P blockout.py -- <dwarf.glb> <out_dir>

Metres, front -Y. Proportions measured on the WBC2 sprite Aaeg.rle: the span is
2.6 m beside a dwarf of 1.40 m. Game camera: pitch 38, horizontal FOV 54 (T143),
16 m of ground across the middle. Writes guide-game.png and guide-sheet.png (front
at eye level, front and back from the game camera, one below the other).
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
    "arm": (.10, .045, .02), "flight": (.36, .15, .03), "white": (.8, .78, .7), "body": (.13, .075, .045),
    "blue": (.03, .11, .4), "beak": (.55, .32, .03), "ground": (.13, .15, .07)}.items()}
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

# Wing stations: x, leading edge y, trailing edge y, z. The wrist is highest and most forward.
WING = [(.07, -.16, .24, 0), (.30, -.21, .29, .06), (.58, -.27, .30, .11), (.85, -.22, .27, .09), (1.08, -.12, .20, .04)]
for side in (-1, 1):
    for mat, lo, hi in (("arm", 0, .5), ("flight", .5, .85), ("white", .85, 1)):
        skin(mat, [[(side * x, a + (b - a) * t, z + .03 * (1 - t)) for t in (lo, hi)] for x, a, b, z in WING])
    # Five spread feathers at the tip, white at the end.
    for i in range(5):
        root = Vector((side * 1.06, -.08 + .062 * i, .04))
        angle = math.radians(8 + 13 * i)
        way = Vector((side * math.cos(angle), math.sin(angle), -.12))
        across = Vector((-way.y, way.x, 0)).normalized() * .033
        length = .27 - .02 * i
        mid, end = root + way * length * .6, root + way * length
        skin("flight", [[root - across, root + across], [mid - across, mid + across]])
        skin("white", [[mid - across, mid + across], [end - across * .3, end + across * .3]])

ball("body", (0, 0, 0), (.115, .30, .105))
ball("white", (0, -.33, .02), (.068, .115, .066))
rod("beak", (0, -.42, .02), (0, -.50, -.005), .03, .018)
rod("beak", (0, -.495, .0), (0, -.51, -.05), .018, .003)
# Tail: a short fan in the team colour with white tips.
for i in range(-3, 4):
    a = math.radians(9 * i)
    way, across = Vector((math.sin(a), math.cos(a), 0)), Vector((math.cos(a), -math.sin(a), 0)) * .03
    root = Vector((.012 * i, .24, .004 * abs(i)))
    skin("blue", [[root - across * .7, root + across * .7], [root + way * .19 - across, root + way * .19 + across]])
    skin("white", [[root + way * .19 - across, root + way * .19 + across], [root + way * .25 - across * .6, root + way * .25 + across * .6]])
for side in (-1, 1):
    x = side * .06
    rod("body", (x, .06, -.05), (x, .02, -.17), .05, .025)
    rod("beak", (x, .02, -.16), (x, 0, -.22), .016)
    for dx, dy in ((-.03, -.06), (0, -.07), (.03, -.06), (0, .05)):
        rod("beak", (x, 0, -.22), (x + dx, dy, -.25), .012, .005)

eagle = bpy.data.objects.new("eagle", None)
bpy.context.collection.objects.link(eagle)
for o in parts:
    o.parent = eagle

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
eagle.location.z, eagle.rotation_euler.z = FLIGHT, math.radians(-35)
shot("guide-game", 38, 0, (0, .3, .5), GROUND / 2 / math.tan(math.radians(27)), (1536, 864))
eagle.location.z = eagle.rotation_euler.z = 0

for o in dwarves + [ground]:
    o.hide_render = True
world.color = (1, 1, 1)
s.render.film_transparent = True
cam.type, cam.ortho_scale = "ORTHO", 3.0
sun.energy = 2
so.rotation_euler = (math.radians(30), 0, math.radians(-12))
for name, pitch, turn in (("front", 0, 0), ("high-front", 38, 0), ("high-back", 38, 180)):
    shot(f"view-{name}", pitch, turn, (0, 0, 0), 10, (1536, 512))
