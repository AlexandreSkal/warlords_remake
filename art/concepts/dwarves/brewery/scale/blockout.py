"""Scale guide of the Dwarf Brewery: plain blocks seen by the game camera (T464).

    blender -b --factory-startup -P blockout.py -- <dwarf.glb> <out_dir> [game|views]

Metres, front -Y, ground at 0. Game camera: pitch 38, horizontal FOV 54, 40 m of ground
across the middle, as in Unreal (T143). Measured on the WBC2 sprite BPBR, whose camera looks
down 31 degrees; it keeps the pose of the sprite. The numbers below are at the scale of the
Armory (14.8 pixels a metre); FIT makes all of it 0.85 times as large, for the 7 x 5 cells
(14 x 10 m) of the balance: 11.8 m wide, the hall 10.9 m across. Dwarves are 2.24 m, the size
they have beside buildings in the match (T420); the door is 0.3 m higher than in the sprite,
so that they fit through it. Writes guide-game.png, guide-game-back.png and, on white,
view-front.png, view-high-front.png and view-high-back.png, joined side by side:
    magick view-front.png view-high-front.png view-high-back.png -background white -alpha remove +append +repage guide-sheet.png
"""
import math
import sys

import bpy
from mathutils import Vector

DWARF, OUT, *ONLY = sys.argv[sys.argv.index("--") + 1:]  # ONLY: one group of pictures, to run both at once
PITCH, HFOV, GROUND, HEIGHT, FIT = 38, 54, 40.0, 2.24, 0.85
SPOTS = [(-6.2, -5.2), (-3.0, -7.8), (0.8, -8.0), (4.4, -7.2), (7.6, -3.6), (-8.4, -1.4), (-7.8, 3.4), (8.6, 1.4)]
HOME = Vector((-0.7, 0, 0))  # axis of the hall
TOWER = HOME + Vector((4.45, 3.7, 0))
TURRET = HOME + Vector((6.6, 3.85, 0))
UP = Vector((0, 0, 1))
# Outer line of the hall wall, (radius, height): a dome cut off at the stone rim.
WALL = [(6.43, 0), (6.38, 0.5), (6.2, 1.1), (5.92, 1.7), (5.55, 2.3), (5.1, 2.9), (4.62, 3.4)]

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
    "wall": (.30, .18, .09), "roof": (.52, .36, .13), "iron": (.07, .07, .08), "blue": (.03, .11, .4), "beam": (.42, .17, .09),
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


# Hall: clay dome, rim of stones, shingle belt, timber ring with six spokes, dark gap, pointed cap, pole.
turned("wall", HOME, WALL)
for i in range(36):
    box("stone", at(HOME, i * 10, 4.68, 3.42), (0.74, 0.55, 0.36), i * 10)
turned("roof", HOME, [(4.5, 3.4), (4.25, 3.95), (3.8, 4.5), (3.2, 4.95)])
turned("beam", HOME, [(3.3, 4.8), (3.3, 5.05), (2.95, 5.05), (2.95, 4.6)])
turned("dark", HOME, [(2.95, 4.75), (2.3, 4.75), (2.3, 5.3)])
for i in range(6):
    o = box("beam", at(HOME, 30 + i * 60, 2.35, 5.12), (0.38, 2.1, 0.24), 30 + i * 60)
turned("roof", HOME, [(2.55, 5.08), (2.57, 5.2), (2.2, 5.62), (1.6, 6.05), (0.95, 6.5), (0.4, 6.92), (0, 7.15)])
post("iron", HOME + 7.0 * UP, HOME + 8.4 * UP, 0.10)
ball("iron", HOME + 8.45 * UP, 0.13)

for a in (-2.5, 13, 33, 50, 67, 83):  # six almond windows, right half
    window(HOME, a, 1.55, radius(1.55), 1.6, 0.66, 0.5)

# Door: 46 degrees to the left, blue stones round two leaves of upright planks, two knockers, pale sill.
D, W, S = -46, 1.42, 2.0  # angle, half width of the opening, height where the arch starts
o_, s_ = at(Vector(), D, 1, 0), at(Vector(), D + 90, 1, 0)


def door(x, y, z):
    """The door leans in with the wall. x: along it, y: out of the wall."""
    return HOME + o_ * (math.sqrt(max(0, radius(z) ** 2 - x * x)) * 0.5 + (radius(z) - 0.16) * 0.5 + y) + s_ * x + z * UP


def top(x):
    return S + 0.9 * math.sqrt(max(0, 1 - (x / W) ** 2))


for i in range(12):
    x0, x1 = -W + i * W / 6, -W + (i + 1) * W / 6
    for mat, a, b in (("wood", x0, x1 - 0.06), ("dark", x1 - 0.06, x1)):
        n, h = 8, top((a + b) / 2)
        pts = [door(x, 0.10, h * k / n) for k in range(n + 1) for x in (a, b)]
        mesh(mat, pts, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(n)])
stones = [(s * (W + 0.2), z) for s in (-1, 1) for z in (0.25, 0.75, 1.25, 1.75)] + [
    ((W + 0.2) * math.cos(math.radians(a)), S + 1.12 * math.sin(math.radians(a))) for a in range(8, 180, 23)]
for x, z in stones:
    box("blue", door(x, 0.05, z), (0.5, 0.55, 0.48), D)
for x in (-0.36, 0.36):
    ball("gold", door(x, 0.18, 1.75), 0.15)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.19, minor_radius=0.05, location=door(x, 0.22, 1.45))
    paint("gold").rotation_euler = (math.pi / 2, 0, math.radians(D))
box("sill", door(0, 0.2, 0.06), (3.0, 0.9, 0.12), D)

# Tower with a bulging pointed roof, and the turret with an iron ball on its right side.
turned("wall", TOWER, [(1.85, 0), (1.72, 2.5), (1.66, 5.3)])
turned("roof", TOWER, [(1.5, 4.95), (1.78, 5.2), (1.85, 5.6), (1.6, 6.15), (1.15, 6.75), (0.6, 7.35), (0, 7.9)])
post("iron", TOWER + 7.7 * UP, TOWER + 8.5 * UP, 0.07)
ball("iron", TOWER + 8.55 * UP, 0.13)
turned("wall", TURRET, [(0.58, 0), (0.55, 4.2)])
ball("iron", TURRET + 4.45 * UP, 0.56)
window(TOWER, -12, 4.45, 1.70, 0.8, 0.36)
window(TOWER, 28, 3.45, 1.72, 0.85, 0.38)
window(TOWER, 50, 2.7, 1.74, 0.75, 0.34, blind=True)
window(TURRET, 20, 3.05, 0.57, 0.7, 0.28)

for a in (-19.5, -8):  # two iron barrels at the right of the door
    p = at(HOME, a, 7.0, 0)
    turned("iron", p, [(0, 0), (0.42, 0), (0.55, 0.35), (0.56, 0.6), (0.43, 1.12), (0, 1.12)], 32)
    for z in (0.22, 0.5, 0.8):
        turned("iron", p, [(0.4, z - 0.05), (0.6, z), (0.4, z + 0.05)], 32)

for a, b in ((4, 17), (31, 44), (56, 69)):  # three pairs of iron posts, one rod in each
    ends = [at(HOME, t, 6.85, 0) for t in (a, b)]
    for p in ends:
        post("iron", p, p + 0.75 * UP, 0.08)
        ball("iron", p + 0.82 * UP, 0.13)
    post("iron", ends[0] + 0.68 * UP, ends[1] + 0.68 * UP, 0.04)

frame = bpy.data.objects.new("frame", None)
bpy.context.collection.objects.link(frame)
for o in list(bpy.data.objects):
    if o.type == "MESH":
        o.parent = frame
frame.scale = (FIT, FIT, FIT)
bpy.context.view_layer.update()
pts = [o.matrix_world @ v.co for o in frame.children for v in o.data.vertices]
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
    shot("guide-game", PITCH, False, (0, 0.5, 0), far, (1536, 864))
    shot("guide-game-back", PITCH, True, (0, 0.5, 0), far, (1536, 864))
if ONLY == ["game"]:
    sys.exit()

for o in dwarves + [ground]:
    o.hide_render = True
box("ground", Vector((0, 0, -5)), (60, 60, 10))  # hides what goes below the ground
bpy.context.object.is_holdout = True
s.render.film_transparent = True
so.rotation_euler = (math.radians(35), 0, 0)
cam.type, cam.ortho_scale = "ORTHO", 13.4
for name, pitch, back in (("view-front", 0, False), ("view-high-front", PITCH, False), ("view-high-back", PITCH, True)):
    so.rotation_euler.z = math.pi if back else 0.0  # light from the side of the camera
    shot(name, pitch, back, (0, 0, 3.3 if pitch == 0 else 1.9), 60, (1024, 1024))
