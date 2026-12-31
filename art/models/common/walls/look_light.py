"""Pictures of the light walls (T592): what the game gets, in one line with its gate.

    blender -b --factory-startup -P look_light.py -- <folder of make_light.py> <out> <stone|wood|bone|elf> <views,...> [pixels] [progress]

views as in look.py, and aslant (a line that turns aslant). With a progress (0 to 1) the building site stands there.
film: the whole work, a picture for each of its FRAMES. glb: the line with its gate as one model, for the Hub.
card and card-gate: the pictures on the cards of the match, content/ui/pictures/.
"""
import json
import math
import os
import sys
from pathlib import Path

import bmesh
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
RAW, DATA, LOOK = {}, {}, []
FRAMES = 96  # of 4 s of film; the last quarter shows the finished wall


def raw(name):
    """The mesh of a file and the hours of its points, or None for one that has none."""
    if name not in RAW:
        bpy.ops.import_scene.gltf(filepath=str(SRC / f"{name}.glb"))
        o = bpy.context.selected_objects[0]
        me = o.data
        me.transform(o.matrix_world)
        LOOK.append(me.materials[0])
        me.materials[0] = LOOK[0]  # every file brings the same pictures
        hours = None
        if name.endswith("Site"):
            when, vert = np.empty(len(me.loops) * 2, np.float32), np.empty(len(me.loops), int)
            me.uv_layers[1].uv.foreach_get("vector", when)
            me.loops.foreach_get("vertex_index", vert)
            hours = np.zeros((len(me.vertices), 2), np.float32)
            hours[vert] = when.reshape(-1, 2)
        bpy.data.objects.remove(o)
        RAW[name] = me, hours
    return RAW[name]


def model(name):
    if name in DATA:
        return DATA[name]
    site = AT is not None and (SRC / f"{name}Site.glb").exists()
    me, own = raw(name + "Site" if site else name)
    if site:
        me = me.copy()
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        k = np.clip((AT - own[:, 0]) / FALL, 0, 1)
        co[2::3] += DROP * (1 - k) ** 2 * ("film" in VIEWS)                     # in a still what comes down lies already
        me.vertices.foreach_set("co", co)
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.flatnonzero((AT < own[:, 0]) | (AT >= own[:, 1]))], context="VERTS")
        bm.to_mesh(me)
        bm.free()
    elif AT is not None and AT < .95:
        me = None
    DATA[name] = me
    return me


def put(what):
    for o in [o for o in scene.collection.objects if o.type == "MESH" and not o.name.startswith(("ground", "figure"))]:
        bpy.data.objects.remove(o)
    for name, matrix in what:
        me = model(name)
        if me:
            o = bpy.data.objects.new(name, me)
            o.matrix_world = matrix
            scene.collection.objects.link(o)


def card(gate):
    m = kit.move
    if gate:
        w = kit.WIDE if KIND == "wood" else kit.OPEN
        return [("Post", m(-6)), ("Gate", m()), ("Post", m(6)), ("Leaf", m(-w, .35, turn=62)), ("Leaf", m(w, .35, turn=118))] + ([("Brazier", m(-6)), ("Brazier", m(6))] if KIND in kit.STONE else [])
    return [("Post", m(-4)), ("Section", m()), ("Section", m(4)), ("Section", m(8))] + ([("Steps", m(-4)), *(("Merlon", m(-4, turn=q)) for q in (0, 180, 270))] if KIND in kit.STONE else [])


def aslant():
    m, s = kit.move, 4.0
    made = [("Post", m(-10)), ("Section", m(-6)), ("Section", m(-2)), ("Post", m(2)), ("Aslant", m(2 + s, s, 0, 45)), ("Aslant", m(2 + 2 * s, 2 * s, 0, 45)), ("Post", m(2 + 3 * s, 3 * s)),
            ("Stub", m(2, 0, 0, 45)), ("Stub", m(2 + 3 * s, 3 * s, 0, 225))]
    return made + ([("Steps", m(-10)), ("Steps", m(2, 0, 0, 180))] if KIND in kit.STONE else [])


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


def ground():
    """Dark earth with grass, for the pictures in the camera of the match; figures: FIGURE=<glb>,<metres of the art> in the environment."""
    me = bpy.data.meshes.new("ground")
    me.from_pydata([(-90, -90, 0), (90, -90, 0), (90, 90, 0), (-90, 90, 0)], [], [(0, 1, 2, 3)])
    n = kit.solid.Nodes("ground")
    c = n.mix(n.ramp(n.noise(.35, 6), .42, .60), (.075, .055, .036, 1), (.085, .095, .035, 1))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(5, 8), .4, .7), .5), c, (.040, .036, .018, 1))
    me.materials.append(n.finish(c, 1, 0, n.noise(4, 8), .8, .08))
    made = [bpy.data.objects.new("ground", me)]
    scene.collection.objects.link(made[0])
    if os.environ.get("FIGURE"):
        file, high = os.environ["FIGURE"].split(",")
        old = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=file)
        scene.frame_set(1)
        posed = bpy.context.evaluated_depsgraph_get()                       # in the first pose of its clip
        body = []
        for o in [o for o in bpy.data.objects if o not in old]:
            o.hide_render = True
            if o.type == "MESH" and len(o.data.vertices) > 100:
                body.append(bpy.data.objects.new("posed", bpy.data.meshes.new_from_object(o.evaluated_get(posed), depsgraph=posed)))
                body[-1].matrix_world = o.matrix_world
        co = np.array([o.matrix_world @ v.co for o in body for v in o.data.vertices])
        for x, y, turn in ((-9, -7, -20), (0, -9, 25), (9.5, -4, 160), (-3, 6, 0)):
            k = kit.move(x, y, 0, turn) @ Matrix.Scale(float(high) / np.ptp(co[:, 2]), 4) @ Matrix.Translation((-co[:, 0].mean(), -co[:, 1].mean(), -co[:, 2].min()))
            for o in body:
                c = bpy.data.objects.new("figure", o.data)
                c.matrix_world = k @ o.matrix_world
                scene.collection.objects.link(c)
    return made


def film():
    global AT
    land = None  # the bone wall is filmed on the ground, bent and with its gate
    scene.cycles.samples, scene.render.film_transparent = 8, False
    back.inputs[0].default_value, back.inputs[1].default_value = (.5, .6, .45, 1), .6
    first, last = map(int, os.environ.get("FILM", f"0 {FRAMES}").split())  # a part of it, to draw two side by side
    for frame in range(first, last):
        AT = min(1, frame / (FRAMES * .75))
        AT = None if AT == 1 else AT
        DATA.clear()
        put(kit.yard(True) if KIND == "bone" else kit.scene(KIND, False))
        land = land or (KIND == "bone" and ground())
        scene.render.filepath = f"{OUT}/film-{KIND}/{frame:03d}.png"
        bpy.ops.render.render(write_still=True)


for view in VIEWS:
    if view == "glb":
        put(kit.scene(KIND, True))
        name = f"walls-{KIND}-{'light' if AT is None else f'stage-{1 if AT < .4 else 2}'}.glb"
        bpy.ops.object.select_all(action="DESELECT")
        for o in scene.collection.objects:
            o.select_set(o.type == "MESH")
        bpy.ops.export_scene.gltf(filepath=f"{OUT}/{name}", use_selection=True, export_format="GLB", export_image_format="JPEG", export_image_quality=90)
        print("MADE", name, sum(len(p.vertices) - 2 for o in scene.collection.objects if o.type == "MESH" for p in o.data.polygons), "triangles", flush=True)
        continue
    pitch, turn, wide, tall, mid = 0, 0, 42, 12, (0, 0, 4.2)
    scene.render.film_transparent = True
    if view.startswith("one-"):
        put([(view[4:], Matrix())])
        pitch, turn, wide, tall, mid = 30, 28, 11, 9, (0, 0, 3)
    elif view.startswith("card"):
        put(card(view == "card-gate"))
        pitch, turn = 28, 32 if view == "card-gate" else -38
        wide, tall, mid = (15.5, 15.5, (0, 0, 3.2)) if view == "card-gate" else (10, 10, (-2, 0, 3.1))
    elif view.startswith("gate:"):  # gate:<turn>: a gate with its leaves half open, whole; gate:shut<turn>: closed between two blocks, in the camera of the match
        shut = view[5:].startswith("shut")
        put([(name, matrix) for name, matrix in card(True) if name == "Gate"] + [("Leaf", kit.move(-kit.OPEN, .35, turn=0 if shut else 28)), ("Leaf", kit.move(kit.OPEN, .35, turn=180 if shut else 152))] + ([("Post", kit.move(-6)), ("Post", kit.move(6))] if shut else []))
        pitch, turn, wide, tall, mid = (38, int(view[9:]), 17, 13, (0, 0, 2.4)) if shut else (24, int(view[5:]), 11, 10, (0, 0, 3.2))
    elif view.startswith("sheet") or view == "sides":  # as in look.py
        turn = int(view[6:] or -45) if view != "sides" else 0
        put(kit.sides() if view == "sides" else kit.sheet(turn))
        pitch, wide, tall, mid = (0, 28, 8, (0, 0, 3.2)) if view == "sides" else (0 if turn == 0 else 34, 23, 12, (0, 0, 2.6))
    elif view.startswith("yard"):  # yard:<turn>: a bent wall on the ground, in the camera of the match
        turn = int(view[5:] or 0)
        put(kit.yard())
        ground()
        pitch, wide, tall, mid = 38, 35, 22, (-1, 5, 1.5)
        scene.render.film_transparent = False
    elif view == "aslant":
        put(aslant())
        pitch, wide, tall, mid = 38, 32, 18, (2, 5, 2.5)
    else:
        put(kit.scene(KIND, view not in ("game", "film")))
        turn = {"left": 90, "back": 180, "right": 270}.get(view, 0)
        wide = 14 if view in ("left", "right") else 42
        if view in ("game", "film"):
            pitch, tall, mid = 38, 16, (0, 0, 2.5)
        if view == "film" and KIND == "bone":
            turn, wide, tall, mid = -25, 40, 22.5, (-3, 6, 1.5)
    a, p, s = math.radians(turn), math.radians(pitch), math.radians(turn - 40)
    way = Vector((math.sin(a) * math.cos(p), -math.cos(a) * math.cos(p), math.sin(p)))
    eye.location, eye.rotation_euler = Vector(mid) + way * 60, way.to_track_quat("Z", "Y").to_euler()
    eye.data.ortho_scale = wide
    sun.rotation_euler = Vector((math.sin(s) * .7, -math.cos(s) * .7, .75)).to_track_quat("Z", "Y").to_euler()
    scene.render.resolution_x, scene.render.resolution_y = PIXELS, round(PIXELS * tall / wide)
    scene.render.filepath = f"{OUT}/light-{KIND}-{view.replace(chr(58), chr(95))}{'' if AT is None else f'-{round(AT * 100):02d}'}.png"
    film() if view == "film" else bpy.ops.render.render(write_still=True)
    print("DRAWN", view, flush=True)
