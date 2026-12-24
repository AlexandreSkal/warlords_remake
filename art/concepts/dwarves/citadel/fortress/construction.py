"""Construction stages of the new Citadel, level 1, in plain blocks (T293).

    blender -b --factory-startup -P construction.py -- <dwarf.glb> <out_dir> <1|2> <game|back|front|left|right|back-side>

Same plot, radii, heights and cameras as level 1 of levels.py, so a wall never
moves between stages: every wall is cut from the finished one at one height.
Stage 1 is the foundation, stage 2 stands at two thirds.
game, back   site from the game camera, with crane, stock and builders
others       the four sides, parallel, 30 degrees from above, building and its
             scaffolding only ("left" is the building's own left, the quarters)
"""
import math
import sys

import bpy
from mathutils import Vector

DWARF, OUT, STAGE, VIEW = sys.argv[sys.argv.index("--") + 1:]
STAGE = int(STAGE)
SITE = VIEW in ("game", "back")
KY, WY = 2.2, -1.5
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
    "stone": (.30, .28, .25), "rough": (.17, .16, .145), "iron": (.045, .045, .05), "wood": (.30, .18, .08),
    "dark": (.012, .01, .009), "dug": (.07, .05, .035), "mud": (.12, .09, .06), "ground": (.13, .15, .07)}.items()}


def put(mat):
    o = bpy.context.object
    o.data.materials.clear()
    o.data.materials.append(M[mat])
    return o


def cone(mat, x, y, z, r1, r2, h, n=48):
    bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r1, radius2=r2, depth=h, location=(x, y, z + h / 2))
    return put(mat)


bpy.ops.mesh.primitive_cube_add(size=1)
CUBE = bpy.context.object.data.copy()
bpy.data.objects.remove(bpy.context.object)
CUBES = {}  # One shared mesh for each material: hundreds of blocks in a second.


def cube(mat):
    if mat not in CUBES:
        CUBES[mat] = CUBE.copy()
        CUBES[mat].materials.append(M[mat])
    o = bpy.data.objects.new("block", CUBES[mat])
    bpy.context.collection.objects.link(o)
    return o


def box(mat, x, y, z, w, d, h, rot=0.0):
    o = cube(mat)
    o.location, o.scale, o.rotation_euler = (x, y, z + h / 2), (w, d, h), (0, 0, rot)


def beam(mat, a, b, t):
    a, b = Vector(a), Vector(b)
    o = cube(mat)
    o.location, o.scale = (a + b) / 2, (t, t, (b - a).length)
    o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()


def step(i, n, high=.3):
    """The open top climbs in single courses round the wall, once: no battlements."""
    return high * [0, 1, 2, 1][i * 4 // n]


def shell(x, y, foot, foot_h, r1, r2, h, cut, thick=0.75, door=None, joined=False):
    """A round wall open at the top, cut at `cut`; the top edge steps like masonry.

    door: (angle in degrees, half width in degrees), left open.
    joined: stops at the wall of the keep, nothing runs on inside it."""
    n = 40
    for i in range(n):
        a = 2 * math.pi * (i + .5) / n
        if door and abs((math.degrees(a) - door[0] + 180) % 360 - 180) < door[1]:
            continue
        if joined and math.hypot(x + r1 * math.cos(a), y + r1 * math.sin(a) - KY) < 4.3:
            continue
        top = cut + step(i, n, .18)
        for mat, z1, z2, ra, rb in (("rough", 0, min(foot_h, top), *foot), ("stone", foot_h, top, r1, r1 + (r2 - r1) * (top - foot_h) / h)):
            if z2 - z1 < .02:
                continue
            r = (ra + rb) / 2
            w = 2 * r * math.sin(math.pi / n) + .05
            box(mat, x + (r - thick / 2) * math.cos(a), y + (r - thick / 2) * math.sin(a), z1, w, thick, z2 - z1, a + math.pi / 2)


def scaffold(x, y, r, top, arc, levels):
    """Few thick poles and rings of planks, all at the same heights."""
    at = lambda d, z, k=0.0: (x + (r + k) * math.cos(math.radians(d)), y + (r + k) * math.sin(math.radians(d)), z)
    for d in arc:
        beam("wood", at(d, 0), at(d, top), .2)
    for z in levels:
        for a, b in zip(arc, arc[1:]):
            beam("wood", at(a, z, -.25), at(b, z, -.25), .32)
            beam("wood", at(a, z + .75), at(b, z + .75), .1)


def frame(x, y, w, h, rot):
    c, s = math.cos(rot), math.sin(rot)
    for k in (-1, 1):
        beam("wood", (x + k * w / 2 * c, y + k * w / 2 * s, 0), (x + k * w / 2 * c, y + k * w / 2 * s, h), .24)
    beam("wood", (x - w * .6 * c, y - w * .6 * s, h), (x + w * .6 * c, y + w * .6 * s, h), .24)


cut = (lambda low, high: low if STAGE == 1 else high)
# Walls, with the radii of levels.py: keep, door tower, side towers, forge, quarters.
shell(0, KY, (5.7, 4.8), 1.8, 4.7, 3.9, 4.4, cut(1.0, 4.1), 1.0)
shell(0, -2.7, (1.70, 1.52), .8, 1.5, 1.18, 4.2, cut(.8, 3.3), .5, (270, 24), True)
for s, h in ((-1, 5.6), (1, 4.9)):
    shell(s * 5.0, 3.6, (2.42, 2.16), .9, 2.13, 1.67, h - .9, cut(.8, h * .66), .6, joined=True)
shell(-6.6, WY, (2.6, 2.4), .6, 2.35, 2.1, 1.7, cut(.6, 1.5), .5, (290, 20))
shell(6.6, WY, (2.5, 2.3), .6, 2.25, 2.0, 1.5, cut(.6, 1.4), .5, (250, 14))
# Ring wall and gate.
R, GAP, N = 11.3, 17, 40
for i in range(N):
    a = math.radians(-90 + GAP + (360 - 2 * GAP) * (i + .5) / N)
    w = 2 * R * math.sin(math.radians((360 - 2 * GAP) / N / 2)) + .12
    x, y = R * math.cos(a), R * math.sin(a)
    top = cut(.45, 1.25) + step(i, N, .2)
    box("rough", x, y, 0, w, 1.7, min(.8, top), a + math.pi / 2)
    if top > .8:
        box("stone", x, y, .8, w, 1.25, top - .8, a + math.pi / 2)
for s in (-1, 1):
    shell(s * 2.7, -11.0, (1.75, 1.6), .9, 1.55, 1.3, 2.6, cut(.7, 2.3), .55)
if STAGE == 1:
    frame(0, -4.25, 1.4, 2.3, 0)
    if SITE:  # low trestles by the keep and string lines on pegs
        for x in (-3.4, 3.4):
            box("wood", x, KY - 5.6, .8, 2.6, .6, .1, x * .13)
            for k in (-1, 1):
                box("wood", x + k, KY - 5.6 + k * x * .13, 0, .15, .6, .8)
else:
    frame(0, -4.25, 1.4, 2.3, 0)
    for s in (-1, 1):  # centring of the gate arch
        beam("wood", (s * 1.15, -11.9, 0), (s * 1.15, -11.9, 2.1), .22)
    for i in range(6):
        a, b = math.pi * i / 6, math.pi * (i + 1) / 6
        beam("wood", (1.15 * math.cos(a), -11.9, 2.1 + 1.15 * math.sin(a)), (1.15 * math.cos(b), -11.9, 2.1 + 1.15 * math.sin(b)), .22)
    scaffold(0, KY, 5.9, 5.6, range(35, 146, 22), (2.0, 4.0))
    scaffold(0, KY, 5.9, 5.6, (215, 232, 249), (2.0, 4.0))
    scaffold(0, KY, 5.9, 5.6, (291, 308, 325), (2.0, 4.0))
    for s in (-1, 1):  # two ladders at the front, up to the second ring
        for k in (-.3, .3):
            beam("wood", (s * 3.6 + k, -5.0, 0), (s * 3.0 + k, -2.9, 4.6), .12)
        for i in range(1, 9):
            u = i / 9
            beam("wood", (s * (3.6 - .6 * u) - .3, -5.0 + 2.1 * u, 4.6 * u), (s * (3.6 - .6 * u) + .3, -5.0 + 2.1 * u, 4.6 * u), .08)
    scaffold(-5.0, 3.6, 2.85, 5.0, range(105, 256, 30), (2.0, 4.0))
    scaffold(5.0, 3.6, 2.85, 5.0, range(-75, 76, 30), (2.0, 4.0))
cone("mud", 0, 0, -.05, 11.2, 11.2, .07, 64)

if SITE:
    # One treadwheel crane in the yard, on the free right side of the way to the door.
    x, y, h = 3.2, -6.6, 8.2
    for dx, dy in ((-1.1, -1.1), (1.1, -1.1), (1.1, 1.1), (-1.1, 1.1)):
        beam("wood", (x + dx, y + dy, .1), (x, y, .4 * h), .22)
    beam("wood", (x, y, 0), (x, y, h), .4)
    tip = (x - 1.6, y + 3.4, h + 1.0)
    beam("wood", (x + .9, y - 1.8, h - .5), tip, .3)
    beam("dug", tip, (tip[0], tip[1], cut(3.2, 5.6)), .08)
    box("stone", tip[0], tip[1], cut(2.6, 5.0), .9, .7, .6)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.4, minor_radius=.2, location=(x + 1.5, y, 1.6), rotation=(math.pi / 2, 0, 0))
    put("wood")
    # Stock in straight rows: outside the wall at the left of the gate, timber at the right.
    for i in range(4):
        for j in range(cut(2, 1)):
            box("stone", -12.6 + i * 1.5, -11.0 - j * 1.2, 0, 1.1, .8, .8)
    for i in range(2):
        box("wood", -6.0, -13.0 - i * .9, 0, 1.6, .6, .35)
    for i in range(5):
        for j in range(3):
            beam("wood", (7.0, -11.8 - i * .3, .15 + j * .26), (11.0, -11.8 - i * .3, .15 + j * .26), .24)
    if STAGE == 2:  # iron plates and ribs ready for the domes
        for i in range(3):
            box("iron", 12.6 + i * 1.4, -8.0, 0, 1.2, 1.2, .5)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1.4, location=(-14.2, -7.4, .4))
        bpy.context.object.scale.z = .8
        put("iron")
    bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, -.06))
    put("ground")
    cone("mud", 0, 0, -.055, 15.5, 15.5, .03, 64)
    box("mud", 0, -20, -.055, 3.2, 14, .03)
    spots = [(-3.0, -5.2), (1.0, -8.4), (-9.0, -13.4), (6.0, -12.8), (-4.4, -13.4), (6.6, -4.6), (0.4, -14.6), (-7.0, 8.0)]
    if VIEW == "back":
        spots = [(-7.6, 9.9), (6.4, 7.4), (0.6, 13.4), (-3.2, 13.0), (10.5, 11.5)]
    for i, (x, y) in enumerate(spots):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=DWARF)
        new = [o for o in bpy.data.objects if o not in before]
        bpy.context.view_layer.update()
        c = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
        low, high = min(p.z for p in c), max(p.z for p in c)
        k = 1.40 / (high - low)
        root = bpy.data.objects.new(f"dwarf{i}", None)
        bpy.context.collection.objects.link(root)
        for o in new:
            if o.parent is None:
                o.parent = root
        root.scale = (k, k, k)
        root.location = (x, y, -low * k)
        root.rotation_euler.z = i * 1.3

sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy, sun.data.angle = 3.5, .05
bpy.context.collection.objects.link(sun)
s = bpy.context.scene
s.world = bpy.data.worlds.new("w")
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
bpy.context.collection.objects.link(cam)
s.camera = cam
try:
    s.render.engine = "BLENDER_EEVEE"
except TypeError:
    s.render.engine = "BLENDER_EEVEE_NEXT"
s.view_settings.view_transform = "Standard"
if SITE:
    p, turn = math.radians(38), 0 if VIEW == "game" else math.pi
    # A little nearer than levels.py: fits the approved concept (character v005).
    dist, target = 43.0 / 2 / math.tan(math.radians(27)), Vector((0, -1.6, 2.0))
    cam.data.angle = math.radians(54)
    sun.rotation_euler = (math.radians(48), 0, math.radians(-50) + turn)
    s.world.color = (.35, .37, .42)
    s.render.resolution_x, s.render.resolution_y = 1920, 1080
else:
    turn, p = math.radians({"front": 0, "left": 90, "back-side": 180, "right": 270}[VIEW]), math.radians(30)
    dist, target = 60, Vector((0, 0, 10.6 / 2 - .6))
    cam.data.type, cam.data.ortho_scale = "ORTHO", 31.0
    sun.rotation_euler = (math.radians(35), 0, turn - math.radians(35))
    s.world.color = (.6, .6, .62)
    s.render.resolution_x = s.render.resolution_y = 1536
    s.render.film_transparent = True
cam.location = target + dist * Vector((math.sin(turn) * math.cos(p), -math.cos(turn) * math.cos(p), math.sin(p)))
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
s.render.filepath = f"{OUT}/stage-{STAGE}-{VIEW}.png"
bpy.ops.render.render(write_still=True)
