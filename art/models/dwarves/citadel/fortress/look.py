"""Pictures of a Citadel model from the angles of its views, to compare them (T247).

    blender -b --factory-startup --python-exit-code 1 -P look.py -- <model.glb> <out_dir> <turn>

turn: degrees that bring the gate of the model to -Y. The model is scaled to 25 m between the outer
faces of the wall. Writes front, left, back, right (30 degrees from above, no perspective, like
fortress/banana), game (38 degrees) and four close-ups, and prints the size and the triangles.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

SRC, OUT, TURN = sys.argv[sys.argv.index("--") + 1:][:3]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
bpy.context.view_layer.update()
meshes = [o for o in bpy.data.objects if o.type == "MESH"]


def bounds():
    c = [o.matrix_world @ Vector(v) for o in meshes for v in o.bound_box]
    return Vector(map(min, zip(*c))), Vector(map(max, zip(*c)))


root = bpy.data.objects.new("root", None)
bpy.context.collection.objects.link(root)
for o in [o for o in bpy.data.objects if o.parent is None and o is not root]:
    o.parent = root
root.rotation_euler.z = math.radians(float(TURN))
bpy.context.view_layer.update()
lo, hi = bounds()
AS_IS = os.environ.get("LOOK_AS_IS")  # Metres already, with the building in the middle: the stages have stock round it.
k = 1.0 if AS_IS else 25.0 / (hi.x - lo.x)
mid = Vector((0, 0, 0)) if AS_IS else (lo + hi) / 2
root.matrix_world = Matrix.Scale(k, 4) @ Matrix.Translation((-mid.x, -mid.y, 0 if AS_IS else -lo.z)) @ root.matrix_world
bpy.context.view_layer.update()
lo, hi = bounds()
tris = sum(len(p.vertices) - 2 for o in meshes for p in o.data.polygons)
print("STATS", json.dumps({"triangles": tris, "size_m": [round(v, 2) for v in hi - lo], "meshes": len(meshes)}))

s = bpy.context.scene
IDS = {}
if os.environ.get("LOOK_IDS"):  # Flat colours that tell the materials apart, for look_colors.py.
    for i, m in enumerate(sorted(bpy.data.materials, key=lambda m: m.name)):
        IDS[m.name] = [(i % 3) / 2, (i // 3 % 3) / 2, (i // 9) / 2 + .25]
        m.use_nodes = True
        t = m.node_tree
        t.nodes.clear()
        e, o = t.nodes.new("ShaderNodeEmission"), t.nodes.new("ShaderNodeOutputMaterial")
        e.inputs[0].default_value = [(v / 12.92 if v < .04045 else ((v + .055) / 1.055) ** 2.4) for v in IDS[m.name]] + [1]
        t.links.new(e.outputs[0], o.inputs[0])
s.world = bpy.data.worlds.new("w")
s.world.color = (.55, .56, .6)
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy, sun.data.angle = 3.0, 0.1
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
for o in (sun, cam):
    bpy.context.collection.objects.link(o)
s.camera = cam
cam.data.type = "ORTHO"
try:
    s.render.engine = "BLENDER_EEVEE"
except TypeError:
    s.render.engine = "BLENDER_EEVEE_NEXT"
s.view_settings.view_transform = "Standard"
s.render.film_transparent = True
s.render.resolution_x = s.render.resolution_y = 1024


def shot(name, turn, pitch, width, target):
    a, p = math.radians(turn), math.radians(pitch)
    t = Vector(target)
    cam.location = t + 80 * Vector((math.sin(a) * math.cos(p), -math.cos(a) * math.cos(p), math.sin(p)))
    cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = width
    sun.rotation_euler = (math.radians(40), 0, a - math.radians(35))
    s.render.filepath = f"{OUT}/{name}.png"
    bpy.ops.render.render(write_still=True)


PART = os.environ.get("LOOK_PART")  # "sides" or "close": the two halves can run at the same time.
for name, turn in (("front", 0), ("left", 90), ("back", 180), ("right", 270)) if PART != "close" else ():
    shot(name, turn, 30, 31, (0, 0, 4))
if IDS or PART == "sides":
    CLOSE = ()
else:
    CLOSE = (("game", 0, 38, 31, (0, 0, 4)), ("close-gate", 15, 30, 12, (0, -8, 2.5)), ("close-forge", -25, 35, 13, (-5, -2, 3.5)),
             ("close-keep", 0, 30, 12, (0, 2.2, 7)), ("low-keep", 40, 4, 14, (0, 2.2, 7)), ("close-wall", -30, 25, 8, (-5, -9, 1.5)))
for args in CLOSE:
    shot(*args)
