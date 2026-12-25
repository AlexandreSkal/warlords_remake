"""The Dwarf Tower going up: shade, film and mesh for the game (T364). Hours and movement come from going_up.py.

    B="blender -b --factory-startup --python-exit-code 1 -P make_going_up.py --"
    $B mesh <work dir>                                   tower-going-up.npz with the shade, for the rest; needs places.pickle
    $B glb  <work dir> <pictures>                        tower-dwarf-going-up.glb and .json
    PART=1/4 $B film <work dir> <pictures> <field.png> <clips of the Smith>    frames of the film
    PART=1/4 $B back ...                                 stops, runs backwards, goes on
    AT=.30,.56 $B still ...                              single moments

<pictures>: tower_{color,orm,normal}.png of make_light.py. The GLB has every piece at its place. UV2: start, end. UV3: x, y of
where it comes from. UV4: z of it and how long it takes, negative when it does not leave the same way. UV5: kind
(KINDS) and 0; Blender leaves the alpha of the colour out of the file, so it cannot be there. As in every glTF file, the second number of each UV is stored as 1 - value. The JSON has the movement of each kind, sampled over the progress.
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
sys.path.insert(0, HERE)
import baking
import going_up as up

MODE, WORK, *rest = sys.argv[sys.argv.index("--") + 1:]
FPS, SECONDS, HOLD = 24, 30, 3
DATA = os.path.join(WORK, "tower-going-up.npz")
bpy.ops.wm.read_factory_settings(use_empty=True)


# ---------------------------------------------------------------- shade
def shade(w, p, use, there):
    """How much of the sky each corner sees up to 1.2 m around, as make_light.py does it."""
    co, first = w.at(p), np.r_[0, np.cumsum(w.size)]
    faces = [list(range(first[f], first[f + 1])) for f in np.flatnonzero(there)]
    tree = BVHTree.FromPolygons(co.tolist() + [(-30, -30, -.03), (30, -30, -.03), (30, 30, -.03), (-30, 30, -.03)], faces + [[len(co) + i for i in range(4)]])
    k = np.arange(24) + .5
    z, turn = np.sqrt(1 - k / 24), k * math.pi * (1 + 5 ** .5)
    rays = np.stack([np.sqrt(1 - z * z) * np.cos(turn), np.sqrt(1 - z * z) * np.sin(turn), z], 1)
    out = {}
    for f in np.flatnonzero(use):
        at = slice(first[f], first[f + 1])
        q = co[at]
        c = q.mean(0)
        d = np.cross(q - c, np.roll(q, -1, 0) - c).sum(0)
        if np.linalg.norm(d) < 1e-9:
            out[f] = np.ones(len(q))
            continue
        d /= np.linalg.norm(d)
        if w.kind[at][0] == 0 and d @ w.no[at].mean(0) < 0:
            d = -d
        x = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))
        x /= np.linalg.norm(x)
        turned = [Vector(r) for r in (rays @ np.stack([x, np.cross(d, x), d])).tolist()]
        tone = []
        for v in q:
            start, near = Vector(v * .88 + c * .12 + d * .03), 0
            for r in turned:
                hit = tree.ray_cast(start, r, 1.2)[3]
                near += 0 if hit is None else (1 - hit / 1.2) ** .8
            tone.append(1 - .62 * min(1, max(0, near / len(turned) - .06)))
        out[f] = np.array(tone)
    return out


def mesh():
    w = up.everything(os.path.join(WORK, "places.pickle"))
    tone, first = np.ones(len(w.co)), np.r_[0, np.cumsum(w.size)]
    # What stays takes the shade of the finished tower; what is only seen during the work that of the site as it is then.
    moments = np.array((.08, .16, .24, .30, .36, .42, .48, .56, .62, .68, .74, .80, .86, 1.0))
    when = np.where(w.final, len(moments) - 1, np.minimum(np.searchsorted(moments, w.start + w.dur), len(moments) - 2))
    for i, p in enumerate(moments):
        use = (when == i) & (w.there(p) | w.final)
        for f, t in shade(w, p, use, w.there(p)).items():
            tone[first[f]:first[f + 1]] = t
    np.savez(DATA, tone=tone, **{k: getattr(w, k) for k in up.FIELDS})
    print("STATS shaded", len(w.size), "faces")


# ---------------------------------------------------------------- mesh
def works():
    w, d = up.Works(), dict(np.load(DATA))
    for k, v in d.items():
        setattr(w, k, v)
    w.prepare()
    return w


def to_object(w, tex, extra=False):
    first = np.cumsum(w.size) - w.size
    me = bpy.data.meshes.new("tower-going-up")
    me.from_pydata(w.co.tolist(), [], [list(range(a, a + n)) for a, n in zip(first.tolist(), w.size.tolist())], shade_flat=False)
    me.uv_layers.new(name="UVMap").uv.foreach_set("vector", w.uv.astype(np.float32).ravel())
    o_ = w.owner
    if extra:
        for title, a, b in (("Hours", w.start[o_], w.end[o_]), ("Path", w.path[:, 0], w.path[:, 1]), ("More", w.path[:, 2], (w.dur * np.where(w.leaves, 1, -1))[o_]), ("Kind", w.kind, 0 * w.kind)):
            me.uv_layers.new(name=title).uv.foreach_set("vector", np.stack([a, b], 1).astype(np.float32).ravel())
    tone = np.ones((len(w.co), 4), np.float32)
    tone[:, :3] = w.tone[:, None]
    me.color_attributes.new("Tone", "BYTE_COLOR", "POINT").data.foreach_set("color", tone.ravel())
    for name in ("tower", "team"):
        me.materials.append(baking.material(name, os.path.join(tex, "tower"), True))
    me.polygons.foreach_set("material_index", w.team.astype(np.int32))
    me.normals_split_custom_set(w.no.tolist())
    o = bpy.data.objects.new("tower-going-up", me)
    bpy.context.scene.collection.objects.link(o)
    return o


def triangles(w):
    """Every face as a fan of triangles: tangents are only made for these."""
    first = np.cumsum(w.size) - w.size
    face = np.repeat(np.arange(len(w.size)), w.size - 2)
    k = np.arange(len(face)) - np.repeat(np.cumsum(w.size - 2) - (w.size - 2), w.size - 2)
    corner = np.stack([first[face], first[face] + k + 1, first[face] + k + 2], 1).ravel()
    for name in ("co", "no", "uv", "path", "kind", "tone"):
        setattr(w, name, getattr(w, name)[corner])
    for name in ("start", "end", "dur", "leaves", "final", "team"):
        setattr(w, name, getattr(w, name)[face])
    w.size = np.full(len(face), 3)
    w.prepare()


def glb(tex):
    w = works()
    triangles(w)
    o = to_object(w, tex, True)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    path = os.path.join(WORK, "tower-dwarf-going-up.glb")
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format="GLB", export_tangents=True, export_image_format="JPEG", export_image_quality=88)
    tri = w.size - 2
    line = np.linspace(0, 1, 961)
    table = {k: [] for k in up.KINDS if k != "still"}
    for p in line:
        for k, (turn, scale, high) in up.moves(p).items():
            table[next(n for n in table if up.KINDS[n] == k)].append([round(turn, 4), round(scale, 4), round(high, 4)])
    info = {"stages": up.STAGES, "kinds": up.KINDS, "triangles": int(tri.sum()), "mostAtOnce": int(max(tri[w.there(p)].sum() for p in line[::4])),
            "centres": {"form 1": [0, 0, 0], "form 2": [0, 0, 0], "wheel": up.WHEEL.tolist(), "jib": up.BASE.tolist(), "load": up.BASE.tolist()},
            "note": "the second number of each UV is stored as 1 - value, as glTF does", "moves": {"note": "961 rows from progress 0 to 1: turn (radians; the wheel turns about -Y, the others about Z), scale from the axis of the tower, way up in metres", **table}}
    json.dump(info, open(path[:-4] + ".json", "w"), separators=(",", ":"))
    print("STATS", info["triangles"], "triangles,", info["mostAtOnce"], "at once,", os.path.getsize(path) >> 20, "MB")


# ---------------------------------------------------------------- the Dwarven Smiths, in their own clips
RUN, JOG, CLIMB = 3.03 / 20, 1.25 / 15, 5.2 / 24  # metres a frame


def ring(z, *turns):
    """Along a platform, by degrees from the front."""
    return [(2.62 * math.sin(math.radians(a)), -2.62 * math.cos(math.radians(a)), z) for a in turns]


def ladder(deg, foot, z0, z1):
    a = math.radians(deg)
    return [(r * math.sin(a), -r * math.cos(a), z) for r, z in ((foot, z0), (foot - .2 * (z1 - z0), z1))]


ONE, TWO, THREE, FOUR = 1.42, 3.62, 5.66, 7.81  # what the feet stand on
TO_ONE = [(-3.35, -1.2), (-3.35, 1.0), (-2.0, 3.2), (1.6, 3.4), *ladder(135, 3.30, 0, ONE), *ring(ONE, 112, 90, 67, 45, 22)]
TO_TWO = [(1.0, -3.9), (-2.5, -3.7), *ladder(-45, 3.72, 0, TWO), *ring(TWO, -45, -22, 0)]
# Each man: where he waits, then (from this progress, way there, place, turn, clip). Turn 0 looks at the camera.
MEN = [
    ((5.6, -7.9, -15), [(.034, [(5.7, -4.6), (7.5, -1.2)], (7.5, .7, .14), 90, "Wheel"), (.875, [(7.5, -1.2), (5.7, -4.6)], (5.6, -7.9), -15, "Idle")]),
    ((-4.7, -7.8, 15), [(.012, [], (-4.6, -5.0), 215, "Attack"), (.800, [], (-4.7, -7.8), 15, "Idle")]),
    ((-.5, -8.0, 0), [(.022, [(1.2, -7.2), (1.2, -5.4)], (.35, -5.15), 20, "Attack"), (.772, [(1.2, -5.4), (1.2, -7.2)], (-.5, -8.0), 0, "Idle")]),
    ((2.6, -8.2, -10), [(.016, [], (3.15, -4.65), 90, "Attack"), (.745, [(1.3, -5.3), (1.2, -7.6)], (2.6, -8.2), -10, "Idle")]),
    ((-3.3, -7.9, 10), [(.050, [(-2.4, -5.6)], (-2.5, -3.75), 90, ("Jog", (3.2, -3.75))), (.800, [(-2.4, -5.6)], (-3.3, -7.9), 10, "Idle")]),
    ((1.0, -8.3, 5), [(.030, [(1.2, -5.0), (.4, -3.9)], (-2.05, -2.05), 135, "Attack"), (.378, TO_ONE, (-.35, -2.52, ONE), 180, "Attack"),
                      (.600, [*TO_ONE[:3:-1], (2.9, 2.5), (3.3, .2), (3.1, -2.6), (1.3, -5.0)], (1.0, -6.7), 90, "Attack"), (.765, [], (1.0, -8.3), 5, "Idle")]),
    ((-1.9, -8.2, 5), [(.026, [(-2.0, -5.0), (1.0, -4.2)], (1.9, -3.0), 208, "Attack"), (.440, TO_TWO, (1.28, -2.32, TWO), 200, "Attack"),
                       (.655, ladder(45, 2.84, TWO, THREE), ring(THREE, 28)[0], 208, "Attack"), (.708, ladder(45, 2.84, THREE, FOUR), ring(FOUR, 24)[0], 204, "Attack"),
                       (.830, [*ladder(45, 2.84, THREE, FOUR)[::-1], *ladder(45, 2.84, TWO, THREE)[::-1], *TO_TWO[:1:-1], (-2.5, -5.0)], (-1.9, -8.2), 5, "Idle")]),
]


class Man:
    def __init__(self, home, jobs, i):
        self.at, self.turn = np.array((*home[:2], 0.0)), home[2]
        self.jobs, self.job, self.way, self.seed, self.out = [(-1, [], home[:2], home[2], "Idle"), *jobs], 0, [], i * 13, False

    def face(self, to):
        self.turn += ((to - self.turn + 180) % 360 - 180) * .35

    def step(self, f, p, moving):
        """Where he is and what he does in frame f: place, turn, clip, frame of the clip."""
        now = max(k for k, j in enumerate(self.jobs) if j[0] <= p)
        if now != self.job:
            self.way = [*self.jobs[now][1], self.jobs[now][2]] if now > self.job else [*self.jobs[self.job][1][::-1], self.jobs[now][2]]
            self.job = now
        _, _, place, turn, clip = self.jobs[self.job]
        errand = isinstance(clip, tuple)
        if errand and not self.way and moving:  # back and forth with the clay
            self.out = not self.out
            self.way = [clip[1] if self.out else place]
        if errand and not moving and self.way and self.way[0] in (clip[1], place):
            return self.at, self.turn, "Idle", f + self.seed
        if self.way:
            to = np.array((*self.way[0], 0.0)[:3])
            d = to - self.at
            far = np.linalg.norm(d)
            steep = abs(d[2]) > .3
            carrying = errand and self.way[0] in (clip[1], place)
            fast, name = (CLIMB, "Walk") if steep else (JOG * 1.35, "Jog") if carrying else (RUN * 1.15, "Sprint")
            if far <= fast:
                self.at, self.way = to, self.way[1:]
            else:
                self.at = self.at + d * fast / far
                self.face(math.degrees(math.atan2(-self.at[0], self.at[1])) if steep else math.degrees(math.atan2(d[0], -d[1])))
            return self.at, self.turn, name, f + self.seed
        self.face(turn)
        if clip == "Wheel":  # he treads as fast as the wheel turns
            return self.at, self.turn, "Walk", int(up.crane(p)[2] * 1.40 / .77 * 24)
        return self.at, self.turn, clip if moving else "Idle", f + self.seed


def smiths(clips):
    """One mesh for each frame of each clip."""
    s, out = bpy.context.scene, {}
    for name, n in (("Idle", 56), ("Walk", 24), ("Jog", 15), ("Sprint", 20), ("Attack", 35)):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=sorted(glob.glob(f"{clips}/{name.lower()}/v*/{name}.glb"))[-1])
        new = [o for o in bpy.data.objects if o not in before]
        body = next(o for o in new if o.type == "MESH" and o.find_armature())
        rig = body.find_armature()
        first = round(rig.animation_data.action.frame_range[0]) if rig.animation_data and rig.animation_data.action else 0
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
    speed, out, p = 1 / (SECONDS * FPS), [], .46
    for seconds, way in ((3, 1), (1.5, 0), (6, -1.5), (1, 0), (4, 1.5)):
        for _ in range(int(seconds * FPS)):
            p += way * speed
            out.append(p)
    return out


def stage(field):
    """Camera and light of the approved in-game pictures; the drawn battlefield lies on the ground and takes the shadows."""
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.eevee.taa_render_samples = 24
    s.eevee.use_raytracing = True
    s.view_settings.view_transform = "Standard"
    s.render.resolution_x, s.render.resolution_y = 1920, 1080
    s.render.image_settings.file_format = "PNG"
    world = s.world = bpy.data.worlds.new("sky")
    world.use_nodes = True
    N, L = world.node_tree.nodes, world.node_tree.links
    bg = next(n for n in N if n.type == "BACKGROUND")
    coord, split, ramp = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeValToRGB")
    L.new(coord.outputs["Generated"], split.inputs[0])
    L.new(split.outputs["Z"], ramp.inputs[0])
    L.new(ramp.outputs[0], bg.inputs["Color"])
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (.30, .28, .25, 1), (.95, .98, 1.05, 1)
    bg.inputs["Strength"].default_value = .46
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle, sun.rotation_euler = 1.35, math.radians(35), (math.radians(48), 0, math.radians(28))
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    for o in (sun, cam):
        s.collection.objects.link(o)
    s.camera = cam
    cam.data.angle = math.radians(54)
    a, dist = math.radians(38), 20 / math.tan(math.radians(27))
    cam.location = Vector((0, 4.5 - dist * math.cos(a), dist * math.sin(a)))
    cam.rotation_euler = (Vector((0, 4.5, 0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    me = bpy.data.meshes.new("ground")
    me.from_pydata([(-90, -40, 0), (90, -40, 0), (90, 120, 0), (-90, 120, 0)], [], [(0, 1, 2, 3)])
    m = bpy.data.materials.new("ground")
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    white, rgb, grey, over = (N.new("ShaderNode" + k) for k in ("BsdfDiffuse", "ShaderToRGB", "RGBToBW", "Math"))
    pic, where, times, glow, out = (N.new("ShaderNode" + k) for k in ("TexImage", "TexCoord", "Mix", "Emission", "OutputMaterial"))
    white.inputs[0].default_value = (.5, .5, .5, 1)
    pic.image, pic.extension = bpy.data.images.load(field), "EXTEND"
    L.new(white.outputs[0], rgb.inputs[0])
    L.new(rgb.outputs[0], grey.inputs[0])
    L.new(grey.outputs[0], over.inputs[0])
    over.operation, over.use_clamp, over.inputs[1].default_value = "DIVIDE", True, float(os.environ.get("OPEN", .307))
    L.new(where.outputs["Window"], pic.inputs[0])
    times.data_type, times.blend_type, times.inputs[0].default_value = "RGBA", "MULTIPLY", 1
    L.new(pic.outputs[0], times.inputs[6])
    L.new(over.outputs[0], times.inputs[7])
    L.new(times.outputs[2], glow.inputs[0])
    L.new(glow.outputs[0], out.inputs[0])
    me.materials.append(m)
    s.collection.objects.link(bpy.data.objects.new("ground", me))
    return s


def film(names):
    tex, field, clips = rest[:3]
    w = works()
    s = stage(field)
    tower = to_object(w, tex)
    bodies = smiths(clips)
    team = []
    for i, (home, jobs) in enumerate(MEN):
        o = bpy.data.objects.new("smith", bodies["Idle"][0])
        s.collection.objects.link(o)
        team.append((Man(home, jobs, i), o))
    old = None
    for f, (p, name) in enumerate(names):
        places = [man.step(f, p, old is None or p != old) for man, _ in team]
        old = p
        if name is None:
            continue
        tower.data.vertices.foreach_set("co", w.at(p).astype(np.float32).ravel())
        tower.data.update()
        for (_, o), (at, turn, clip, k) in zip(team, places):
            o.data = bodies[clip][k % len(bodies[clip])]
            o.location, o.rotation_euler = at.tolist(), (0, 0, math.radians(turn))
        s.render.filepath = name
        bpy.ops.render.render(write_still=True)


if MODE == "mesh":
    mesh()
elif MODE == "glb":
    glb(rest[0])
elif MODE == "still":  # the men run their ways up to that moment
    want = {round(float(v) * SECONDS * FPS): v for v in os.environ["AT"].split(",")}
    film([(p, os.path.join(WORK, f"still-{p:.3f}.png") if f in want else None) for f, p in enumerate(forward()[:max(want) + 1])])
else:
    part, of = map(int, os.environ.get("PART", "1/1").split("/"))
    line = forward() if MODE == "film" else back()
    os.makedirs(os.path.join(WORK, MODE), exist_ok=True)
    path = lambda f: os.path.join(WORK, MODE, f"frame-{f:04d}.png")
    before = [] if MODE == "film" else [(p, None) for p in forward() if p <= line[0]]  # the men are already at work
    film(before + [(p, path(f) if f % of == part - 1 and not os.path.exists(path(f)) else None) for f, p in enumerate(line)])
