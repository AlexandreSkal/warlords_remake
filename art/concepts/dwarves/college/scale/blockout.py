"""Scale guide of the Dwarf College: plain blocks seen by the game camera (T481).

    blender -b --factory-startup -P blockout.py -- <dwarf.glb> <out_dir> [game|views]

Metres, front -Y, ground at 0. Game camera: pitch 38, horizontal FOV 54, 40 m of ground
across the middle, as in Unreal (T143). Measured on the WBC2 sprite BPCL at the scale of the
Armory (14.8 pixels a metre); its camera looks down 44 degrees (the open tubes of the building
stages show it). Heights are 0.91 of what that gives, so that our flatter camera shows the outline
of the sprite: 14.2 m high, 6.4 m across the turrets, inside its 4 x 4 cells (8 x 8 m).
Dwarves are 2.24 m, the size they have beside buildings in the match (T420). Writes guide-game.png,
guide-empty.png, guide-game-back.png and, on white, view-front.png, view-high-front.png and view-high-back.png (and
check-sprite.png, 44 degrees, to lay beside the sprite):
    magick view-front.png view-high-front.png view-high-back.png -background white -alpha remove +append +repage guide-sheet.png
"""
import math
import sys

import bpy
from mathutils import Matrix, Vector

DWARF, OUT, *ONLY = sys.argv[sys.argv.index("--") + 1:]  # ONLY: one group of pictures, to run both at once
PITCH, HFOV, GROUND, HEIGHT = 38, 54, 40.0, 2.24
SPOTS = [(-4.8, -3.4), (-1.6, -5.4), (3.0, -5.2), (5.6, -3.4), (-6.0, 0.4), (6.0, 0.6), (-7.8, -2.0), (8.4, -2.4)]
HOME = Vector((0, 0, 0))
TURN, SMALL = 2.42, 0.66  # turrets: distance from the axis, radius
UP = Vector((0, 0, 1))
# Outer line of the tower wall, (radius, height).
WALL = [(2.2, 0), (2.12, 1), (1.98, 2.3), (1.82, 3.6), (1.62, 4.8), (1.45, 5.7), (1.45, 12.5)]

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
    "wall": (.30, .18, .09), "turret": (.24, .11, .06), "star": (.85, .50, .16), "roof": (.52, .36, .13), "iron": (.07, .07, .08), "blue": (.03, .11, .4), "beam": (.13, .075, .04),
    "dark": (.01, .008, .006), "wood": (.10, .05, .03), "stone": (.55, .33, .2), "frame": (.75, .27, .06), "gold": (.65, .45, .15),
    "sill": (.62, .36, .15), "ground": (.13, .15, .07)}.items()}


def paint(mat):
    o = bpy.context.object
    o.data.materials.clear()
    o.data.materials.append(M[mat])
    return o


def post(mat, p, q, r0, r1=None, sides=24):
    bpy.ops.mesh.primitive_cone_add(vertices=sides, radius1=r0, radius2=r0 if r1 is None else r1, depth=(q - p).length, location=(p + q) / 2)
    o = paint(mat)
    o.rotation_euler = (q - p).to_track_quat("Z", "Y").to_euler()
    return o


def ball(mat, p, r):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r, location=p)
    paint(mat)


def box(mat, p, size, turn=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=p)
    o = paint(mat)
    o.scale, o.rotation_euler = size, (0, 0, math.radians(turn))
    return o


def mesh(mat, points, faces):
    m = bpy.data.meshes.new(mat)
    m.from_pydata([tuple(p) for p in points], [], faces)
    o = bpy.data.objects.new(mat, m)
    m.materials.append(M[mat])
    bpy.context.collection.objects.link(o)


def turned(mat, home, line, k=96):
    """Round body from its outer line of (radius, height)."""
    pts = [home + Vector((r * math.cos(2 * math.pi * i / k), r * math.sin(2 * math.pi * i / k), z)) for r, z in line for i in range(k)]
    mesh(mat, pts, [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(len(line) - 1) for i in range(k)])


def at(home, angle, r, z):
    """angle: degrees from the front, turning to the right of the picture."""
    a = math.radians(angle)
    return home + Vector((math.sin(a) * r, -math.cos(a) * r, z))


def radius(z):
    for (r0, z0), (r1, z1) in zip(WALL, WALL[1:]):
        if z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return WALL[-1][0]


def window(home, angle, z, r, high, wide, lean=0.0, blind=False):
    """Upright almond: frame, and a dark slit in it. r: radius of the wall at height z; lean: wall going in per metre."""
    for mat, k, out in (("frame", 1.0, 0.03), ("frame" if blind else "dark", 0.55, 0.06)):
        ring = []
        for i in range(24):
            t = 2 * math.pi * i / 24
            x, y = wide / 2 * k * math.sin(t) * abs(math.sin(t)) ** 0.35, high / 2 * k * math.cos(t)
            ring.append(at(home, angle + math.degrees(x / r), r + out - lean * y, z + y))
        mesh(mat, ring, [tuple(range(24))])


# Lower tower, waist, straight shaft, great dome.
turned("wall", HOME, WALL)
turned("sill", HOME, [(1.45, 12.40), (1.50, 12.44), (1.50, 12.54), (1.40, 12.58)])
turned("iron", HOME, [(1.48 * math.cos(math.radians(a)), 12.52 + 1.65 * math.sin(math.radians(a))) for a in range(0, 91, 6)])

# Wooden ribs from the waist: a ring of short ones, and a fan that carries each turret.
for i in range(22):
    a = i * 360 / 22
    post("beam", at(HOME, a, 1.40, 5.45), at(HOME, a, 1.46, 7.3), 0.13, 0.10, 6)
for c in (0, 90, 180, 270):
    for i in (-3, -1.5, 0, 1.5, 3):
        post("beam", at(HOME, c + i * 11, 1.46, 5.6), at(HOME, c + i * 4.5, 2.15 + 0.16 * (3 - abs(i)), 7.75 + 0.12 * (3 - abs(i))), 0.09, 0.07, 8)
    p = at(HOME, c, TURN, 0)
    # Turret: straight tube whose lower end is cut aslant, low at the shaft and high outside.
    k, out = 48, at(Vector(), c, 1, 0)
    side = at(Vector(), c + 90, 1, 0)
    low, top_ = [], []
    for j in range(k):
        t = 2 * math.pi * j / k
        d = out * math.cos(t) * SMALL + side * math.sin(t) * SMALL
        low.append(p + d + UP * (7.95 + 0.6 * math.cos(t)))
        top_.append(p + d + UP * 10.45)
    mesh("turret", low + top_, [(j, (j + 1) % k, k + (j + 1) % k, k + j) for j in range(k)] + [tuple(range(k))])
    turned("sill", p, [(SMALL, 10.42), (SMALL + .04, 10.45), (SMALL + .04, 10.53), (SMALL - .05, 10.55)], 48)
    turned("iron", p, [(0.67 * math.cos(math.radians(a)), 10.56 + 0.86 * math.sin(math.radians(a))) for a in range(0, 91, 6)], 48)
    window(p, c, 9.7, SMALL, 0.8, 0.32)
    post("beam", at(HOME, c, 1.3, 9.35), at(HOME, c, TURN - SMALL + .1, 9.35), 0.12)

for a, z in ((54, 10.95), (54, 9.0), (-54, 8.8), (126, 9.0), (-126, 10.95), (-126, 8.8)):
    window(HOME, a, z, 1.45, 0.98, 0.38)
for a in (-18, -88, 92, 162, -152):
    window(HOME, a, 4.2, radius(4.2), 1.45, 0.52, 0.16)

for a in (-20, -62, -105, -148, 170, 128, 96):  # sloping clay slabs against the foot
    o = box("sill", at(HOME, a, 2.35, 0.62), (0.78, 0.34, 1.6), a)
    o.rotation_euler = (math.radians(-24), 0, math.radians(a))

# Door: 47 degrees to the right, blue stones, one leaf of planks, one knob, clay sill.
D, W, S = 47, 1.02, 1.45
o_, s_ = at(Vector(), D, 1, 0), at(Vector(), D + 90, 1, 0)


def door(x, y, z):
    """The door leans in with the wall. x: along it, y: out of the wall."""
    return HOME + o_ * (math.sqrt(max(0, radius(z) ** 2 - x * x)) * 0.6 + radius(z) * 0.4 + y) + s_ * x + z * UP


def top(x):
    return S + 1.15 * (1 - (abs(x) / W) ** 1.6)


for i in range(7):
    x0, x1 = -W + i * 2 * W / 7, -W + (i + 1) * 2 * W / 7
    for mat, a, b in (("wood", x0, x1 - 0.05), ("dark", x1 - 0.05, x1)):
        n, h = 8, max(top((a + b) / 2), 1.3)
        pts = [door(x, 0.06, h * k / n) for k in range(n + 1) for x in (a, b)]
        mesh(mat, pts, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(n)])
line = [(-W - .16, 0), (-W - .14, .75), (-W - .08, 1.45), (-W * .62, 2.2), (0, 2.75), (W * .62, 2.2), (W + .08, 1.45), (W + .14, .75), (W + .16, 0)]
for (x0, z0), (x1, z1) in zip(line, line[1:]):
    p, q = door(x0, 0.06, z0), door(x1, 0.06, z1)
    o = box("blue", (p + q) / 2, (0.42, 0.34, (q - p).length - 0.03))
    z_ = (q - p).normalized()
    y_ = (o_ - z_ * o_.dot(z_)).normalized()
    o.rotation_euler = Matrix((y_.cross(z_), y_, z_)).transposed().to_euler()
ball("gold", door(0.62, 0.16, 1.15), 0.10)
box("sill", door(0, 0.15, 0.06), (2.4, 0.7, 0.12), D)

# Six stars of eight points in an arc over the door.
for a, z in ((17, 3.35), (26, 3.9), (38, 4.25), (53, 4.3), (66, 3.95), (76, 3.4)):
    c = at(HOME, a, radius(z) + 0.05, z)
    u = at(Vector(), a + 90, 1, 0)
    ring = [c + (u * math.sin(math.pi * i / 8) + UP * math.cos(math.pi * i / 8)) * (0.32 if i % 2 == 0 else 0.12) for i in range(16)]
    mesh("star", ring, [tuple(range(16))])

# Two low rails of two clay posts each, along both sides of the way to the door.
for ends in (((1.39, -2.7), (2.0, -3.43)), ((2.62, -1.49), (3.24, -2.14))):
    for x, y in ends:
        turned("sill", Vector((x, y, 0)), [(0.22, 0), (0.17, 0.4), (0.15, 0.62), (0.19, 0.72), (0.13, 0.86), (0, 0.9)], 24)
    (x0, y0), (x1, y1) = ends
    post("sill", Vector((x0, y0, .55)), Vector((x1, y1, .55)), 0.06)

bpy.context.view_layer.update()
pts = [o.matrix_world @ v.co for o in bpy.data.objects if o.type == "MESH" for v in o.data.vertices]
print("SIZE", [(round(min(p[i] for p in pts), 2), round(max(p[i] for p in pts), 2)) for i in range(3)])

bpy.ops.mesh.primitive_plane_add(size=300)
ground = paint("ground")

dwarves = []
bpy.ops.import_scene.gltf(filepath=DWARF)
meshes = [o for o in bpy.context.selected_objects if o.type == "MESH"]
bpy.context.view_layer.update()
pts = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
low, high = min(p.z for p in pts), max(p.z for p in pts)
k = HEIGHT / (high - low)
source = [(o.data, o.matrix_world.copy()) for o in meshes]
for o in list(bpy.context.selected_objects):
    o.hide_render = True
for i, (x, y) in enumerate(SPOTS):
    root = bpy.data.objects.new(f"dwarf{i}", None)
    bpy.context.collection.objects.link(root)
    root.scale = (k, k, k)
    root.location = (x, y, -low * k)
    root.rotation_euler.z = 0.8 * math.sin(i * 7)
    for data, matrix in source:
        o = bpy.data.objects.new(f"dwarf{i}", data)
        bpy.context.collection.objects.link(o)
        o.parent, o.matrix_local = root, matrix
        dwarves.append(o)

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


def shot(name, pitch, back, target, dist, size):
    p, side = math.radians(pitch), 1 if back else -1
    co.location = Vector(target) + Vector((0, side * dist * math.cos(p), dist * math.sin(p)))
    co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
    s.render.resolution_x, s.render.resolution_y = size
    s.render.filepath = f"{OUT}/{name}.png"
    bpy.ops.render.render(write_still=True)


cam.angle = math.radians(HFOV)
far = GROUND / 2 / math.tan(math.radians(HFOV / 2))
if ONLY != ["views"]:
    shot("guide-game", PITCH, False, (0, 7.2, 0), far, (1536, 864))
    tower = [o for o in bpy.data.objects if o.type == "MESH" and o not in dwarves and o != ground and not o.hide_render]
    for o in tower:
        o.hide_render = True
    shot("guide-empty", PITCH, False, (0, 7.2, 0), far, (1536, 864))  # ground and dwarves only, for layout_option.sh
    for o in tower:
        o.hide_render = False
    shot("guide-game-back", PITCH, True, (0, -7.2, 0), far, (1536, 864))
if ONLY == ["game"]:
    sys.exit()

for o in dwarves + [ground]:
    o.hide_render = True
box("ground", Vector((0, 0, -5)), (60, 60, 10))  # hides what goes below the ground
bpy.context.object.is_holdout = True
s.render.film_transparent = True
so.rotation_euler = (math.radians(35), 0, 0)
cam.type, cam.ortho_scale = "ORTHO", 15.6
for name, pitch, back in (("view-front", 0, False), ("view-high-front", PITCH, False), ("view-high-back", PITCH, True), ("check-sprite", 44, False)):
    so.rotation_euler.z = math.pi if back else 0.0  # light from the side of the camera
    shot(name, pitch, back, (0, 0, 7.1 if pitch == 0 else 6.6), 60, (640, 1024))
