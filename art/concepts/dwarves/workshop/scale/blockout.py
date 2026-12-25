"""Scale guide of the Dwarf Workshop: plain blocks seen by the game camera (T416).

    blender -b --factory-startup -P blockout.py -- <dwarf.glb> <out_dir> [game|views]

Metres, front -Y, ground at 0. Game camera: pitch 38, horizontal FOV 54, 40 m of
ground across the middle, as in Unreal (T143). Measured on the WBC2 sprite BPWS, at
the scale of the Armory (14.8 pixels a metre): drum 6.5 m wide, dome top 7.1 m, chimneys
9.1 m. It keeps the pose of the sprite, because from the door side the window is hidden:
door 45 degrees to the right of the camera, window 45 to the left, one chimney straight
behind the door, the other on the right. Inside the 5 x 4 cells (10 x 8 m) of the balance.
Dwarves are 1.40 m. Writes guide-game.png, guide-game-back.png and, on white,
view-front.png, view-high-front.png and view-high-back.png, joined side by side:
    magick view-front.png view-high-front.png view-high-back.png -background white -alpha remove +append +repage guide-sheet.png
"""
import math
import sys

import bpy
from mathutils import Vector

DWARF, OUT, *ONLY = sys.argv[sys.argv.index("--") + 1:]  # ONLY: one group of pictures, to run both at once
PITCH, HFOV, GROUND, HEIGHT = 38, 54, 40.0, 1.40
SPOTS = [(-2.2, -6.6), (0.4, -7.0), (3.0, -7.6), (6.4, -4.6), (7.2, -0.6), (-5.8, -4.2), (-6.8, 0.6), (5.6, 3.8)]
DOOR, WINDOW, CHIMNEYS = 45, -45, (225, 118)  # degrees from the front, turning to the right of the picture
HOME = Vector((-0.5, 0.5, 0))  # the middle of the drum in the plot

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
    "wall": (.30, .18, .09), "foot": (.42, .26, .13), "rim": (.68, .42, .22), "iron": (.07, .07, .08), "blue": (.03, .11, .4),
    "frame": (.75, .27, .06), "dark": (.01, .008, .006), "wood": (.10, .05, .03), "ramp": (.72, .5, .3), "bone": (.8, .75, .62),
    "stone": (.72, .66, .5), "straw": (.45, .27, .1), "ground": (.13, .15, .07)}.items()}


def paint(mat):
    o = bpy.context.object
    o.data.materials.clear()
    o.data.materials.append(M[mat])
    return o


def at(angle, r, z):
    a = math.radians(angle)
    return HOME + Vector((math.sin(a) * r, -math.cos(a) * r, z))


def cone(mat, p, q, r0, r1):
    """Round post from p to q, which may lean."""
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=r0, radius2=r1, depth=(q - p).length, location=(p + q) / 2)
    paint(mat).rotation_euler = (q - p).to_track_quat("Z", "Y").to_euler()


def ball(mat, p, r, high=1.0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=r, location=p)
    paint(mat).scale.z = high


def box(mat, p, size, turn=0.0, lean=0.0, roll=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=p)
    o = paint(mat)
    o.scale = size
    o.rotation_euler = (lean, roll, math.radians(turn))


UP = Vector((0, 0, 1))


def ring(mat, z, r, thick, high=1.0):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=thick, major_segments=96, minor_segments=16, location=HOME + z * UP)
    paint(mat).scale.z = high


def cut(o, tool):
    m = o.modifiers.new("cut", "BOOLEAN")
    m.operation, m.object, m.solver = "DIFFERENCE", tool, "EXACT"
    tool.hide_render = True
    bpy.context.view_layer.objects.active = o


def face(angle, r):
    """Points on an upright plane that touches the wall: x to the right, h up, d outwards."""
    a = math.radians(angle)
    right, out = Vector((math.cos(a), math.sin(a), 0)), Vector((math.sin(a), -math.cos(a), 0))
    return lambda x, h, d=0.0: HOME + out * (r + d) + right * x + UP * h


def arch(angle, r, path, block, mat="stone", deep=0.5):
    """Frame of rough blocks along a path of (x, h)."""
    f = face(angle, r)
    for (x0, h0), (x1, h1) in zip(path, path[1:]):
        long = math.hypot(x1 - x0, h1 - h0)
        n = max(1, round(long / 0.42))
        for i in range(n):
            t = (i + 0.5) / n
            box(mat, f(x0 + (x1 - x0) * t, h0 + (h1 - h0) * t), (block, deep, long / n + 0.02), turn=angle, roll=math.atan2(x1 - x0, h1 - h0))


RIM = 4.4
cone("rim", HOME, HOME + 0.55 * UP, 3.28, 3.25)  # pale lower step
ring("foot", 0.80, 2.86, 0.28)  # round upper step
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=2.92, depth=RIM, location=HOME + RIM / 2 * UP)
wall = paint("wall")
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=2.55, depth=RIM, location=HOME + (RIM / 2 + 1.0) * UP)
cut(wall, paint("wall"))
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=2.56, depth=0.1, location=HOME + 1.05 * UP)
paint("straw")
ring("foot", RIM, 2.80, 0.27)

# Dome: two iron shells with a slit between them, from above the window over the top; round smoke hole.
bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=2.68, location=HOME + RIM * UP)
dome = paint("iron")
bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=2.52, location=HOME + RIM * UP)
cut(dome, paint("iron"))
bpy.ops.mesh.primitive_cube_add(size=1, location=HOME + (RIM + 1.5) * UP)
slit = paint("iron")
slit.scale, slit.rotation_euler = (0.85, 7, 3.4), (0, 0, math.radians(WINDOW))
cut(dome, slit)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.85, depth=3, location=HOME + (RIM + 2.5) * UP)
cut(dome, paint("iron"))
bpy.ops.mesh.primitive_cube_add(size=8, location=HOME + (RIM - 4) * UP)
cut(dome, paint("iron"))

for a in CHIMNEYS:  # riveted iron, blue band, round cap with a mouth that looks at the dome
    p = at(a, 3.36, 0)
    cone("iron", p, p + 8.3 * UP, 0.80, 0.80)
    ball("iron", p + 8.3 * UP, 0.80)
    cone("blue", p + 7.1 * UP, p + 7.5 * UP, 0.88, 0.88)
    q = (HOME - p).normalized()
    m = p + 8.35 * UP
    cone("iron", m, m + q * 0.80 + 0.1 * UP, 0.50, 0.50)
    cone("dark", m, m + q * 0.83 + 0.1 * UP, 0.38, 0.38)
    for z in [0.5 + 0.62 * i for i in range(11)] + [7.75]:
        for i in range(10):
            t = 2 * math.pi * i / 10
            ball("bone", p + Vector((math.cos(t) * 0.81, math.sin(t) * 0.81, z)), 0.055)

# Window: wide and low, flat sill, arch in the wall; open, shavings inside.
f = face(WINDOW, 2.86)
hole = [(-1.05, 1.75), (-1.05, 2.45), (-0.55, 2.95), (0.55, 2.95), (1.05, 2.45), (1.05, 1.75)]
box("dark", f(0, 2.05, 0.02), (2.1, 0.12, 0.8), turn=WINDOW)
box("dark", f(0, 2.6, 0.02), (1.5, 0.12, 0.6), turn=WINDOW)
box("straw", f(0, 1.95, 0.06), (2.0, 0.12, 0.45), turn=WINDOW)
arch(WINDOW, 2.80, [(-1.2, 1.65), (-1.2, 2.5), (-0.6, 3.05), (0.6, 3.05), (1.2, 2.5), (1.2, 1.65), (-1.2, 1.65)], 0.34)

# Door, its pale stone frame and the ramp.
f = face(DOOR, 3.05)
box("wall", f(0, 1.35, -0.35), (2.8, 0.8, 2.1), turn=DOOR)
box("wall", f(0, 2.7, -0.35), (1.5, 0.8, 1.2), turn=DOOR)
box("wood", f(0, 1.7, 0.08), (2.5, 0.14, 2.2), turn=DOOR)
box("wood", f(0, 2.95, 0.08), (1.7, 0.14, 0.7), turn=DOOR)
arch(DOOR, 3.05, [(-1.45, 0.3), (-1.45, 2.4), (-0.75, 3.35), (0.75, 3.35), (1.45, 2.4), (1.45, 0.3)], 0.42, deep=0.7)
for x in (-0.33, 0.33):
    ball("bone", f(x, 2.35, 0.22), 0.16)
    box("bone", f(x, 2.13, 0.2), (0.17, 0.12, 0.2), turn=DOOR)
for i in range(5):  # soft worn steps
    h = 1.10 - i * 0.22
    box("ramp", f(0, h / 2, 0.45 + i * 0.34), (2.5, 0.36, h), turn=DOOR)

# Racks of long shafts with dark heads: before the wall, along the ramp, right of the ramp.
for x, y, turn in ((-0.1, -3.85, 0), (1.35, -4.25, -65), (3.75, -1.25, 0)):
    c = HOME + Vector((x, y, 0))
    r = Vector((math.cos(math.radians(turn)), math.sin(math.radians(turn)), 0))
    for z in (0.25, 0.5, 1.7):
        box("wood", c + z * UP, (1.25, 0.10, 0.10), turn)
    for i in range(6):
        p = c + r * (-0.5 + i * 0.2)
        box("wood", p + 1.05 * UP, (0.07, 0.07, 1.9), turn)
        box("iron", p + 2.15 * UP, (0.14, 0.05, 0.40), turn)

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
    shot("guide-game", PITCH, False, (0, 3.0, 0), far, (1536, 864))
    shot("guide-game-back", PITCH, True, (0, -3.0, 0), far, (1536, 864))
if ONLY == ["game"]:
    sys.exit()

for o in dwarves + [ground]:
    o.hide_render = True
box("ground", Vector((0, 0, -5)), (40, 40, 10))  # hides what goes below the ground
bpy.context.object.is_holdout = True
s.render.film_transparent = True
so.rotation_euler = (math.radians(35), 0, 0)
cam.type, cam.ortho_scale = "ORTHO", 12.6
for name, pitch, back in (("view-front", 0, False), ("view-high-front", PITCH, False), ("view-high-back", PITCH, True)):
    so.rotation_euler.z = math.pi if back else 0.0  # light from the side of the camera
    shot(name, pitch, back, (0, 0, 4.2), 60, (1024, 1024))
