"""Scale guide of the Dwarf Tower: plain blocks seen by the game camera (T294).

    blender -b --factory-startup -P blockout.py -- <dwarf.glb> <out_dir> [modern]

"modern" is option C of round 2 (T339): slate skirts behind the caps and a small
stair turret with the door, both like the keep of the Citadel VA06.

Metres, front -Y, ground at 0. Game camera: pitch 38, horizontal FOV 54, 40 m
of ground across the middle, as in Unreal (T143). Sizes were
measured on the WBC2 sprite BWTD, with the foot 4.2 m wide so that the widest
ring stays inside the 3 x 3 cells (6 m). Dwarves are 1.40 m.
Writes guide-game.png, guide-game-back.png and, on white, view-front.png,
view-high-front.png and view-high-back.png, joined side by side:
    magick view-front.png view-high-front.png view-high-back.png -background white -alpha remove +append guide-sheet.png
"""
import math
import sys

import bpy
from mathutils import Vector

DWARF, OUT, *variant = sys.argv[sys.argv.index("--") + 1:]
MODERN = "modern" in variant
PITCH, HFOV, GROUND, HEIGHT = 38, 54, 40.0, 1.40
SPOTS = [(-4.6, -2.6), (-3.2, -4.4), (-0.9, -5.0), (1.5, -4.2), (4.2, -3.0), (6.4, -0.5), (-6.8, 1.0), (3.4, 4.6)]
BRACKETS, WINDOWS = 24, 8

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
    "wall": (.33, .22, .13), "bracket": (.24, .14, .08), "cap": (.5, .33, .19), "iron": (.07, .07, .08),
    "blue": (.03, .11, .4), "frame": (.75, .27, .06), "dark": (.01, .008, .006), "ground": (.13, .15, .07), "slate": (.10, .12, .14)}.items()}


def paint(mat):
    o = bpy.context.object
    o.data.materials.clear()
    o.data.materials.append(M[mat])
    return o


def drum(mat, z0, z1, r0, r1):
    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=r0, radius2=r1, depth=z1 - z0, location=(0, 0, (z0 + z1) / 2))
    return paint(mat)


def ring_of_brackets(z0, z1, r0, r1):
    """Separate upright brackets leaning outwards, each with a paler block on top."""
    lean = math.atan2(r1 - r0, z1 - z0)
    for i in range(BRACKETS):
        a = 2 * math.pi * i / BRACKETS
        out = Vector((math.sin(a), -math.cos(a), 0))
        for mat, z, r, h, d, w in (("bracket", (z0 + z1) / 2, (r0 + r1) / 2, z1 - z0, 0.30, 0.48),
                                ("cap", z1 + 0.10, r1 - 0.02, 0.24, 0.34, 0.34)):
            bpy.ops.mesh.primitive_cube_add(size=1, location=out * (r - 0.12) + Vector((0, 0, z)))
            o = paint(mat)
            o.scale = (w, d, h)
            o.rotation_euler = (lean, 0, a)


def ring_of_windows(z0, z1, r):
    """Tall almond openings: a thick copper frame round a black slot."""
    for i in range(WINDOWS):
        a = 2 * math.pi * i / WINDOWS
        out = Vector((math.sin(a), -math.cos(a), 0))
        for mat, w, h, d in (("frame", 0.25, (z1 - z0) / 2, 0.10), ("dark", 0.13, (z1 - z0) / 2 - 0.18, 0.13)):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=out * r + Vector((0, 0, (z0 + z1) / 2)))
            o = paint(mat)
            o.scale = (w, d, h)
            o.rotation_euler.z = a


drum("wall", 0, 3.4, 2.10, 2.08)
drum("blue", 1.5, 2.05, 2.16, 2.16)
ring_of_brackets(2.05, 3.25, 2.15, 2.42)
drum("wall", 3.3, 7.4, 2.02, 1.88)
ring_of_windows(3.6, 4.8, 1.98)
drum("blue", 5.8, 6.3, 1.98, 1.96)
ring_of_brackets(6.3, 7.35, 1.95, 2.20)
drum("wall", 7.3, 9.6, 1.84, 1.68)
ring_of_windows(7.7, 8.7, 1.78)
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1.70, location=(0, 0, 9.8))
paint("iron")
if MODERN:
    drum("slate", 3.30, 3.62, 2.36, 2.02)
    drum("slate", 7.40, 7.68, 2.16, 1.82)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.95, depth=2.5, location=(0, -2.0, 1.25))
    paint("wall")
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1.0, location=(0, -2.0, 2.5))
    paint("iron").scale.z = 0.85
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -2.92, 0.8))
    paint("dark").scale = (0.8, 0.12, 1.6)

bpy.ops.mesh.primitive_plane_add(size=300)
ground = paint("ground")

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
    root.rotation_euler.z = 0.8 * math.sin(i * 7)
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


def shot(name, pitch, back, target, dist, size):
    p, side = math.radians(pitch), 1 if back else -1
    co.location = Vector(target) + Vector((0, side * dist * math.cos(p), dist * math.sin(p)))
    co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
    s.render.resolution_x, s.render.resolution_y = size
    s.render.filepath = f"{OUT}/{name}.png"
    bpy.ops.render.render(write_still=True)


cam.angle = math.radians(HFOV)
far = GROUND / 2 / math.tan(math.radians(HFOV / 2))
shot("guide-game", PITCH, False, (0, 4.5, 0), far, (1536, 864))
shot("guide-game-back", PITCH, True, (0, -4.5, 0), far, (1536, 864))

for o in dwarves + [ground]:
    o.hide_render = True
s.render.film_transparent = True
so.rotation_euler = (math.radians(35), 0, 0)
cam.type, cam.ortho_scale = "ORTHO", 13.0
for name, pitch, back in (("view-front", 0, False), ("view-high-front", PITCH, False), ("view-high-back", PITCH, True)):
    so.rotation_euler.z = math.pi if back else 0.0  # light from the side of the camera
    shot(name, pitch, back, (0, 0, 5.75), 60, (512, 1024))
