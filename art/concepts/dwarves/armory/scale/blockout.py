"""Scale guide of the Dwarf Armory: plain blocks seen by the game camera (T362).

    blender -b --factory-startup -P blockout.py -- <dwarf.glb> <out_dir>

Metres, front -Y, ground at 0. Game camera: pitch 38, horizontal FOV 54, 40 m of
ground across the middle, as in Unreal (T143). Measured on the WBC2 sprite BAAR:
11.4 m across two opposite corner pillars, 12 m high, inside its 6 x 6 cells (12 m)
except for the corners of the weapon racks. Dwarves are 1.40 m.
Writes guide-game.png, guide-game-back.png and, on white, view-front.png,
view-high-front.png and view-high-back.png, joined side by side:
    magick view-front.png view-high-front.png view-high-back.png -background white -alpha remove +append guide-sheet.png
"""
import math
import sys

import bpy
from mathutils import Vector

DWARF, OUT = sys.argv[sys.argv.index("--") + 1:]
PITCH, HFOV, GROUND, HEIGHT = 38, 54, 40.0, 1.40
SPOTS = [(-2.0, -8.0), (0.3, -7.6), (2.6, -8.6), (5.6, -6.6), (7.6, -3.0), (-6.2, -6.4), (-8.0, -1.0), (7.0, 4.6)]
FACES, CORNERS = (0, 90, 180, 270), (45, 135, 225, 315)  # 0 is the front, turning to the right of the picture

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
    "ground": (.13, .15, .07)}.items()}


def paint(mat):
    o = bpy.context.object
    o.data.materials.clear()
    o.data.materials.append(M[mat])
    return o


def at(angle, r, z):
    a = math.radians(angle)
    return Vector((math.sin(a) * r, -math.cos(a) * r, z))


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


def window(angle, r, z, high, wide):
    """Almond opening: a copper frame round a black slot."""
    for mat, w, h, d in (("frame", wide / 2, high / 2, 0.10), ("dark", wide / 4, high / 2 - 0.16, 0.14)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=at(angle, r, z))
        o = paint(mat)
        o.scale = (w, d, h)
        o.rotation_euler = (-0.09, 0, math.radians(angle))


UP = Vector((0, 0, 1))
wall = lambda z: 3.95 - (z - 2.2) * 0.85 / 6.7  # noqa: E731  radius of the wall at height z
cone("foot", Vector(), 2.2 * UP, 4.70, 3.97)
cone("wall", 2.2 * UP, 8.9 * UP, 3.95, 3.10)
cone("rim", 8.72 * UP, 8.95 * UP, 3.22, 3.22)
cone("dark", 8.95 * UP, 9.02 * UP, 3.0, 3.0)
ball("iron", 9.0 * UP, 3.06, 0.92)

for a in CORNERS:  # leaning pillars, each with its iron ball
    p, q = at(a, 4.60, 0), at(a, 4.02, 5.9)
    seam = p.lerp(q, 0.62)
    cone("foot", p, seam, 1.18, 1.05)
    cone("wall", seam, q, 1.03, 0.94)
    cone("rim", q - 0.08 * UP, q + 0.05 * UP, 0.99, 0.99)
    ball("iron", q + 0.05 * UP, 0.93)
    window(a, 5.08, 4.85, 1.0, 0.40)

for a in FACES:  # corbelled turrets over the middle of each side
    p, q = at(a, 3.15, 6.0), at(a, 3.05, 11.0)
    cone("wall", p, p.lerp(q, 0.55), 0.12, 0.74)
    cone("wall", p.lerp(q, 0.55), q, 0.74, 0.76)
    cone("rim", q - 0.06 * UP, q + 0.05 * UP, 0.80, 0.80)
    ball("iron", q + 0.05 * UP, 0.77)
    window(a, 3.82, 10.2, 0.85, 0.36)
    window(a, 3.78, 9.1, 0.85, 0.36)
    for off in (-16, -5.3, 5.3, 16):
        window(a + off, wall(4.9) + 0.02, 4.9, 1.0, 0.36)
    if a:  # half height buttress; the door takes its place at the front
        cone("foot", at(a, 4.42, 0), at(a, 3.80, 2.4), 1.05, 0.62)

LEAN = -0.20  # the door leans back with the wall
base = Vector((0, -4.50, 0.85))
up, out = Vector((0, math.sin(-LEAN), math.cos(LEAN))), Vector((0, -1, 0))
face = lambda x, h, d=0.0: base + Vector((x, 0, 0)) + up * h + out * d  # noqa: E731
box("wall", face(0, 1.2, -0.45), (2.1, 0.9, 2.4), lean=LEAN)
box("wood", face(0, 1.05, 0.02), (1.7, 0.12, 2.1), lean=LEAN)
box("wood", face(0, 2.2, 0.02), (1.2, 0.12, 0.5), lean=LEAN)
path = [(-1.10, 0), (-1.0, 1.85), (-0.55, 2.5), (0.55, 2.5), (1.0, 1.85), (1.10, 0)]
for (x0, h0), (x1, h1) in zip(path, path[1:]):
    n = max(2, round(math.hypot(x1 - x0, h1 - h0) / 0.42))
    for i in range(n):
        t = (i + 0.5) / n
        box("blue", face(x0 + (x1 - x0) * t, h0 + (h1 - h0) * t, 0.08), (0.36, 0.4, math.hypot(x1 - x0, h1 - h0) / n + 0.05),
            lean=LEAN, roll=math.atan2(x1 - x0, h1 - h0))
for x in (-0.28, 0.28):
    ball("bone", face(x, 1.35, 0.16), 0.15)
    box("bone", face(x, 1.12, 0.14), (0.16, 0.12, 0.22), lean=LEAN)
for i in range(4):  # worn pale steps
    box("ramp", Vector((0, -4.72 - i * 0.34, (0.85 - i * 0.21) / 2)), (2.3, 0.40, 0.85 - i * 0.21))

for side in (-1, 1):  # one weapon rack in front of each front pillar
    c = Vector((side * 3.05, -5.0, 0))
    for y in (-0.22, 0.22):
        box("wood", c + Vector((0, y, 0.18)), (1.9, 0.12, 0.14))
    box("wood", c + Vector((0, 0, 1.45)), (1.9, 0.12, 0.14))
    for x in (-0.85, 0.85):
        box("wood", c + Vector((x, 0, 0.75)), (0.12, 0.12, 1.5))
    for i in range(5):
        x = -0.6 + i * 0.3
        box("wood", c + Vector((x, 0, 1.05)), (0.07, 0.07, 1.8))
        box("iron", c + Vector((x, 0, 2.1)), (0.13, 0.04, 0.45))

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
shot("guide-game", PITCH, False, (0, 4.2, 0), far, (1536, 864))
shot("guide-game-back", PITCH, True, (0, -4.2, 0), far, (1536, 864))

for o in dwarves + [ground]:
    o.hide_render = True
box("ground", Vector((0, 0, -5)), (40, 40, 10))  # hides what goes below the ground
bpy.context.object.is_holdout = True
s.render.film_transparent = True
so.rotation_euler = (math.radians(35), 0, 0)
cam.type, cam.ortho_scale = "ORTHO", 16.2
for name, pitch, back in (("view-front", 0, False), ("view-high-front", PITCH, False), ("view-high-back", PITCH, True)):
    so.rotation_euler.z = math.pi if back else 0.0  # light from the side of the camera
    shot(name, pitch, back, (0, 0, 5.0), 60, (1024, 1024))
