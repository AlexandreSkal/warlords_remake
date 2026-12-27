"""Scale guide of the Dragon: plain shapes seen by the game camera (T491).

    blender -b --factory-startup -P blockout.py -- <dwarf.glb> <out_dir>

Metres, front -Y. Proportions measured on the WBC2 sprite Aadr.rle, at the scale of the
Eagle (T319, 44 px = 1 m): span 5.6 m, 3.1 m from nose to tail, beside a dwarf of 1.40 m.
Game camera: pitch 38, horizontal FOV 54 (T143), 16 m of ground across the middle. Writes
guide-game.png and guide-sheet.png (front at eye level, front and back from the game
camera, one below the other).
"""
import math
import subprocess
import sys

import bpy
from mathutils import Vector

DWARF, OUT = sys.argv[-2:]
HEIGHT, GROUND, FLIGHT = 1.40, 16.0, 2.6
SPOTS = [(-2.8, 5.0), (3.6, 2.8), (-5.4, 2.4), (4.4, -1.6), (1.6, -3.4), (6.0, .6)]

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
    "red": (.33, .02, .015), "wing": (.16, .02, .015), "yellow": (.8, .55, .12),
    "blue": (.03, .11, .4), "ground": (.13, .15, .07)}.items()}
parts = []

def done(mat):
    o = bpy.context.object
    o.data.materials.clear()
    o.data.materials.append(M[mat])
    parts.append(o)
    return o

def rod(mat, a, b, r, r2=None):
    a, b = Vector(a), Vector(b)
    bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=r, radius2=r if r2 is None else r2, depth=(b - a).length, location=(a + b) / 2)
    bpy.context.object.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    return done(mat)

def skin(mat, rows):
    """A thin sheet through rows of points, both sides."""
    n = len(rows[0])
    mesh = bpy.data.meshes.new("skin")
    mesh.from_pydata([p for r in rows for p in r], [],
                     [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n - 1)])
    o = bpy.data.objects.new("skin", mesh)
    bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    o.modifiers.new("thick", "SOLIDIFY").thickness = .015
    return done(mat)

def ball(mat, at, size):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, location=at)
    bpy.context.object.scale = size
    return done(mat)

# Wing plan, one side: x, y, z. Read from the side view (y) and the view from behind (x).
SHOULDER, WRIST, BEND, TIP = (.22, -.12, .10), (.94, -.62, .22), (2.14, -.35, .16), (2.82, .32, .02)
FINGERS = [((1.68, -.18, .17), (1.71, .64, .06)), ((1.21, 0, .18), (1.20, .74, .08)), ((.80, .08, .17), (.46, .40, .08))]
ROOT = (.24, .12, .10)
# The rear edge, from the tip to the body: finger ends with a deep hollow between them.
REAR = [TIP, (2.12, .30, .07), (1.71, .56, .07), (1.45, .43, .09), (1.20, .66, .09), (.86, .40, .10), (.50, .36, .09), ROOT]
FRONT = [TIP, BEND, (1.68, -.46, .19), (1.30, -.54, .21), WRIST, (.70, -.36, .17), (.45, -.20, .13), SHOULDER]
for side in (-1, 1):
    at = lambda p: (side * p[0], p[1], p[2])
    skin("wing", [[at(p) for p in FRONT], [at(p) for p in REAR]])
    rod("red", at(SHOULDER), at(WRIST), .05, .04)
    rod("blue", at((.24, -.13, .115)), at((.66, -.42, .185)), .055, .05)
    rod("red", at(WRIST), at((1.02, -.82, .28)), .04, .004)
    rod("red", at(WRIST), at(BEND), .04, .03)
    rod("blue", at(BEND), at(TIP), .042, .012)
    for knee, end in FINGERS:
        rod("red", at(WRIST), at(knee), .026, .026)
        rod("blue", at(knee), at(end), .038, .014)

ball("red", (0, .18, 0), (.27, .56, .25))
for a, b, r, q in (((0, -.2, .04), (0, -.55, .07), .16, .095), ((0, -.55, .07), (0, -.86, .03), .095, .085),
                   ((0, .55, 0), (0, .95, .0), .17, .08), ((0, .95, 0), (0, 1.64, -.06), .08, .03),
                   ((0, 1.60, -.06), (0, 1.67, -.065), .03, .065), ((0, 1.67, -.065), (0, 1.82, -.08), .065, .004),
                   ((0, -.78, .03), (0, -1.28, -.07), .12, .035)):
    rod("red", a, b, r, q)
for side in (-1, 1):
    # A yellow horn: from the brow outwards, then back, the thin end turned out.
    path = [(.02, -.97, .09), (.11, -.93, .10), (.12, -.82, .13), (.07, -.72, .16), (.10, -.60, .20)]
    for i, (a, b) in enumerate(zip(path, path[1:])):
        rod("yellow", (side * a[0], *a[1:]), (side * b[0], *b[1:]), .024 - .005 * i, .019 - .005 * i)
    rod("red", (side * .08, -.86, .02), (side * .21, -.66, .03), .045, .004)
    for y, sx, knee, foot in ((-.12, .20, (.27, -.14, -.36), (.25, -.38, -.40)), (.48, .20, (.29, .36, -.32), (.27, .56, -.52))):
        rod("red", (side * sx, y, -.08), (side * knee[0], *knee[1:]), .11, .055)
        rod("red", (side * knee[0], *knee[1:]), (side * foot[0], *foot[1:]), .05, .035)
        for dx in (-.05, 0, .05):
            rod("yellow", (side * foot[0], *foot[1:]), (side * foot[0] + dx, foot[1] - .12, foot[2] - .06), .02, .003)

dragon = bpy.data.objects.new("dragon", None)
bpy.context.collection.objects.link(dragon)
for o in parts:
    o.parent = dragon

bpy.ops.mesh.primitive_plane_add(size=300)
ground = bpy.context.object
ground.data.materials.append(M["ground"])

dwarves = []
for i, (x, y) in enumerate(SPOTS):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=DWARF)
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
    low, high = min(p.z for p in pts), max(p.z for p in pts)
    k = HEIGHT / (high - low)
    root = bpy.data.objects.new(f"dwarf{i}", None)
    bpy.context.collection.objects.link(root)
    for o in new:
        if o.parent is None:
            o.parent = root
    root.scale = (k, k, k)
    root.location = (x, y, -low * k)
    root.rotation_euler.z = math.radians(-35) + 0.3 * math.sin(i * 7)
    dwarves += new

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

def shot(name, pitch, turn, target, dist, size):
    """turn: degrees around the machine, 0 = from the front, 180 = from behind."""
    p, t = math.radians(pitch), math.radians(turn)
    co.location = Vector(target) + dist * Vector((math.sin(t) * math.cos(p), -math.cos(t) * math.cos(p), math.sin(p)))
    co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
    s.render.resolution_x, s.render.resolution_y = size
    s.render.filepath = f"{OUT}/{name}.png"
    bpy.ops.render.render(write_still=True)

cam.angle = math.radians(54)
dragon.location.z, dragon.rotation_euler.z = FLIGHT, math.radians(-35)
shot("guide-game", 38, 0, (0, .3, .8), GROUND / 2 / math.tan(math.radians(27)), (1536, 864))
dragon.location.z = dragon.rotation_euler.z = 0

for o in dwarves + [ground]:
    o.hide_render = True
world.color = (1, 1, 1)
s.render.film_transparent = True
cam.type, cam.ortho_scale = "ORTHO", 6.2
sun.energy = 2
so.rotation_euler = (math.radians(30), 0, math.radians(-12))
for name, pitch, turn, high in (("front", 0, 0, 420), ("high-front", 38, 0, 558), ("high-back", 38, 180, 558)):
    shot(f"view-{name}", pitch, turn, (0, .25 if pitch else 0, -.05), 10, (1536, high))
views = [f"{OUT}/view-{n}.png" for n in ("front", "high-front", "high-back")]
subprocess.run(["magick", *views, "-background", "white", "-alpha", "remove", "-append", f"{OUT}/guide-sheet.png"], check=True)
