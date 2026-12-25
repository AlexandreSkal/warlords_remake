"""Scale guide of the clay Dwarf Citadel, level 1: plain blocks seen by the game camera (T373).

    blender -b --factory-startup -P blockout.py -- <dwarf.glb> <out_dir>

Metres, front -Y, ground at 0, the middle of the 8 x 8 cells (16 m) at the origin. Game camera:
pitch 38, horizontal FOV 54, 40 m of ground across the middle, as in Unreal (T143). Measured on
the WBC2 sprite BKD0 (drawn from about 43 degrees, 13.7 pixels to the metre): 15.9 m across the
two wings, 7.6 m high. Dwarves are 1.40 m. Writes guide-game.png, guide-game-back.png,
guide-level-5.png (the five levels must fit the same plot) and, on white, view-front.png,
view-high-front.png and view-high-back.png, joined side by side:
    magick view-front.png view-high-front.png view-high-back.png -background white -alpha remove +append guide-sheet.png
"""
import math
import sys

import bpy
from mathutils import Vector

DWARF, OUT = sys.argv[sys.argv.index("--") + 1:]
PITCH, HFOV, GROUND, HEIGHT = 38, 54, 40.0, 1.40
SPOTS = [(-2.9, -9.0), (0.2, -8.7), (3.1, -9.4), (9.2, -5.6), (9.6, 0.5), (-3.0, -5.6), (-9.8, -2.0), (3.0, -5.9)]
UP = Vector((0, 0, 1))
MAIN = Vector((0, 2.0, 0))  # centre of the main body on the plot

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
    "wall": (.30, .18, .09), "foot": (.42, .26, .13), "rim": (.80, .58, .28), "brick": (.33, .08, .05), "straw": (.55, .38, .16), "iron": (.07, .07, .08), "blue": (.03, .11, .4),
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


def tower(p, r0, r1, high, dome, tall=1.0, foot=True):
    """Tapering round body with a pale rim and a bare iron ball."""
    cone("wall", p, p + high * UP, r0, r1)
    if foot:
        cone("brick", p, p + 0.18 * UP, r0 + 0.08, r0 + 0.06)
    if dome:
        cone("rim", p + (high - 0.08) * UP, p + (high + 0.04) * UP, r1 + 0.05, r1 + 0.05)
        ball("iron", p + high * UP, dome, tall)


def lancet(mat, p, turn, wide, high, thick, lean=0.0):
    """Pointed arch, flat at the bottom."""
    n = 16
    half = [(wide / 2 * (1 - (i / n) ** 2.2), high * i / n) for i in range(n + 1)]
    ring = [(-x, z) for x, z in half] + [(x, z) for x, z in reversed(half[:-1])]
    verts = [(x, y, z) for y in (-thick, thick) for x, z in ring]
    k = len(ring)
    data = bpy.data.meshes.new("lancet")
    data.from_pydata(verts, [], [tuple(range(k)), tuple(range(k, 2 * k))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)])
    o = bpy.data.objects.new("lancet", data)
    bpy.context.collection.objects.link(o)
    data.materials.append(M[mat])
    o.location, o.rotation_euler = p, (-lean, 0, math.radians(turn))


def opening(centre, angle, r, z, wide, high, lean, frame=True):
    if frame:
        lancet("rim", centre + at(angle, r, z), angle, wide, high, 0.12, lean)
    lancet("dark", centre + at(angle, r, z + (0.02 if frame else 0)), angle, wide - (0.34 if frame else 0), high - (0.32 if frame else 0), 0.16, lean)


def citadel(level):
    """Level 1, and level 5 only to see that it still fits the plot."""
    cone("brick", MAIN, MAIN + 0.18 * UP, 5.63, 5.61)
    cone("wall", MAIN, MAIN + 6.8 * UP, 5.55, 3.65)
    cone("blue", MAIN + 6.55 * UP, MAIN + 7.05 * UP, 3.75, 3.70)
    cone("straw", MAIN + 7.0 * UP, MAIN + 7.06 * UP, 3.2, 3.2)
    if level == 1:
        cone("foot", MAIN + 7.0 * UP, MAIN + 7.3 * UP, 1.8, 1.8)
        ball("iron", MAIN + 7.2 * UP, 0.75, 0.8)
    for s in (-1, 1):
        wing = MAIN + Vector((s * 5.18, 0.55, 0))
        tower(wing, 2.72, 1.56 if level == 1 else 1.95, 3.95 if level == 1 else 6.4, 1.55 if level == 1 else 1.95, 0.92)
        for turn in (34, 68):
            r = 2.72 - 1.16 * 2.3 / 3.95
            opening(wing, s * turn, r - 0.02, 2.2, 0.26, 1.35, 0.28, False)
        opening(MAIN, s * 37, 4.88, 2.35, 1.35, 2.5, 0.27)
        if level == 1:
            ring = MAIN + Vector((s * 6.06, -7.3, 0))
            for i in range(6):
                p = ring + at(90 + 60 * i, 1.75, 0)
                box("iron", p + 0.88 * UP, (0.19, 0.19, 1.76), 30)
                ball("iron", p + 1.85 * UP, 0.16)
            bpy.ops.mesh.primitive_torus_add(major_radius=1.75, minor_radius=0.05, location=ring + 1.3 * UP)
            paint("iron")
            cone("wood", ring, ring + 4.85 * UP, 0.055, 0.045)
            box("rim", ring + 4.65 * UP, (1.8, 0.08, 0.08))
            lancet("blue", ring + Vector((0, -0.07, 4.62)), 0, 1.45, -1.9, 0.02)
        else:
            tower(MAIN + Vector((s * 6.2, -7.3, 0)), 1.62, 1.18, 3.3, 1.2)
            tower(MAIN + Vector((s * 6.2, 4.2, 0)), 1.62, 1.18, 4.4, 1.2)
        for y in (-6.75, -7.95, -9.15):
            p = MAIN + Vector((s * 1.44, y, 0))
            cone("wall", p, p + 0.55 * UP, 0.31, 0.31)
            cone("brick", p + 0.55 * UP, p + 0.6 * UP, 0.31, 0.31)
    gate = MAIN + Vector((0, -4.48, 0))
    tower(gate, 1.28, 1.0, 6.0 if level == 1 else 7.6, 1.0, 1.1)
    for x in (-0.36, -0.12, 0.12, 0.36):
        opening(gate, math.degrees(x / 1.08), 1.12, 4.0, 0.13, 1.3, 0.05, False)
    for s in (-1, 1):
        opening(gate, s * 55, 1.20, 2.3, 0.30, 1.4, 0.05, False)
    lancet("rim", gate + Vector((0, -1.0, 0)), 0, 2.2, 3.6, 0.45, 0.06)
    lancet("wood", gate + Vector((0, -1.05, 0)), 0, 1.5, 3.0, 0.45, 0.06)
    ball("rim", gate + Vector((-0.2, -1.52, 1.15)), 0.09)
    if level == 5:
        tower(MAIN + 6.9 * UP, 2.5, 1.75, 3.0, 1.8, foot=False)
        cone("iron", MAIN + 11.5 * UP, MAIN + 13.2 * UP, 0.09, 0.07)
        ball("iron", MAIN + 13.3 * UP, 0.22)


citadel(1)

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
shot("guide-game", PITCH, False, (0, 1.0, 0), far, (1536, 864))
shot("guide-game-back", PITCH, True, (0, -1.0, 0), far, (1536, 864))

for o in dwarves + [ground]:
    o.hide_render = True
box("ground", Vector((0, 0, -5)), (40, 40, 10))  # hides what goes below the ground
bpy.context.object.is_holdout = True
s.render.film_transparent = True
so.rotation_euler = (math.radians(35), 0, 0)
cam.type, cam.ortho_scale = "ORTHO", 18.4
for name, pitch, back in (("view-front", 0, False), ("view-high-front", PITCH, False), ("view-high-back", PITCH, True)):
    so.rotation_euler.z = math.pi if back else 0.0  # light from the side of the camera
    shot(name, pitch, back, (0, 0, 3.4), 60, (1024, 1024))

for o in list(bpy.data.objects):  # only to check that level 5 fits
    if o.type == "MESH" and o not in dwarves and o is not ground:
        bpy.data.objects.remove(o)
for o in dwarves + [ground]:
    o.hide_render = False
citadel(5)
s.render.film_transparent = False
cam.type, cam.angle = "PERSP", math.radians(HFOV)
so.rotation_euler = (math.radians(45), 0, math.radians(-50))
shot("guide-level-5", PITCH, False, (0, 1.0, 0), far, (1536, 864))
