"""Pictures of the light walls (T592): what the game gets, in one line with its gate.

    blender -b --factory-startup -P look_light.py -- <folder of make_light.py> <out> <stone|wood> <views,...> [pixels] [progress]

views as in look.py, and aslant (a line that turns aslant). With a progress (0 to 1) the building site stands there.
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
import kit  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
SRC, OUT, KIND, VIEWS = Path(args[0]) / args[2], args[1], args[2], args[3].split(",")
PIXELS, AT = int(args[4]) if len(args) > 4 else 1600, float(args[5]) if len(args) > 5 else None
FALL, DROP = .035, 1.2  # as in the material of the game: how long a part comes down, and from how high
scene = bpy.context.scene
DATA = {}


def model(name):
    if name in DATA:
        return DATA[name]
    file = SRC / f"{name}Site.glb"
    if AT is None or not file.exists():
        file = SRC / f"{name}.glb"
    bpy.ops.import_scene.gltf(filepath=str(file))
    o = bpy.context.selected_objects[0]
    me = o.data
    me.transform(o.matrix_world)
    if AT is not None and "Site" in file.name:
        n = len(me.loops)
        when = np.empty(n * 2, np.float32)
        me.uv_layers[1].uv.foreach_get("vector", when)
        when = when.reshape(-1, 2)
        vert = np.empty(n, int)
        me.loops.foreach_get("vertex_index", vert)
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        own = np.zeros((len(co), 2), np.float32)
        own[vert] = when
        k = np.clip((AT - own[:, 0]) / FALL, 0, 1)
        co[:, 2] += DROP * (1 - k) ** 2
        co[(AT < own[:, 0]) | (AT >= own[:, 1])] = (0, 0, -300)
        me.vertices.foreach_set("co", co.ravel())
    elif AT is not None and AT < .95:
        me = None
    bpy.data.objects.remove(o)
    DATA[name] = me
    return me


def put(what):
    for o in [o for o in scene.collection.objects if o.type == "MESH"]:
        bpy.data.objects.remove(o)
    for name, matrix in what:
        me = model(name)
        if me:
            o = bpy.data.objects.new(name, me)
            o.matrix_world = matrix
            scene.collection.objects.link(o)


def aslant():
    m, s = kit.move, 4.0
    made = [("Post", m(-10)), ("Section", m(-6)), ("Section", m(-2)), ("Post", m(2)), ("Aslant", m(2 + s, s, 0, 45)), ("Aslant", m(2 + 2 * s, 2 * s, 0, 45)), ("Post", m(2 + 3 * s, 3 * s)),
            ("Stub", m(2, 0, 0, 45)), ("Stub", m(2 + 3 * s, 3 * s, 0, 225))]
    return made + ([("Steps", m(-10)), ("Steps", m(2, 0, 0, 180))] if KIND == "stone" else [])


world = scene.world = bpy.data.worlds.new("sky")
world.use_nodes = True
back = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
back.inputs[0].default_value, back.inputs[1].default_value = (.85, .9, 1, 1), .75
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy, sun.data.angle, sun.data.color = 2.6, .15, (1, .95, .88)
scene.collection.objects.link(sun)
eye = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
scene.collection.objects.link(eye)
scene.camera, eye.data.type = eye, "ORTHO"
scene.render.engine = "CYCLES"
scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.max_bounces = 12, True, 2
scene.render.threads_mode, scene.render.threads = "FIXED", 8
scene.view_settings.view_transform = "Standard"
scene.render.film_transparent = True
for view in VIEWS:
    pitch, turn, wide, tall, mid = 0, 0, 42, 12, (0, 0, 4.2)
    if view.startswith("one-"):
        put([(view[4:], Matrix())])
        pitch, turn, wide, tall, mid = 30, 28, 11, 9, (0, 0, 3)
    elif view == "aslant":
        put(aslant())
        pitch, wide, tall, mid = 38, 32, 18, (2, 5, 2.5)
    else:
        put(kit.scene(KIND, view != "game"))
        turn = {"left": 90, "back": 180, "right": 270}.get(view, 0)
        wide = 14 if view in ("left", "right") else 42
        if view == "game":
            pitch, tall, mid = 38, 16, (0, 0, 2.5)
    a, p, s = math.radians(turn), math.radians(pitch), math.radians(turn - 40)
    way = Vector((math.sin(a) * math.cos(p), -math.cos(a) * math.cos(p), math.sin(p)))
    eye.location, eye.rotation_euler = Vector(mid) + way * 60, way.to_track_quat("Z", "Y").to_euler()
    eye.data.ortho_scale = wide
    sun.rotation_euler = Vector((math.sin(s) * .7, -math.cos(s) * .7, .75)).to_track_quat("Z", "Y").to_euler()
    scene.render.resolution_x, scene.render.resolution_y = PIXELS, round(PIXELS * tall / wide)
    scene.render.filepath = f"{OUT}/light-{KIND}-{view}{'' if AT is None else f'-{round(AT * 100):02d}'}.png"
    bpy.ops.render.render(write_still=True)
    print("DRAWN", view, flush=True)
