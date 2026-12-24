"""The five levels of the Dwarf Citadel on one plot: plain blocks (T236).

    blender -b --factory-startup -P levels.py -- <dwarf.glb> <out_dir> <level 1-5>
    ... -- <dwarf.glb> <out_dir> <level 1-5> <front|left|back|right>    guide for one of the four sides:
        no perspective, 30 degrees from above so the yard shows over the wall, building only.
        "left" is the building's own left (the quarters): its gate points to the left of the picture.
    sheet.sh <dwarf.glb> <out_dir>    all five and the labelled sheet

Metres, front -Y. Game camera a little farther out, to fit level 5. Every level keeps the pieces of
the one before, at the same place, as in WBC2 (BKD0 to BKD4); nothing leaves the
circle of 12.5 m, so the footprint never changes. Each level has its own outline
(T245): 3 grows wide and stays low, 4 grows tall under great domes, 5 adds the
central tower. All bodies are round, all caps
are iron: no gables, no battlements, no slate cones.
"""
import math
import sys

import bpy
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:]
DWARF, OUT, LEVEL = ARGS[0], ARGS[1], int(ARGS[2])
SIDE = ARGS[3] if len(ARGS) > 3 else None
PITCH, HFOV, GROUND, HEIGHT = 38, 54, 57.0, 1.40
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
    "stone": (.27, .25, .22), "rough": (.17, .16, .145), "slate": (.10, .105, .115), "iron": (.045, .045, .05),
    "band": (.075, .06, .05), "wood": (.13, .075, .04), "blue": (.05, .13, .36), "dark": (.012, .01, .009),
    "ember": (.8, .16, .02), "mud": (.12, .09, .06), "ground": (.13, .15, .07)}.items()}


def put(mat):
    o = bpy.context.object
    o.data.materials.clear()
    o.data.materials.append(M[mat])
    return o


def cone(mat, x, y, z, r1, r2, h, n=48):
    bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r1, radius2=r2, depth=h, location=(x, y, z + h / 2))
    return put(mat)


def box(mat, x, y, z, w, d, h, rot=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z + h / 2))
    bpy.context.object.scale = (w, d, h)
    bpy.context.object.rotation_euler.z = rot
    return put(mat)


def hoop(x, y, z, r, thick=0.13, mat="band"):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=thick, location=(x, y, z), major_segments=48)
    return put(mat)


def dome(x, y, z, r, squash=0.8, ribs=8):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(x, y, z))
    bpy.context.object.scale.z = squash
    put("iron")
    for i in range(ribs // 2):
        bpy.ops.mesh.primitive_torus_add(major_radius=r * 1.01, minor_radius=r * 0.035, location=(x, y, z),
                                         rotation=(math.pi / 2, 0, i * 2 * math.pi / ribs))
        bpy.context.object.scale.y = squash
        put("band")
    hoop(x, y, z, r * 1.02, r * 0.07)


def tower(x, y, r, h, squash=0.8):
    """Tapering round tower: boulder foot, two hoops, riveted dome."""
    top = r * 0.76
    cone("rough", x, y, 0, r * 1.1, r * 0.98, h * 0.16)
    cone("stone", x, y, h * 0.16, r * 0.97, top, h * 0.84)
    hoop(x, y, h * 0.55, r * 0.87, 0.09)
    dome(x, y, h, top * 1.08, squash)


def beam(mat, a, b, w, t):
    """A straight piece from a to b, w wide and t thick."""
    a, b = Vector(a), Vector(b)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(a + b) / 2)
    o = put(mat)
    o.scale = ((b - a).length, w, t)
    o.rotation_euler = (b - a).to_track_quat("X", "Z").to_euler()
    return o


KY = 2.2
# --- Level 1: keep, two side towers, gate tower, two round workshops, ring wall.
cone("rough", 0, KY, 0, 5.7, 4.8, 1.8)
cone("stone", 0, KY, 1.8, 4.7, 3.9, 4.4)
hoop(0, KY, 2.0, 4.72, 0.16)
hoop(0, KY, 4.1, 4.32, 0.14)
cone("wood", 0, KY, 6.0, 4.3, 4.3, 1.0)
cone("slate", 0, KY, 7.0, 4.9, 3.1, 1.2)
hoop(0, KY, 7.05, 4.85, 0.17)
hoop(0, KY, 8.2, 3.1, 0.2)
cone("stone", 0, KY, 7.9, 3.0, 3.0, 0.3)
if LEVEL <= 3:
    cone("stone", 0, KY, 7.9, 2.35, 2.3, 0.9)  # The large dome of the owner's concept (character v005).
    dome(0, KY, 8.8, 2.4, 0.72, 12)
tower(0, -2.7, 1.55, 5.0)
box("dark", 0, -4.15, 0, 1.3, 0.5, 2.3)
for s in (-1, 1):
    if LEVEL < 3:
        tower(s * 5.0, 3.6, 2.2, 5.6 if s < 0 else 4.9)
    elif LEVEL == 3:  # Wide but low: the keep's roof and its posts stay on top.
        tower(s * 6.2, 3.6, 3.3, 5.8, 0.65)
    else:  # Level 4: the same two towers rise above the keep's roof.
        tower(s * 6.2, 3.6, 3.4, 9.2, 0.95)
# Round forge and round quarters: low stone drums under iron shells.
FX, QX, WY = -6.6, 6.6, -1.5
cone("rough", FX, WY, 0, 2.6, 2.4, 0.6)
cone("stone", FX, WY, 0.6, 2.35, 2.1, 1.7)
dome(FX, WY, 2.3, 2.35, 0.72)
cone("iron", FX, WY, 3.7, 0.75, 0.55, 2.6)
hoop(FX, WY, 6.2, 0.62, 0.12)
box("ember", FX + 0.75, WY - 2.15, 0.1, 1.5, 0.5, 1.5, 0.35)
cone("rough", QX, WY, 0, 2.5, 2.3, 0.6)
cone("stone", QX, WY, 0.6, 2.25, 2.0, 1.5)
dome(QX, WY, 2.1, 2.25, 0.62)
cone("iron", QX + 0.3, WY + 0.3, 3.2, 0.3, 0.28, 0.9)
box("dark", QX - 0.75, WY - 2.05, 0, 1.0, 0.5, 1.5, -0.35)
# Ring wall: thick, leaning in, iron cap, iron straps; higher at levels 4 and 5.
H = {1: 2.1, 2: 2.1, 3: 2.1, 4: 3.3, 5: 3.9}[LEVEL]
R, GAP, N = 11.3, 17, 40
for i in range(N):
    a = math.radians(-90 + GAP + (360 - 2 * GAP) * (i + 0.5) / N)
    w = 2 * R * math.sin(math.radians((360 - 2 * GAP) / N / 2)) + 0.12
    x, y = R * math.cos(a), R * math.sin(a)
    box("rough", x, y, 0, w, 1.7, 0.8, a + math.pi / 2)
    box("stone", x, y, 0.8, w, 1.25, H - 0.8, a + math.pi / 2)
    box("iron", x, y, H, w, 1.45, 0.22, a + math.pi / 2)
    if i % 4 == 0:
        o = box("band", x * 1.05, y * 1.05, 0, 0.4, 0.75, H + 0.45, a + math.pi / 2)
# Gate: one squat round-backed block with a riveted hood; taller towers from level 4.
GATE = 2.6 if LEVEL < 4 else 4.4
for s in (-1, 1):
    cone("rough", s * 2.7, -11.0, 0, 1.75, 1.6, 0.9)
    cone("stone", s * 2.7, -11.0, 0.9, 1.55, 1.3, GATE)
    hoop(s * 2.7, -11.0, 1.9, 1.5, 0.11)
    dome(s * 2.7, -11.0, 0.9 + GATE, 1.42, 0.5 if LEVEL < 4 else 0.8)
    box("blue", s * 2.7, -12.55, 1.0, 1.0, 0.08, 2.0)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1.9, depth=2.2, location=(0, -11.0, 2.3), rotation=(math.pi / 2, 0, 0))
put("iron")
box("dark", 0, -12.0, 0, 2.5, 0.4, 2.6)
box("blue", 0, KY - 4.65, 5.95, 2.4, 0.1, 0.9)
for s in (-1, 1):
    box("blue", s * 2.9, KY - 3.55, 2.7, 1.2, 0.1, 3.0, s * 0.68)
# Yard: anvil on its block, crane, stock.
BEFORE = set(o.name for o in bpy.data.objects)
box("rough", -2.6, -7.2, 0, 1.3, 1.0, 0.5)
box("iron", -2.6, -7.2, 0.5, 1.3, 0.55, 0.55)
beam("wood", (4.0, -6.6, 0), (4.0, -6.6, 3.6), 0.3, 0.3)
beam("iron", (4.0, -6.6, 3.5), (2.2, -7.2, 4.1), 0.22, 0.22)
box("stone", 2.3, -7.2, 0.9, 0.8, 0.7, 0.6, 0.3)

YARD = set(o.name for o in bpy.data.objects) - BEFORE

# --- Level 2: four outer towers on the ring, tied to the keep by covered ways.
BACK = 5.4 if LEVEL < 4 else 8.0
FRONT = 4.6 if LEVEL < 4 else 6.2
if LEVEL >= 2:
    for a, r, h in ((-47, 1.75, FRONT), (-133, 1.75, FRONT), (31, 1.8, BACK), (149, 1.8, BACK)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        x, y = (10.7 if a < 0 else 11.0) * c, (10.7 if a < 0 else 11.0) * s
        tower(x, y, r, h)
        front = a < 0
        sx = 1 if x > 0 else -1
        start = (sx * 3.0, KY - 3.0, 4.6) if front else (sx * 3.2, KY + 2.6, 4.9)
        end = (x * 0.9, y * 0.9, 3.3 if front else 4.2)
        beam("stone", start, end, 1.0, 0.5)
        beam("iron", (start[0], start[1], start[2] + 0.75), (end[0], end[1], end[2] + 0.75), 1.15, 0.16)
        if LEVEL < 4 or not front:
            mid = [(p + q) / 2 for p, q in zip(start, end)]
            box("rough", mid[0], mid[1], 0, 0.9, 0.9, mid[2])
        else:  # Level 4: the front ways become solid walls.
            for t in range(9):
                k = (t + 0.5) / 9
                p = [u + (v - u) * k for u, v in zip(start, end)]
                box("stone", p[0], p[1], 0, 1.0, 1.0, p[2], math.atan2(end[1] - start[1], end[0] - start[0]))
# --- Level 3: back tower and a crown of iron posts round the keep's roof.
if LEVEL >= 3:
    tower(0, 9.0, 2.0, 7.6 if LEVEL == 3 else 9.0)
if LEVEL == 3:
    for i in range(8):
        a = i * math.pi / 4 + 0.39
        x, y = 3.3 * math.cos(a), KY + 3.3 * math.sin(a)
        cone("iron", x, y, 7.9, 0.24, 0.17, 2.3, 10)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.36, location=(x, y, 10.4))
        put("iron")
    hoop(0, KY, 9.7, 3.3, 0.13, "iron")
# --- Level 4: a great dome covers the whole roof of the keep.
if LEVEL == 4:
    cone("stone", 0, KY, 7.5, 4.3, 4.1, 1.3)
    dome(0, KY, 8.8, 4.2, 0.8, 16)
# --- Level 5: the dome is lifted on a tall second drum, with an iron spire.
if LEVEL == 5:
    cone("stone", 0, KY, 7.5, 3.9, 2.9, 6.3)
    hoop(0, KY, 9.8, 3.55, 0.16)
    hoop(0, KY, 11.9, 3.22, 0.16)
    dome(0, KY, 13.8, 3.2, 0.9, 16)
    cone("iron", 0, KY, 16.5, 0.5, 0.12, 3.2, 12)
    cone("iron", 0, KY, 17.6, 0.55, 0.55, 0.3, 12)

if SIDE:
    for o in [o for o in bpy.data.objects if o.type == "MESH" and (o.data.materials[0] == M["blue"] or o.name in YARD)]:
        bpy.data.objects.remove(o)
    cone("mud", 0, 0, -0.05, 11.2, 11.2, 0.07, 64)
    BUILDING = set(o.name for o in bpy.data.objects)
bpy.ops.mesh.primitive_plane_add(size=300)
put("ground")
bpy.ops.mesh.primitive_circle_add(vertices=64, radius=13.2, fill_type="NGON", location=(0, 0, 0.02))
put("mud")
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -18, 0.02))
bpy.context.object.scale = (3.2, 13, 1)
put("mud")
SPOTS = [(-0.6, -14.6), (0.7, -15.8), (-3.4, -15.4), (4.6, -14.8), (0.5, -7.6), (-4.0, -5.4), (9.0, -13.4), (-9.5, -13.8)]
for i, (x, y) in enumerate(SPOTS):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=DWARF)
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    c = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
    low, high = min(p.z for p in c), max(p.z for p in c)
    k = HEIGHT / (high - low)
    root = bpy.data.objects.new(f"dwarf{i}", None)
    bpy.context.collection.objects.link(root)
    for o in new:
        if o.parent is None:
            o.parent = root
    root.scale = (k, k, k)
    root.location = (x, y, -low * k)
    root.rotation_euler.z = 0.6 * math.sin(i * 7)

sun = bpy.data.lights.new("sun", "SUN")
sun.energy, sun.angle = 3.5, 0.05
so = bpy.data.objects.new("sun", sun)
so.rotation_euler = (math.radians(48), 0, math.radians(-50))
bpy.context.collection.objects.link(so)
s = bpy.context.scene
s.world = bpy.data.worlds.new("w")
s.world.color = (.35, .37, .42)
cam = bpy.data.cameras.new("cam")
cam.angle = math.radians(HFOV)
co = bpy.data.objects.new("cam", cam)
bpy.context.collection.objects.link(co)
s.camera = co
s.render.resolution_x, s.render.resolution_y = 1920, 1080
try:
    s.render.engine = "BLENDER_EEVEE"
except TypeError:
    s.render.engine = "BLENDER_EEVEE_NEXT"
s.view_settings.view_transform = "Standard"
p = math.radians(PITCH)
dist = GROUND / 2 / math.tan(math.radians(HFOV / 2))
target = Vector((0, -0.6, 5.0))
co.location = target + Vector((0, -dist * math.cos(p), dist * math.sin(p)))
co.rotation_euler = (target - co.location).to_track_quat("-Z", "Y").to_euler()
s.render.filepath = f"{OUT}/level-{LEVEL}.png"
if SIDE:
    for o in list(bpy.data.objects):  # Ground, path and dwarves: everything added after the building.
        if o.name not in BUILDING and o not in (so, co):
            bpy.data.objects.remove(o)
    top = {1: 10.6, 2: 10.6, 3: 10.8, 4: 12.4, 5: 19.8}[LEVEL]
    a, p = math.radians({"front": 0, "left": 90, "back": 180, "right": 270}[SIDE]), math.radians(30)
    target = Vector((0, 0, top / 2 - 0.6))
    co.location = target + 60 * Vector((math.sin(a) * math.cos(p), -math.cos(a) * math.cos(p), math.sin(p)))
    co.rotation_euler = (target - co.location).to_track_quat("-Z", "Y").to_euler()
    so.rotation_euler = (math.radians(35), 0, a - math.radians(35))  # The light turns with the camera.
    cam.type, cam.ortho_scale = "ORTHO", 31.0
    s.render.resolution_x = s.render.resolution_y = 1536
    s.render.film_transparent = True
    s.world.color = (.6, .6, .62)
    s.render.filepath = f"{OUT}/level-{LEVEL}-{SIDE}.png"
bpy.ops.render.render(write_still=True)
