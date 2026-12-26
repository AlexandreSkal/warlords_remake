"""Scale guide of the Dwarf Trading Post: plain blocks seen by the game camera (T460).

    blender -b --factory-startup -P blockout.py -- <dwarf.glb> <out_dir> [game|views]

Metres, front -Y, ground at 0. Game camera: pitch 38, horizontal FOV 54, 40 m of ground
across the middle, as in Unreal (T143). Measured on the WBC2 sprite BPTP: both wings lie 45
degrees to the camera, which looks down 44 degrees there. The numbers below are at the scale
of the Armory (14.8 pixels a metre); FIT makes all of it 0.9 times as large, so that it stays
in the 9 x 8 cells (18 x 16 m) of the balance. Dwarves are 2.24 m, the size they have beside
buildings in the match (T420). Writes guide-game.png, guide-game-back.png and, on white,
view-front.png, view-high-front.png and view-high-back.png, joined side by side:
    magick view-front.png view-high-front.png view-high-back.png -background white -alpha remove +append +repage guide-sheet.png
"""
import math
import sys

import bpy
from mathutils import Vector

DWARF, OUT, *ONLY = sys.argv[sys.argv.index("--") + 1:]  # ONLY: one group of pictures, to run both at once
PITCH, HFOV, GROUND, HEIGHT, FIT = 38, 54, 40.0, 2.24, 0.9
SPOTS = [(-0.4, -1.6), (-2.4, -8.6), (0.6, -9.6), (6.6, -7.6), (9.8, -2.6), (-8.6, -4.4), (-10.2, 1.0), (9.0, 4.4)]
KNEE = Vector((-0.6, 5.7, 0))  # below the ridge at the corner of the L, before FIT
H = math.sqrt(0.5)
ALONG = {"left": Vector((-H, -H, 0)), "right": Vector((H, -H, 0))}  # from the corner to the gable
INNER = {"left": Vector((H, -H, 0)), "right": Vector((-H, -H, 0))}  # from the ridge to the yard
LONG = {"left": 9.8, "right": 11.7}  # ridge from the corner to the gable
WALL, EAVE, RIDGE = 1.95, 3.2, 5.4  # half width of the walls, height of eaves and ridge
UP = Vector((0, 0, 1))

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
    "wall": (.30, .18, .09), "pillar": (.24, .10, .04), "roof": (.52, .36, .13), "back": (.17, .11, .05), "iron": (.07, .07, .08),
    "blue": (.03, .11, .4), "beam": (.62, .30, .16), "dark": (.01, .008, .006), "wood": (.10, .05, .03), "tusk": (.80, .72, .5),
    "stone": (.72, .66, .5), "slab": (.75, .5, .33), "cask": (.33, .13, .06), "cloth": (.85, .76, .5), "cart": (.22, .15, .05),
    "ground": (.13, .15, .07)}.items()}


def paint(mat):
    o = bpy.context.object
    o.data.materials.clear()
    o.data.materials.append(M[mat])
    return o


def wing(side, a, n, z=0.0):
    """Point of a wing: a along the ridge from the corner, n from the ridge towards the yard."""
    return KNEE + ALONG[side] * a + INNER[side] * n + z * UP


def yard(x, y, z=0.0):
    return Vector((KNEE.x + x, KNEE.y + y, z))


def post(mat, p, q, r0, r1=None, sides=24):
    bpy.ops.mesh.primitive_cone_add(vertices=sides, radius1=r0, radius2=r0 if r1 is None else r1, depth=(q - p).length, location=(p + q) / 2)
    o = paint(mat)
    o.rotation_euler = (q - p).to_track_quat("Z", "Y").to_euler()
    return o


def ball(mat, p, r, high=1.0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r, location=p)
    paint(mat).scale.z = high


def box(mat, p, size, turn=0.0, lean=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=p)
    o = paint(mat)
    o.scale, o.rotation_euler = size, (lean, 0, math.radians(turn))
    return o


def mesh(mat, points, faces):
    m = bpy.data.meshes.new(mat)
    m.from_pydata([tuple(p) for p in points], [], faces)
    o = bpy.data.objects.new(mat, m)
    m.materials.append(M[mat])
    bpy.context.collection.objects.link(o)


def sweep(mat, side, outline, end):
    """Closed outline of (n, z), from the mitre at the corner of the L to `end` along the wing."""
    k = len(outline)
    points = [wing(side, n, n, z) for n, z in outline] + [wing(side, end, n, z) for n, z in outline]
    mesh(mat, points, [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)] + [tuple(range(k)), tuple(range(k, 2 * k))])


def slope(n):
    """Height of the bulging roof at n from the ridge."""
    return EAVE - 0.1 + (RIDGE - EAVE + 0.1) * (1 - (abs(n) / 2.45) ** 1.45)


TURN = {"left": 45, "right": -45}  # turn of a box whose long side follows the wing
for side in ("left", "right"):
    end = LONG[side]
    under = [(n / 10 * WALL, slope(n / 10 * WALL) - 0.12) for n in range(-10, 11)]
    sweep("wall", side, [(-WALL, 0), *under, (WALL, 0)], end - 0.1)
    for mat, ns in (("roof", [i * 0.245 for i in range(11)]), ("back", [-i * 0.245 for i in range(11)])):
        top = [(n, slope(n)) for n in ns]
        sweep(mat, side, top + [(n, z - 0.16) for n, z in reversed(top)], end + 0.45)
    a = {"left": 6.6, "right": 8.3}[side]  # chimney on the ridge
    band = 0.22
    for s, e in ((0.35, a - 0.45), (a + 0.45, end + 0.3)):
        box("blue", wing(side, (s + e) / 2, band, slope(band) + 0.05), (e - s, 0.26, 0.12), TURN[side])
    o = post("iron", wing(side, a, 0.05, RIDGE - 0.35), wing(side, a, 0.05, RIDGE + 1.0), 0.78, 0.45, sides=4)
    post("back", wing(side, -2.4, -2.4, slope(2.4) - 0.05), wing(side, end + 0.55, -2.4, slope(2.4) - 0.05), 0.14)
    for n in (-1.95, 0.0, 1.95):  # gable: three thick pillars and two beam ends between them
        post("pillar", wing(side, end + 0.05, n), wing(side, end + 0.05, n, 3.1 if n else 3.35), 0.66, 0.34)
    for n in (-1.0, 1.0):
        box("beam", wing(side, end + 0.15, n, 2.85), (0.9, 0.42, 0.34), TURN[side])
    n = {"left": 5.6, "right": 9.3}[side]  # pillar on the wall of the yard
    for m in (1, -1):  # the one behind is our guess
        post("pillar", wing(side, n, m * (WALL + 0.15)), wing(side, n, m * (WALL + 0.15), 3.1), 0.64, 0.38)

post("beam", KNEE + Vector((0, -0.05, RIDGE + 0.12)), KNEE + Vector((0, -1.7, slope(1.2) + 0.14)), 0.12)  # pole in the valley
post("beam", KNEE + Vector((0, -1.7, slope(1.2) + 0.14)), KNEE + Vector((0, -3.55, EAVE + 0.02)), 0.12)

for side, a, n in (("left", 7.05, WALL), ("right", 7.75, WALL), ("right", 10.35, WALL)):
    box("beam", wing(side, a, n + 0.1, 2.75), (0.42, 0.9, 0.34), TURN[side])

for side, a in (("left", 7.15), ("right", 7.75)):  # windows: flat sill, round arch, pale rim of small stones
    box("dark", wing(side, a, WALL, 1.50), (1.15, 0.10, 0.60), TURN[side])
    for i in range(16):
        t = math.pi * i / 15
        x, z = 0.72 * math.cos(t), 1.35 + 0.72 * math.sin(t)
        box("stone", wing(side, a + x, WALL + 0.04, z), (0.2, 0.2, 0.2), TURN[side])
        if i < 6:
            box("stone", wing(side, a - 0.6 + i * 0.24, WALL + 0.04, 1.18), (0.2, 0.2, 0.2), TURN[side])
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.62, depth=0.1, location=wing(side, a, WALL, 1.35))
    paint("dark").rotation_euler = (math.pi / 2, 0, math.radians(TURN[side]))

# Round turret at the left wing, by the corner: rough foot, three iron bars before a dark gap, shingle dome.
t = wing("left", 3.8, 2.4)
post("pillar", t, t + 1.05 * UP, 0.86, 0.80)
post("wall", t + 1.05 * UP, t + 3.2 * UP, 0.72)
for a in (-38, -8, 22, 52):
    q = Vector((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)) * 0.76
    post("iron", t + q + 1.15 * UP, t + q + 2.75 * UP, 0.09)
ball("roof", t + 3.75 * UP, 1.15)

# Door in the right wing by the corner: planks, skull, two tusks that meet in a point under a knot.
DOOR = 4.75
box("wood", wing("right", DOOR, WALL + 0.02, 1.2), (2.1, 0.12, 2.4), TURN["right"])
for i in range(9):
    box("dark", wing("right", DOOR - 0.96 + i * 0.24, WALL + 0.09, 1.2), (0.05, 0.04, 2.4), TURN["right"])
ball("tusk", wing("right", DOOR, WALL + 0.18, 1.95), 0.2)
box("tusk", wing("right", DOOR, WALL + 0.18, 1.68), (0.2, 0.16, 0.22), TURN["right"])
for s in (-1, 1):
    line = [(1.62 * (1 - (i / 8) ** 2.1), 3.1 * (i / 8) ** 0.85, 0.36 * (1 - i / 8) + 0.10) for i in range(9)]
    for (x0, z0, r0), (x1, z1, r1) in zip(line, line[1:]):
        post("tusk", wing("right", DOOR + s * x0, WALL + 0.62 - z0 * 0.1, z0), wing("right", DOOR + s * x1, WALL + 0.62 - z1 * 0.1, z1), r0, r1)
        ball("tusk", wing("right", DOOR + s * x1, WALL + 0.62 - z1 * 0.1, z1), r1)
ball("beam", wing("right", DOOR, WALL + 0.32, 3.12), 0.22)

# Banner: post, arm to the right, square ragged cloth.
p = yard(1.15, -10.9)
post("wood", p, p + 4.7 * UP, 0.13)
post("beam", p + Vector((-0.3, 0, 4.4)), p + Vector((1.95, 0, 4.55)), 0.10)
box("blue", p + Vector((1.02, -0.02, 3.55)), (1.35, 0.06, 1.55))
box("cloth", p + Vector((1.02, -0.07, 3.45)), (0.14, 0.04, 0.8))
box("cloth", p + Vector((1.02, -0.07, 3.85)), (0.45, 0.04, 0.2))

for i in range(8):  # low wall of eight square slabs
    box("slab", yard(0.08 + i * 0.6, -12.8 + i * 0.63, 0.22), (0.72, 0.72, 0.42 + 0.06 * (i % 2)), 45 + 5 * (-1) ** i)

# Handcart: tray, two wheels, two shafts to the lower left.
c, f = yard(3.35, -12.1), Vector((-0.57, -0.82, 0))
turn, side = math.degrees(math.atan2(f.y, f.x)), Vector((-f.y, f.x, 0))
box("cart", c + 0.72 * UP, (2.3, 1.35, 0.10), turn)
for s in (-1, 1):
    box("cart", c + side * 0.66 * s + 0.95 * UP, (2.3, 0.09, 0.5), turn)
    box("cart", c + f * 1.12 * s + 0.95 * UP, (0.09, 1.35, 0.5), turn)
    post("cart", c + side * 0.74 * s - f * 0.35 + 0.52 * UP, c + side * 0.92 * s - f * 0.35 + 0.52 * UP, 0.52)
    post("cart", c + side * 0.6 * s + f * 0.9 + 0.7 * UP, c + side * 0.6 * s + f * 3.0 + 0.25 * UP, 0.07)

# Cream awning: four pulled corners and a peak on a pole.
c = yard(5.1, -10.5)
corners = [c + Vector((1.25 * x, 1.25 * y, 0.45)) for x, y in ((-1, 0), (0, -1), (1, 0), (0, 1))]
mids = [(corners[i] + corners[(i + 1) % 4]) / 2 * 0.86 + (c + 0.6 * UP) * 0.14 for i in range(4)]
mesh("cloth", corners + mids + [c + 1.75 * UP], [f for i in range(4) for f in ((i, 4 + i, 8), (4 + i, (i + 1) % 4, 8))])
post("dark", c, c + 2.05 * UP, 0.05)

for x, y in ((-3.4, -8.1), (-2.4, -7.6), (-3.0, -9.05)):  # three large casks
    ball("cask", yard(x, y, 0.85), 0.50, 1.7)
for x, y in ((-1.95, -8.7), (-1.3, -9.05), (-2.2, -9.5), (-1.55, -9.85)):  # four small jars
    post("slab", yard(x, y), yard(x, y, 0.72), 0.30, 0.26)

posts = [yard(-4.1, -9.25), yard(-3.05, -10.3), yard(-2.0, -11.4), yard(-0.76, -10.15)]
for p in posts:  # four pale posts, one rail
    post("slab", p, p + 1.15 * UP, 0.27, 0.17)
for a, b in zip([yard(-4.75, -8.6)] + posts, posts):
    post("beam", a + 0.75 * UP, b + 0.75 * UP, 0.09)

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
cam.type, cam.ortho_scale = "ORTHO", 18.6
for name, pitch, back in (("view-front", 0, False), ("view-high-front", PITCH, False), ("view-high-back", PITCH, True)):
    so.rotation_euler.z = math.pi if back else 0.0  # light from the side of the camera
    shot(name, pitch, back, (0, 0, 2.6 if pitch == 0 else 1.2), 60, (1024, 1024))
