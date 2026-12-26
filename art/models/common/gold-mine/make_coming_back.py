"""The Gold Mine coming back: shade, film and model for the game (T359). Places and hours come from coming_back.py.

    B="blender -b --factory-startup --python-exit-code 1 -P make_coming_back.py --"
    $B shade <work dir> [1|2|3]                                     tones-N.npy of each stage, from pieces.npz of make_mine.py
    AT=.30,.56 $B still <work dir> <pictures> <textures> <idle.glb>    single moments
    PART=1/4 $B film ...                                            frames of the film; `back` stops, runs backwards, goes on
    $B glb <work dir> <pictures>                                    gold-mine-coming-back.glb: one bone for each part, the
                                                                    heap changes shape; its clip lasts 1 s, so time = progress

level-2 or level-3 at the end: the larger mines (T441, T407), from coming_back_level_2.py and coming_back_level.py.

<pictures>: mine_color, mine_orm, mine_normal .png of make_mine.py. <textures>: Poly Haven, as for ground.py. The mine
comes back grey, without owner; the last second of the film shows it converted, with the colour of a side.
"""
import json
import math
import os
import struct
import subprocess
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "content/art/building-standard.json").exists())
sys.path[:0] = [str(HERE), str(ROOT / "art/concepts/common"), str(ROOT / "art/concepts/common/gold-mine")]
import coming_back
import coming_back_level
import coming_back_level_2

MODE, WORK, *rest = sys.argv[sys.argv.index("--") + 1:]
LEVEL = next((n for n in (2, 3) if f"level-{n}" in rest), 1)
rest = [r for r in rest if r != f"level-{LEVEL}"]
NAME = f"gold-mine-level-{LEVEL}" if LEVEL > 1 else "gold-mine"
FPS, HOLD = 24, 4
PAINT, GREY, BLUE = .62, (.125, .122, .116), (.026, .098, .33)  # as in make_mine.py
WIDE = int(os.environ.get("WIDE", 1920))
bpy.ops.wm.read_factory_settings(use_empty=True)
mine = {1: coming_back, 2: coming_back_level_2, 3: coming_back_level}[LEVEL].Return(f"{WORK}/pieces.npz")
SECONDS = mine.SECONDS
FIRST = np.cumsum(mine.sizes) - mine.sizes
FACES = [mine.corner[a:a + n].tolist() for a, n in zip(FIRST, mine.sizes)]
LOOP_PART = mine.owner[mine.corner]


# ---------------------------------------------------------------- shade
def shade(only=(1, 2, 3)):
    """The shade of the pieces on each other in a stage, as make_mine.py bakes it; NaN where a piece is away."""
    k = np.arange(40) + .5
    z, turn = np.sqrt(1 - k / 40), k * math.pi * (1 + 5 ** .5)
    rays_up = np.stack([np.sqrt(1 - z * z) * np.cos(turn), np.sqrt(1 - z * z) * np.sin(turn), z], 1)
    for s in only:
        p, out = (.30, .56, 1.0)[s - 1], np.full(len(mine.corner), np.nan)
        co, there = mine.at(p), mine.there(p)[mine.owner]
        use = [n for n, f in enumerate(FACES) if there[f[0]]]
        ground = [(-30, -30, -.03), (30, -30, -.03), (30, 30, -.03), (-30, 30, -.03)]
        tree = BVHTree.FromPolygons(co.tolist() + ground, [FACES[n] for n in use] + [[len(co) + i for i in range(4)]])
        for n in use:
            pts = co[FACES[n]]
            c = pts.mean(0)
            d = np.cross(pts - c, np.roll(pts, -1, 0) - c).sum(0)
            if np.linalg.norm(d) < 1e-9:
                out[FIRST[n]:FIRST[n] + len(pts)] = 1
                continue
            d /= np.linalg.norm(d)
            x = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))
            x /= np.linalg.norm(x)
            rays = [Vector(r) for r in (rays_up @ np.stack([x, np.cross(d, x), d])).tolist()]
            for i, v in enumerate(pts):
                start, near = Vector(v * .88 + c * .12 + d * .03), 0
                for r in rays:
                    hit = tree.ray_cast(start, r, 1.6)[3]
                    near += 0 if hit is None else (1 - hit / 1.6) ** .8
                out[FIRST[n] + i] = 1 - .62 * min(1, max(0, near / len(rays) - .06))
        np.save(f"{WORK}/tones-{s}.npy", out)
        print("STATS shade of stage", s, len(use), "faces", flush=True)


def tones():
    t = np.stack([np.load(f"{WORK}/tones-{s}.npy") for s in (1, 2, 3)], 1)
    known = np.isfinite(t)
    return np.where(known, t, 0), known


def tone_at(p, t, known):
    w = mine.blend(p)[LOOP_PART] * known + known * 1e-6
    total = w.sum(1)
    return np.where(total > 0, (t * w).sum(1) / np.maximum(total, 1e-9), .95)


# ---------------------------------------------------------------- mesh
def material(name, tex, team=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    bsdf = next(n for n in N if n.type == "BSDF_PRINCIPLED")

    def picture(kind):
        n = N.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(f"{tex}/mine_{kind}.png", check_existing=True)
        if kind != "color":
            n.image.colorspace_settings.name = "Non-Color"
        return n.outputs[0]

    def times(a, b):
        n = N.new("ShaderNodeMix")
        n.data_type, n.blend_type = "RGBA", "MULTIPLY"
        n.inputs[0].default_value = 1
        L.new(a, n.inputs[6])
        L.new(b, n.inputs[7])
        return n.outputs[2]
    tone = N.new("ShaderNodeVertexColor")
    tone.layer_name = "Tone"
    c = times(picture("color"), tone.outputs[0])
    if team:
        paint = N.new("ShaderNodeRGB")
        paint.name = "owner"
        c = times(c, paint.outputs[0])
    L.new(c, bsdf.inputs["Base Color"])
    sep, nm = N.new("ShaderNodeSeparateColor"), N.new("ShaderNodeNormalMap")
    L.new(picture("orm"), sep.inputs[0])
    L.new(sep.outputs[1], bsdf.inputs["Roughness"])
    L.new(sep.outputs[2], bsdf.inputs["Metallic"])
    L.new(picture("normal"), nm.inputs["Color"])
    L.new(nm.outputs[0], bsdf.inputs["Normal"])
    return m


def to_object(co, tex=None):
    me = bpy.data.meshes.new("mine")
    me.from_pydata(co.tolist(), [], FACES)
    me.uv_layers.new(name="UVMap").uv.foreach_set("vector", mine.uv.astype(np.float32).ravel())
    me.color_attributes.new("Tone", "FLOAT_COLOR", "CORNER")
    if tex:
        me.materials.append(material("mine", tex))
        me.materials.append(material("team", tex, True))
    me.polygons.foreach_set("material_index", mine.team.astype(np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(FACES), bool))
    me.set_sharp_from_angle(angle=math.radians(38))
    o = bpy.data.objects.new("mine", me)
    bpy.context.scene.collection.objects.link(o)
    return o


# ---------------------------------------------------------------- films
def forward():
    n = SECONDS * FPS
    return [(min(1.0, f / n), min(1, max(0, (f - n - 1.6 * FPS) / FPS))) for f in range(n + HOLD * FPS)]


def back():
    """It comes back, stops, falls into the ruin again, stops, and goes on."""
    speed, out, p = 1 / (SECONDS * FPS), [], .40
    for seconds, way in ((4, 1), (1.5, 0), (6, -1.5), (1, 0), (4, 1.5)):
        for _ in range(int(seconds * FPS)):
            p += way * speed
            out.append((p, 0))
    return out


def spot(pitch, turn):
    p, a = math.radians(pitch), math.radians(turn)
    return Vector((math.sin(a) * math.cos(p), -math.cos(a) * math.cos(p), math.sin(p)))


def film(shots):
    """shots: (progress, how much of the owner's colour, number of the frame, file)."""
    import ground
    import solid
    tex, photos, man = rest[:3]
    solid.materials(photos, (.1, .1, .1, 1))
    ground.SPOTS = [(-7.6, -2.0, 60), (7.0, 1.4, 250), (6.6, -3.4, 200)]  # they only give the size, and do nothing
    if LEVEL == 2:  # the meadow of its approved picture
        ground.TRODDEN, ground.ROAD, ground.FAR, ground.SIDE = 5.6, 6.9, 46, 220
        ground.SEEN = lambda right, up: up > -16 and abs(right) < 17 + .62 * max(0, up)
        ground.SPOTS = [(-8.6, -2.2, 60), (8.4, 1.2, 250), (7.4, -4.2, 200)]
    if LEVEL == 3:  # the larger meadow of game.py
        ground.TRODDEN, ground.ROAD, ground.FAR, ground.SIDE = 6.2, 7.5, 80, 260
        ground.SEEN = lambda right, up: up > -14 and abs(right) < 17 + .62 * max(0, up)
        ground.SPOTS = [(-9.6, -2.8, 60), (9.6, 1.2, 250), (8.2, -4.6, 200)]
    ground.make(photos, [man], 3)
    loops = []
    for o in bpy.data.objects:
        for track in (o.animation_data.nla_tracks if o.animation_data else ()):
            strip = track.strips[0]
            a, b = strip.action.frame_range
            shift = strip.action_frame_start - a
            strip.action_frame_start, strip.action_frame_end, strip.repeat = a, b, 60
            strip.frame_start_ui = -shift - (b - a)
            loops.append(b - a)
    s = bpy.context.scene
    w = s.world = bpy.data.worlds.new("w")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value, bg.inputs[1].default_value = (.40, .44, .49, 1), .75
    sun, cam = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")), bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    for o in (sun, cam):
        s.collection.objects.link(o)
    s.camera = cam
    sun.data.energy, sun.data.angle, sun.data.color = 3.9, .06, (1, .93, .83)
    sun.rotation_euler = spot(48, -17).to_track_quat("Z", "Y").to_euler()
    cam.data.angle = math.radians(54)  # the camera of concept/*/in-game.png
    a, up = math.radians(45), {1: .4, 2: 1.8, 3: 2.3}[LEVEL]
    cam.location = Vector((-up * math.sin(a), up * math.cos(a), 1.2)) + spot(38, 45) * 14 / math.tan(math.radians(27))
    cam.rotation_euler = spot(38, 45).to_track_quat("Z", "Y").to_euler()
    s.render.engine = "BLENDER_EEVEE"
    s.eevee.taa_render_samples = 24
    s.view_settings.view_transform = "Standard"
    s.render.resolution_x, s.render.resolution_y = WIDE, WIDE * 9 // 16
    if LEVEL == 2:  # that of its approved picture, a little higher: the wheels fly over the frames
        cam.data.shift_y = .05
        s.render.resolution_y = WIDE * 2 // 3
    if LEVEL == 3:  # the camera of its approved picture, cut to its middle
        cam.data.shift_y = .095
        s.render.resolution_y = WIDE * 5 // 6
    s.render.image_settings.file_format = "PNG"
    house = to_object(mine.at(1), tex)
    me = house.data
    paint = me.materials[1].node_tree.nodes["owner"].outputs[0]
    t, known = tones()
    colour = np.ones((len(me.loops), 4), np.float32)
    for p, own, f, name in shots:
        me.vertices.foreach_set("co", mine.at(p).astype(np.float32).ravel())
        colour[:, :3] = tone_at(p, t, known)[:, None]
        me.color_attributes["Tone"].data.foreach_set("color", colour.ravel())
        me.update()
        paint.default_value = [(g + (b - g) * own) / PAINT for g, b in zip(GREY, BLUE)] + [1]
        s.frame_set(f)
        s.render.filepath = name
        bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------- the model for the game
def glb(tex):
    """Mesh, bones and one clip, written by hand: Blender would turn the parts into its own bones."""
    o = to_object(mine.at(1))
    me = o.data
    me.calc_loop_triangles()
    tri = np.array([t.loops[:] for t in me.loop_triangles])
    face = np.array([t.polygon_index for t in me.loop_triangles])
    # Rest: each part at its middle, unturned. The skin of the heap rests as the finished one.
    rest_co = mine.local.copy()
    me.vertices.foreach_set("co", mine.co.astype(np.float32).ravel())
    me.update()
    no = np.array([n.vector[:] for n in me.corner_normals])
    t, known = tones()
    final = np.where(known.any(1), np.where(known[:, 2], t[:, 2], np.where(known[:, 1], t[:, 1], t[:, 0])), .95)
    blob, doc = bytearray(), {"asset": {"version": "2.0", "generator": "make_coming_back.py"}, "accessors": [], "bufferViews": [], "scene": 0}
    turned = lambda v: np.stack([v[..., 0], v[..., 2], -v[..., 1]], -1)  # glTF has Y up
    code = {np.dtype("f4"): 5126, np.dtype("u4"): 5125, np.dtype("u2"): 5123, np.dtype("u1"): 5121}

    def put(raw, **kw):
        while len(blob) % 4:
            blob.append(0)
        doc["bufferViews"].append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(raw), **kw})
        blob.extend(raw)
        return len(doc["bufferViews"]) - 1

    def acc(a, kind, dtype="f4", limits=False, **kw):
        a = np.ascontiguousarray(a, dtype)
        doc["accessors"].append({"bufferView": put(a.tobytes()), "componentType": code[a.dtype], "count": len(a), "type": kind, **kw})
        if limits:
            b = a.reshape(len(a), -1)
            doc["accessors"][-1].update(min=b.min(0).tolist(), max=b.max(0).tolist())
        return len(doc["accessors"]) - 1
    skin = mine.owner == mine.owner[mine.skin_rows[0]]

    def primitive(use, mat, bones=True):
        loops = tri[use].ravel()
        v = mine.corner[loops]
        row = np.concatenate([rest_co[v] if bones else mine.co[v], no[loops], mine.uv[loops], final[loops][:, None], mine.owner[v][:, None]], 1)
        row, back_ = np.unique(row.round(6), axis=0, return_inverse=True)
        n = len(row)
        out = {"attributes": {"POSITION": acc(turned(row[:, :3]), "VEC3", limits=True), "NORMAL": acc(turned(row[:, 3:6]), "VEC3"),
                              "TEXCOORD_0": acc(row[:, 6:8] * (1, -1) + (0, 1), "VEC2"),
                              "COLOR_0": acc(np.c_[np.repeat(np.round(row[:, 8:9] * 255), 3, 1), np.full(n, 255)], "VEC4", "u1", normalized=True)},
               "indices": acc(back_.reshape(-1), "SCALAR", "u4"), "material": mat}
        if bones:
            out["attributes"]["JOINTS_0"] = acc(np.c_[row[:, 9:10], np.zeros((n, 3))], "VEC4", "u2")
            out["attributes"]["WEIGHTS_0"] = acc(np.tile((1, 0, 0, 0), (n, 1)), "VEC4")
        else:  # the heap: three other shapes
            at = {tuple(k): j for j, k in enumerate(mine.co[mine.skin_rows].round(6))}
            which = [at[tuple(k)] for k in row[:, :3]]
            out["targets"] = [{"POSITION": acc(turned((mine.skin[k] - mine.skin[3])[which]), "VEC3", limits=True)} for k in (0, 1, 2)]
        return out
    is_skin = skin[mine.corner[tri[:, 0]]]
    team = mine.team[face]
    doc["meshes"] = [{"name": "pieces", "primitives": [primitive(~is_skin & ~team, 0), primitive(~is_skin & team, 1)]},
                     {"name": "heap", "weights": [0, 0, 0], "primitives": [primitive(is_skin, 0, False)]}]
    for kind in ("color", "orm", "normal"):
        path = f"{WORK}/{kind}.jpg"
        subprocess.run(["magick", f"{tex}/mine_{kind}.png", "-alpha", "off", "-quality", "88", path], check=True)
        doc.setdefault("images", []).append({"bufferView": put(Path(path).read_bytes()), "mimeType": "image/jpeg", "name": f"mine_{kind}"})
    doc["textures"] = [{"source": k} for k in range(3)]
    look = {"pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicRoughnessTexture": {"index": 1}}, "normalTexture": {"index": 2}}
    doc["materials"] = [{"name": "mine", **look}, {"name": "team", **look, "pbrMetallicRoughness": {**look["pbrMetallicRoughness"], "baseColorFactor": [round(c / PAINT, 4) for c in GREY] + [1]}}]
    # Keys: where a way begins and ends, where a stone swells or goes, and enough in between.
    samplers, channels, times = [], [], {}
    q_up = lambda q: np.stack([q[..., 1], q[..., 3], -q[..., 2], q[..., 0]], -1)
    n = len(mine.parts)
    turns = np.r_[mine.start, mine.end[mine.end < 1], mine.gap[mine.gap < 1]]  # what comes or goes does so within 0.00002
    turns = np.ceil(turns * 1e6) / 1e6  # never a hair before the hour, when the part is still away
    grid = np.unique(np.r_[np.linspace(0, 1, 20 * SECONDS + 1), .30, .56, turns, turns - 2e-5].round(6))
    poses = [mine.pose(p) for p in grid]
    C, Q, S = (np.stack([q[k] for q in poses]) for k in range(3))
    on = np.stack([mine.there(p) for p in grid])
    S = np.where(on[..., None], S, 0)
    nodes = []

    def thin(v, tol):
        """Keys that a straight line between their neighbours does not give."""
        keep, a = [0], 0
        while a < len(v) - 1:
            step, best = 1, a + 1
            while a + step < len(v):
                b = a + step
                k = np.linspace(0, 1, step + 1)[:, None]
                if abs(v[a] + (v[b] - v[a]) * k - v[a:b + 1]).max() > tol:
                    break
                best = b
                step *= 2
            keep.append(best)
            a = best
        return np.array(keep)

    def channel(node, path, v, tol, kind):
        keys = thin(v, tol)
        if len(keys) == 2 and abs(v[0] - v[-1]).max() <= tol:
            return
        at = grid[keys].astype("f4")
        if at.tobytes() not in times:
            times[at.tobytes()] = acc(at, "SCALAR", limits=True)
        samplers.append({"input": times[at.tobytes()], "output": acc(v[keys].ravel() if path == "weights" else v[keys], kind), "interpolation": "LINEAR"})
        channels.append({"sampler": len(samplers) - 1, "target": {"node": node, "path": path}})
        if path == "weights":
            doc["accessors"][samplers[-1]["output"]]["count"] = len(keys) * 3
    for j in range(n):
        q = Q[:, j].copy()
        for k in range(1, len(q)):
            if (q[k] * q[k - 1]).sum() < 0:
                q[k] *= -1
        nodes.append({"name": f"{mine.names[j].replace(' ', '-')}-{j}", "translation": turned(C[-1, j]).tolist(), "rotation": q_up(q[-1]).tolist(), "scale": S[-1, j][[0, 2, 1]].tolist()})
        channel(j, "translation", turned(C[:, j]), .004, "VEC3")
        channel(j, "rotation", q_up(q), .003, "VEC4")
        channel(j, "scale", S[:, j][:, [0, 2, 1]], .01, "VEC3")
    doc["nodes"] = nodes + [{"name": "mine", "children": list(range(n))}, {"name": "pieces", "mesh": 0, "skin": 0}, {"name": "heap", "mesh": 1}]
    doc["skins"] = [{"joints": list(range(n)), "skeleton": n}]
    weights = np.zeros((len(grid), 3))
    for k, p in enumerate(grid):
        i = sum(p > h[0] for h in coming_back.HEAP[1:])
        u = float(coming_back.smooth((p - coming_back.HEAP[i][0]) / (coming_back.HEAP[i][1] - coming_back.HEAP[i][0])))
        weights[k, i] = 1 - u
        if i < 2:
            weights[k, i + 1] = u
    channel(n + 2, "weights", weights, .002, "SCALAR")
    doc["animations"] = [{"name": "ComingBack", "samplers": samplers, "channels": channels}]
    doc["scenes"] = [{"nodes": [n, n + 1, n + 2]}]
    doc["extras"] = {"stages": coming_back.STAGES, "note": "time in seconds = progress; every part is one bone"}
    while len(blob) % 4:
        blob.append(0)
    doc["buffers"] = [{"byteLength": len(blob)}]
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    path = f"{WORK}/{NAME}-coming-back.glb"
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(text) + len(blob)) + struct.pack("<I4s", len(text), b"JSON") + text + struct.pack("<I4s", len(blob), b"BIN\0") + blob)
    print("STATS glb", n, "bones", len(tri), "triangles", len(channels), "channels", os.path.getsize(path) >> 20, "MB")


if MODE == "shade":
    shade([int(r) for r in rest] or (1, 2, 3))
elif MODE == "glb":
    glb(rest[0])
elif MODE == "still":
    film([(float(v), 0, round(float(v) * SECONDS * FPS), f"{WORK}/still-{float(v):.3f}.png") for v in os.environ["AT"].split(",")])
else:
    part, of = map(int, os.environ.get("PART", "1/1").split("/"))
    line = forward() if MODE == "film" else back()
    os.makedirs(f"{WORK}/{MODE}", exist_ok=True)
    film([(p, own, f, f"{WORK}/{MODE}/frame-{f:04d}.png") for f, (p, own) in enumerate(line) if f % of == part - 1 and not os.path.exists(f"{WORK}/{MODE}/frame-{f:04d}.png")])
