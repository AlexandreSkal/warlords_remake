"""Scale guide of the Dwarf Foundry: plain blocks seen by the game camera (T415).

    blender -b --factory-startup -P blockout.py -- <dwarf.glb> <out_dir>

Metres, front -Y, ground at 0. Game camera: pitch 38, horizontal FOV 54, 40 m of
ground across the middle, as in Unreal (T143). Measured on the WBC2 sprite BPFO, with
the building turned as WBC2 shows it: no single wall is its front, and turned so it fits
its 7 x 6 cells (14 x 12 m). About 14 m wide, 8.2 m high. Dwarves are 1.40 m.
Writes guide-game.png, guide-game-back.png and, on white, view-front.png,
view-high-front.png and view-high-back.png, joined side by side:
    magick view-front.png view-high-front.png view-high-back.png -background white -alpha remove +append guide-sheet.png
"""
import math
import sys

import bpy
from mathutils import Matrix, Vector

DWARF, OUT = sys.argv[sys.argv.index("--") + 1:]
PITCH, HFOV, GROUND, HEIGHT = 38, 54, 40.0, 1.40
SPOTS = [(-3.2, -6.4), (-0.6, -7.6), (2.6, -6.2), (4.6, -3.4), (6.6, -0.6), (-6.4, -4.6), (-9.0, -0.6), (9.4, 2.4)]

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
    "rock": (.42, .38, .35), "rust": (.25, .10, .04), "ground": (.13, .15, .07)}.items()}


def paint(mat):
    o = bpy.context.object
    o.data.materials.clear()
    o.data.materials.append(M[mat])
    return o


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
S = Vector((0, -0.6, 0))  # keeps everything on the 7 x 6 cells
U, V = Vector((0.8, -0.6, 0)), Vector((0.6, 0.8, 0))  # wheel, grate and saw stand on these two lines, as in WBC2
TURN = math.degrees(math.atan2(V.y, V.x))  # a box turned so has its long side (x) along V


def ring(mat, p, r, thick, axis=UP):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=thick, major_segments=96, minor_segments=20, location=p)
    paint(mat).rotation_euler = axis.to_track_quat("Z", "Y").to_euler()


def beam(mat, p, q, wide, high):
    """Squared timber from p to q."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(p + q) / 2)
    o = paint(mat)
    o.scale = (wide, high, (q - p).length)
    o.rotation_euler = (q - p).to_track_quat("Z", "Y").to_euler()


# furnace: clay drum, two pale rims, iron dome with the ring of the team colour
D = Vector((-3.47, 1.0, 0)) + S
cone("wall", D, D + 4.0 * UP, 3.15, 3.10)
ring("rim", D + 0.38 * UP, 3.12, 0.38)
ring("rim", D + 4.0 * UP, 3.08, 0.33)
ball("iron", D + 4.1 * UP, 2.98, 4.1 / 2.98)
on = lambda r: 4.1 + 4.1 * math.sqrt(1 - (r / 2.98) ** 2)  # noqa: E731  height of the dome at distance r
for i in range(24):
    r0, r1 = 1.38 + i * 0.02, 1.40 + i * 0.02
    cone("blue", D + (on(r1) + 0.03) * UP, D + (on(r0) + 0.04) * UP, r1, r0)
for r, n in ((1.25, 14), (2.02, 20)):
    for i in range(n):
        a = math.tau * i / n
        ball("bone", D + Vector((r * math.cos(a), r * math.sin(a), on(r) + 0.02)), 0.075)

# rock: one crag behind and to the right of the drum, its foot running out under the wheel
for x, y, r, h in ((0.7, 3.6, 2.3, 7.3), (2.1, 2.7, 1.9, 5.9), (1.0, 0.9, 1.6, 4.3), (0.5, -1.6, 1.25, 1.9), (0.1, -2.9, 0.9, 1.0)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=Vector((x, y, 0)) + S)
    paint("rock").scale.z = h / r

# wheel on its table
F = Vector((0.55, -2.65, 0)) + S  # middle of the front edge of the table
C = F - 0.75 * U + 5.2 * UP
for side in (0.0, -1.5):
    beam("wood", F - 3.2 * V + side * U + 2.5 * UP, F + 3.2 * V + side * U + 2.5 * UP, 0.28, 0.45)
for t in (-2.0, 2.0):
    box("wood", F + t * V - 0.75 * U + 2.45 * UP, (2.4, 1.3, 0.12), TURN)
for t, w in ((-3.0, 0.62), (0.1, 0.34), (3.0, 0.62)):
    beam("wood", F + t * V * 1.06 + 0.1 * U, F + t * V * 0.95 + 2.4 * UP, w, w)
cone("iron", C - 3.0 * U, C + 0.55 * U, 0.85, 0.85)
cone("dark", C + 0.5 * U, C + 0.60 * U, 0.5, 0.5)
ring("iron", C + 0.62 * U, 1.5, 0.11, U)
for i in range(12):
    a = math.tau * (i + 0.5) / 12
    d = V * math.cos(a) + UP * math.sin(a)
    bpy.ops.mesh.primitive_cube_add(size=1, location=C + d * 2.05)
    o = paint("wood")
    o.scale = (1.0, 0.12, 2.1)
    x, z = U, d
    y = z.cross(x)
    o.rotation_euler = Matrix((x, y, z)).transposed().to_euler()

# barred mouth of the forge tunnel
G = Vector((3.75, 1.55, 0)) + S
for i in range(9):
    a = math.pi * i / 8
    box("bone", G + V * 1.2 * math.cos(a) + UP * (1.5 + 1.2 * math.sin(a)), (0.45, 0.6, 0.45), TURN, 0, 0)
for t in (-1.2, 1.2):
    box("bone", G + V * t + 0.7 * UP, (0.45, 0.6, 1.4), TURN)
box("dark", G - 0.25 * U + 1.3 * UP, (2.2, 0.2, 2.5), TURN)
for i in range(5):
    t = -0.88 + i * 0.44
    beam("iron", G + V * t, G + V * t + (1.45 + 1.15 * math.sqrt(1 - (t / 1.2) ** 2)) * UP, 0.13, 0.13)
for z in (0.4, 0.9, 1.4, 1.9, 2.35):
    w = 1.1 if z < 1.6 else 0.85 if z < 2.2 else 0.5
    beam("iron", G - V * w + z * UP, G + V * w + z * UP, 0.13, 0.13)

# saw on its trestle
E = Vector((5.95, 4.35, 0)) + S  # middle between the two front legs
for t in (-0.42, 0.42):
    q = E + V * t
    beam("wood", q - 3.9 * U + 4.1 * UP, q + 0.35 * U + 4.1 * UP, 0.42, 0.5)
    for back in (0.0, -3.4):
        lean = 0.35 if back == 0 else -0.25
        beam("wood", q + (back + lean) * U + V * t * 0.4, q + back * U + 3.9 * UP, 0.5, 0.5)
beam("wood", E - V * 0.7 + 4.25 * UP, E + V * 0.7 + 4.25 * UP, 0.4, 0.45)
B = E - 2.35 * U + 4.35 * UP
cone("iron", B - 0.06 * V, B + 0.06 * V, 1.95, 1.95)
for i in range(20):  # teeth
    a = math.tau * i / 20
    d = U * math.cos(a) + UP * math.sin(a)
    cone("iron", B + d * 1.85, B + d * 2.45, 0.28, 0.0)
cone("rust", B - 1.9 * V, B - 0.05 * V, 0.35, 0.35)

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
so.rotation_euler = (math.radians(45), 0, math.radians(35))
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
cam.type, cam.ortho_scale = "ORTHO", 17.0
for name, pitch, back in (("view-front", 0, False), ("view-high-front", PITCH, False), ("view-high-back", PITCH, True)):
    so.rotation_euler.z = math.pi if back else 0.0  # light from the side of the camera
    shot(name, pitch, back, (0, 0, 3.6), 60, (1024, 1024))
