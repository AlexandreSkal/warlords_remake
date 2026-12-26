"""Scale guide of the Dwarf Eyrie, level 1: plain blocks seen by the game camera (T427).

    blender -b --factory-startup -P blockout.py -- <dwarf.glb> <out_dir> [game|views]

Metres, front -Y, ground at 0. Game camera: pitch 38, horizontal FOV 54, 40 m of ground across the
middle, as in Unreal (T143). Measured on the WBC2 sprite BAE0, at the scale of the Armory (14.8
pixels a metre): crag 5.4 m wide, nest 5.2 m across, eggs 7.3 m high, four stones up to 1.75 m. It keeps the
pose of the sprite. The stones stand in the outer cells of the 5 x 3 plot (10 x 6 m) of the balance.
Dwarves are 1.40 m, the Eagle 2.6 m from tip to tip. Writes guide-game.png, guide-game-back.png and, on
white, view-front.png, view-high-front.png and view-high-back.png, joined side by side:
    magick view-front.png view-high-front.png view-high-back.png -background white -alpha remove +append +repage guide-sheet.png
"""
import math
import sys

import bpy
from mathutils import Vector, noise

DWARF, OUT, *ONLY = sys.argv[sys.argv.index("--") + 1:]  # ONLY: one group of pictures, to run both at once
PITCH, HFOV, GROUND, HEIGHT = 38, 54, 40.0, 1.40
SPOTS = [(-3.0, -6.0), (0.3, -6.0), (3.4, -6.6), (6.4, -4.0), (7.0, 0.0), (-6.2, -3.6), (5.4, 4.2)]
HOME = Vector((0, 0.6, 0))  # the axis of the rock in the plot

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
    "rock": (.13, .10, .075), "boulder": (.19, .15, .11), "straw": (.75, .42, .14), "root": (.32, .15, .04), "egg": (.85, .87, .88),
    "stone": (.12, .09, .07), "blue": (.03, .11, .4), "feather": (.12, .06, .03), "white": (.8, .8, .75), "ground": (.13, .15, .07)}.items()}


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


def ring(mat, z, r, thick, high=1.0):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=thick, major_segments=96, minor_segments=16, location=HOME + z * UP)
    paint(mat).scale.z = high


def strands(mat, lines, thick):
    """Many thin round strands in one object: one operator for each would take minutes."""
    c = bpy.data.curves.new("strands", "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution = "3D", thick, 1
    for points in lines:
        line = c.splines.new("POLY")
        line.points.add(len(points) - 1)
        for k, p in enumerate(points):
            line.points[k].co = (*p, 1)
    c.materials.append(M[mat])
    bpy.context.collection.objects.link(bpy.data.objects.new("strands", c))


def lump(mat, p, size, turn=0.0, lean=0.0, roll=0.0, seed=0, square=0.45):
    """Rough block of rock: a cube, half rounded, with a crumpled surface."""
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = paint(mat)
    m = o.modifiers.new("fine", "SUBSURF")
    m.subdivision_type, m.levels, m.render_levels = "SIMPLE", 4, 4
    m = o.modifiers.new("round", "CAST")
    m.factor, m.radius, m.use_radius_as_size = 1 - square, 0.62, False
    for a in (o.modifiers["fine"].name, o.modifiers["round"].name):
        bpy.ops.object.modifier_apply(modifier=a)
    for v in o.data.vertices:
        q = v.co * 2.6 + Vector((seed * 3.7, seed * 1.3, seed))
        v.co += v.co.normalized() * (noise.noise(q) * 0.13 + noise.noise(q * 2.7) * 0.05)
    o.scale = size
    o.rotation_euler = (math.radians(lean), math.radians(roll), math.radians(turn))
    o.location = HOME + Vector(p)


# The crag: tilted slabs one on another, wide shoulders on the left, a narrower neck right of the middle.
for i, (p, size, turn, lean, roll) in enumerate((
        ((-0.1, 0.0, 0.7), (5.0, 4.4, 2.4), 8, 0, 3), ((0.3, -0.2, 1.7), (5.2, 4.5, 1.7), -12, 5, 8),
        ((1.0, 0.2, 2.2), (3.6, 3.8, 2.0), 25, 0, 4), ((-0.4, 0.1, 2.8), (4.9, 4.0, 1.6), 5, 4, 10),
        ((0.6, -0.1, 3.4), (3.7, 3.5, 1.2), -15, -4, -8), ((-0.9, 0.3, 3.3), (3.4, 3.0, 1.2), 10, 0, 5),
        ((0.45, 0.0, 4.2), (3.0, 2.8, 1.3), 20, 4, -6), ((0.4, 0.1, 5.1), (2.7, 2.6, 1.8), 0, 0, 3),
        ((1.75, 0.5, 4.5), (0.7, 1.2, 1.9), 15, 0, 5))):
    lump("rock", p, size, turn, lean, roll, i)
for i, (p, size, turn, roll) in enumerate((  # fallen boulders, left to right
        ((-2.75, -0.7, 0.65), (1.0, 1.0, 1.7), 20, 8), ((-1.8, -1.7, 0.5), (1.1, 1.0, 1.3), 40, -10),
        ((-0.7, -2.2, 0.5), (1.7, 1.2, 1.3), -8, 14), ((1.7, -2.0, 0.3), (1.8, 1.1, 0.8), 15, -12))):
    lump("boulder", p, size, turn, 0, roll, 20 + i, 0.75)

# Nest: thick straw ring, hanging over to the left; six eggs on end in its bowl.
NEST = HOME + Vector((-0.37, 0, 6.2))
bpy.ops.mesh.primitive_torus_add(major_radius=1.80, minor_radius=0.80, major_segments=96, minor_segments=24, location=NEST)
paint("straw").scale.z = 0.95
straws = []  # strands over the ring, from the hole outwards and down
for i in range(64):
    a = 2 * math.pi * i / 64
    straws.append([NEST + Vector((math.cos(a) * (1.8 + 0.8 * math.cos(math.radians(t))), math.sin(a) * (1.8 + 0.8 * math.cos(math.radians(t))),
                          0.76 * math.sin(math.radians(t)))) for t in range(150, -50, -10)])
strands("root", straws, 0.02)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1.6, depth=0.3, location=NEST - 0.35 * UP)
paint("root")
for x, y, z, lean, roll in ((-0.75, 0.35, 0.4, -6, -10), (0.15, 0.75, 0.65, 0, 4), (0.8, 0.2, 0.45, 0, 8), (-0.05, 0.05, 0.55, 0, 0),
                            (-0.55, -0.6, 0.35, 8, -12), (0.4, -0.65, 0.35, 8, 6)):
    ball("egg", NEST + Vector((x, y, z)), 0.44, 1.42)
    bpy.context.object.rotation_euler = (math.radians(lean), math.radians(roll), 0)

# Dry roots hanging in tufts from the cracks: across, height, width, length; laid on the rock from the front.
bpy.context.view_layer.update()
for x, z, wide, long in ((-0.45, 5.15, 0.5, 0.8), (1.35, 5.2, 0.6, 0.9), (0.75, 4.5, 0.55, 1.0), (1.95, 4.4, 0.7, 1.3),
                         (-0.3, 3.6, 0.9, 1.2), (-1.5, 3.4, 0.45, 0.8), (-2.2, 3.2, 0.7, 1.4), (-1.0, 2.6, 0.3, 0.45)):
    hits = [bpy.context.scene.ray_cast(bpy.context.view_layer.depsgraph, HOME + Vector((x, -20, h)), Vector((0, 1, 0)))[1].y for h in (z, z - long / 2, z - long)]
    front = min(h for h in hits if h != 0) - 0.05
    tuft = []
    for k in range(9):
        t = k / 8 - 0.5
        p = Vector((HOME.x + x + t * wide * 0.4, front, z))
        tuft.append([p, p + Vector((t * wide * 0.7, -0.08, -long * (1 - abs(t))))])
    strands("root", tuft, 0.04)

# Four standing stones in a half ring before the crag, each with a band of the team colour.
for i, (x, y, r, high, turn) in enumerate(((-4.45, -0.6, 0.56, 1.35, 0), (-1.85, -3.4, 0.58, 1.75, 45), (2.2, -3.3, 0.54, 1.45, 10), (4.45, 0.0, 0.50, 1.55, 30))):
    p = HOME + Vector((x, y, 0))
    sides = 4 if i == 1 else 8
    for mat, z0, z1, r0, r1 in (("stone", 0, 0.56, r, r * 1.02), ("blue", 0.52, 0.68, r * 1.08, r * 1.02), ("stone", 0.64, 1.0, r * 0.95, 0.06)):
        bpy.ops.mesh.primitive_cone_add(vertices=sides, radius1=r0 * (1.2 if i == 1 else 1), radius2=r1 * (1.2 if i == 1 and z1 < 1 else 1),
                                        depth=(z1 - z0) * high, location=p + (z0 + z1) / 2 * high * UP)
        paint(mat).rotation_euler.z = math.radians(turn)

# The Eagle it trains, 2.6 m from tip to tip, flying past.
bird = []
EAGLE = Vector((-6.2, 1.0, 6.0))
ball("feather", EAGLE, 0.14)
bpy.context.object.scale = (0.13, 0.45, 0.13)
bird.append(bpy.context.object)
ball("white", EAGLE + Vector((0, -0.48, 0.02)), 0.11)
bird.append(bpy.context.object)
box("blue", EAGLE + Vector((0, 0.5, 0)), (0.28, 0.3, 0.04))
bird.append(bpy.context.object)
for side in (-1, 1):
    box("feather", EAGLE + Vector((side * 0.68, -0.05, 0.12)), (1.25, 0.42, 0.04), roll=-side * 0.18)
    bird.append(bpy.context.object)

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

for o in dwarves + bird + [ground]:
    o.hide_render = True
box("ground", Vector((0, 0, -5)), (40, 40, 10))  # hides what goes below the ground
bpy.context.object.is_holdout = True
s.render.film_transparent = True
so.rotation_euler = (math.radians(35), 0, 0)
cam.type, cam.ortho_scale = "ORTHO", 11.4
for name, pitch, back in (("view-front", 0, False), ("view-high-front", PITCH, False), ("view-high-back", PITCH, True)):
    so.rotation_euler.z = math.pi if back else 0.0  # light from the side of the camera
    shot(name, pitch, back, (0, -0.6, 3.7), 60, (1024, 1024))
