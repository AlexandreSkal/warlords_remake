"""Scale guide for the Dwarf Citadel: plain blocks seen by the game camera (T171).

    blender -b --factory-startup -P blockout.py -- <dwarf.glb> <out_dir>

Metres. Camera as in Unreal (T143): pitch 38, horizontal FOV 54, 40 m of
ground across the middle of the screen. The dwarves are 1.40 m tall. Renders
level 1 from the front and the back, and level 5 to check that it still fits.
"""
import math
import sys

import bpy
from mathutils import Vector

DWARF, OUT = sys.argv[-2:]
PITCH, HFOV, GROUND, HEIGHT = 38, 54, 40.0, 1.40
SCALE = 1.2  # of the building blocks below: level 1 is about 14 m wide, 6.5 m high
SPOTS = [(-8, -8), (-6.5, -8.6), (-5, -8), (-1.8, -10), (1.9, -6.6), (5, -9), (6.5, -8.2), (10, -4)]


def material(name, color):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    node = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    node.inputs["Base Color"].default_value = (*color, 1)
    node.inputs["Roughness"].default_value = 0.8
    return m


def put(o, mat, parts):
    o.data.materials.clear()
    o.data.materials.append(mat)
    parts.append(o)


def tower(parts, x, y, base, top, height, dome=True):
    """A tapering round body (radii in metres) with an iron dome."""
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=base, radius2=top, depth=height, location=(x, y, height / 2))
    put(bpy.context.object, M["wall"], parts)
    if dome:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=top * 1.03, location=(x, y, height))
        put(bpy.context.object, M["iron"], parts)


def citadel(level):
    parts = []
    tower(parts, 0, 0, 4.0, 2.8, 5.2, dome=False)
    bpy.ops.mesh.primitive_torus_add(major_radius=2.75, minor_radius=0.22, location=(0, 0, 5.25))
    put(bpy.context.object, M["blue"], parts)
    side = (2.4, 1.5, 4.6) if level >= 3 else (2.1, 1.15, 3.3)
    for s in (-1, 1):
        tower(parts, s * 3.9, 0.3, *side)
    tower(parts, 0, -3.5, 1.0, 0.75, 3.9)
    bpy.ops.mesh.primitive_cube_add(location=(0, -4.35, 1.0))
    bpy.context.object.scale = (0.6, 0.25, 1.0)  # door: 2.4 m high
    put(bpy.context.object, M["door"], parts)
    if level == 1:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.6, location=(0, 0, 5.2))
        put(bpy.context.object, M["iron"], parts)
    else:
        tower(parts, 0, 0, 2.1, 1.4, 7.4)
        for x in (-1, 1):
            for y in (-1, 1):
                tower(parts, x * 5.6, y * 4.6, 1.3, 0.85, 2.8)
    for o in parts:
        o.location *= SCALE
        o.scale *= SCALE
    return parts


bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()
M = {k: material(k, c) for k, c in {"wall": (.33, .22, .13), "iron": (.12, .12, .13), "blue": (.03, .11, .4),
                                    "door": (.04, .02, .01), "ground": (.16, .17, .08)}.items()}
bpy.ops.mesh.primitive_plane_add(size=300)
bpy.context.object.data.materials.append(M["ground"])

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
    root.rotation_euler.z = 0.5 * math.sin(i * 7)

sun = bpy.data.lights.new("sun", "SUN")
sun.energy = 4
so = bpy.data.objects.new("sun", sun)
so.rotation_euler = (math.radians(45), 0, math.radians(-50))
bpy.context.collection.objects.link(so)
world = bpy.data.worlds.new("w")
bpy.context.scene.world = world
world.color = (.35, .35, .38)

cam = bpy.data.cameras.new("cam")
cam.angle = math.radians(HFOV)
co = bpy.data.objects.new("cam", cam)
bpy.context.collection.objects.link(co)
s = bpy.context.scene
s.camera = co
s.render.resolution_x, s.render.resolution_y = 1536, 864
try:
    s.render.engine = "BLENDER_EEVEE"
except TypeError:
    s.render.engine = "BLENDER_EEVEE_NEXT"
s.view_settings.view_transform = "Standard"
dist = GROUND / 2 / math.tan(math.radians(HFOV / 2))
p = math.radians(PITCH)


def shot(name, back=False):
    side = 1 if back else -1
    target = Vector((0, -3.5 * (-1 if back else 1), 0))
    co.location = target + Vector((0, side * dist * math.cos(p), dist * math.sin(p)))
    co.rotation_euler = (target - co.location).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = f"{OUT}/{name}.png"
    bpy.ops.render.render(write_still=True)


for level in (1, 5):
    parts = citadel(level)
    shot(f"guide-level-{level}")
    if level == 1:
        shot("guide-level-1-back", back=True)
    for o in parts:
        bpy.data.objects.remove(o)
