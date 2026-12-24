"""Scale guide of the Citadel as a fortress with a courtyard: plain blocks (T236).

    blender -b --factory-startup -P blockout.py -- <dwarf.glb> <out_dir>

Metres, front -Y, ground at 0. Game camera: pitch 38, horizontal FOV 54,
46 m of ground across the middle. Outer wall about 24 m wide, dwarves 1.40 m.
"""
import math
import sys

import bpy
from mathutils import Vector

DWARF, OUT = sys.argv[-2:]
PITCH, HFOV, GROUND, HEIGHT = 38, 54, 46.0, 1.40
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
    "stone": (.27, .25, .22), "rough": (.17, .16, .145), "slate": (.075, .085, .1), "iron": (.05, .05, .055),
    "wood": (.13, .075, .04), "blue": (.05, .13, .36), "dark": (.015, .012, .01), "mud": (.12, .09, .06),
    "ground": (.13, .15, .07)}.items()}


def put(mat, rot=0.0):
    o = bpy.context.object
    o.data.materials.clear()
    o.data.materials.append(M[mat])
    o.rotation_euler.z += rot
    return o


def cone(mat, x, y, z, r1, r2, h, n=40):
    bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r1, radius2=r2, depth=h, location=(x, y, z + h / 2))
    return put(mat)


def box(mat, x, y, z, w, d, h, rot=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z + h / 2))
    bpy.context.object.scale = (w, d, h)
    return put(mat, rot)


def dome(x, y, z, r, squash=0.8):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(x, y, z))
    bpy.context.object.scale.z = squash
    return put("iron")


def gable(x, y, z, w, d, h, rot, mat="slate"):
    """Pitched roof, ridge along its own x."""
    v = [(-w/2, -d/2, 0), (w/2, -d/2, 0), (w/2, d/2, 0), (-w/2, d/2, 0), (-w/2, 0, h), (w/2, 0, h)]
    f = [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (3, 2, 1, 0)]
    me = bpy.data.meshes.new("gable")
    me.from_pydata(v, [], f)
    o = bpy.data.objects.new("gable", me)
    bpy.context.collection.objects.link(o)
    me.materials.append(M[mat])
    o.location, o.rotation_euler.z = (x, y, z), rot
    return o


# Keep: battered foot, drum, timber gallery, slate skirt roof, iron dome.
KX, KY = 0.8, 2.6
cone("rough", KX, KY, 0, 5.6, 4.7, 1.8)
cone("stone", KX, KY, 1.8, 4.6, 3.9, 4.6)
cone("wood", KX, KY, 6.2, 4.4, 4.4, 1.3)
cone("slate", KX, KY, 7.5, 5.0, 2.5, 1.7)
cone("stone", KX, KY, 9.1, 2.4, 2.3, 1.0)
dome(KX, KY, 10.1, 2.45, 0.7)
# Two smaller towers of different height, as in WBC2.
cone("stone", -4.3, 4.4, 0, 2.3, 1.8, 6.8)
dome(-4.3, 4.4, 6.8, 1.95)
cone("stone", 5.9, 3.9, 0, 2.0, 1.6, 5.0)
dome(5.9, 3.9, 5.0, 1.75)
# Slim gate tower with the pointed door.
cone("stone", KX, -2.0, 0, 1.5, 1.15, 5.0)
dome(KX, -2.0, 5.0, 1.25)
box("dark", KX, -3.4, 0, 1.3, 0.5, 2.3)
# Forge on the left, quarters on the right, both leaning on the keep.
box("stone", -5.6, -0.6, 0, 4.4, 5.0, 2.7, 0.12)
gable(-5.6, -0.6, 2.7, 5.6, 5.3, 2.0, 0.12 + math.pi / 2)
box("rough", -7.6, 1.2, 0, 1.3, 1.3, 7.4, 0.12)
box("dark", -5.3, -3.2, 0, 1.8, 0.4, 1.8, 0.12)
box("wood", 6.6, -0.6, 0, 3.8, 5.6, 3.0, -0.1)
box("stone", 6.6, -0.6, 0, 4.0, 5.8, 1.3, -0.1)
gable(6.6, -0.6, 3.0, 6.4, 4.8, 2.1, -0.1 + math.pi / 2)
# Uneven curtain wall: angle in degrees, radius; the gate is at -90.
P = [(-76, 10.6), (-45, 11.6), (-10, 12.0), (28, 11.2), (62, 10.6), (95, 10.2), (130, 11.0), (165, 11.9),
     (200, 11.7), (230, 11.4), (256, 10.6)]
pts = [Vector((r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), 0)) for a, r in P]
for i, (a, b) in enumerate(zip(pts, pts[1:])):
    m, d = (a + b) / 2, b - a
    r = math.atan2(d.y, d.x)
    h = 2.5 if i % 3 else 2.9
    box("rough", m.x, m.y, 0, d.length + .6, 1.3, 0.8, r)
    box("stone", m.x, m.y, 0.8, d.length + .3, 0.8, h - 0.8, r)
    inner = m * 0.93
    box("wood", inner.x, inner.y, h - 0.9, d.length, 1.0, 0.15, r)
for i in (1, 3, 6, 8):  # squat corner towers
    cone("stone", pts[i].x, pts[i].y, 0, 1.6, 1.25, 3.6, 12)
    cone("slate", pts[i].x, pts[i].y, 3.6, 1.75, 0.1, 1.3, 12)
# Gatehouse: two unequal square towers and a timber bridge between them.
box("stone", -2.6, -10.6, 0, 2.3, 2.5, 4.6)
gable(-2.6, -10.6, 4.6, 2.9, 3.0, 1.3, 0)
box("stone", 2.7, -10.6, 0, 2.5, 2.7, 3.9)
gable(2.7, -10.6, 3.9, 3.1, 3.2, 1.3, 0)
box("wood", 0, -10.6, 3.0, 3.2, 1.6, 0.9)
box("dark", 0, -10.3, 0, 2.6, 0.3, 2.9)
# Team colour: two cloths on the gate, one big one on the keep, a canvas awning.
box("blue", -2.6, -11.9, 1.7, 1.1, 0.08, 2.3)
box("blue", 2.7, -12.0, 1.3, 1.1, 0.08, 2.1)
box("blue", 3.4, -1.55, 3.0, 1.5, 0.1, 3.0, 0.55)
o = box("blue", -3.0, -6.0, 2.0, 2.6, 2.2, 0.08)
o.rotation_euler.x = 0.25
# Stone crane, anvil block, stock.
box("wood", 7.0, -6.0, 0, 0.35, 0.35, 4.6)
o = box("wood", 5.9, -6.0, 4.3, 3.6, 0.28, 0.28)
o.rotation_euler.y = 0.3
box("stone", 4.7, -6.0, 0, 1.2, 0.9, 0.8, 0.3)
box("iron", -3.2, -6.0, 0, 0.9, 0.5, 0.7)
for x, y in ((5.6, -7.2), (6.7, -7.5), (-7.6, -5.6), (-8.2, -4.7)):
    box("rough", x, y, 0, 0.9, 0.7, 0.5, x)

bpy.ops.mesh.primitive_plane_add(size=300)
put("ground")
bpy.ops.mesh.primitive_circle_add(vertices=48, radius=12.8, fill_type="NGON", location=(0, 0, 0.02))
put("mud")
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -18, 0.02))
bpy.context.object.scale = (3.2, 13, 1)
put("mud")

SPOTS = [(-0.6, -14.0), (0.7, -15.2), (-3.4, -15.0), (4.6, -14.4), (0.4, -7.6), (-4.4, -6.6), (9.0, -13.2), (-9.5, -13.8)]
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


def shot(name, turn, ground):
    dist = ground / 2 / math.tan(math.radians(HFOV / 2))
    a = math.radians(turn)
    target = Vector((0, -1.5, 1.5))
    co.location = target + Vector((math.sin(a) * dist * math.cos(p), -math.cos(a) * dist * math.cos(p), dist * math.sin(p)))
    co.rotation_euler = (target - co.location).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = f"{OUT}/{name}.png"
    bpy.ops.render.render(write_still=True)


shot("guide-game", 0, GROUND)
shot("guide-turned", 35, 34)
shot("guide-back", 180, 34)
