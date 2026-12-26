"""The Crystal Mine coming back: shade, film and model for the game (T374). Places and hours come from coming_back.py.

    B="blender -b --factory-startup --python-exit-code 1 -P make_coming_back.py --"
    $B shade <work dir> <1|2|3>                                     tones-N.npy, from pieces.npz of make_mine.py; one for each stage
    AT=.30,.56 $B still <work dir> <pictures> <media> <checkout>    single moments; <checkout> has unreal SourceArt
    PART=1/4 $B film ...                                            frames of the film; `back` stops, runs backwards, goes on
    $B glb <work dir> <pictures>                                    crystal-mine-coming-back.glb: one bone for each part;
                                                                    its clip lasts 1 s, so time = progress
    $B touch <work dir>                                             which big pieces pass through each other, and when

level-3 or level-2 at the end: the mine of that level (T408, T458), from coming_back_level.py or coming_back_level_2.py.

<pictures>: mine_color, mine_orm, mine_normal .png of make_mine.py. Field, light and camera are those of the
approved picture in the game (character.py). The mine comes back grey, without owner; the last second of the film shows
it converted, with the colour of a side.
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
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "content/art/building-standard.json").exists())
CONCEPT = ROOT / "art/concepts/common/crystal-mine"
sys.path.insert(0, str(HERE))
import coming_back
import coming_back_level
import coming_back_level_2

MODE, WORK, *rest = sys.argv[sys.argv.index("--") + 1:]
LEVEL = next((n for n in (2, 3) if f"level-{n}" in rest), 1)
rest = [r for r in rest if not r.startswith("level-")]
NAME = f"crystal-mine-level-{LEVEL}" if LEVEL > 1 else "crystal-mine"
FPS, SECONDS, HOLD = 24, 24, 4
PAINT, GREY, BLUE = .62, (.150, .146, .138), (.021, .083, .30)  # as in light_set.py and make_mine.py
WIDE = int(os.environ.get("WIDE", 1920))
bpy.ops.wm.read_factory_settings(use_empty=True)
mine = {1: coming_back, 2: coming_back_level_2, 3: coming_back_level}[LEVEL].Return(f"{WORK}/pieces.npz")
FIRST = np.cumsum(mine.sizes) - mine.sizes
FACES = [mine.corner[a:a + n].tolist() for a, n in zip(FIRST, mine.sizes)]
LOOP_PART = mine.owner[mine.corner]


# ---------------------------------------------------------------- shade
def shade():
    """The shade of the pieces on each other in one stage, as make_mine.py bakes it; NaN where a piece is away."""
    s = int(rest[0]) - 1
    k = np.arange(40) + .5
    z, turn = np.sqrt(1 - k / 40), k * math.pi * (1 + 5 ** .5)
    rays_up = np.stack([np.sqrt(1 - z * z) * np.cos(turn), np.sqrt(1 - z * z) * np.sin(turn), z], 1)
    out = np.full(len(mine.corner), np.nan)
    for p in ((.30, .56, 1.0)[s],):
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
        print("STATS shade of stage", s + 1, len(use), "faces", flush=True)
    np.save(f"{WORK}/tones-{s + 1}.npy", out)


def tones():
    t = np.stack([np.load(f"{WORK}/tones-{n}.npy") for n in (1, 2, 3)], 1)
    known = np.isfinite(t)
    return np.where(known, t, 0), known


def tone_at(p, t, known):
    w = mine.blend(p)[LOOP_PART] * known + known * 1e-6
    total = w.sum(1)
    out = np.where((total > 0) & known.any(1), (t * w).sum(1) / np.maximum(total, 1e-9), .95)
    k = float(coming_back.smooth((p - .10) / .14))  # the first pieces come up alone: nothing shades them yet
    return out * k + np.maximum(out, .85) * (1 - k)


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
        if kind in ("orm", "normal"):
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


def dwarf(path, x, y, face, n):
    """One Dwarf Infantry, 1.40 m, on his guard: he only gives the size."""
    old = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in old]
    rig = next(o for o in new if o.type == "ARMATURE")
    for o in new:
        o.hide_render = o.type == "MESH" and not o.find_armature()  # the shape glTF uses to draw bones
    act = rig.animation_data.action
    a, b = act.frame_range
    strip = rig.animation_data.nla_tracks.new().strips.new("idle", 0, act)
    strip.repeat = 60
    strip.frame_start_ui = -(b - a) * (n * .37 % 1) - (b - a)
    rig.animation_data.action = None
    bpy.context.scene.frame_set(0)
    deps = bpy.context.evaluated_depsgraph_get()
    z = [(o.matrix_world @ v.co).z for o in new if o.type == "MESH" and not o.hide_render for v in o.evaluated_get(deps).data.vertices]
    k = 1.40 / (max(z) - min(z))
    root = bpy.data.objects.new("dwarf", None)
    bpy.context.scene.collection.objects.link(root)
    for o in new:
        if o.parent is None:
            o.parent = root
    root.matrix_world = Matrix.Translation((x, y, -min(z) * k - .02)) @ Matrix.Rotation(face, 4, "Z") @ Matrix.Scale(k, 4)


def film(shots):
    """shots: (progress, how much of the owner's colour, number of the frame, file)."""
    tex, media, checkout = rest[:3]
    # The field, light and camera of the approved picture: the concept script, with an empty in place of the mine.
    root = bpy.data.objects.new("mine", None)
    bpy.context.scene.collection.objects.link(root)
    sys.argv = ["character.py", "--", *([str(LEVEL)] if LEVEL > 1 else []), "game", "none.png", checkout, media]
    text = (CONCEPT / "character.py").read_text()
    for a, b in (("bpy.ops.render.render(write_still=True)", "pass"), ("    dwarves()\n", "")):
        assert a in text, a
        text = text.replace(a, b)
    if LEVEL > 1:  # the field of build_level.py, which reads character.py itself
        whole, text = text, (CONCEPT / "build_level.py").read_text()
        read = 'SOURCE = (Path(__file__).resolve().parent / "character.py").read_text()'
        assert read in text
        text = text.replace(read, "SOURCE = WHOLE")
    names = {"__name__": "mine", "__file__": str(CONCEPT / "character.py"), **({"WHOLE": whole} if LEVEL > 1 else {})}
    exec(compile(text, "character.py", "exec"), names)
    man = f"{media}/art/dwarves/dwarf-infantry/animation/idle-shield/v002/IdleShield.glb"
    for n, ((x, y), face) in enumerate(zip(names["SPOTS"], (2.0, .9, .3, -.8, -1.3, -2.3, 1.2, 1.5))):
        dwarf(man, x, y, face, n)
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.eevee.taa_render_samples = 24
    s.render.resolution_x, s.render.resolution_y = WIDE, WIDE * 9 // 16
    s.render.resolution_percentage = 100
    s.render.image_settings.file_format = "PNG"
    house = to_object(mine.at(1), tex)
    house.parent = root
    me = house.data
    paint = me.materials[1].node_tree.nodes["owner"].outputs[0]
    t, known = tones()
    colour = np.ones((len(me.loops), 4), np.float32)
    for p, own, f, name in shots:
        place, normal = mine.at(p, True)
        me.vertices.foreach_set("co", place.astype(np.float32).ravel())
        colour[:, :3] = tone_at(p, t, known)[:, None]
        me.color_attributes["Tone"].data.foreach_set("color", colour.ravel())
        me.update()
        me.normals_split_custom_set(normal)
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
    # Rest: each part at its middle, unturned.
    rest_co = mine.local.copy()
    no = mine.normal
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

    def primitive(use, mat):
        loops = tri[use].ravel()
        v = mine.corner[loops]
        row = np.concatenate([rest_co[v], no[loops], mine.uv[loops], final[loops][:, None], mine.owner[v][:, None]], 1)
        row, back_ = np.unique(row.round(6), axis=0, return_inverse=True)
        n = len(row)
        return {"attributes": {"POSITION": acc(turned(row[:, :3]), "VEC3", limits=True), "NORMAL": acc(turned(row[:, 3:6]), "VEC3"),
                               "TEXCOORD_0": acc(row[:, 6:8] * (1, -1) + (0, 1), "VEC2"),
                               "COLOR_0": acc(np.c_[np.repeat(np.round(row[:, 8:9] * 255), 3, 1), np.full(n, 255)], "VEC4", "u1", normalized=True),
                               "JOINTS_0": acc(np.c_[row[:, 9:10], np.zeros((n, 3))], "VEC4", "u2"), "WEIGHTS_0": acc(np.tile((1, 0, 0, 0), (n, 1)), "VEC4")},
                "indices": acc(back_.reshape(-1), "SCALAR", "u4"), "material": mat}
    team = mine.team[face]
    doc["meshes"] = [{"name": "pieces", "primitives": [primitive(~team, 0), primitive(team, 1)]}]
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
    grid = np.unique(np.r_[np.linspace(0, 1, 481), .30, .56, turns, turns - 2e-5].round(6))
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
        samplers.append({"input": times[at.tobytes()], "output": acc(v[keys], kind), "interpolation": "LINEAR"})
        channels.append({"sampler": len(samplers) - 1, "target": {"node": node, "path": path}})
    for j in range(n):
        q = Q[:, j].copy()
        for k in range(1, len(q)):
            if (q[k] * q[k - 1]).sum() < 0:
                q[k] *= -1
        nodes.append({"name": f"{mine.names[j].replace(' ', '-')}-{j}", "translation": turned(C[-1, j]).tolist(), "rotation": q_up(q[-1]).tolist(), "scale": S[-1, j][[0, 2, 1]].tolist()})
        channel(j, "translation", turned(C[:, j]), .004, "VEC3")
        channel(j, "rotation", q_up(q), .003, "VEC4")
        channel(j, "scale", S[:, j][:, [0, 2, 1]], .01, "VEC3")
    doc["nodes"] = nodes + [{"name": "mine", "children": list(range(n))}, {"name": "pieces", "mesh": 0, "skin": 0}]
    doc["skins"] = [{"joints": list(range(n)), "skeleton": n}]
    doc["animations"] = [{"name": "ComingBack", "samplers": samplers, "channels": channels}]
    doc["scenes"] = [{"nodes": list(range(n, len(doc["nodes"])))}]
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


def touch():
    """Big pieces that pass through each other on their way, by how many of their faces cross; pieces that rest are left out."""
    big = [n for n, q in enumerate(mine.parts) if not q.name.startswith(("chip", "fresh", "load", "burst", "pebble", "1 ", "crystal", "foot top"))]
    by = {n: [] for n in big}
    for f in FACES:
        if mine.owner[f[0]] in by:
            by[mine.owner[f[0]]].append(f)
    rows = {n: np.where(mine.owner == n)[0] for n in big}
    faces = {n: [[v - rows[n][0] for v in f] for f in by[n]] for n in big}
    assert all((np.diff(rows[n]) == 1).all() for n in big)
    seen = {}
    for p in np.linspace(.30, 1, 141):
        co, seg, here = mine.at(p), mine.now(p), mine.there(p)
        moves = [n for n in big if here[n] and 0 < seg[1][n] < 1]
        trees = {}
        tree = lambda n: trees.setdefault(n, BVHTree.FromPolygons(co[rows[n]].tolist(), faces[n]))
        for a in moves:
            for b in big:
                if b == a or not here[b] or (b in moves and b < a) or (co[rows[a]].min(0) > co[rows[b]].max(0)).any() or (co[rows[b]].min(0) > co[rows[a]].max(0)).any():
                    continue
                n = len(tree(a).overlap(tree(b)))
                if n:
                    seen.setdefault((mine.names[a], mine.names[b]), []).append((round(float(p), 3), n))
    for (a, b), hits in sorted(seen.items(), key=lambda q: -max(n for _, n in q[1])):
        print("STATS", a, "|", b, "|", hits[0][0], "to", hits[-1][0], "most", max(hits, key=lambda q: q[1]))


if MODE == "touch":
    touch()
elif MODE == "shade":
    shade()
elif MODE == "glb":
    glb(rest[0])
elif MODE == "still":
    film([(float(v), 0, round(float(v) * SECONDS * FPS), f"{WORK}/still-{float(v):.3f}.png") for v in os.environ["AT"].split(",")])
else:
    part, of = map(int, os.environ.get("PART", "1/1").split("/"))
    line = forward() if MODE == "film" else back()
    os.makedirs(f"{WORK}/{MODE}", exist_ok=True)
    film([(p, own, f, f"{WORK}/{MODE}/frame-{f:04d}.png") for f, (p, own) in enumerate(line) if f % of == part - 1 and not os.path.exists(f"{WORK}/{MODE}/frame-{f:04d}.png")])
