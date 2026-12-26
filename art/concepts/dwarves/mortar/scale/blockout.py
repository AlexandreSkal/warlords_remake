"""Scale guide of the Dwarf Mortar: plain blocks seen by the game camera (T465).

    blender -b --factory-startup -P blockout.py -- <dwarf.glb> <out_dir> [modern]

Metres, ground at 0. The camera looks along +Y; the machine lies 45 degrees to it as in the WBC2
sprite BWMO: the mouth end points to the lower left, the furnace to the upper right. u runs from the
front ends of the beams to the back, v from the middle to the near beam. Scale of the Armory sprite
(14.8 pixels a metre, seen 44 degrees from above); it has to stay in the 4 x 3 cells (8 x 6 m).
Game camera: pitch 38, horizontal FOV 54, 40 m of ground across the middle (T143). Dwarves are 2.24 m,
the size they have beside buildings in the match (T420). `modern` leans the barrel 14 degrees to the
front and puts three bombs on a sleeper, for option C. Writes guide-game.png, guide-game-back.png,
check-sprite.png (44 degrees, to lay beside the sprite) and three views on white:
    magick view-front.png view-high-front.png view-high-back.png -background white -alpha remove +append +repage guide-sheet.png
"""
import math
import sys

import bpy
from mathutils import Matrix, Vector

DWARF, OUT, *REST = sys.argv[sys.argv.index("--") + 1:]
MODERN = REST == ["modern"]
PITCH, HFOV, GROUND, HEIGHT = 38, 54, 40.0, 2.24
SPOTS = [(-4.6, -3.4), (-1.6, -5.0), (1.8, -4.6), (4.6, -2.2), (-5.6, 0.6), (6.2, 1.8), (-7.6, -1.6), (3.6, -6.6)]
H = math.sqrt(0.5)
BACK, NEAR, UP = Vector((H, H, 0)), Vector((H, -H, 0)), Vector((0, 0, 1))
ORIGIN = Vector((-1.8, -1.75, 0))  # middle between the front ends of the beams
K, AXLE, TEETH = 1.65, 2.3, 10  # u of the barrel, height of its axle, points of each zigzag
LEAN = Matrix.Rotation(math.radians(14 if MODERN else 0), 4, NEAR)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()


def material(name, color):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    n.inputs["Base Color"].default_value = (*color, 1)
    n.inputs["Roughness"].default_value = 0.8
    return m


M = {k: material(k, c) for k, c in {
    "iron": (.10, .10, .11), "dark": (.008, .008, .008), "lip": (.05, .05, .055), "brass": (.62, .42, .08), "blue": (.03, .11, .4),
    "wood": (.50, .24, .07), "box": (.16, .05, .03), "grid": (.14, .15, .17), "ember": (.9, .33, .03), "copper": (.7, .30, .10),
    "rivet": (.75, .75, .75), "spike": (.62, .58, .5), "ground": (.13, .15, .07)}.items()}


def at(u, v, z=0.0):
    return ORIGIN + BACK * u + NEAR * v + UP * z


def barrel(p):
    """Move a point that belongs to the barrel when it leans."""
    c = at(K, 0, AXLE)
    return c + LEAN @ (p - c)


def paint(mat):
    o = bpy.context.object
    o.data.materials.clear()
    o.data.materials.append(M[mat])
    return o


def post(mat, p, q, r0, r1=None, sides=32):
    bpy.ops.mesh.primitive_cone_add(vertices=sides, radius1=r0, radius2=r0 if r1 is None else r1, depth=(q - p).length, location=(p + q) / 2)
    paint(mat).rotation_euler = (q - p).to_track_quat("Z", "Y").to_euler()


def ball(mat, p, r):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=r, location=p)
    paint(mat)


def mesh(mat, points, faces, smooth=False):
    m = bpy.data.meshes.new(mat)
    m.from_pydata([tuple(p) for p in points], [], faces)
    if smooth:
        m.shade_smooth()
    m.materials.append(M[mat])
    bpy.context.collection.objects.link(bpy.data.objects.new(mat, m))


def slab(mat, side, u0, u1, v0, v1):
    """Block from u0 to u1 whose ends are (z0, z1) each; v measured to the outside on both sides."""
    p = [at(u, side * v, z) for u, zs in (u0, u1) for v in (v0, v1) for z in zs]
    mesh(mat, p, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])


PROFILE = [(0.0, .45), (.6, .5), (1.0, .85), (1.42, 1.3), (1.64, 1.7), (1.71, 2.15), (1.70, 2.65), (1.60, 3.2), (1.43, 3.75), (1.22, 4.3), (1.02, 4.8), (.98, 5.0)]


def radius(z):
    for (r0, z0), (r1, z1) in zip(PROFILE, PROFILE[1:]):
        if z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return PROFILE[-1][0]


def skin(mat, low, high, grow, n=240, rows=14):
    """Band of the barrel between two heights that may change with the angle."""
    pts = []
    for j in range(rows + 1):
        for i in range(n):
            t = 2 * math.pi * i / n
            z = low(t) + (high(t) - low(t)) * j / rows
            r = radius(z) + grow
            pts.append(barrel(at(K, 0, z) + Vector((r * math.cos(t), r * math.sin(t), 0))))
    mesh(mat, pts, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(rows) for i in range(n)], True)


def zigzag(top, deep):
    return lambda t: top - deep * (1 - abs(((t * TEETH / (2 * math.pi)) % 1) * 2 - 1))


def flat(z):
    return lambda t: z


def ring(mat, z, r, thick):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=thick, major_segments=64, minor_segments=12, location=barrel(at(K, 0, z)), rotation=LEAN.to_euler())
    paint(mat)


skin("dark", flat(.46), flat(1.7), 0)  # bowl under the hoop
skin("iron", flat(1.7), flat(5.0), 0)
skin("brass", zigzag(4.15, .42), flat(5.0), .025)
skin("blue", zigzag(3.5, .48), zigzag(4.15, .42), .045)
ring("brass", 1.7, 1.66, .06)
for i in range(24):  # two rows of pale rivets, over and under the hoop
    t = 2 * math.pi * i / 24
    for z in (1.56, 1.84):
        ball("rivet", barrel(at(K, 0, z) + 1.68 * Vector((math.cos(t), math.sin(t), 0))), .055)
ring("lip", 5.1, .99, .18)
post("dark", barrel(at(K, 0, 5.08)), barrel(at(K, 0, 5.10)), .88)
for i in range(12):
    t = 2 * math.pi * (i + .5) / 12
    d = Vector((math.cos(t), math.sin(t), 0))
    post("spike", barrel(at(K, 0, 5.1) + d * 1.15), barrel(at(K, 0, 5.13) + d * 1.72), .10, .01, 12)

for s in (-1, 1):
    post("iron", at(K, s * 1.3, AXLE), at(K, s * 2.0, AXLE), .56)  # trunnion with its flat round cap
    post("lip", at(K, s * 1.98, AXLE), at(K, s * 2.08, AXLE), .60)
    post("iron", at(K, s * 2.06, AXLE), at(K, s * 2.15, AXLE), .36)
    slab("iron", s, (K - .62, (.95, 2.2)), (K + .62, (1.05, 2.2)), 1.28, 1.84)  # bracket
    slab("wood", s, (0, (0, .92)), (.42, (0, .92)), 1.06, 1.84)  # end block
    slab("wood", s, (.42, (0, .55)), (.85, (0, .55)), 1.12, 1.78)  # notch
    slab("wood", s, (.85, (0, 1.05)), (2.6, (0, 1.12)), 1.06, 1.84)
    slab("wood", s, (2.6, (0, 1.12)), (5.3, (.08, .98)), 1.06, 1.84)
    post("lip", at(1.35, s * 1.8, .48), at(1.35, s * 2.08, .48), .40)
    ball("copper", at(2.62, s * 1.5, 1.16), .13)

# Furnace: case with a lower sloping shoulder at the back, plate with glowing holes, knobs, three hoses a side.
B0, B1, W, TOP = 3.25, 5.0, .78, 2.4
slab("box", 1, (B0, (.35, TOP)), (B1, (.35, TOP)), -W, W)
slab("box", 1, (B1, (.35, TOP - .55)), (B1 + .35, (.35, 1.2)), -W, W)
slab("grid", 1, (B0 + .1, (TOP, TOP + .07)), (B1 - .5, (TOP, TOP + .07)), -.52, .52)
for i in range(5):
    for v in (-.36, -.12, .12, .36):
        ball("ember", at(B0 + .26 + i * .23, v, TOP + .07), .07)
ball("copper", at(B1 - .24, .42, TOP + .08), .21)
ball("copper", at(B1 - .24, -.42, TOP + .08), .21)
for s in (-1, 1):
    for i in range(3):
        u = B0 + .32 + i * .53
        ball("copper", at(u, s * (W - .02), TOP - .12), .19)
        line = [(W, TOP - .14), (W + .22, TOP - .22), (W + .30, TOP - .55), (W + .28, 1.4), (W + .14, .6)]
        for (v0, z0), (v1, z1) in zip(line, line[1:]):
            post("lip", at(u, s * v0, z0), at(u, s * v1, z1), .17)
            ball("lip", at(u, s * v1, z1), .17)

if MODERN:
    slab("wood", 1, (.12, (0, .42)), (.72, (0, .42)), -1.06, 1.06)
    for v in (-.7, 0, .7):
        ball("lip", at(.42, v, .74), .34)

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
shot("guide-game", PITCH, False, (0, 0.5, 0), far, (1536, 864))
shot("guide-game-back", PITCH, True, (0, 0.5, 0), far, (1536, 864))

for o in dwarves + [ground]:
    o.hide_render = True
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -5))  # hides what goes below the ground
bpy.context.object.scale = (60, 60, 10)
bpy.context.object.is_holdout = True
s.render.film_transparent = True
so.rotation_euler = (math.radians(35), 0, 0)
cam.type, cam.ortho_scale = "ORTHO", 8.6
for name, pitch, back in (("view-front", 0, False), ("view-high-front", PITCH, False), ("view-high-back", PITCH, True), ("check-sprite", 44, False)):
    so.rotation_euler.z = math.pi if back else 0.0  # light from the side of the camera
    shot(name, pitch, back, (0, 0, 2.7 if pitch == 0 else 2.0), 60, (1024, 1024))
