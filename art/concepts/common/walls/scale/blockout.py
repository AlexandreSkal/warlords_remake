"""Scale guide of the walls and the gate: plain blocks seen by the game camera (T570).

    blender -b --factory-startup -P blockout.py -- <dwarf light-set.glb> <out_dir> [name of one picture]

Metres of the match (a building cell is 1 m, T530), front -Y. Measured on the WBC2 sprites Bwg0-2 and
Bwra (about 31 pixels for 2 cells): post 2 x 2 m, section 2 m long and 1.15 m thick, both 2.5 m high;
rampart 2 x 2 cells, sticks up to 2 m. The gate is ours: 4 cells long, opening 2.8 m wide and 2.4 m high.
Writes guide-game.png (open gate, dwarves), guide-game-8m.png (a gate of 8 m, to compare) and
guide-sheet.png (closed gate, on white).
Second round, after the owner's pictures of 2026-12-27: guide-manned.png and guide-manned-sheet.png. The stone wall is 1.5 m
thick with a walkway at 2.1 m and one crossbow for every two sections, a door at the foot of the posts; a post stands on
each side of a gate, so the opening is 3.4 m; the wooden wall is a closed palisade with a gate of its own.
guide-slots.png: a selected line, one field for every two sections (4 m): green is free, red has a shooter.
"""
import math
import random
import sys

import bpy
from mathutils import Vector

DWARF, OUT, *ONLY = sys.argv[sys.argv.index("--") + 1:]
PITCH, HFOV, GROUND, HEIGHT = 38, 54, 24.0, 1.40
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()


def material(name, color):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    n.inputs["Base Color"].default_value = (*color, 1)
    n.inputs["Roughness"].default_value = 0.85
    return m


M = {k: material(k, c) for k, c in {"stone": (.2, .18, .16), "top": (.42, .35, .27), "wood": (.2, .1, .045), "stick": (.25, .13, .06),
                                    "blue": (.03, .11, .4), "fire": (.9, .4, .03), "ground": (.13, .15, .07), "free": (.02, .75, .08), "taken": (.85, .02, .02)}.items()}


CUBES = {}


def paint(mat):
    o = bpy.context.object
    o.data.materials.clear()
    o.data.materials.append(M[mat])
    return o


def box(mat, low, high):
    low, high = Vector(low), Vector(high)
    if mat not in CUBES:  # one mesh for all: an operator for each box is slow
        a = .5
        CUBES[mat] = bpy.data.meshes.new(mat)
        CUBES[mat].from_pydata([(x, y, z) for x in (-a, a) for y in (-a, a) for z in (-a, a)], [],
                               [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
        CUBES[mat].materials.append(M[mat])
    o = bpy.data.objects.new(mat, CUBES[mat])
    bpy.context.collection.objects.link(o)
    o.location, o.scale = (low + high) / 2, high - low


def stick(p, q, r=0.055):
    p, q = Vector(p), Vector(q)
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=r, radius2=r * 0.35, depth=(q - p).length, location=(p + q) / 2)
    paint("stick").rotation_euler = (q - p).to_track_quat("Z", "Y").to_euler()


def block(cx, cy, sx, sy, high=2.0, merlons=(2, 2), sides="xy"):
    """Stone body with the band, a wider top and merlons on the sides named by the axis they look along."""
    hx, hy = sx / 2, sy / 2
    box("stone", (cx - hx, cy - hy, 0), (cx + hx, cy + hy, high - .1))
    box("blue", (cx - hx - .03, cy - hy - .03, .25), (cx + hx + .03, cy + hy + .03, .5))
    box("top", (cx - hx - .06, cy - hy - .06, high - .1), (cx + hx + .06, cy + hy + .06, high + .1))
    for along, n, on in ((0, merlons[0], "y" in sides), (1, merlons[1], "x" in sides)):
        long, other = (sx, hy) if along == 0 else (sy, hx)
        for i in range(n if on else 0):
            t = -long / 2 + long * (i + .5) / n
            for s in (-1, 1):
                u = s * (other - .1)
                x, y = (cx + t, cy + u) if along == 0 else (cx + u, cy + t)
                a, b = (long / n * .3, .14) if along == 0 else (.14, long / n * .3)
                box("top", (x - a, y - b, high), (x + a, y + b, high + .5))


def post(cx, cy):
    block(cx, cy, 2, 2, merlons=(4, 4))
    for x in (-.3, .3):
        for y in (-.3, .3):
            box("fire", (cx + x - .07, cy + y - .07, 2.1), (cx + x + .07, cy + y + .07, 2.35))


def section(cx, cy, along="x"):
    if along == "x":
        block(cx, cy, 2, 1.15, sides="y")
    else:
        block(cx, cy, 1.15, 2, sides="x")


def gate(cx, cy, long=4.0, opened=True):
    half, jamb, d = long / 2, .6, .9
    for s in (-1, 1):
        x = cx + s * (half - jamb / 2)
        block(x, cy, jamb, 2 * d, 3.0, merlons=(1, 2))
    box("stone", (cx - half + jamb, cy - .6, 2.4), (cx + half - jamb, cy + .6, 3.0))
    box("top", (cx - half + jamb, cy - .66, 2.9), (cx + half - jamb, cy + .66, 3.1))
    n = round(long)
    for i in range(n):
        x = cx - half + jamb + (long - 2 * jamb) * (i + .5) / n
        for s in (-1, 1):
            box("top", (x - .2, cy + s * .5 - .13, 3.0), (x + .2, cy + s * .5 + .13, 3.45))
    leaf = half - jamb
    for s in (-1, 1):
        if opened:
            box("wood", (cx + s * leaf - .08, cy + .6, 0), (cx + s * leaf + .08, cy + .6 + leaf, 2.35))
        else:
            box("wood", (min(cx, cx + s * leaf) + .02, cy - .3, 0), (max(cx, cx + s * leaf) - .02, cy - .12, 2.38))


def sticks(cx, cy, seed):
    r = random.Random(seed)
    for i in range(26):
        x, y = cx + r.uniform(-.98, .98), cy + r.uniform(-.4, .4)
        stick((x, y, 0), (x + r.uniform(-.25, .25), y + r.uniform(-.2, .2), r.uniform(1.2, 2.0)))
    for i in range(6):
        x = cx + r.uniform(-.8, .8)
        stick((x, cy - .7, 0), (x + r.uniform(-.5, .5), cy + .1, 1.3))
    for x in (-.6, .1, .7):
        box("blue", (cx + x - .07, cy - .55, .5), (cx + x + .07, cy - .41, .75))


def stick_post(cx, cy, seed):
    """Square end: a ring of upright sticks, tied by two rails."""
    r = random.Random(seed)
    for i in range(44):
        t, side = (i % 11) / 10 * 1.8 - .9, i // 11
        x, y = ((t, -.9), (t, .9), (-.9, t), (.9, t))[side]
        stick((cx + x, cy + y, 0), (cx + x * 1.03, cy + y * 1.03, r.uniform(1.8, 2.2)), .08)
    for z in (.6, 1.4):
        box("wood" if z > 1 else "blue", (cx - 1, cy - 1.02, z), (cx + 1, cy - .96, z + .13))
        for s in (-1, 1):
            box("wood" if z > 1 else "blue", (cx + s - .03, cy - 1, z), (cx + s + .03, cy + 1, z + .13))


def scene(long=4.0, opened=True):
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    side = long / 2
    y = 2.5
    for s in (-1, 1):
        for i in range(2 if long < 6 else 1):
            section(s * (side + 1 + 2 * i), y)
        post(s * (7 if long < 6 else 7), y)
    gate(0, y, long, opened)
    section(7, y + 2, "y")
    section(7, y + 4, "y")
    post(7, y + 6)
    f = -3.5
    stick_post(-7, f, 1)
    for i in range(4):
        sticks(-5 + 2 * i, f, 10 + i)
    stick_post(3, f, 2)


def light():
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 4
    so = bpy.data.objects.new("sun", sun)
    so.rotation_euler = (math.radians(45), 0, math.radians(-50))
    bpy.context.collection.objects.link(so)
    world = bpy.context.scene.world or bpy.data.worlds.new("w")
    bpy.context.scene.world = world
    world.color = (.35, .35, .38)


def dwarves(spots):
    bpy.ops.import_scene.gltf(filepath=DWARF)
    meshes = [o for o in bpy.context.selected_objects if o.type == "MESH"]
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
    low, high = min(p.z for p in pts), max(p.z for p in pts)
    k = HEIGHT / (high - low)
    source = [(o.data, o.matrix_world.copy()) for o in meshes]
    for o in list(bpy.context.selected_objects):
        o.hide_render = True
    for i, (x, y, *up) in enumerate(spots):
        root = bpy.data.objects.new(f"dwarf{i}", None)
        bpy.context.collection.objects.link(root)
        root.scale, root.location = (k, k, k), (x, y, (up[0] if up else 0) - low * k)
        root.rotation_euler.z = 0.6 * math.sin(i * 7)
        for data, matrix in source:
            o = bpy.data.objects.new(f"dwarf{i}", data)
            bpy.context.collection.objects.link(o)
            o.parent, o.matrix_local = root, matrix


def shot(name, size, white=False):
    s = bpy.context.scene
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    bpy.context.collection.objects.link(co)
    s.camera = co
    try:
        s.render.engine = "BLENDER_EEVEE"
    except TypeError:
        s.render.engine = "BLENDER_EEVEE_NEXT"
    s.view_settings.view_transform = "Standard"
    cam.angle = math.radians(HFOV)
    far, p = GROUND / 2 / math.tan(math.radians(HFOV / 2)), math.radians(PITCH)
    target = Vector((0, 1.0, .8))
    co.location = target + Vector((0, -far * math.cos(p), far * math.sin(p)))
    co.rotation_euler = (target - co.location).to_track_quat("-Z", "Y").to_euler()
    s.render.film_transparent = white
    s.render.resolution_x, s.render.resolution_y = size
    s.render.filepath = f"{OUT}/{name}.png"
    bpy.ops.render.render(write_still=True)


def tall_post(cx, cy):
    """Square block, half a metre over the walkway, with a door at its foot."""
    block(cx, cy, 2, 2, 2.7, merlons=(4, 4))
    box("wood", (cx - .35, cy - 1.05, 0), (cx + .35, cy - .9, 1.5))


def walk(cx, cy, along="x"):
    block(cx, cy, *((2, 1.5) if along == "x" else (1.5, 2)), sides="y" if along == "x" else "x")


def leaves(cx, cy, half, opened, high):
    for s in (-1, 1):
        if opened:
            box("wood", (cx + s * half - .08, cy + .5, 0), (cx + s * half + .08, cy + .5 + half, high))
        else:
            box("wood", (min(cx, cx + s * half) + .02, cy - .3, 0), (max(cx, cx + s * half) - .02, cy - .12, high))


def palisade(x0, x1, cy):
    r, n = random.Random(int(x0 * 10)), round((x1 - x0) / .25)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + .5) / n
        stick((x, cy, 0), (x, cy, r.uniform(1.9, 2.15)), .13)
    box("blue", (x0, cy - .17, .45), (x1, cy - .1, .7))
    box("wood", (x0, cy + .1, 1.3), (x1, cy + .22, 1.45))


def log_post(cx, cy):
    box("wood", (cx - .95, cy - .95, 0), (cx + .95, cy + .95, 2.4))
    box("blue", (cx - 1, cy - 1, .45), (cx + 1, cy + 1, .7))
    for t in range(8):
        u = -.9 + 1.8 * t / 7
        for x, y in ((u, -.9), (u, .9), (-.9, u), (.9, u)):
            stick((cx + x, cy + y, 2.2), (cx + x, cy + y, 3.0), .1)


def manned(opened):
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    y, f = 3.0, -4.2
    for s in (-1, 1):  # gate of 4 cells, a post on each side of it, two sections, a post
        tall_post(s * 3, y)
        walk(s * 5, y)
        walk(s * 7, y)
        tall_post(s * 9, y)
        box("stone", (s * 2 - .3 * (s > 0), y - .75, 0), (s * 2 + .3 * (s < 0), y + .75, 2.5))
    box("stone", (-2, y - .75, 2.5), (2, y + .75, 3.0))
    box("top", (-2, y - .82, 3.0), (2, y + .82, 3.2))
    for i in range(4):
        for s in (-1, 1):
            box("top", (-1.7 + i, y + s * .7 - .14, 3.2), (-1.3 + i, y + s * .7 + .14, 3.65))
    leaves(0, y, 1.7, opened, 2.45)
    walk(9, y + 2, "y")
    walk(9, y + 4, "y")
    tall_post(9, y + 6)
    for s in (-1, 1):
        log_post(s * 3, f)
        palisade(*sorted((s * 4, s * 8)), f)
        log_post(s * 9, f)
        box("wood", (s * 2 - .2, f - .2, 0), (s * 2 + .2, f + .2, 2.9))
    box("wood", (-2, f - .25, 2.5), (2, f + .25, 2.9))
    leaves(0, f, 1.8, opened, 2.3)


def slots():
    """One line of eight sections, a corner and four more: six fields, three taken."""
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    y = -1.0
    tall_post(-9, y)
    tall_post(9, y)
    for i in range(8):
        walk(-7 + 2 * i, y)
    for i in range(4):
        walk(9, y + 2 + 2 * i, "y")
    tall_post(9, y + 10)
    for i, mat in enumerate(("taken", "free", "taken", "free")):
        x = -6 + 4 * i
        box(mat, (x - 1.9, y - .52, 2.1), (x + 1.9, y + .52, 2.16))
    for i, mat in enumerate(("taken", "free")):
        box(mat, (8.48, y + 3 + 4 * i - 1.9, 2.1), (9.52, y + 3 + 4 * i + 1.9, 2.16))


WALKERS = [(-.7, -.4), (.5, .3), (-.3, 1.6), (.8, 2.6), (5.6, -2.0), (5.8, -4.6), (-9, -.5), (-4, .2)]
TOP = 2.1
CROWD = [(-6, 3, TOP), (6, 3, TOP), (9, 6, TOP), (-.6, 1.0, 0), (.6, 2.4, 0), (9.3, 1.0, 0), (-.5, -5.8, 0), (.5, -4.0, 0), (10.8, -5.4, 0), (-8, .6, 0)]
MANNED = [(-6, -1, TOP), (2, -1, TOP), (9, 2, TOP), (-9.6, -3.4, 0), (-7.8, -4.4, 0)]
for name, build, opened, people in (("guide-slots", slots, True, MANNED), ("guide-game", lambda: scene(4, True), True, WALKERS), ("guide-game-8m", lambda: scene(8, True), True, WALKERS),
                                    ("guide-sheet", lambda: scene(4, False), False, []), ("guide-manned", lambda: manned(True), True, CROWD),
                                    ("guide-manned-sheet", lambda: manned(False), False, [])):
    if ONLY and name not in ONLY:
        continue
    GROUND = 31.0 if "manned" in name or name == "guide-slots" else 24.0
    build()
    light()
    if opened:
        dwarves(people)
        bpy.ops.mesh.primitive_plane_add(size=300)
        paint("ground")
    shot(name, (1536, 864), white=not opened)
