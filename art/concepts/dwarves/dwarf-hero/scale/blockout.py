"""Scale guide of the Dwarf Hero: plain shapes in four views and from the game camera (T562).

    blender -b --factory-startup -P blockout.py -- <dwarf.glb> <out_dir>

Metres, front -Y, his left hand at +X. Sizes measured on the WBC2 sprite Adhx.rle (wbc2-details.md).
Game camera: pitch 38, horizontal FOV 54 (T143), 16 m of ground across the middle.
Writes guide-game.png and view-*.png; make_guides.sh joins those as guide-sheet.png.
"""
import math
import sys

import bpy
from mathutils import Matrix, Vector

DWARF, OUT = sys.argv[-2:]
SPOTS = [(-3.0, 1.7), (-2.3, -1.5), (-4.6, .3), (-5.6, 2.2), (-4.4, -2.0)]
FOES = [(2.4, -.9), (3.5, .6), (4.6, -1.2), (5.2, 1.2), (2.9, 2.2)]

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
    "gold": (.50, .30, .06), "steel": (.42, .43, .45), "iron": (.07, .07, .075), "mail": (.10, .11, .14), "wood": (.27, .09, .03),
    "blue": (.03, .11, .4), "skin": (.62, .33, .2), "hair": (.16, .05, .025), "tan": (.35, .23, .12), "white": (.8, .8, .8),
    "boot": (.07, .035, .02), "orange": (.8, .2, .02), "ground": (.13, .15, .07), "bone": (.55, .5, .38)}.items()}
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


def ball(mat, at, size):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, location=at)
    bpy.context.object.scale = size
    return done(mat)


def box(mat, at, size):
    bpy.ops.mesh.primitive_cube_add(size=1, location=at)
    bpy.context.object.scale = size
    return done(mat)


def slab(mat, outline, y, thick, place=None):
    """A flat board across x and z, from y to y + thick; place turns and moves it."""
    n = len(outline)
    mesh = bpy.data.meshes.new("slab")
    mesh.from_pydata([(x, y + d, z) for d in (0, thick) for x, z in outline], [],
                     [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)])
    o = bpy.data.objects.new("slab", mesh)
    if place:
        o.matrix_world = place
    bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    return done(mat)


# Legs
for s in (-1, 1):
    ball("boot", (s * .135, -.05, .07), (.085, .15, .075))
    rod("boot", (s * .13, 0, .05), (s * .13, 0, .24), .085, .09)
    rod("gold", (s * .13, -.01, .22), (s * .125, -.01, .40), .092, .10)
    rod("white", (s * .125, 0, .40), (s * .12, 0, .44), .085)
    rod("tan", (s * .12, 0, .43), (s * .11, 0, .62), .10, .12)
# Skirt, hip plates, sash, chest
box("gold", (0, 0, .62), (.27, .33, .28))
for z in (.53, .62, .71):
    for s in (-1, 1):
        ball("steel", (s * .19, 0, z), (.09, .175, .055))
rod("blue", (0, 0, .755), (0, 0, .85), .225, .225).scale.y = .8
ball("mail", (0, 0, .97), (.25, .185, .25))
for s in (-1, 1):
    ball("gold", (s * .15, -.10, .98), (.10, .09, .10))
# Great collar: front point, larger back plate, wings with an upright point
slab("gold", [(-.24, 1.20), (.24, 1.20), (.19, 1.04), (.07, .90), (-.07, .90), (-.19, 1.04)], -.22, .05)
slab("gold", [(-.25, 1.21), (.25, 1.21), (.23, 1.0), (.12, .84), (-.12, .84), (-.23, 1.0)], .17, .05)
ball("gold", (0, 0, 1.16), (.29, .22, .09))
for s in (-1, 1):
    slab("gold", [(s * .2, 1.21), (s * .39, 1.17), (s * .37, 1.12), (s * .2, 1.10)], -.13, .27)
    slab("gold", [(s * .22, 1.16), (s * .27, 1.28), (s * .29, 1.16)], -.10, .2)
# Head
ball("skin", (0, -.03, 1.36), (.105, .12, .14))
rod("steel", (0, -.03, 1.385), (0, -.03, 1.43), .119, .112)
for s in (-1, 1):
    box("steel", (s * .102, -.075, 1.34), (.018, .05, .12))
ball("hair", (0, -.095, 1.27), (.085, .075, .085))
# Right arm with the hammer: head low in front, shaft pointing back
hand = Vector((-.40, -.12, .62))
rod("steel", (-.29, 0, 1.12), (-.37, .03, .90), .09, .08)
rod("gold", (-.37, .03, .90), hand + Vector((0, .02, .06)), .085, .05)
ball("skin", hand, (.05, .055, .055))
along = Vector((0, -.95, -.30)).normalized()
rod("wood", hand - along * .80, hand + along * .18, .021)
rod("iron", hand - along * .85, hand - along * .79, .027)
c = hand + along * .24
up = Vector((0, -.30, .95)).normalized()
rod("steel", c - up * .02, c - up * .15, .055, .095)
box("steel", c, (.08, .10, .11))
rod("steel", c + up * .04, c + up * .19, .04, .003)
ball("orange", c, (.048, .025, .025))
# Left arm and the standard: leans outwards and forward
grip = Vector((.60, -.20, .92))
rod("steel", (.29, 0, 1.12), (.44, .0, .98), .09, .08)
rod("gold", (.42, 0, .99), grip - Vector((.05, -.02, 0)), .085, .05)
ball("skin", grip, (.055, .055, .06))
axis = Vector((.13, -.27, .95)).normalized()
foot = grip - axis * .92
top = foot + axis * 2.3
rod("wood", foot + axis * .1, top - axis * .05, .022)
rod("iron", foot + axis * .12, foot, .025, .004)
side = Vector((1, 0, 0)) - axis * axis.x
side.normalize()
back = axis.cross(side)
F = Matrix((side, back, axis)).transposed().to_4x4()
F.translation = top
for s in (-1, 1):
    a, b = F @ Vector((s * .08, 0, 0)), F @ Vector((s * .50, 0, -.16))
    rod("wood", a, b, .02)
    ball("iron", b, (.03, .03, .03))
slab("gold", [(-.17, .02), (0, .05), (.17, .02), (.10, -.10), (.02, -.22), (-.02, -.22), (-.10, -.10)], -.035, .07, F)
ball("iron", F @ Vector((0, -.05, -.03)), (.055, .055, .055))
slab("blue", [(-.48, -.17), (-.2, -.08), (.2, -.08), (.48, -.17), (.40, -.45), (.04, -.92), (-.04, -.92), (-.40, -.45)], -.025, .02, F)
for y in (-.032, .001):
    slab("white", [(-.10, -.38), (.10, -.38), (.10, -.48), (.02, -.46), (.012, -.78), (-.012, -.78), (-.02, -.46), (-.10, -.48)], y, .006, F)
    for x, z in ((-.32, -.36), (-.17, -.25), (0, -.27), (.17, -.25), (.32, -.36)):
        star = [(x + r * math.sin(i * math.pi / 5), z + r * math.cos(i * math.pi / 5)) for i, r in enumerate((.04, .016) * 5)]
        slab("white", star, y, .006, F)
ball("blue", F @ Vector((0, 0, -.94)), (.05, .05, .045))
rod("blue", F @ Vector((.02, -.04, -.95)), F @ Vector((.02, -.06, -1.30)), .025, .075)

hero = bpy.data.objects.new("hero", None)
bpy.context.collection.objects.link(hero)
for o in parts:
    o.parent = hero
parts = []

bpy.ops.mesh.primitive_plane_add(size=300)
ground = bpy.context.object
ground.data.materials.append(M["ground"])
scene_only = [ground]
for i, (x, y) in enumerate(SPOTS):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=DWARF)
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
    low, high = min(p.z for p in pts), max(p.z for p in pts)
    k = 1.40 / (high - low)
    root = bpy.data.objects.new(f"dwarf{i}", None)
    bpy.context.collection.objects.link(root)
    for o in new:
        if o.parent is None:
            o.parent = root
    root.scale = (k, k, k)
    root.location = (x, y, -low * k)
    root.rotation_euler.z = math.radians(80) + 0.2 * math.sin(i * 7)
    scene_only += new
for x, y in FOES:
    rod("bone", (x, y, 0), (x, y, 1.45), .13, .16)
    ball("bone", (x, y, 1.58), (.11, .11, .13))
scene_only += parts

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
    """turn: degrees around the hero, 0 = from the front, 180 = from behind."""
    p, t = math.radians(pitch), math.radians(turn)
    co.location = Vector(target) + dist * Vector((math.sin(t) * math.cos(p), -math.cos(t) * math.cos(p), math.sin(p)))
    co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
    s.render.resolution_x, s.render.resolution_y = size
    s.render.filepath = f"{OUT}/{name}.png"
    bpy.ops.render.render(write_still=True)


cam.angle = math.radians(54)
hero.rotation_euler.z = math.radians(35)
shot("guide-game", 38, 0, (0, .4, .6), 8 / math.tan(math.radians(27)), (1536, 864))
hero.rotation_euler.z = 0
for o in scene_only:
    o.hide_render = True
world.color = (1, 1, 1)
s.render.film_transparent = True
cam.type, cam.ortho_scale = "ORTHO", 2.7
sun.energy = 2
for name, pitch, turn in (("front", 0, 0), ("back", 0, 180), ("high-front", 38, 0), ("high-back", 38, 180)):
    so.rotation_euler = (math.radians(30), 0, math.radians(turn - 12))
    shot(f"view-{name}", pitch, turn, (.36, -.2, 1.1), 12, (780, 1024))
