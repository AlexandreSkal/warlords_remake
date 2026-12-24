"""Stages, building mesh and film of the Citadel (T183).

    blender -b -P make_site.py -- stages <pictures dir> <out dir> [dir with Run.glb, Attack.glb, Idle.glb]
    PART=1/4 blender -b -P make_site.py -- film <pictures dir> <out dir> [dir with Run.glb, Attack.glb, Idle.glb]

stages  citadel-stage-1.glb, citadel-stage-2.glb and their pictures, and
        citadel-build.glb: every piece, with its hours (start, end) in the
        second texture coordinate, for the game
film    frames of the whole construction, 24 fps
"""
import json, math, os, sys
import bpy
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render, shape, works

MODE, TEX, OUT, *rest = sys.argv[sys.argv.index("--") + 1:]
WORKER = rest[0] if rest else None
SECONDS, FPS = 12, 24
bpy.ops.wm.read_factory_settings(use_empty=True)
pieces = works.everything(); mat = render.material(TEX)


def mesh(p, name, all_pieces=False):
    co, there = works.at(pieces, p, still=True); q = shape.Quads(); hours = []
    for k, c, on in zip(pieces, co, there):
        n = 8 if not all_pieces and k.kind == "brick" and k.start < p - .10 else len(c)  # buried bricks need no top or ends
        if on or all_pieces: q.co += list(np.array(k.q.co) if all_pieces else c)[:n]; q.no += k.q.no[:n]; q.uv += k.q.uv[:n]; q.tone += k.q.tone[:n]; hours += [(k.start, min(k.end, 1.01))] * n
    o = shape.to_object(q, name, bpy); o.data.materials.append(mat)
    if all_pieces: o.data.uv_layers.new(name="Hours").data.foreach_set("uv", np.array(hours, np.float32).ravel())
    return o


def export(o, path):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format="GLB", export_tangents=True, export_image_format="JPEG", export_image_quality=90)
    o.data.calc_loop_triangles(); return len(o.data.loop_triangles)


# where the masons stand: x, y, turn (degrees, 0 looks at the camera), from, until, clip, first frame.
# The clips are those of the Dwarf Runner until there are clips for building work.
JOBS = [(-4.9, -8.7, 180, .03, .93, "Attack", 0), (-2.2, -7.4, 150, 0, 1.1, "Idle", 5), (3.0, -7.6, 200, .02, 1.1, "Idle", 20), (9.6, -7.4, 270, .03, .9, "Attack", 9),
        (12.95, -1.0, 90, .10, .93, "Run", 0), (8.9, -4.6, 150, .06, 1.1, "Idle", 33), (-7.6, -4.9, 135, .03, 1.1, "Attack", 17)]


def workers():
    if not WORKER: return []
    clips = {}
    for clip in sorted({j[5] for j in JOBS}):
        before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(WORKER, clip + ".glb")); new = [o for o in bpy.data.objects if o not in before]
        body = [o for o in new if o.type == "MESH" and o.find_armature()]; act = max(bpy.data.actions, key=lambda a: a.frame_range[1]); a, b = map(int, act.frame_range); clips[clip] = []
        for f in range(a, b):
            bpy.context.scene.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); m = bpy.data.meshes.new_from_object(body[0].evaluated_get(dg)); m.transform(body[0].matrix_world); clips[clip].append(m)
        for o in new: bpy.data.objects.remove(o)
        for x in list(bpy.data.actions): bpy.data.actions.remove(x)
    zs = [v.co.z for v in clips["Idle"][0].vertices]; k = 1.40 / (max(zs) - min(zs)); print("WORKER", {c: len(m) for c, m in clips.items()}, "scale", round(k, 3))
    out = []
    for x, y, turn, a, b, clip, first in JOBS:
        o = bpy.data.objects.new("mason", clips[clip][0]); bpy.context.scene.collection.objects.link(o)
        o.location = (x, y, -min(zs) * k + (.24 if clip == "Run" else 0)); o.scale = (k, k, k); o.rotation_euler.z = math.radians(turn); out.append((o, a, b, clips[clip], first))
    return out


def pose(team, frame, p):
    for o, a, b, clip, first in team:
        o.data = clip[(frame + first) % len(clip)]; o.hide_render = not a <= p < b


if MODE == "stages":  # VIEWS=game,back limits the pictures and skips the export
    stats = {}; VIEWS = os.environ.get("VIEWS")
    for name, p in () if VIEWS else works.STAGES.items():
        o = mesh(p, "Citadel " + name); stats[name] = export(o, os.path.join(OUT, f"citadel-{name}.glb")); bpy.data.objects.remove(o)
    if not VIEWS: o = mesh(1, "Citadel build", True); stats["build"] = export(o, os.path.join(OUT, "citadel-build.glb")); bpy.data.objects.remove(o)
    s, cam = render.stage(1280, 800, TEX); team = workers()
    for name, p in works.STAGES.items():
        o = mesh(p, name); pose(team, 8, p)
        for view, target, az, pitch, across in (("game", (.6, -1.6, 1.2), 0, 38, 31), ("back", (.6, 0, 1.2), 180, 38, 31), ("close", (-1, -4, 1.6), -24, 24, 15), ("crane", (9, -2, 3.2), 28, 18, 17)):
            if VIEWS and view not in VIEWS.split(","): continue
            render.look(cam, target, az, pitch, across); render.shot(os.path.join(OUT, f"{name}-{view}.png"))
        bpy.data.objects.remove(o)
    print("STATS " + json.dumps(stats))
else:
    s, cam = render.stage(1280, 720, TEX); render.look(cam, (.6, -1.4, 1.6), 0, 38, 33); team = workers()
    q = shape.Quads()
    for k in pieces: q.join(k.q)
    o = shape.to_object(q, "site", bpy); o.data.materials.append(mat)
    lamps = render.lamps(shape.lights(), .5)
    part, of = map(int, os.environ.get("PART", "1/1").split("/")); total = SECONDS * FPS
    # two seconds more on the finished building
    for f in range(part - 1, total + 2 * FPS, of):
        if f < int(os.environ.get("FIRST", 0)): continue  # redo only the end
        p = min(1, f / total); co, _ = works.at(pieces, p)
        o.data.vertices.foreach_set("co", np.concatenate(co).astype(np.float32).ravel()); o.data.update()
        pose(team, f, p)
        for l, (kind, _, k) in zip(lamps, shape.lights()): l.hide_render = p < {"window": .81, "torch": .93}[kind]
        render.shot(os.path.join(OUT, f"frame-{f:04d}.png"))
