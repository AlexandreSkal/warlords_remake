"""The Dwarf Brewery going up: shade, film and mesh for the game (T488). Hours and movement come from going_up.py.
From ../workshop/make_going_up.py. The Smiths have the size of the match (T420), 1.6 times that of the Foundry's film. The meadow is a picture for each of three moments (empty_ground.py).

    B="blender -b --factory-startup --python-exit-code 1 -P make_going_up.py --"
    $B mesh <work dir>                                   brewery-going-up.npz with the shade, for the rest; needs places.pickle
    $B glb  <work dir> <pictures>                        brewery-going-up.glb and .json
    PART=1/4 $B film <work dir> <pictures> <dir of ground-*.png> <clips of the Smith>    frames of the film
    PART=1/4 $B back ...                                 stops, runs backwards, goes on
    AT=.30,.56 $B still ...                              single moments

<pictures>: brewery_{color,orm,normal}.png of make_light.py. The GLB has every piece at its place. UV2: start, end. UV3: x, y of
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
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "tower-dwarf")]
import baking

sys.path.insert(0, HERE)
import going_up as up

MODE, WORK, *rest = sys.argv[sys.argv.index("--") + 1:]
FPS, SECONDS, HOLD = 24, 52, 3
OPEN = .5635  # how bright a grey plane is in this light, measured: the shadows on the meadow start under it
DATA = os.path.join(WORK, "brewery-going-up.npz")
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
    # What stays takes the shade of the finished building; what is only seen during the work that of the site as it is then.
    moments = np.array((.05, .08, .13, .18, .24, .30, .34, .37, .40, .44, .48, .53, .56, .60, .64, .68, .71, .74, .78, .82, .87, 1.0))
    when = np.where(w.final, len(moments) - 1, np.minimum(np.searchsorted(moments, w.start + w.dur), len(moments) - 2))
    ends = np.searchsorted(moments, w.end) - 1  # clay and moulds: as late as they are seen, when the moulds beside them have gone up
    when = np.where(~w.final & ~w.leaves, np.maximum(when, ends), when)
    for stage in up.STAGES.values():  # what stands at a stage takes the shade of that moment
        when[~w.final & (w.start + w.dur <= stage) & (stage < w.end)] = int(abs(moments - stage).argmin())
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
    me = bpy.data.meshes.new("brewery-going-up")
    me.from_pydata(w.co.tolist(), [], [list(range(a, a + n)) for a, n in zip(first.tolist(), w.size.tolist())], shade_flat=False)
    me.uv_layers.new(name="UVMap").uv.foreach_set("vector", w.uv.astype(np.float32).ravel())
    o_ = w.owner
    if extra:
        for title, a, b in (("Hours", w.start[o_], w.end[o_]), ("Path", w.path[:, 0], w.path[:, 1]), ("More", w.path[:, 2], (w.dur * np.where(w.leaves, 1, -1))[o_]), ("Kind", w.kind, 0 * w.kind)):
            me.uv_layers.new(name=title).uv.foreach_set("vector", np.stack([a, b], 1).astype(np.float32).ravel())
    tone = np.ones((len(w.co), 4), np.float32)
    tone[:, :3] = w.tone[:, None]
    me.color_attributes.new("Tone", "BYTE_COLOR", "POINT").data.foreach_set("color", tone.ravel())
    for name in ("brewery", "team"):
        me.materials.append(baking.material(name, os.path.join(tex, "brewery"), True))
    me.polygons.foreach_set("material_index", w.team.astype(np.int32))
    me.normals_split_custom_set(w.no.tolist())
    o = bpy.data.objects.new("brewery-going-up", me)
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
    path = os.path.join(WORK, "brewery-going-up.glb")
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format="GLB", export_tangents=True, export_image_format="JPEG", export_image_quality=88)
    tri = w.size - 2
    line = np.linspace(0, 1, 961)
    table = {k: [] for k in up.KINDS if k != "still"}
    for p in line:
        for k, (turn, scale, high) in up.moves(p).items():
            table[next(n for n in table if up.KINDS[n] == k)].append([round(turn, 4), round(scale, 4), round(high, 4)])
    info = {"stages": up.STAGES, "kinds": up.KINDS, "triangles": int(tri.sum()), "mostAtOnce": int(max(tri[w.there(p)].sum() for p in line[::4])),
            "centres": {"wheel": up.r.Crane.WHEEL.tolist(), "jib": up.r.Crane.BASE.tolist(), "load": up.r.Crane.BASE.tolist()},
            "note": "the second number of each UV is stored as 1 - value, as glTF does", "moves": {"note": "961 rows from progress 0 to 1: turn (radians; the wheel turns about -Y, the others about Z), scale (always 1), way up in metres", **table}}
    json.dump(info, open(path[:-4] + ".json", "w"), separators=(",", ":"))
    print("STATS", info["triangles"], "triangles,", info["mostAtOnce"], "at once,", os.path.getsize(path) >> 20, "MB")


# ---------------------------------------------------------------- the Dwarven Smiths, in their own clips
SMITH = 1.6  # how large, see art/concepts/dwarves/brewery/stages/stages.py
RUN, JOG, CLIMB = SMITH * 3.03 / 20, SMITH * 1.25 / 15, 5.2 / 24  # metres a frame


def pol(deg, r, z=0.0):
    """Round the hall, degrees from the front."""
    return tuple(up.polar(deg, r, z))


def tow(deg, r, z=0.0):
    """Round the tower."""
    return tuple(up.polar(deg, r, z, up.TOWER))


def look(at, to):
    """Place and the way he looks: at `to`."""
    return tuple(at), math.degrees(math.atan2(to[0] - at[0], at[1] - to[1]))


def follow(way, side=0.0, behind=1.35):
    """Behind something on its way: his place and the way he looks at a progress."""
    def at(p):
        c, d = way.at(p)
        q = c * (1, 1, 0) - d * behind + np.cross(up.UP, d) * side
        return q, math.degrees(math.atan2(d[0], -d[1]))
    return at


def shove(side):
    """Up the slipway behind the ring."""
    def at(p):
        s = max(float((up.RING[0].at(p)[0] - up.D) @ up.ALONG) + 3.35, up.CREST + .1)
        z = .06 + max(0, up.FOOT - s) / (up.FOOT - up.CREST) * (up.TOP - .10)
        return up.D + up.ALONG * s + up.ASIDE * side + up.UP * (z if s < up.FOOT else 0), math.degrees(math.atan2(-up.ALONG[0], up.ALONG[1]))
    return at


def roll():
    """Up the other one behind the ball."""
    behind, goal = follow(up.BALL[0], 0, 1.05), up.BALL[0].c[-1]
    d = (goal - up.BALL_FOOT) * (1, 1, 0)
    long = np.linalg.norm(d)

    def at(p):
        q, turn = behind(p)
        t = float((q - up.BALL_FOOT) @ d) / long
        return q + up.UP * (.06 + (goal[2] - .33) * min(1, t / (long - .56)) if t > 0 else 0), turn
    return at


DECK, HIGH, RIM = up.DECK + .04, 4.63, 4.36                      # trestles, high deck of the tower, timber ring
WHEEL = (-12.55, 2.5, .17)
DOORWAY = [pol(up.DOOR, 7.0), pol(up.DOOR, 4.5, .08)]
RIGHT = [pol(97, 7.6), pol(97, 6.4, DECK)]                       # the ladder of the right trestle
LEFT = [pol(-80, 7.6), pol(-80, 6.4, DECK)]                      # it serves the left one after stage 2
FRONT = [pol(-21, 7.1), pol(-21, 4.35, 3.75), pol(-21, 2.67, RIM)]  # over the front ladder to the timber ring
BEHIND = [tow(170, 4.3), tow(170, 3.0, 3.03)]                    # the ladder of the tower


def men():
    """Home, look, and jobs: (hour, way there, place, look, what he does)."""
    home = lambda i: (-7.7 + 2.2 * i, -7.4)  # noqa: E731
    do = lambda t, way, where, to: (t, way, *look(where, to), "Attack")  # noqa: E731
    rest = lambda t, way, i: (t, way, (home(i)[0], -9.3), 0, "Idle")  # noqa: E731  # a step back, so the barrels are seen
    push = lambda n: (up.BARRELS[n].t[0] - .006, [], follow(up.BARRELS[n], 0, 1.15), None, "Walk")  # noqa: E731
    crane, left = [(-9.9, -5.6), (-10.0, -1.0), (-12.55, .4)], [(-7.9, -4.6), (-8.2, -1.0)]
    side = [(4.6, -5.8), (6.8, -3.2)]
    return [
        (home(0), 0, [(.012, crane, WHEEL, 270, "Wheel"), rest(.772, crane[::-1], 0)]),
        (home(1), 0, [do(.010, [], (-10.4, -4.9), (-12.6, -4.4)), (.325, [], (-10.3, -4.6), 200, ("Walk", pol(-108, 7.0))), do(.450, [], (-10.5, -4.9), (-12.6, -4.2)), rest(.800, [], 1)]),
        (home(2), 0, [do(.030, left, pol(-128, 6.4), up.D), do(.452, [*left[::-1], (-2.0, -7.0), *side, *RIGHT, pol(97, 5.0, DECK + .06), pol(-80, 5.0, DECK + .06)], pol(-80, 5.7, DECK), up.D),
                      do(.606, [], pol(-94, 5.9, DECK), up.r.Crane.HOOK), do(.722, [], pol(-86, 4.8, DECK), up.D), rest(.800, [*LEFT[::-1], *left[::-1]], 2)]),
        (home(3), 0, [do(.022, [(-5.0, -6.6), *DOORWAY], pol(48, 3.5, .08), pol(50, 5)), do(.318, [*DOORWAY[::-1], (-1.0, -7.0)], pol(24, 6.9), up.D), do(.400, [side[1], *RIGHT], pol(97, 5.4, DECK), up.D),
                      do(.556, [*RIGHT[::-1], (8.0, 2.6), (7.6, 6.4), *BEHIND], tow(158, 2.2, 3.03), up.TOWER), do(.675, [tow(170, 2.9, 3.03), tow(170, 2.9, HIGH)], tow(150, 2.25, HIGH), up.TOWER),
                      do(.780, [tow(170, 2.9, HIGH), tow(170, 4.3), (7.6, 6.4), (10.9, 3.2)], (12.9, .6), (12.1, -.7)), push(1), rest(.916, [], 3)]),
        (home(4), 0, [do(.026, [], (-3.4, -7.4), (-3.4, -9.2)), do(.322, [], pol(7, 6.9), up.D), do(.470, [], (-5.0, -6.7), (-5.0, -9.0)), do(.603, [], pol(up.DOOR, 6.9), up.D),
                      do(.712, FRONT[:1], pol(-21, 4.6, 3.50), up.D), do(.808, FRONT[:1], pol(up.DOOR, 6.9), up.D), rest(.925, [], 4)]),
        (home(5), 0, [do(.022, [], (2.6, -7.3), (2.6, -9.1)), do(.404, [(4.6, -5.8)], (7.0, -5.0), (10.6, -5.6)), (up.RING[0].t[0] - .010, [], shove(.40), None, "Walk"), do(.688, [pol(63, 2.67, RIM)], pol(24, 2.67, RIM), up.D),
                      rest(.820, FRONT[::-1], 5)]),
        (home(6), 0, [do(.022, [], (7.6, -6.9), (7.6, -9.0)), do(.404, [(7.2, -3.0)], (10.6, -2.0), (10.6, -5.6)), (up.RING[0].t[0] - .012, [(13.9, -3.5)], shove(-.40), None, "Walk"), do(.690, [pol(63, 2.67, RIM)], pol(92, 2.67, RIM), up.D),
                      rest(.822, [pol(50, 2.67, RIM), pol(10, 2.67, RIM), *FRONT[::-1]], 6)]),
        (home(7), 0, [do(.026, [(7.2, -4.6), (7.6, -2.9)], (10.8, -2.9), (10.8, -4.4)), do(.345, [(8.3, -2.4), (8.3, .2)], (10.8, .3), (10.8, -1.3)), do(.500, [], (9.3, .9), (9.1, -.7)), do(.562, [], (11.6, .8), (11.6, -.7)),
                      (up.BALL[0].t[0] - .010, [(10.2, .2)], roll(), None, "Walk"), do(up.BALL[0].t[-1] + .002, [tuple(up.BALL_FOOT)], (11.0, .9), (11.0, -.7)), push(0), rest(up.BARRELS[0].t[-1] + .006, [], 7)]),
    ]


class Man:
    def __init__(self, home, jobs, i):
        self.at, self.turn = np.array((*home[:2], 0.0)), home[2]
        self.jobs, self.job, self.way, self.seed, self.out = [(-1, [], home[:2], home[2], "Idle"), *jobs], 0, [], i * 13, False
        self.joined, self.gone = False, 0.0

    def face(self, to):
        self.turn += ((to - self.turn + 180) % 360 - 180) * .35

    def step(self, f, p, moving):
        """Where he is and what he does in frame f: place, turn, clip, frame of the clip."""
        now = max(k for k, j in enumerate(self.jobs) if j[0] <= p)
        if now != self.job:
            goal = [] if callable(self.jobs[now][2]) else [self.jobs[now][2]]
            self.way = [*self.jobs[now][1], *goal] if now > self.job else [*self.jobs[self.job][1][::-1], *goal]
            self.job, self.joined = now, False
        _, _, place, turn, clip = self.jobs[self.job]
        if callable(place) and not self.way:  # he keeps up with what he pushes
            to, look = place(p)
            d = to - self.at
            far = np.linalg.norm(d)
            fast = RUN * (1.3 if self.joined else 1.8)
            self.joined |= far < .3
            self.at = to if far <= fast else self.at + d * fast / far
            self.face(look if self.joined else math.degrees(math.atan2(d[0], -d[1])))
            self.gone += min(far, fast)
            return self.at, self.turn, ("Walk" if self.joined else "Sprint") if far > .004 else "Idle", int(self.gone / (.055 * SMITH)) + self.seed if far > .004 else f + self.seed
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
                look = d if d[2] >= 0 or not steep else -d  # down a ladder he goes backwards
                self.face(math.degrees(math.atan2(look[0], -look[1])))
            return self.at, self.turn, name, f + self.seed
        self.face(turn)
        if clip == "Wheel":  # he treads as fast as the wheel turns
            return self.at, self.turn, "Walk", int(abs(up.CRANE.at(p)[2]) * 1.82 / (.77 * SMITH) * 24)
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
    speed, out, p = 1 / (SECONDS * FPS), [], .575
    for seconds, way in ((3, 1), (1.5, 0), (6, -1.5), (1, 0), (4, 1.5)):
        for _ in range(int(seconds * FPS)):
            p += way * speed
            out.append(p)
    return out


def stage(grounds):
    """Camera and light of the approved in-game pictures; their meadow lies on the ground and takes the shadows."""
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.eevee.taa_render_samples = 24
    s.eevee.use_raytracing = True
    s.view_settings.view_transform = "Standard"
    s.render.resolution_x, s.render.resolution_y = 1920, 1080
    s.render.resolution_percentage = int(os.environ.get("SIZE", "100"))  # smaller for a look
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
    bg.inputs["Strength"].default_value = .80
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle, sun.rotation_euler = 2.6, math.radians(9), (math.radians(46), 0, math.radians(-42))
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    for o in (sun, cam):
        s.collection.objects.link(o)
    s.camera = cam
    cam.data.angle = math.radians(54)
    a, dist = math.radians(38), 20 / math.tan(math.radians(27))
    cam.location = Vector((0, 1.8 - dist * math.cos(a), dist * math.sin(a)))
    cam.rotation_euler = (Vector((0, 1.8, 0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    me = bpy.data.meshes.new("ground")
    me.from_pydata([(-90, -40, 0), (90, -40, 0), (90, 120, 0), (-90, 120, 0)], [], [(0, 1, 2, 3)])
    m = bpy.data.materials.new("ground")
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    white, rgb, grey, over = (N.new("ShaderNode" + k) for k in ("BsdfDiffuse", "ShaderToRGB", "RGBToBW", "Math"))
    where, times, glow, out = (N.new("ShaderNode" + k) for k in ("TexCoord", "Mix", "Emission", "OutputMaterial"))
    white.inputs[0].default_value = (.5, .5, .5, 1)
    L.new(white.outputs[0], rgb.inputs[0])
    L.new(rgb.outputs[0], grey.inputs[0])
    L.new(grey.outputs[0], over.inputs[0])
    over.operation, over.use_clamp, over.inputs[1].default_value = "DIVIDE", True, OPEN
    color, fades = None, []
    for name in ("before", "site", "after"):  # one meadow turns into the next
        pic = N.new("ShaderNodeTexImage")
        pic.image, pic.extension = bpy.data.images.load(os.path.join(grounds, f"ground-{name}.png")), "EXTEND"
        L.new(where.outputs["Window"], pic.inputs[0])
        if color:
            mix = N.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            L.new(color, mix.inputs[6])
            L.new(pic.outputs[0], mix.inputs[7])
            fades.append(mix.inputs[0])
        color = mix.outputs[2] if fades else pic.outputs[0]
    times.data_type, times.blend_type, times.inputs[0].default_value = "RGBA", "MULTIPLY", 1
    L.new(color, times.inputs[6])
    L.new(over.outputs[0], times.inputs[7])
    L.new(times.outputs[2], glow.inputs[0])
    L.new(glow.outputs[0], out.inputs[0])
    me.materials.append(m)
    s.collection.objects.link(bpy.data.objects.new("ground", me))
    return s, fades


def film(names):
    tex, field, clips = rest[:3]
    w = works()
    s, (trodden, green) = stage(field)
    building = to_object(w, tex)
    bodies = smiths(clips)
    team = []
    up.everything(os.path.join(WORK, "places.pickle"))  # the ways of what is pushed
    for i, (home, turn, jobs) in enumerate(men()):
        o = bpy.data.objects.new("smith", bodies["Idle"][0])
        o.scale = (SMITH,) * 3
        s.collection.objects.link(o)
        team.append((Man((*home, turn), jobs, i), o))
    old = None
    for f, (p, name) in enumerate(names):
        places = [man.step(f, p, old is None or p != old) for man, _ in team]
        old = p
        if name is None:
            continue
        building.data.vertices.foreach_set("co", w.at(p).astype(np.float32).ravel())
        building.data.update()
        trodden.default_value, green.default_value = float(up.smooth((p - .005) / .12)), float(up.smooth((p - .90) / .10))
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
