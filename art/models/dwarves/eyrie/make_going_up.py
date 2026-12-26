"""The Dwarf Eyrie going up and being raised level by level: shade, films and mesh for the game (T456).
Hours and movement come from going_up.py (level 1) and upgrades.py (levels 2 and 3); from ../citadel-wbc2/make_going_up.py.

    B="blender -b --factory-startup --python-exit-code 1 -P make_going_up.py --"
    $B mesh <level> <work dir>                          <name>.npz with the shade, for the rest; needs places-N.pickle
    $B glb  <level> <work dir> <pictures>               <name>.glb and .json
    PART=1/2 $B film <level> <work dir> <pictures> <dir of ground-*.png> <clips of the Smith>    frames of the film
    PART=1/2 $B back ...                                stops, runs backwards, goes on
    AT=.30,.56 $B still ...                             single moments

<name>: eyrie-going-up, or eyrie-level-N-upgrade. <pictures>: eyrie-N_{color,orm,normal}.png of make_light.py; an
upgrade uses three sets: that of the level below, its own, and that of level 1 for timber, crane and stock.
The GLB has every piece at its place. UV2: start, end. UV3: x, y of where it comes from. UV4: z of it and how long it takes,
negative when it does not leave the same way. UV5: kind (KINDS) and 0. A start of -1: it stands from the beginning. As in
every glTF file, the second number of each UV is stored as 1 - value. The JSON has the movement of each kind.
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
import smiths
import work

raising = work.r
SMITH = smiths.SMITH
MODE, LEVEL, WORK, *rest = sys.argv[sys.argv.index("--") + 1:]
LEVEL = int(LEVEL)
FPS, HOLD = 24, 3
LEAD = 0 if LEVEL == 1 else 1  # seconds on the level below before the work begins
NAME = "eyrie-going-up" if LEVEL == 1 else f"eyrie-level-{LEVEL}-upgrade"
SETS = (max(1, LEVEL - 1), LEVEL, 1)  # picture sets of OLD, NEW and SITE
OPEN = .5635  # how bright a grey plane is in this light, measured: the shadows on the meadow start under it
DATA = os.path.join(WORK, NAME + ".npz")
bpy.ops.wm.read_factory_settings(use_empty=True)
if LEVEL == 1:
    import going_up
    PLAN = going_up.everything(WORK)
else:
    import upgrades
    PLAN = upgrades.everything(WORK, LEVEL)
SECONDS = PLAN.seconds


def plan():
    return PLAN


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
    w = plan()
    tone, first = np.ones(len(w.co)), np.r_[0, np.cumsum(w.size)]
    # What stays takes the shade of the finished building, what was there before that of the level below; what is only
    # seen during the work that of the site as it is then.
    moments = np.array((0, .08, .16, .24, .30, .34, .37, .40, .44, .48, .53, .56, .62, .68, .74, .80, .86, 1.0))
    last = len(moments) - 1
    come = np.maximum(w.start, 0) + w.dur
    when = np.where(w.final, last, np.clip(np.searchsorted(moments, come), 1, last - 1))
    ends = np.searchsorted(moments, w.end) - 1  # clay and shutters: as late as they are seen
    when = np.where(~w.final & ~w.leaves, np.maximum(when, np.minimum(ends, last - 1)), when)
    for stage in w.stages.values():  # what stands at a stage takes the shade of that moment
        when[~w.final & (come <= stage) & (stage < w.end)] = int(abs(moments - stage).argmin())
    when[w.start < 0] = 0
    for i, p in enumerate(moments):
        use = when == i
        for f, t in shade(w, p, use, w.there(p) | (use & w.final)).items():
            tone[first[f]:first[f + 1]] = t
    np.savez(DATA, tone=tone, **{k: getattr(w, k) for k in raising.FIELDS})
    print("STATS shaded", len(w.size), "faces")


# ---------------------------------------------------------------- mesh
def works():
    w, d = plan(), dict(np.load(DATA))
    assert len(d["co"]) == len(w.co), "the hours have changed: run mesh again"
    for k, v in d.items():
        setattr(w, k, v)
    w.prepare()
    return w


def to_object(w, tex, extra=False):
    first = np.cumsum(w.size) - w.size
    me = bpy.data.meshes.new(NAME)
    me.from_pydata(w.co.tolist(), [], [list(range(a, a + n)) for a, n in zip(first.tolist(), w.size.tolist())], shade_flat=False)
    me.uv_layers.new(name="UVMap").uv.foreach_set("vector", w.uv.astype(np.float32).ravel())
    o_ = w.owner
    if extra:
        for title, a, b in (("Hours", w.start[o_], w.end[o_]), ("Path", w.path[:, 0], w.path[:, 1]), ("More", w.path[:, 2], (w.dur * np.where(w.leaves, 1, -1))[o_]), ("Kind", w.kind, 0 * w.kind)):
            me.uv_layers.new(name=title).uv.foreach_set("vector", np.stack([a, b], 1).astype(np.float32).ravel())
    tone = np.ones((len(w.co), 4), np.float32)
    tone[:, :3] = w.tone[:, None]
    me.color_attributes.new("Tone", "BYTE_COLOR", "POINT").data.foreach_set("color", tone.ravel())
    slots, index = {}, np.zeros(len(w.size), np.int32)
    for f, key in enumerate(zip((SETS[i] for i in w.pic), w.team.tolist())):
        if key not in slots:
            slots[key] = len(slots)
            me.materials.append(baking.material(("team" if key[1] else "eyrie") + f"-{key[0]}", os.path.join(tex, f"eyrie-{key[0]}"), True))
        index[f] = slots[key]
    me.polygons.foreach_set("material_index", index)
    me.normals_split_custom_set(w.no.tolist())
    o = bpy.data.objects.new(NAME, me)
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
    for name in ("start", "end", "dur", "leaves", "final", "team", "pic"):
        setattr(w, name, getattr(w, name)[face])
    w.size = np.full(len(face), 3)
    w.prepare()


def glb(tex):
    w = works()
    triangles(w)
    o = to_object(w, tex, True)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    path = os.path.join(WORK, NAME + ".glb")
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format="GLB", export_tangents=True, export_image_format="JPEG", export_image_quality=88)
    tri = w.size - 2
    line = np.linspace(0, 1, 961)
    kinds, C = raising.KINDS, raising.Crane
    table = {k: [] for k in kinds if k != "still"}
    for p in line:
        for k, (turn, scale, high) in w.crane.moves(p).items():
            table[next(n for n in table if kinds[n] == k)].append([round(turn, 4), round(scale, 4), round(high, 4)])
    info = {"stages": w.stages, "kinds": kinds, "triangles": int(tri.sum()), "mostAtOnce": int(max(tri[w.there(p)].sum() for p in line[::4])),
            "pictureSets": sorted(set(SETS)), "centres": {"wheel": C.WHEEL.tolist(), "jib": C.BASE.tolist(), "load": C.BASE.tolist()},
            "note": "the second number of each UV is stored as 1 - value, as glTF does", "moves": {"note": "961 rows from progress 0 to 1: turn (radians; the wheel turns about -Y, the others about Z), scale (always 1), way up in metres", **table}}
    json.dump(info, open(path[:-4] + ".json", "w"), separators=(",", ":"))
    print("STATS", info["triangles"], "triangles,", info["mostAtOnce"], "at once,", os.path.getsize(path) >> 20, "MB")


# ---------------------------------------------------------------- the Dwarven Smiths, in their own clips
def bodies_of(clips):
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
    return [0.0] * (LEAD * FPS) + [min(1.0, f / n) for f in range(n + HOLD * FPS)]


def back():
    """Goes on, stops, is taken down again, stops, goes on. An upgrade is cancelled: it goes all the way back."""
    speed, out = 1 / (SECONDS * FPS), []
    p, plan_ = (.46, ((3, 1), (1.5, 0), (6, -1.5), (1, 0), (4, 1.5))) if LEVEL == 1 else (.40, ((3, 1), (1.5, 0), (7.6, -2.0), (1.5, 0)))
    for seconds, way in plan_:
        for _ in range(int(seconds * FPS)):
            p = max(0.0, p + way * speed)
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
    s.render.resolution_percentage = int(os.environ.get("SIZE", 100))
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
    cam.location = Vector((0, 3.0 - dist * math.cos(a), dist * math.sin(a)))
    cam.rotation_euler = (Vector((0, 3.0, 0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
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
    for name in ("before" if LEVEL == 1 else "after", "site", "after"):  # one meadow turns into the next
        pic = N.new("ShaderNodeTexImage")
        pic.image, pic.extension = bpy.data.images.load(os.path.join(grounds, f"ground-{name}.png"), check_existing=True), "EXTEND"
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
    for m in building.data.materials:
        m.use_backface_culling = True  # as the game draws it
    bodies = bodies_of(clips)
    team = []
    for i, (home, turn, jobs) in enumerate(smiths.men(w, LEVEL)):
        o = bpy.data.objects.new("smith", bodies["Idle"][0])
        o.scale = (SMITH,) * 3
        s.collection.objects.link(o)
        team.append((smiths.Man(home, turn, jobs, i, w.crane), o))
    old = None
    for f, (p, name) in enumerate(names):
        places = [man.step(f, p, old is None or p != old) for man, _ in team]
        old = p
        if name is None:
            continue
        building.data.vertices.foreach_set("co", w.at(p).astype(np.float32).ravel())
        building.data.update()
        trodden.default_value, green.default_value = float(raising.smooth((p - .005) / .12)), float(raising.smooth((p - .90) / .10))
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
    want = {LEAD * FPS + round(float(v) * SECONDS * FPS): v for v in os.environ["AT"].split(",")}
    film([(p, os.path.join(WORK, f"still-{LEVEL}-{p:.3f}.png") if f in want else None) for f, p in enumerate(forward()[:max(want) + 1])])
else:
    part, of = map(int, os.environ.get("PART", "1/1").split("/"))
    line = forward() if MODE == "film" else back()
    folder = os.path.join(WORK, f"{MODE}-{LEVEL}")
    os.makedirs(folder, exist_ok=True)
    path = lambda f: os.path.join(folder, f"frame-{f:04d}.png")
    before = [] if MODE == "film" else [(p, None) for p in forward() if p <= line[0]]  # the men are already at work
    film(before + [(p, path(f) if f % of == part - 1 and not os.path.exists(path(f)) else None) for f, p in enumerate(line)])
