"""Pictures of a high detail piece of the Dwarf Hero (T575).

    blender -b --factory-startup -P show.py -- <piece.glb> <out prefix> <front: +X or -Y> [name:side:up:zoom ...]

Without places: front, left, back, right and corner. A place such as `head:0:.85:.25` looks at the piece from
`side` degrees (90 = its left), at that part of its height, with that part of its size in the frame.
"""
import math
import sys

import bpy
from mathutils import Vector

src, out, axis, *places = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
s = bpy.context.scene
pts = [o.matrix_world @ v.co for o in s.objects if o.type == "MESH" for v in o.data.vertices]
lo, hi = (Vector([f(p[i] for p in pts) for i in range(3)]) for f in (min, max))
mid, size = (lo + hi) / 2, max(hi - lo)
print("STATS", src.split("/")[-1], sum(len(p.vertices) - 2 for o in s.objects if o.type == "MESH" for p in o.data.polygons), "triangles", [round(v, 3) for v in hi - lo])
s.render.engine = next(e for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT") if e in s.render.bl_rna.properties["engine"].enum_items.keys())
s.render.resolution_x = s.render.resolution_y = 900
s.view_settings.view_transform = "Standard"
s.world = bpy.data.worlds.new("w")
s.world.use_nodes = True
bg = next(n for n in s.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value, bg.inputs[1].default_value = (.62, .62, .63, 1), .85
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = "ORTHO"
cam.data.clip_end = 100
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy, sun.data.angle = 2.2, .6
for o in (cam, sun):
    s.collection.objects.link(o)
s.camera = cam
for place in places or ("front:0:.5:1", "left:90:.5:1", "back:180:.5:1", "right:270:.5:1", "corner:35:.5:1"):
    name, side, up, zoom = place.split(":")
    a = math.radians(float(side) - (0 if axis == "+X" else 90))
    pitch = math.radians(38 if name == "corner" else 0)
    away = lambda turn, high: Vector((math.cos(a + turn) * math.cos(high), math.sin(a + turn) * math.cos(high), math.sin(high)))
    at = Vector((mid.x, mid.y, lo.z + (hi.z - lo.z) * float(up)))
    cam.location = at + away(0, pitch) * size * 3
    cam.rotation_euler = (-away(0, pitch)).to_track_quat("-Z", "Y").to_euler()
    sun.rotation_euler = (-away(-.6, .8)).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = size * 1.1 * float(zoom)
    s.render.filepath = f"{out}-{name}.png"
    bpy.ops.render.render(write_still=True)
