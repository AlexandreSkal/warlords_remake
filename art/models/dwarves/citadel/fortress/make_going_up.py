"""The Citadel going up: mesh for the game and film (T350). Hours and movement come from going_up.py.

    B="blender -b --factory-startup --python-exit-code 1 -P make_going_up.py --"
    $B mesh  <pictures of light_bake.py> <work dir>                                   citadel-going-up.npz, for the rest
    $B glb   <pictures> <work dir>                                                    citadel-going-up.glb and .json
    PART=1/4 $B film <pictures> <work dir> <dir with ground_*.jpg> <clips of the Smith>   frames of the film
    PART=1/4 $B back ...                                                              stops, runs backwards, goes on
    AT=.30,.56 $B still ...                                                           single moments

The GLB has every piece at its place. UV2: start, end. UV3: x, y of where it comes from. UV4: z of it and how long
it takes. Alpha of the colour: kind / 8 (KINDS). The numbers of the crane are in the JSON.
"""
import glob
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import going_up as up
import light_shape as light
import render

MODE, TEX, OUT, *rest = sys.argv[sys.argv.index("--") + 1:]
FPS, SECONDS, HOLD = 24, 24, 3
DATA = os.path.join(OUT, "citadel-going-up.npz")
FIELDS = ("co", "no", "uv", "tone", "start", "end", "dur", "path", "kind")
bpy.ops.wm.read_factory_settings(use_empty=True)


# ---------------------------------------------------------------- shade
def shade(co, no, off, tree):
    """How much sky each corner sees up to 3.5 m around, as make_light.py does it."""
    k = np.arange(24) + .5
    z, turn = np.sqrt(1 - k / 24), k * math.pi * (1 + 5 ** .5)
    rays = np.stack([np.sqrt(1 - z * z) * np.cos(turn), np.sqrt(1 - z * z) * np.sin(turn), z], 1)
    P = co * .94 + co.mean(1, keepdims=True) * .06 + no * off[:, None, None]
    row = np.concatenate([P.reshape(-1, 3).round(3), no.reshape(-1, 3).round(2)], 1)
    row, back = np.unique(row, axis=0, return_inverse=True)
    out = np.ones(len(row))
    for i, r in enumerate(row):
        d = r[3:]
        x = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))
        x /= np.linalg.norm(x)
        start, near = Vector(r[:3]), 0
        for ray in (rays @ np.stack([x, np.cross(d, x), d])).tolist():
            hit = tree.ray_cast(start, ray, 3.5)[3]
            near += 0 if hit is None else (1 - hit / 3.5) ** .7
        out[i] = 1 - .68 * max(0, near / len(rays) - .12)
    return out[back.reshape(-1)].reshape(len(co), 4)


def tones(w):
    tree = lambda co: BVHTree.FromPolygons(co.reshape(-1, 3).tolist(), np.arange(len(co) * 4).reshape(-1, 4).tolist())
    out = np.ones((len(w.co), 4))
    off = np.where(w.what == "roof", .22, .05)
    last = (w.final > 0) | (w.what == "wall")
    out[last] = shade(w.co[last], w.no[last], off[last], tree(w.co[w.there(1) & (w.what != "inner")]))
    # What is only seen during the work takes its shade from the site as it is then.
    moments = (.12, .22, .30, .43, .56, .65, .72, .83)
    c = w.co.mean(1)
    stock = (w.what == "wood") & (c[:, 1] < -10.2) & (abs(c[:, 0]) > 6)  # The lower stones as they lie when the upper ones are used.
    when = np.minimum(np.searchsorted(moments, np.where(stock, w.end - .1, w.start + .02)), len(moments) - 1)
    for i, p in enumerate(moments):
        use = ~last & (when == i)
        if use.any():
            out[use] = shade(w.co[use], w.no[use], off[use], tree(w.at(p)[w.there(p)]))
    out[np.isin(w.what, ("door", "light"))] = np.maximum(out[np.isin(w.what, ("door", "light"))], .9)
    return np.clip(out * w.tone[:, None], 0, 1)


# ---------------------------------------------------------------- mesh
def to_object(name, d, extra=False):
    n = len(d["co"])
    me = bpy.data.meshes.new(name)
    me.from_pydata(d["co"].reshape(-1, 3).tolist(), [], np.arange(n * 4).reshape(-1, 4).tolist(), shade_flat=False)
    me.uv_layers.new(name="UVMap").uv.foreach_set("vector", d["uv"].astype(np.float32).ravel())
    if extra:
        path = d["path"]
        for title, a, b in (("Hours", d["start"], d["end"]), ("Path", path[:, 0], path[:, 1]), ("More", path[:, 2], d["dur"])):
            me.uv_layers.new(name=title).uv.foreach_set("vector", np.repeat(np.stack([a, b], 1), 4, 0).astype(np.float32).ravel())
    tone = np.ones((n * 4, 4), np.float32)
    tone[:, :3] = d["tone"].reshape(-1, 1)
    if extra:
        tone[:, 3] = np.repeat(d["kind"] / 8, 4)
    me.color_attributes.new("Tone", "BYTE_COLOR", "POINT").data.foreach_set("color", tone.ravel())
    me.materials.append(render.material(TEX, 1.6))
    me.normals_split_custom_set(d["no"].reshape(-1, 3).tolist())
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def mesh():
    w = up.everything()
    d = {k: getattr(w, k) for k in FIELDS}
    old = dict(np.load(DATA)) if os.path.exists(DATA) and os.environ.get("KEEP_SHADE") else None
    same = old is not None and np.array_equal(old["co"], d["co"]) and np.array_equal(old["no"], d["no"])
    d["tone"] = old["tone"] if same else tones(w)  # KEEP_SHADE=1: enough when only hours changed.
    np.savez(DATA, **d)
    print("STATS shaded")


def glb():
    d = dict(np.load(DATA))
    o = to_object("citadel-going-up", d, True)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    path = os.path.join(OUT, "citadel-going-up.glb")
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format="GLB", export_tangents=True, export_image_format="JPEG", export_image_quality=88)
    o.data.calc_loop_triangles()
    info = {"stages": up.STAGES, "kinds": up.KINDS, "crane": {"mast": light.MAST.tolist(), "tip": light.TIP.tolist(), "wheel": light.WHEEL.tolist(), "cycle": up.CYCLE, "atStage": up.AT_STAGE, "pick": up.PICK},
            "triangles": len(o.data.loop_triangles), "pieces": len(np.unique(np.concatenate([d["start"][:, None], d["path"], d["end"][:, None]], 1), axis=0))}
    json.dump(info, open(path[:-4] + ".json", "w"), indent=1)
    print("STATS", json.dumps(info), os.path.getsize(path) >> 20, "MB")


# ---------------------------------------------------------------- the Dwarven Smiths, in their own clips
RUN, JOG = 3.03 / 20, 1.25 / 15  # Metres a frame.
IN = [(0, -14.2), (0, -9.4)]
WHEEL_MAN = (4.95, -6.5)
# Each man: where he waits, then (from this progress, way there, place, turn, clip). Turn 0 looks at the camera.
MEN = [
    ((-1.4, -15.0, 10), [(.045, [*IN, (2.0, -9.0), (4.95, -8.6)], WHEEL_MAN, -90, "Wheel"), (.865, [(4.95, -8.6), (2.0, -9.0), *IN[::-1]], (-1.4, -15.0), 10, "Idle")]),
    ((5.4, -16.6, -10), [(.012, [], (5.2, -14.45), 180, "Attack"), (.905, [], (5.4, -16.6), -10, "Idle")]),
    ((-4.4, -17.0, 15), [(.016, [], (-4.7, -14.65), 180, "Attack"), (.905, [], (-4.4, -17.0), 15, "Idle")]),
    ((-7.2, -15.4, 25), [(.010, [], (-8.6, -13.9), 90, ("Jog", (-2.2, -13.9))), (.79, [], (-7.2, -15.4), 25, "Idle")]),
    ((1.6, -16.4, -15), [(.020, [], (.35, -14.6), 180, ("Jog", (.35, -8.9))), (.885, [], (1.6, -16.4), -15, "Idle")]),
    ((-.2, -16.6, 0), [(.024, [*IN, (-4.6, -7.9)], (-6.6, -5.05), 180, "Attack"), (.835, [(-4.6, -7.9), (0, -9.4), (0, -14.2)], (-.2, -16.6), 0, "Idle")]),
    ((-3.0, -15.8, 20), [(.030, IN, (-2.0, -8.5), 60, "Attack"), (.865, IN[::-1], (-3.0, -15.8), 20, "Idle")]),
    ((3.2, -15.4, -25), [(.110, IN, (-3.3, -5.0), 180, "Attack"), (.325, [(-3.0, -6.6), (0, -9.2), (3.2, -9.3), (6.9, -7.3)], (7.3, -5.05), 165, "Attack"),
                         (.800, [(6.9, -7.3), (3.2, -9.3), *IN[::-1]], (3.2, -15.4), -25, "Idle")]),
]


def heading(a, b):
    return math.degrees(math.atan2(b[0] - a[0], -(b[1] - a[1])))


class Man:
    def __init__(self, home, jobs, i):
        self.x, self.y, self.turn = home
        self.jobs, self.job, self.way, self.seed, self.out = [(-1, [], home[:2], home[2], "Idle"), *jobs], 0, [], i * 13, False

    def step(self, f, p, moving):
        """Where he is and what he does in frame f: x, y, z, turn, clip, frame of the clip."""
        now = max(k for k, j in enumerate(self.jobs) if j[0] <= p)
        if now != self.job:
            self.way = [*self.jobs[now][1], self.jobs[now][2]] if now > self.job else [*self.jobs[self.job][1][::-1], self.jobs[now][2]]
            self.job = now
        _, _, place, turn, clip = self.jobs[self.job]
        fast, name = RUN, "Sprint"
        if not self.way and isinstance(clip, tuple):  # Back and forth with his errands.
            if moving:
                self.out = not self.out
                self.way = [clip[1] if self.out else place]
        if isinstance(clip, tuple) and self.way and self.way[0] in (clip[1], place):
            fast, name = JOG, "Jog"
            if not moving:
                return self.x, self.y, 0, self.turn, "Idle", f + self.seed
        if self.way:
            a, b = (self.x, self.y), self.way[0]
            far = math.dist(a, b)
            if far <= fast:
                (self.x, self.y), self.way = b, self.way[1:]
            else:
                self.turn += ((heading(a, b) - self.turn + 180) % 360 - 180) * .35
                self.x, self.y = a[0] + (b[0] - a[0]) * fast / far, a[1] + (b[1] - a[1]) * fast / far
            return self.x, self.y, 0, self.turn, name, f + self.seed
        if not isinstance(clip, tuple):
            self.turn += ((turn - self.turn + 180) % 360 - 180) * .35
        if clip == "Wheel":
            return self.x, self.y, .27, self.turn, "Walk", int(up.crane(p)[2] * 1.45 / .77 * 24)
        return self.x, self.y, 0, self.turn, clip if moving or clip == "Idle" else "Idle", f + self.seed


def smiths(clips):
    """One mesh for each frame of each clip."""
    s, out = bpy.context.scene, {}
    for name, n in (("Idle", 56), ("Walk", 24), ("Jog", 15), ("Sprint", 20), ("Attack", 35)):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=sorted(glob.glob(f"{clips}/{name.lower()}/v*/{name}.glb"))[-1])
        new = [o for o in bpy.data.objects if o not in before]
        body = next(o for o in new if o.type == "MESH" and not o.name.startswith("Icosphere"))
        first = round(next(o for o in new if o.type == "ARMATURE").animation_data.action.frame_range[0]) if any(o.type == "ARMATURE" and o.animation_data and o.animation_data.action for o in new) else 0
        out[name] = []
        for f in range(n):
            s.frame_set(first + f)
            dg = bpy.context.evaluated_depsgraph_get()
            me = bpy.data.meshes.new_from_object(body.evaluated_get(dg), depsgraph=dg)
            me.transform(body.matrix_world)
            out[name].append(me)
        for o in new:
            bpy.data.objects.remove(o)
    return out


# ---------------------------------------------------------------- films
def forward():
    n = SECONDS * FPS
    return [min(1.0, f / n) for f in range(n + HOLD * FPS)]


def back():
    """Goes on, stops, is taken down again, stops, goes on."""
    speed, out, p = 1 / (SECONDS * FPS), [], .44
    for seconds, way in ((3, 1), (1.5, 0), (6, -1.5), (1, 0), (4, 1.5)):
        for _ in range(int(seconds * FPS)):
            p += way * speed
            out.append(p)
    return out


def film(names):
    ground, clips = rest[:2]
    w = up.Works()
    for k, v in np.load(DATA).items():
        setattr(w, k, v)
    s, cam = render.stage(1920, 1080, ground, reach=14.0)
    render.day()
    cam.data.angle = math.radians(54)
    render.look(cam, (0, -2.6, 1.0), 0, 38, 46)  # The camera of the approved pictures.
    house = to_object("citadel", {k: getattr(w, k) for k in FIELDS})
    team = [(Man(home, jobs, i), bpy.data.objects.new("smith", None)) for i, (home, jobs) in enumerate(MEN)]
    bodies = smiths(clips)
    for i, (man, _) in enumerate(team):
        o = bpy.data.objects.new("smith", bodies["Idle"][0])
        s.collection.objects.link(o)
        team[i] = (man, o)
    old = None
    for f, (p, name) in enumerate(names):
        places = [man.step(f, p, old is None or p != old or p >= 1) for man, _ in team]
        old = p
        if name is None:
            continue
        house.data.vertices.foreach_set("co", w.at(p).astype(np.float32).ravel())
        house.data.update()
        for (_, o), (x, y, z, turn, clip, k) in zip(team, places):
            o.data = bodies[clip][k % len(bodies[clip])]
            o.location, o.rotation_euler = (x, y, z), (0, 0, math.radians(turn))
        render.shot(name)


if MODE == "mesh":
    mesh()
elif MODE == "glb":
    glb()
elif MODE == "still":  # The men run their ways up to that moment.
    want = [round(float(v) * SECONDS * FPS) for v in os.environ["AT"].split(",")]
    film([(p, os.path.join(OUT, f"still-{p:.3f}.png") if f in want else None) for f, p in enumerate(forward()[:max(want) + 1])])
else:
    part, of = map(int, os.environ.get("PART", "1/1").split("/"))
    line = forward() if MODE == "film" else back()
    os.makedirs(os.path.join(OUT, MODE), exist_ok=True)
    path = lambda f: os.path.join(OUT, MODE, f"frame-{f:04d}.png")
    film([(p, path(f) if f % of == part - 1 and not os.path.exists(path(f)) else None) for f, p in enumerate(line)])
