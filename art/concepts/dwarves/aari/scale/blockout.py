"""Scale guide of the Griffon: plain shapes seen by the game camera (T492).

    blender -b --factory-startup -P blockout.py -- <dwarf.glb> <out_dir>

Metres, front -Y. Proportions measured on the WBC2 sprite Aari.rle, in the scale of our
Eagle: span 3.55 m beside a dwarf of 1.40 m. Game camera: pitch 38, horizontal FOV 54
(T143), 16 m of ground across the middle. Writes guide-game.png (in flight) and
view-*.png (standing); montage.sh joins those as guide-sheet.png.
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
    "blue": (.03, .11, .4), "beak": (.6, .25, .02), "cream": (.75, .68, .52), "dark": (.09, .045, .015), "gold": (.36, .2, .06), "fur": (.36, .23, .10), "head": (.55, .40, .22), "ground": (.13, .15, .07)}.items()}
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

def tail(points, mat, r):
    for a, b in zip(points, points[1:]):
        rod(mat, a, b, r)

# Wing stations: x, leading edge y, trailing edge y, z. The wrist is most forward.
WING = [(.10, -.33, .30, 0), (.45, -.36, .34, .05), (.85, -.42, .34, .09), (1.15, -.43, .30, .10), (1.38, -.30, .20, .08)]
Z = .98
for side in (-1, 1):
    for mat, lo, hi in (("cream", 0, .45), ("dark", .45, .58), ("cream", .58, 1)):
        skin(mat, [[(side * x, a + (b - a) * t, Z + z + .04 * (1 - t)) for t in (lo, hi)] for x, a, b, z in WING])
    skin("dark", [[(side * 1.12, y, Z + .16), (side * 1.21, y, Z + .16)] for y in (-.36, -.1)])
    # Rear edge: feather ends in turn brown and cream.
    for i in range(16):
        x = .14 + i * .078
        skin("gold" if i % 2 else "cream", [[(side * x, .30, Z + .06), (side * (x + .07), .30, Z + .06)],
                                             [(side * (x + .01), .43 - .006 * max(0, i - 9) ** 1.6, Z + .04), (side * (x + .06), .43 - .006 * max(0, i - 9) ** 1.6, Z + .04)]])
    # Six spread feathers at the tip.
    for i in range(6):
        root = Vector((side * 1.34, -.25 + .085 * i, Z + .08))
        angle = math.radians(2 + 12 * i)
        way = Vector((side * math.cos(angle), math.sin(angle), -.05))
        across = Vector((-way.y, way.x, 0)).normalized() * .04
        end = root + way * (.44 - .025 * i)
        skin("cream" if i % 2 else "arm", [[root - across, root + across], [root + way * .25 - across, root + way * .25 + across], [end - across * .3, end + across * .3]])

ball("fur", (0, .10, .82), (.20, .42, .20))
ball("fur", (0, .46, .84), (.19, .22, .20))
ball("body", (0, -.20, .80), (.24, .24, .24))
ball("blue", (0, -.44, .90), (.27, .25, .28))
ball("head", (0, -.70, .98), (.125, .19, .115))
rod("beak", (0, -.84, .97), (0, -.98, .93), .075, .045)
rod("beak", (0, -.975, .94), (0, -1.01, .83), .04, .006)

def legs(flying):
    """Standing as in the portrait, or gathered in flight as on the sprite."""
    for side in (-1, 1):
        x = side * .15
        if flying:
            front = [(x, -.28, .74), (x, -.42, .52), (x, -.72, .42), (x, -.86, .38)]
            back = [(x, .50, .78), (x, .58, .52), (x, .84, .44), (x, .74, .30)]
        else:
            front = [(x, -.26, .74), (x, -.24, .42), (x, -.27, .10), (x, -.34, .05)]
            back = [(x, .50, .78), (x, .42, .46), (x, .62, .30), (x, .58, .05)]
        for kind, (a, b, c, d) in (("front", front), ("back", back)):
            rod("body" if kind == "front" else "fur", a, b, .11, .07)
            rod("fur", b, c, .065, .05)
            if kind == "front":
                low, high, foot = c, tuple(Vector(c).lerp(Vector(b), .33)), d
            else:
                low, high, foot = tuple(Vector(d).lerp(Vector(c), .25)), tuple(Vector(d).lerp(Vector(c), .8)), d
            rod("fur", c, d, .05)
            rod("blue", low, high, .063)
            ball("fur", (foot[0], foot[1] - .05, foot[2]), (.08, .12, .05))

root, mid, low, end = (0, .66, .92), (0, .80, .76), (0, .90, .46), (0, .94, .30)
tail([root, mid], "blue", .03)
tail([mid, low], "arm", .024)
rod("arm", low, end, .045, .01)
STILL = list(parts)
legs(False)
STAND = parts[len(STILL):]
legs(True)
FLY = parts[len(STILL) + len(STAND):]

griffon = bpy.data.objects.new("griffon", None)
bpy.context.collection.objects.link(griffon)
for o in parts:
    o.parent = griffon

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

def pose(flying):
    for o in STAND:
        o.hide_render = flying
    for o in FLY:
        o.hide_render = not flying

cam.angle = math.radians(54)
pose(True)
griffon.location.z, griffon.rotation_euler.z = FLIGHT - .8, math.radians(-35)
shot("guide-game", 38, 0, (0, .3, .5), GROUND / 2 / math.tan(math.radians(27)), (1536, 864))
griffon.location.z = griffon.rotation_euler.z = 0
pose(False)

for o in dwarves + [ground]:
    o.hide_render = True
world.color = (1, 1, 1)
s.render.film_transparent = True
cam.type, cam.ortho_scale = "ORTHO", 3.9
sun.energy = 2
so.rotation_euler = (math.radians(30), 0, math.radians(-12))
for name, pitch, turn in (("front", 0, 0), ("side", 0, 90), ("high-front", 38, 0), ("high-back", 38, 180)):
    shot(f"view-{name}", pitch, turn, (0, 0, .65), 10, (1024, 768))
