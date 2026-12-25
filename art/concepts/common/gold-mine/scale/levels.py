"""Scale guide of the Gold Mine at every level: plain blocks with the parts of VC02 (T375).

    blender -b --factory-startup -P levels.py -- <dwarf.glb> <out_dir> <level 1-3>

Metres, front -Y (the side with the carts), right +X, ground at 0. Level 1 has the sizes of
blockout.py; 2 and 3 are measured on BRG1.RLE and BRG2.RLE with the scale of BRG0.RLE.
Game camera as in blockout.py: pitch 38, FOV 54, 28 m of ground across, so units are equally
large at every level. The pictures are 3:2, level 3 square: in 16:9 it would not fit.
Writes level-N-game.png and, on white, level-N-{front,corner,rear}.png; levels.sh joins them.
"""
import math
import sys

import bpy
from mathutils import Vector

DWARF, OUT, LEVEL = sys.argv[-3], sys.argv[-2], int(sys.argv[-1])
FLOOR, H = .50, .74
# decks: (top, half width) from below; foot: middle of a corner post on the ground.
# heap: x, radius, height; chute: the deck it leaves, its mouth; cart: x, y, turn of the tongue.
S = {
    1: dict(decks=[(4.05, 2.2)], foot=1.98, hole=.95, heap=(-4.0, 1.95, 3.3), chute=(0, -3.5, 4.05), carts=[(-.85, -3.45, -28)],
            barrels=[(1.05, -2.55, 0), (1.5, -2.75, 1), (2.62, 1.05, 0), (2.7, 1.65, 1)]),
    2: dict(decks=[(3.7, 2.65), (7.3, 2.2)], foot=2.30, hole=1.25, heap=(-4.75, 2.55, 4.7), chute=(1, -4.35, 6.35),
            carts=[(-1.35, -4.55, -97), (1.05, -4.75, -72)],
            barrels=[(2.45, -3.2, 0), (3.0, -3.0, 1), (3.1, -1.35, 0), (3.2, -.75, 1), (3.1, 1.45, 1), (3.1, 2.1, 0)]),
    3: dict(decks=[(2.9, 3.0), (6.4, 2.6), (10.1, 2.2)], foot=2.60, hole=1.55, heap=(-5.2, 2.8, 5.1), chute=(1, -4.75, 5.95),
            carts=[(-2.45, -4.95, -108), (-.1, -5.15, -92), (2.2, -5.3, -72)],
            barrels=[(3.55, -3.55, 0), (3.85, -3.0, 1), (4.05, -.55, 1), (4.35, -.05, 0), (3.6, 1.95, 1), (3.6, 2.6, 0)]),
}[LEVEL]
TOP, HALF = S["decks"][-1]
AX, AXLE = -.07, TOP + 1.85
SPOTS = {1: [(-6.2, -2.2), (-4.6, -4.2), (-1.6, -5.2), (1.4, -5.0), (4.4, -3.6), (6.2, -1.2), (7.4, 1.6), (-8.4, .6)],
         2: [(-8.6, -2.2), (-6.9, -4.6), (-3.2, -7.0), (1.6, -6.6), (5.0, -4.6), (6.8, -1.8), (8.4, 1.2), (-10.6, .8)],
         3: [(-9.4, -2.6), (-7.9, -5.2), (-4.0, -7.9), (2.3, -7.6), (6.0, -5.2), (7.8, -2.2), (9.4, 1.2), (-11.6, .6)]}[LEVEL]

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def material(name, color):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    n.inputs["Base Color"].default_value = (*color, 1)
    n.inputs["Roughness"].default_value = .85
    return m


M = {k: material(k, c) for k, c in {
    "oak": (.10, .068, .045), "plank": (.17, .115, .075), "tar": (.035, .028, .024), "wheel": (.045, .04, .038), "rope": (.42, .30, .15),
    "blue": (.03, .11, .4), "iron": (.16, .16, .17), "earth": (.10, .06, .04), "barrel": (.22, .13, .07), "gold": (.85, .48, .04),
    "stone": (.27, .26, .23), "hole": (.004, .003, .003), "ground": (.13, .15, .07)}.items()}
parts = []


def done(mat):
    o = bpy.context.object
    o.data.materials.clear()
    o.data.materials.append(M[mat])
    parts.append(o)
    return o


def box(mat, x, y, z):
    x, y, z = (sorted(r) for r in (x, y, z))
    bpy.ops.mesh.primitive_cube_add(size=1, location=[sum(r) / 2 for r in (x, y, z)])
    bpy.context.object.scale = [r[1] - r[0] for r in (x, y, z)]
    return done(mat)


def rod(mat, a, b, r, r2=None, sides=32):
    a, b = Vector(a), Vector(b)
    bpy.ops.mesh.primitive_cone_add(vertices=sides, radius1=r, radius2=r if r2 is None else r2, depth=(b - a).length, location=(a + b) / 2)
    bpy.context.object.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    return done(mat)


def bar(mat, a, b, w, t):
    a, b = Vector(a), Vector(b)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(a + b) / 2)
    o = bpy.context.object
    o.scale = (w, t, (b - a).length)
    o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    return done(mat)


def floor(z, half, hole):
    for s in (-1, 1):
        box("plank", (-half, half), (s * hole, s * half), (z - .12, z))
        box("plank", (s * hole, s * half), (-hole, hole), (z - .12, z))


def side(z, half, height, face, gap=None):
    """Railing of one side: 0 front, 1 right, 2 back, 3 left; gap: from, to along the side."""
    def put(p, q, lo, hi, thick):
        c = (half - thick, half + thick)
        if face == 0: box("oak", (p, q), (-c[0], -c[1]), (lo, hi))
        if face == 1: box("oak", c, (p, q), (lo, hi))
        if face == 2: box("oak", (p, q), c, (lo, hi))
        if face == 3: box("oak", (-c[0], -c[1]), (p, q), (lo, hi))
    runs = [(-half, half)] if gap is None else [(-half, gap[0]), (gap[1], half)]
    for a, b in runs:
        for h in (.38, .80):
            put(a, b, z + height * h - .1, z + height * h + .1, .03)
        n = max(1, round((b - a) / 1.45))
        for i in range(n + 1):
            p = a + (b - a) * i / n
            put(p - .075, p + .075, z, z + height + .05, .075)


def post(z):
    """Half distance of the corner posts at height z."""
    return S["foot"] + (1.52 - S["foot"]) * z / (TOP - .3)


# Ground floor with the shaft, decks, and four posts that go through.
low = S["foot"] - .14
floor(FLOOR, low, S["hole"])
box("hole", (-S["hole"], S["hole"]), (-S["hole"], S["hole"]), (0, .02))
for f in range(4):
    gap = (-.7, .7) if f == 0 else (-.35, .75) if f == 1 and LEVEL == 2 else None
    side(FLOOR, low - .06, .66, f, gap)
for n, (z, half) in enumerate(S["decks"]):
    floor(z, half, 1.0 if n == len(S["decks"]) - 1 else 1.15)
    for s in (-1, 1):
        box("plank", (-half - .06, half + .06), (s * (half - .2), s * (half + .06)), (z - .36, z - .10))
        box("plank", (s * (half - .2), s * (half + .06)), (-half, half), (z - .36, z - .10))
    for f in range(4):
        side(z, half - .06, H, f, (.35, 1.35) if LEVEL == 3 and n == 0 and f == 1 else None)
    for x in (-1, 1):  # struts under the edge
        for y in (-1, 1):
            a = post(z - 1.0)
            bar("oak", (x * a, y * a, z - 1.0), (x * a, y * (half - .1), z - .35), .16, .13)
            bar("oak", (x * a, y * a, z - 1.0), (x * (half - .1), y * a, z - .35), .13, .16)
for x in (-1, 1):
    for y in (-1, 1):
        bar("oak", (x * post(.6), y * post(.6), .6), (x * 1.52, y * 1.52, TOP - .3), .46, .46)
        box("stone", (x * post(0) - .47, x * post(0) + .47), (y * post(0) - .47, y * post(0) + .47), (0, .62))
# X braces, front and back; the ground storey of level 3 has none.
storeys = [(FLOOR + .25, S["decks"][0][0] - .45)] + [(a + .3, b - .45) for (a, _), (b, _) in zip(S["decks"], S["decks"][1:])]
for lo, hi in storeys[1 if LEVEL == 3 else 0:]:
    for y in (-1, 1):
        for s in (-1, 1):
            bar("oak", (s * post(lo), y * post(lo), lo), (-s * post(hi), y * post(hi), hi), .13, .28)
        m = (lo + hi) / 2
        rod("iron", (0, y * post(m), m), (0, y * (post(m) + .20), m), .26, sides=8)

# Winding gear, as at level 1.
for y in (-1.25, 1.35):
    for s in (-1, 1):
        bar("tar", (AX + s * 1.28, y, TOP), (AX + s * 1.02, y, AXLE), .46, .46)
        box("blue", (AX + s * 1.26 - .34, AX + s * 1.26 + .34), (y - .34, y + .34), (TOP, TOP + .80))
    box("tar", (AX - 1.5, AX + 1.5), (y - .24, y + .24), (AXLE - .22, AXLE + .22))
rod("iron", (AX, -1.8, AXLE), (AX, 1.9, AXLE), .15)
for y in (-.72, .70):
    for a, b, r in ((-.19, -.09, 1.30), (-.09, .09, 1.14), (.09, .19, 1.30)):
        rod("wheel", (AX, y + a, AXLE), (AX, y + b, AXLE), r)
    for i in range(8):
        a = math.pi / 4 * i
        c = (AX + .8 * math.cos(a), AXLE + .8 * math.sin(a))
        rod("hole", (c[0], y - .20, c[1]), (c[0], y + .20, c[1]), .15)
rod("rope", (AX, -.55, AXLE), (AX, .5, AXLE), .46)
bucket = {1: 1.75, 2: 4.9, 3: 4.4}[LEVEL]
rod("rope", (.42, 0, AXLE), (.42, 0, bucket + .5), .06)
rod("barrel", (.42, 0, bucket - .4), (.42, 0, bucket + .35), .34, .42)

# Heap, chute on its prop, falling earth.
hx, r, top = S["heap"]
for z0, z1, r0, r1 in ((0, .30, 1, .78), (.30, .76, .78, .32), (.76, 1, .32, .04)):
    rod("earth", (hx, -.6, z0 * top), (hx, -.6, z1 * top), r0 * r, r1 * r, 48)
deck, mx, mz = S["chute"]
z, half = S["decks"][deck]
a, b = Vector((-half + .5, -.6, z + .38)), Vector((mx, -.6, mz))
for dy, w, h, mat in ((0, .62, .06, "iron"), (-.33, .07, .36, "plank"), (.33, .07, .36, "plank")):
    o = bar(mat, a + Vector((0, dy, .1 if dy else 0)), b + Vector((0, dy, .1 if dy else 0)), 1, 1)
    o.scale = (h, w, (b - a).length)
    o.rotation_euler = (0, math.atan2((b - a).x, (b - a).z), 0)
p = a.lerp(b, .72)
box("oak", (p.x - .13, p.x + .13), (-.73, -.47), (0, p.z - .1))
rod("earth", (hx - .05, -.6, mz - .05), (hx, -.6, top - .1), .16, .28)

for cx, cy, turn in S["carts"]:
    first = len(parts)
    box("plank", (-1.05, 1.05), (-.55, .55), (.42, .48))
    for s in (-1, 1):
        box("plank", (-1.05, 1.05), (s * .52, s * .60), (.42, 1.02))
        box("plank", (s * 1.05, s * 1.13), (-.60, .60), (.42, 1.02))
        box("blue", (-1.18, 1.18), (s * .50, s * .66), (.98, 1.12))
        box("blue", (s * 1.02, s * 1.18), (-.66, .66), (.98, 1.12))
        for x in (-.66, .66):
            rod("wheel", (x, s * .62, .28), (x, s * .76, .28), .28)
    for x, y, q in ((-.55, 0, .44), (.05, .18, .36), (.10, -.22, .32), (.60, .05, .34), (.75, -.25, .22), (-.1, 0, .4)):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=q, location=(x, y, .90))
        done("gold")
    rod("plank", (1.13, 0, .5), (1.75, 0, .30), .06)
    box("iron", (1.68, 1.80), (-.17, .17), (.22, .36))
    holder = bpy.data.objects.new("cart", None)
    scene.collection.objects.link(holder)
    for o in parts[first:]:
        o.parent = holder
    del parts[first:]
    parts.append(holder)
    holder.location, holder.rotation_euler.z = (cx, cy, 0), math.radians(turn)
for x, y, big in S["barrels"]:
    q = .33 if big else .25
    rod("barrel", (x, y, 0), (x, y, q * 1.25), q * .82, q)
    rod("barrel", (x, y, q * 1.25), (x, y, q * 2.5), q, q * .82)


def ladder(y, foot, head, top, wide=.30):
    a, b = Vector((foot, y, 0)), Vector((head, y, top))
    for s in (-wide, wide):
        bar("barrel", a + Vector((0, s, 0)), b + Vector((0, s, 0)), .09, .09)
    for i in range(1, int(top / .33)):
        c = a.lerp(b, i * .33 / top)
        rod("barrel", c - Vector((0, wide, 0)), c + Vector((0, wide, 0)), .045, sides=8)


if LEVEL == 3:  # one in use, up to the gap of the first deck; two spare ones lean by the front corner
    ladder(.85, 4.05, 3.12, 3.75)
    ladder(-1.75, 3.75, 3.12, 2.65)
    ladder(-1.45, 3.95, 3.22, 2.35)

mine = bpy.data.objects.new("mine", None)
scene.collection.objects.link(mine)
for o in parts:
    o.parent = mine
bpy.ops.mesh.primitive_plane_add(size=300)
ground = bpy.context.object
ground.data.materials.append(M["ground"])
dwarves = []
for i, (x, y) in enumerate(SPOTS):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=DWARF)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.type == "MESH" and any(a.type == "ARMATURE" for a in new) and not o.find_armature():
            o.hide_render = True
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" and not o.hide_render for c in o.bound_box]
    lo, hi = min(p.z for p in pts), max(p.z for p in pts)
    k = 1.40 / (hi - lo)
    root = bpy.data.objects.new(f"dwarf{i}", None)
    scene.collection.objects.link(root)
    for o in new:
        if o.parent is None:
            o.parent = root
    root.scale, root.location, root.rotation_euler.z = (k, k, k), (x, y, -lo * k), .6 * math.sin(i * 7)
    dwarves += new

sun = bpy.data.lights.new("sun", "SUN")
sun.energy = 4
so = bpy.data.objects.new("sun", sun)
so.rotation_euler = (math.radians(45), 0, math.radians(-50))
scene.collection.objects.link(so)
scene.world = bpy.data.worlds.new("w")
scene.world.color = (.35, .35, .38)
cam = bpy.data.cameras.new("cam")
co = bpy.data.objects.new("cam", cam)
scene.collection.objects.link(co)
scene.camera = co
try:
    scene.render.engine = "BLENDER_EEVEE"
except TypeError:
    scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.eevee.taa_render_samples = 16
scene.view_settings.view_transform = "Standard"


def shot(name, pitch, turn, target, dist, size):
    p, t = math.radians(pitch), math.radians(turn)
    co.location = Vector(target) + dist * Vector((math.sin(t) * math.cos(p), -math.cos(t) * math.cos(p), math.sin(p)))
    co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = f"{OUT}/level-{LEVEL}-{name}.png"
    bpy.ops.render.render(write_still=True)


cam.angle = math.radians(54)
mine.rotation_euler.z = math.radians(-45)
up = {1: 0, 2: 1.4, 3: 1.9}[LEVEL]  # the camera looks further up the map, never from further away
shot("game", 38, 0, (0, .4 + up, 1.2), 14 / math.tan(math.radians(27)), (1536, 1536 if LEVEL == 3 else 1024))
mine.rotation_euler.z = 0
for o in dwarves + [ground]:
    o.hide_render = True
scene.render.film_transparent = True
cam.type, cam.ortho_scale = "ORTHO", 18.0
for name, pitch, turn, x in (("front", 0, 0, -1.8), ("corner", 38, 45, -1.4), ("rear", 38, 225, -1.4)):
    so.rotation_euler = (math.radians(40), 0, math.radians(turn - 20))
    shot(name, pitch, turn, (x, -1.0, 5.9 if pitch == 0 else 5.2), 60, (900, 1100))
