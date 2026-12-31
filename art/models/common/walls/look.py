"""Pictures of the detailed walls (T592), from the pieces of kit.py.

    blender -b --factory-startup -P look.py -- <textures> <out> <stone|wood|bone|elf> <views,...> [pixels] [samples]

views: sheet:<turn> and sides (the bone wall), front, left, back, right (straight on), game (38 degrees, gate open) or one-<Mesh> (a single piece).
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
import kit  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
TEX, OUT, KIND, VIEWS = args[0], args[1], args[2], args[3].split(",")
PIXELS, SAMPLES = int((args + ["1600"])[4]) if len(args) > 4 else 1600, int(args[5]) if len(args) > 5 else 24
kit.materials(TEX, KIND)
MESHES = kit.meshes(KIND)
scene = bpy.context.scene
for o in list(scene.collection.objects):  # the samples; only what is placed is seen
    scene.collection.objects.unlink(o)


def sheet(mesh):
    """One collection for each mesh, to be placed as often as needed."""
    c = bpy.data.collections.new(mesh)
    for p in MESHES[mesh][0]:
        for o in p.part.objects:
            n = o.copy()
            n.matrix_world = p.matrix @ o.matrix_world
            c.objects.link(n)
    return c


SHEETS = {m: sheet(m) for m in MESHES}
root = bpy.data.collections.new("set")
scene.collection.children.link(root)


def put(what):
    for o in list(root.objects):
        bpy.data.objects.remove(o)
    for mesh, matrix in what:
        o = bpy.data.objects.new(mesh, None)
        o.instance_type, o.instance_collection, o.matrix_world = "COLLECTION", SHEETS[mesh], matrix
        root.objects.link(o)


world = scene.world = bpy.data.worlds.new("sky")
world.use_nodes = True
back = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
back.inputs[0].default_value, back.inputs[1].default_value = (.85, .9, 1, 1), .75
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy, sun.data.angle, sun.data.color = 2.6, .15, (1, .95, .88)
scene.collection.objects.link(sun)
eye = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
scene.collection.objects.link(eye)
scene.camera = eye
eye.data.type = "ORTHO"
scene.render.engine = "CYCLES"
scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.max_bounces = SAMPLES, True, 3
scene.render.threads_mode, scene.render.threads = "FIXED", 10
scene.view_settings.view_transform = "Standard"
scene.render.film_transparent = True

for view in VIEWS:
    pitch, turn, wide, tall, mid = 0, 0, 42, 12, (0, 0, 4.2)
    if view.startswith("one-"):
        put([(view[4:], Matrix())])
        pitch, turn, wide, tall, mid = 30, 28, 11, 9, (0, 0, 3)
    elif view.startswith("sheet"):      # sheet:<turn>, sides: the figures of the bone wall (T692)
        turn = int(view[6:] or -45)
        put(kit.sheet(turn))
        pitch, wide, tall, mid = 0 if turn == 0 else 34, 23, 12, (0, 0, 2.6)
    elif view == "sides":
        put(kit.sides())
        wide, tall, mid = 28, 8, (0, 0, 3.2)
    else:
        put(kit.scene(KIND, view != "game"))
        turn = {"left": 90, "back": 180, "right": 270}.get(view, 0)
        if view in ("left", "right"):
            wide = 14
        if view == "game":
            pitch, tall, mid = 38, 16, (0, 0, 2.5)
    a, p = math.radians(turn), math.radians(pitch)
    way = Vector((math.sin(a) * math.cos(p), -math.cos(a) * math.cos(p), math.sin(p)))
    eye.location, eye.rotation_euler = Vector(mid) + way * 60, way.to_track_quat("Z", "Y").to_euler()
    eye.data.ortho_scale = wide
    s = math.radians(turn - 40)
    sun.rotation_euler = Vector((math.sin(s) * .7, -math.cos(s) * .7, .75)).to_track_quat("Z", "Y").to_euler()
    scene.render.resolution_x, scene.render.resolution_y = PIXELS, round(PIXELS * tall / wide)
    scene.render.filepath = f"{OUT}/{KIND}-{view.replace(chr(58), chr(95))}.png"
    bpy.ops.render.render(write_still=True)
    print("DRAWN", view, flush=True)
