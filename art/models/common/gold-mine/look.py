"""Pictures of a Gold Mine model (T347).

    blender -b --factory-startup --python-exit-code 1 -P look.py -- <model.glb> <out dir> <front,corner,...> [turn] [pixels]

The angles, size and light of the approved views (build_mine.py): front, left, back, right straight on,
corner and rear from the game pitch (38 degrees), top, and close-ups gear, cart and yard. `turn`: degrees
that bring the front of a Tripo model to -Y; such a model is also scaled to the height of the mine.
A model with `level-2` or `level-3` in its name gets the frame of the views of that level and close-ups of its own (T430, T397).
"""
import math
import sys

import bpy
from mathutils import Matrix, Vector

SRC, OUT, VIEWS, *rest = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
s = bpy.context.scene
meshes = [o for o in s.objects if o.type == "MESH"]
bpy.context.view_layer.update()
if rest:
    m = Matrix.Rotation(math.radians(float(rest[0])), 4, "Z")
    c = [m @ o.matrix_world @ Vector(v) for o in meshes for v in o.bound_box]
    lo, hi = Vector(map(min, zip(*c))), Vector(map(max, zip(*c)))
    k = 7.2 / (hi.z - lo.z)
    m = Matrix.Translation((-.6, 0, 0)) @ Matrix.Scale(k, 4) @ Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)) @ m
    for o in meshes:
        o.matrix_world = m @ o.matrix_world
    print("SIZE", (hi - lo) * k)
print("TRIANGLES", sum(len(p.vertices) - 2 for o in meshes for p in o.data.polygons))
w = s.world = bpy.data.worlds.new("w")
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value, bg.inputs[1].default_value = (.80, .80, .79, 1), .80
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy, sun.data.angle = 1.9, .3
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
for o in (sun, cam):
    s.collection.objects.link(o)
s.camera, cam.data.type = cam, "ORTHO"
s.render.engine = "BLENDER_EEVEE"
s.view_settings.view_transform = "Standard"
s.render.resolution_x = s.render.resolution_y = int(rest[1]) if len(rest) > 1 else 1000
s.render.image_settings.file_format = "PNG"
s.render.film_transparent = True
TURNS = {"front": (0, 0, (-.6, 0, 3.75), 11.2), "left": (0, 90, (0, 0, 3.75), 11.2), "back": (0, 180, (-.6, 0, 3.75), 11.2), "right": (0, 270, (0, 0, 3.75), 11.2),
         "corner": (38, 45, (-.8, -.3, 3), 11.2), "rear": (38, 225, (-.8, -.3, 3), 11.2), "top": (89, 0, (-.6, 0, 0), 11.2),
         "gear": (30, 35, (0, 0, 5.2), 5), "cart": (35, 20, (-.4, -3, .8), 4.6), "yard": (38, 60, (2.2, -.8, 1.2), 5), "heap": (30, 300, (-3.4, 0, 1.6), 5.4)}

if "level-2" in SRC:
    mid = (-1.8, -1.2, 4.8)
    TURNS = {"front": (0, 0, mid, 13.3), "left": (0, 90, mid, 13.3), "back": (0, 180, mid, 13.3), "right": (0, 270, mid, 13.3),
             "corner": (38, 45, (-1.4, -.3, 3.3), 17.2), "rear": (38, 225, (-1.4, -.3, 3.3), 17.2), "top": (89, 0, (-1.8, -.8, 0), 13.3),
             "gear": (30, 35, (0, 0, 8.4), 5.4), "cart": (35, 20, (-.1, -4.5, .8), 6), "decks": (30, 50, (0, 0, 3.8), 7), "yard": (38, 60, (2.6, -.8, 1.3), 6), "heap": (30, 300, (-4.7, 0, 2.6), 7.6)}
if "level-3" in SRC:
    mid = (-1.8, -1.75, 5.85)
    TURNS = {"front": (0, 0, mid, 15.4), "left": (0, 90, mid, 15.4), "back": (0, 180, mid, 15.4), "right": (0, 270, mid, 15.4),
             "corner": (38, 45, (-1.6, -.9, 4.3), 17.8), "rear": (38, 225, (-1.6, -.9, 4.3), 17.8), "top": (89, 0, (-1.8, -1, 0), 15.4),
             "gear": (30, 35, (0, 0, 11.2), 5.6), "cart": (35, 20, (-.1, -5, .8), 7), "decks": (30, 50, (0, 0, 5), 8), "yard": (38, 60, (3, -.8, 1.4), 7), "heap": (30, 300, (-4.9, 0, 3), 8.4)}


def spot(pitch, turn):
    p, a = math.radians(pitch), math.radians(turn)
    return Vector((math.sin(a) * math.cos(p), -math.cos(a) * math.cos(p), math.sin(p)))


for v in VIEWS.split(","):
    pitch, turn, at, wide = TURNS[v]
    cam.location, cam.data.ortho_scale = Vector(at) + 40 * spot(pitch, turn), wide
    cam.rotation_euler = spot(pitch, turn).to_track_quat("Z", "Y").to_euler()
    sun.rotation_euler = spot(48, turn - 32).to_track_quat("Z", "Y").to_euler()
    s.render.filepath = f"{OUT}/{v}.png"
    bpy.ops.render.render(write_still=True)
