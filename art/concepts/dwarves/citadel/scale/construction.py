"""Construction of the Citadel in plain blocks (T173): guides and a draft film.

    blender -b --factory-startup -P construction.py -- sides|stages|film <dwarf.glb> <out_dir>

sides   the finished building and both stages straight from their four sides,
        orthographic
stages  stage 1 (foundation) and stage 2 (half built) from the game camera,
        front and back
film    PNG frames of the whole construction, 24 fps, for ffmpeg

`progress` goes from 0 (empty ground) to 1 (finished). Stage 1 is what stands
at 0.30 and stage 2 at 0.56 (walls at two thirds): every wall keeps its
footprint and only grows. A treadwheel crane stands at the right of the site
in both stages, stock lies in straight rows and the way to the door is free.
Same metres and camera as blockout.py.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

MODE, DWARF, OUT = sys.argv[-3:]
S = 1.2  # as SCALE in blockout.py
STAGES = {"stage-1": 0.30, "stage-2": 0.56}
SECONDS, FPS = 10, 24
# x, y, radius at the ground, radius at the top, height, dome
BODY = (0, 0, 4.0, 2.8, 5.2, False)
TOWERS = [(-3.9, 0.3, 2.1, 1.15, 3.3, True), (3.9, 0.3, 2.1, 1.15, 3.3, True), (0, -3.5, 1.0, 0.75, 3.9, True)]
WORKERS = [(-6.6, -4.6, 2.4), (6.4, -4.4, 3.9), (-1.9, -7.2, 3.0), (2.4, -7.0, 3.5), (9.6, -3.6, 4.6), (-8.4, -0.8, 1.6)]


def ramp(p, a, b):
    t = min(1, max(0, (p - a) / (b - a)))
    return t * t * (3 - 2 * t)


def material(name, color):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    node = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    node.inputs["Base Color"].default_value = (*color, 1)
    node.inputs["Roughness"].default_value = 0.85
    return m


bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()
M = {k: material(k, c) for k, c in {
    "clay": (.33, .22, .13), "brick": (.2, .06, .04), "iron": (.12, .12, .13), "blue": (.03, .11, .4), "door": (.04, .02, .01),
    "wood": (.3, .19, .09), "dirt": (.12, .08, .05), "ground": (.16, .17, .08)}.items()}
parts = []


def keep(mat, smooth=False):
    o = bpy.context.object
    o.data.materials.append(M[mat])
    if smooth:
        for face in o.data.polygons:
            face.use_smooth = True
    parts.append(o)
    return o


def cone(mat, x, y, r1, r2, z1, z2, vertices=40):
    if z2 - z1 > 0.01:
        bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=r1 * S, radius2=r2 * S, depth=(z2 - z1) * S,
                                        location=(x * S, y * S, (z1 + z2) / 2 * S))
        keep(mat)


def beam(a, b, thick=0.1, mat="wood"):
    a, b = Vector(a) * S, Vector(b) * S
    if (b - a).length < 0.02:
        return
    bpy.ops.mesh.primitive_cube_add(size=1, location=(a + b) / 2)
    o = keep(mat)
    o.scale = (thick, thick, (b - a).length)
    o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()


def scaffold(x, y, r1, r2, height, wall, top, arc):
    """Poles and two rings of planks round a wall, up to `top`."""
    if top < 0.3:
        return
    points = [math.radians(d) for d in arc]
    at = lambda a, z: (x + math.cos(a) * (r1 + (r2 - r1) * z / height + 0.45), y + math.sin(a) * (r1 + (r2 - r1) * z / height + 0.45), z)
    for a in points:
        beam(at(a, 0), at(a, top))
    for z in (1.7, 3.3, 4.8):
        if z < top:
            for a, b in zip(points, points[1:]):
                beam(at(a, z), at(b, z), 0.16)


def crane(p):
    """Medieval crane: braced mast, jib with rope and load, and a treadwheel."""
    up = ramp(p, .08, .18) * (1 - ramp(p, .92, .98))
    if up < .05:
        return
    x, y, h = 8.0, 0.2, 7.0 * up
    for dx, dy in ((-1.1, -1.1), (1.1, -1.1), (1.1, 1.1), (-1.1, 1.1)):
        beam((x + dx, y + dy, .12), (x, y, .45 * h), .2)
    beam((x - 1.3, y, .12), (x + 1.3, y, .12), .26)
    beam((x, y - 1.3, .12), (x, y + 1.3, .12), .26)
    beam((x, y, 0), (x, y, h), .34)
    tip = (x - 3.4 * up, y - .9 * up, h + 1.2 * up)
    beam((x + 1.5 * up, y + .4 * up, h - .55 * up), tip, .26)
    beam((x, y, .6 * h), (x - 1.7 * up, y - .45 * up, h + .55 * up), .18)
    load = max(1.0, 5.2 * ramp(p, .16, .82) + 1.0) * up
    beam(tip, (tip[0], tip[1], load), .06, "dirt")
    bpy.ops.mesh.primitive_cube_add(size=1, location=(tip[0] * S, tip[1] * S, load * S))
    keep("brick").scale = (.9 * S * up, .6 * S * up, .45 * S * up)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.15 * S * up, minor_radius=.16 * S * up,
                                     location=((x + .9) * S, y * S, 1.35 * S * up), rotation=(math.pi / 2, 0, 0))
    keep("wood")


def build(p, stock=True):
    while parts:
        o = parts.pop()
        mesh = o.data
        bpy.data.objects.remove(o)
        bpy.data.meshes.remove(mesh)
    dug, footing, walls = ramp(p, 0, .1), ramp(p, .06, .2), ramp(p, .16, .82)
    for x, y, r1, r2, height, _ in [BODY, *TOWERS]:
        cone("dirt", x, y, (r1 + .5) * dug, (r1 + .4) * dug, 0, 0.05 * dug)
        cone("brick", x, y, r1 + .08, r1 + .02, 0, 0.35 * footing)
        top = height * walls
        cone("clay", x, y, r1, r1 + (r2 - r1) * walls, 0, top)
    x, y, r1, r2, height, _ = BODY
    if walls < 1 and footing > 0.5:  # an open shell, not a solid cone
        cone("dirt", 0, 0, (r1 + (r2 - r1) * walls) * .82, (r1 + (r2 - r1) * walls) * .82, height * walls, height * walls + .03)
    # scaffolding stays a little above the wall and goes away at the end
    up = min(1, ramp(p, .3, .4) * (walls + .22)) * (1 - ramp(p, .88, .96))
    scaffold(*BODY[:5], walls, 5.6 * up, range(200, 341, 20))
    scaffold(*BODY[:5], walls, 5.6 * up, range(40, 141, 20))
    scaffold(*TOWERS[0][:5], walls, 3.6 * up, range(130, 271, 28))
    scaffold(*TOWERS[1][:5], walls, 3.6 * up, range(-90, 51, 28))
    # roof ring, then the iron domes are let down into place
    ring = ramp(p, .8, .86)
    if ring > 0:
        bpy.ops.mesh.primitive_torus_add(major_radius=2.75 * S, minor_radius=.22 * S * ring, location=(0, 0, 5.25 * S))
        keep("blue", True)
    for i, (dx, dy, r, z) in enumerate([(0, 0, .6, 5.2), *[(t[0], t[1], t[3] * 1.03, t[4]) for t in TOWERS]]):
        down = ramp(p, .82 + i * .02, .88 + i * .02)
        if down > 0:
            bpy.ops.mesh.primitive_uv_sphere_add(radius=r * S, location=(dx * S, dy * S, (z + 1.6 * (1 - down)) * S))
            keep("iron", True)
    # the door frame stands before the wall reaches it
    if p > .2:
        h = 2 * ramp(p, .2, .34)
        for side in (-.6, .6):
            beam((side, -4.5, 0), (side, -4.5, h), .18)
        if h > 1.9:
            beam((-.6, -4.5, h), (.6, -4.5, h), .18)
        if p > .84:
            bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -4.45 * S, S))
            keep("door").scale = (1.15 * S, .2 * S, 2 * S)
    if stock:
        crane(p)
    # stock in straight rows beside the work, used up as it grows; the way to the door stays free
    left = (1 - ramp(p, .3, .95)) * dug
    if stock and left > .05:
        for i in range(3):
            for j in range(2):
                bpy.ops.mesh.primitive_cube_add(size=1, location=((-8.2 + i * 1.15) * S, (-5.6 + j * 1.0) * S, .45 * left * S))
                keep("brick").scale = (.9 * S, .7 * S, .9 * left * S)
        for x in (-5.0, -4.0):  # mortar troughs
            bpy.ops.mesh.primitive_cube_add(size=1, location=(x * S, -6.0 * S, .18 * S))
            keep("wood").scale = (.7 * S, 1.3 * S, .36 * S)
        for i in range(5):  # timber rack, all one way
            for j in range(max(1, round(3 * left))):
                beam((4.6, -5.0 - i * .24, .15 + j * .22), (7.4, -5.0 - i * .24, .15 + j * .22), .2)
    up = ramp(p, .94, 1)
    if up > 0:
        for side in (-1, 1):
            beam((side * 3.2, -5.6, 0), (side * 3.2, -5.6, 1.9 * up), .08)
            bpy.ops.mesh.primitive_cube_add(size=1, location=(side * 3.2 * S, -5.66 * S, 1.35 * up * S))
            keep("blue").scale = (.8 * S, .05, 1.0 * up * S)


def dwarves():
    out = []
    for i, (x, y, turn) in enumerate(WORKERS):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=DWARF)
        new = [o for o in bpy.data.objects if o not in before]
        bpy.context.view_layer.update()
        z = [(o.matrix_world @ Vector(c)).z for o in new if o.type == "MESH" for c in o.bound_box]
        k = 1.40 / (max(z) - min(z))
        root = bpy.data.objects.new(f"dwarf{i}", None)
        bpy.context.collection.objects.link(root)
        for o in new:
            if o.parent is None:
                o.parent = root
        root.scale = (k, k, k)
        root.location = (x * S, y * S, -min(z) * k)
        root.rotation_euler.z = turn
        out.append(root)
    return out


sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy = 4
sun.rotation_euler = (math.radians(45), 0, math.radians(-50))
bpy.context.collection.objects.link(sun)
s = bpy.context.scene
s.world = bpy.data.worlds.new("w")
s.world.color = (.35, .35, .38)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
bpy.context.collection.objects.link(cam)
s.camera = cam
s.view_settings.view_transform = "Standard"
try:
    s.render.engine = "BLENDER_EEVEE"
except TypeError:
    s.render.engine = "BLENDER_EEVEE_NEXT"


def render(name):
    s.render.filepath = os.path.join(OUT, name)
    bpy.ops.render.render(write_still=True)


def game_camera(side=-1, ground=40.0, ahead=3.5):
    cam.data.type = "PERSP"
    cam.data.angle = math.radians(54)
    d, p = ground / 2 / math.tan(math.radians(27)), math.radians(38)
    target = Vector((0, ahead * side, 0))
    cam.location = target + Vector((0, side * d * math.cos(p), d * math.sin(p)))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()


def four_sides(name):
    """Front, left, back and right; left is the side at the left of the front view."""
    cam.data.type, cam.data.ortho_scale = "ORTHO", 16.0
    s.world.color = (1, 1, 1)
    s.render.resolution_x, s.render.resolution_y = 1024, 640
    for view, spot in {"front": (0, -60), "left": (-60, 0), "back": (0, 60), "right": (60, 0)}.items():
        cam.location = (*spot, 4.2)
        cam.rotation_euler = (Vector((0, 0, 4.2)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        render(f"{name}-{view}.png")
    s.world.color = (.35, .35, .38)


bpy.ops.mesh.primitive_plane_add(size=300)
floor = bpy.context.object
floor.data.materials.append(M["ground"])
if MODE == "sides":  # the building only: no ground, banners or stock
    floor.hide_render = True
    for name, p in {"finished": .93, **STAGES}.items():
        build(p, stock=False)
        for o in parts:
            o.hide_render = name == "finished" and o.data.materials[0] == M["wood"]
        four_sides("sides-" + name)
elif MODE == "stages":
    team = dwarves()
    for name, p in STAGES.items():
        build(p)
        s.render.resolution_x, s.render.resolution_y = 1536, 864
        for side, end in ((-1, ""), (1, "-back")):
            game_camera(side)
            render(f"guide-{name}{end}.png")
elif MODE == "film":
    team = dwarves()
    s.render.resolution_x, s.render.resolution_y = 1280, 720
    game_camera(ground=34.0, ahead=0.5)
    total = SECONDS * FPS
    # one second more on the finished building; PART=1/4 renders a quarter, to run four at once
    part, of = map(int, os.environ.get("PART", "1/1").split("/"))
    for f in range(part - 1, total + FPS, of):
        build(min(1, f / total))
        for i, o in enumerate(team):
            o.rotation_euler.x = 0.10 * math.sin(f / FPS * math.pi * 2 * 1.2 + i) if f < total else 0
        render(f"frame-{f:04d}.png")
