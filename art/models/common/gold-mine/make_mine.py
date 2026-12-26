"""Light Gold Mine and its two stages, baked from the solid of its approved views (T347).

    blender -b --factory-startup --python-exit-code 1 -P make_mine.py -- <textures> <out dir> [shape|keep|pieces] [level-2|level-3] [pixels]

Runs the modelling half of art/concepts/common/gold-mine/build_mine.py for the finished mine, the
ruin and the half restored mine while ../light_solid.py makes a light twin of every piece. All
twins share one picture set (4096 px). Writes gold-mine-{light,stage-1,stage-2}.glb: metres, front
-Y, ground 0, two materials with the same pictures: `mine`, and `team` for the colour of the
owner (a factor on light grey paint, so the game can change it). The vertex colour (Tone) is the
shade of the pieces on each other. `shape` stops before the bake and prints the triangles; `pieces`
too, and writes pieces.npz: every piece with its place in each stage, for coming_back.py (T359).
`level-2` (T430) and `level-3` (T397) make the larger mines from build_level.py and its stages: gold-mine-level-<n>-*.glb.
"""
import json
import math
import os
import random
import struct
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "content/art/building-standard.json").exists())
CONCEPT = ROOT / "art/concepts/common"
sys.path[:0] = [str(HERE.parent), str(CONCEPT), str(CONCEPT / "gold-mine")]
import light_solid as light
import solid

args = sys.argv[sys.argv.index("--") + 1:]
TEX, OUT = args[0], Path(args[1])
SHAPE, SIZE = "shape" in args, next((int(a) for a in args[2:] if a.isdigit()), 4096)
OUT.mkdir(parents=True, exist_ok=True)
KEEP = "keep" in args  # the pictures of the last run
LEVEL = next((n for n in (2, 3) if f"level-{n}" in args), 1)
MINE = f"gold-mine-level-{LEVEL}-" if LEVEL > 1 else "gold-mine-"
LIMIT = json.load(open(ROOT / "content/art/building-standard.json"))["limits"]["triangles"]
NAMES = {3: "light", 1: "stage-1", 2: "stage-2"}
PAINT = .62  # the grey the owner's colour is painted on
TEAM = {3: (.026, .098, .33), 1: (.125, .122, .116), 2: (.125, .122, .116)}
CELL = 7.0 if LEVEL == 1 else 16.0  # room for the widest piece where it stands

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
light.STATE["samples"] = {}
light.RULES.update({
    ("coil", 0): "skip",                                          # core under the rope
    ("bucket", 5): "skip", ("bucket", 6): "skip",                 # small pins and the ring of the bail
    ("trough", 1): "paint",                                       # thin iron floor of the trough
    ("flow", "lumps"): .45,
    ("gold", "lumps"): .62,
    ("debris", "lumps"): .42,
})
if LEVEL == 3:  # three carts, three decks and a larger heap in the same number of triangles
    light.STATE.update(round=36, winding=12, standing=70)
    light.RULES.update({("heap", "lumps"): .42, ("flow", "lumps"): .20, ("gold", "lumps"): .32, ("debris", "lumps"): .40})
if LEVEL == 2:  # two carts, one deck
    light.STATE.update(round=40, winding=14, standing=90)
    light.RULES.update({("heap", "lumps"): .55, ("flow", "lumps"): .28, ("gold", "lumps"): .42, ("debris", "lumps"): .40})
light.watch(solid)


def swap(code):
    """The building script without its fresh start, the owner's colour as light grey paint."""
    code = code.replace("bpy.ops.wm.read_factory_settings(use_empty=True)", "").replace("(.026, .098, .33, 1) if STAGE == 3 else (.125, .122, .116, 1)", "(%s, %s, %s, 1)" % ((PAINT,) * 3))
    assert f"({PAINT}, " in code
    return code


SCRIPT = "build_level.py" if LEVEL > 1 else "build_mine.py"
code = (CONCEPT / "gold-mine" / SCRIPT).read_text().split("# ---------------------------------------------------------------- picture")[0]
if LEVEL > 1:
    # The posts are two timbers in every stage, also in the finished mine: a piece is the same piece in all of them.
    for old, new in (('SOURCE = (HERE / "build_mine.py").read_text()', 'SOURCE = swap((HERE / "build_mine.py").read_text())'), ('("if RUIN:", "if STAGE < 3:")', '("if RUIN:", "if True:")')):
        assert old in code, old
        code = code.replace(old, new)
else:
    code = swap(code)

placed, first = {}, {}
for stage in (3, 1, 2):
    light.STATE.update(count={}, stage=stage)
    solid.GROUP = "all"
    sys.argv = [SCRIPT, "--", TEX, str(OUT), str(stage) if LEVEL == 1 else f"{LEVEL}-{stage}", "none"]
    exec(compile(code, SCRIPT, "exec"), {"__name__": "mine", "__file__": str(CONCEPT / "gold-mine" / SCRIPT), "swap": swap})
    bpy.context.view_layer.update()
    placed[stage] = []
    for o in [o for o in scene.objects if o.type == "MESH" and "group" in o]:
        if o.name in light.UNITS and light.UNITS[o.name].stage == stage:
            u = light.UNITS[o.name]
            whole = next((w for w in first.get(u.key, ()) if w.faces == u.faces), None)
            if whole and u.borrow is None and u.key[0] not in ("heap", "gold"):
                u.verts = whole.verts  # the unevenness of the finished mine, also where the ruin drew other numbers
            placed[stage].append((u, [o.matrix_world @ v for v in u.verts]))
    if stage == 3:
        for u, _ in placed[3]:
            first.setdefault(u.key, []).append(u)
    light.seat_loose()
    # Put this stage away: the next one uses the same names of groups.
    for o in scene.objects:
        if "group" in o and not o["group"].startswith("done"):
            o["group"] = f"done{stage}." + o["group"]
light.STATE["stage"] = 0
sampled = light.samples(solid)

# ---------------------------------------------------------------- pieces that need a place on the picture
charts = {}
for stage in (3, 1, 2):
    for u, _ in placed[stage]:
        if u.borrow is None and u.key not in charts:
            charts[u.key] = u
for u in sampled:
    charts[u.key] = u
print("CHARTS", len(charts))


def tris(faces):
    return sum(len(f) - 2 for f in faces)


def seen(pieces):
    """Leave out faces that lie inside or against others, also those on the ground."""
    verts, faces, owner = [], [], []
    for n, (u, co) in enumerate(pieces):
        base = len(verts)
        verts += co
        faces += [tuple(base + i for i in f) for f in u.faces]
        owner += [(n, i) for i in range(len(u.faces))]
    base = len(verts)
    ground = [Vector(p) for p in ((-30, -30, -.03), (30, -30, -.03), (30, 30, -.03), (-30, 30, -.03))]
    tree = BVHTree.FromPolygons(verts + ground, faces + [tuple(base + i for i in range(4))])
    rays = [Vector((math.cos(a) * math.sqrt(1 - h * h), math.sin(a) * math.sqrt(1 - h * h), h)) for j in range(6) for h in [.1 + .17 * j] for a in [2 * math.pi * k / 12 + j for k in range(12)]]
    keep = set()
    for f, who in zip(faces, owner):
        p = [verts[i] for i in f]
        c = sum(p, Vector()) / len(p)
        n = Vector((0, 0, 0))
        for i in range(len(p)):
            n += (p[i] - c).cross(p[(i + 1) % len(p)] - c)
        if n.length < 1e-9:
            continue
        n.normalize()
        turn = Vector((0, 0, 1)).rotation_difference(n)
        spots = [c] + [c.lerp(q, k) for q in p + [(a + b) / 2 for a, b in zip(p, p[1:] + p[:1])] for k in (.5, .93)]
        if any(tree.ray_cast(s + n * .004, turn @ r)[0] is None for s in spots for r in rays):
            keep.add(who)
    return keep, tree


final = {}
for stage in (3, 1, 2):
    keep, tree = seen(placed[stage])
    final[stage] = keep, tree
    total = sum(len(u.faces[i]) - 2 for n, (u, _) in enumerate(placed[stage]) for i in range(len(u.faces)) if (n, i) in keep)
    by = {}
    for n, (u, _) in enumerate(placed[stage]):
        g = u.key[0].split("-")[0]
        by[g] = by.get(g, 0) + sum(len(f) - 2 for i, f in enumerate(u.faces) if (n, i) in keep)
    print("TRIANGLES", NAMES[stage], total, "of", LIMIT, "| before culling", sum(tris(u.faces) for u, _ in placed[stage]), dict(sorted(by.items(), key=lambda q: -q[1])), flush=True)
print(f"SHAPES {time.process_time():.0f} s", flush=True)


# ---------------------------------------------------------------- one picture for all
def mesh_of(name, verts, faces):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    return o


order = list(charts.values())
verts, faces, flat, span = [], [], [], {}
for n, u in enumerate(order):
    move = Vector(((n % 24 - 12) * CELL + 200, (n // 24) * CELL + 200, 0))
    base, first = len(verts), len(faces)
    verts += [v + move + Vector((0, 0, u.lift)) for v in u.verts]
    faces += [tuple(base + i for i in f) for f in u.faces]
    flat += [None if u.flat is None else (list(reversed(c)) if t else c) for c, t in zip(u.flat or [0] * len(u.faces), u.flip)]
    span[u.key] = first, len(faces)
    for o in u.high:
        o.matrix_world = Matrix.Translation(move)
for o in scene.objects:
    o.hide_render = True
low = mesh_of("atlas", verts, faces)
me = low.data
me.uv_layers.new(name="UVMap")
bpy.ops.object.select_all(action="DESELECT")
low.select_set(True)
bpy.context.view_layer.objects.active = low
for p in me.polygons:
    p.select = flat[p.index] is None
bpy.context.tool_settings.mesh_select_mode = (False, False, True)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0)
bpy.ops.object.mode_set(mode="OBJECT")
uv = me.uv_layers[0].uv
for p in me.polygons:
    if flat[p.index]:
        for i, q in zip(p.loop_indices, flat[p.index]):
            uv[i].vector = q
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.average_islands_scale()
bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=3 / 4096, shape_method="CONCAVE")
bpy.ops.object.mode_set(mode="OBJECT")
uv = np.empty(len(me.loops) * 2, np.float32)
me.uv_layers[0].uv.foreach_get("vector", uv)
uv = uv.reshape(-1, 2)
area = sum(abs(sum(uv[p.loop_indices[i]][0] * uv[p.loop_indices[(i + 1) % p.loop_total]][1] - uv[p.loop_indices[(i + 1) % p.loop_total]][0] * uv[p.loop_indices[i]][1] for i in range(p.loop_total))) / 2 for p in me.polygons)
print(f"PICTURE used {area:.2f}, {SIZE * math.sqrt(area / sum(p.area for p in me.polygons)):.0f} px a metre", flush=True)
places = {}
for key, (a, b) in span.items():
    u, rows = charts[key], []
    for n in range(a, b):
        p = me.polygons[n]
        row = [tuple(uv[i]) for i in p.loop_indices]
        rows.append(list(reversed(row)) if u.flip[n - a] else row)
    places[key] = rows
if LEVEL > 1:  # the ring between rope and bucket is left out: the rope itself reaches the bail
    for u, co in placed[3]:
        if u.key[0] == "line":
            end = min(v.z for v in co)
            for points in (u.verts, co):
                for v in points:
                    v.z -= .09 * (v.z < end + .02)



def write_pieces(path):
    """Every light piece of every stage: its own points, the matrix that puts it there, faces, places on the picture."""
    rows = {k: [] for k in ("stage", "group", "key", "team", "stones", "matrix", "verts", "faces", "co", "sizes", "corner", "uv")}
    for stage in (1, 2, 3):
        for u, _ in placed[stage]:
            rows["stage"].append(stage)
            rows["group"].append(u.obj["group"].split(".", 1)[1])
            rows["key"].append(".".join(map(str, u.key)))
            rows["team"].append(u.mat == "team")
            rows["stones"].append(light.KIND[u.mat] if u.borrow and u.mat in light.KIND else 0)
            rows["matrix"].append([list(r) for r in u.obj.matrix_world])
            rows["verts"].append(len(u.verts))
            rows["faces"].append(len(u.faces))
            rows["co"] += [tuple(v) for v in u.verts]
            for f, row, t in zip(u.faces, u.borrow(places) if u.borrow else places[u.key], u.flip):
                rows["sizes"].append(len(f))
                rows["corner"] += f
                rows["uv"] += list(reversed(row)) if t else list(row)
    np.savez_compressed(path, **{k: np.array(v) for k, v in rows.items()})
    print("PIECES", len(rows["stage"]), path)


if "pieces" in args:
    write_pieces(OUT / "pieces.npz")
    raise SystemExit

for p in me.polygons:
    p.use_smooth = True
me.set_sharp_from_angle(angle=math.radians(38))


def pixels(im):
    a = np.empty(len(im.pixels), np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(im.size[1], im.size[0], 4)


def fill(a, hit):
    """Places no ray reached take the mean of those around them."""
    n, todo, k = a.shape[0], ~hit, 1
    col, w = a[..., :3] * hit[..., None], hit.astype(np.float32)
    while todo.any() and k < n:
        k *= 2
        col, w = col.reshape(n // k, 2, n // k, 2, 3).sum((1, 3)), w.reshape(n // k, 2, n // k, 2).sum((1, 3))
        big = np.repeat(np.repeat(col / np.maximum(w, 1e-6)[..., None], k, 0), k, 1)
        here = todo & (np.repeat(np.repeat(w, k, 0), k, 1) > 0)
        a[here, :3] = big[here]
        todo &= ~here


if not SHAPE and not KEEP:
    scene.render.engine, scene.cycles.device, scene.cycles.samples = "CYCLES", "CPU", 4
    scene.render.threads_mode, scene.render.threads = "FIXED", 10
    b = scene.render.bake
    b.use_selected_to_active, b.cage_extrusion, b.max_ray_distance, b.margin, b.use_clear = True, .045, .30, 6, True
    target = bpy.data.materials.new("target")
    target.use_nodes = True
    me.materials.append(target)
    node = target.node_tree.nodes.new("ShaderNodeTexImage")
    target.node_tree.nodes.active = node
    bpy.context.view_layer.update()
    high, used = light.one_mesh([o for u in order for o in u.high], "high")
    for m in used:
        N = m.node_tree.nodes
        N.new("ShaderNodeEmission").name = "em"
        N.new("ShaderNodeCombineColor").name = "orm"
    bpy.ops.object.select_all(action="DESELECT")
    high.select_set(True)
    low.select_set(True)
    low.hide_render = False
    bpy.context.view_layer.objects.active = low
    for kind in ("color", "orm", "normal"):
        t = time.time()
        im = bpy.data.images.new(kind, SIZE, SIZE, alpha=True)
        im.generated_color = (0, 0, 0, 0)
        im.colorspace_settings.name = "sRGB" if kind == "color" else "Non-Color"
        node.image = im
        for m in used:
            nt = m.node_tree
            N, L = nt.nodes, nt.links
            bsdf, end = (next(n for n in N if n.type == k) for k in ("BSDF_PRINCIPLED", "OUTPUT_MATERIAL"))

            def feed(sock, to):
                if sock.links:
                    L.new(sock.links[0].from_socket, to)
                else:
                    v = sock.default_value
                    to.default_value = tuple(v) if hasattr(v, "__len__") else v
            if kind == "color":
                feed(bsdf.inputs["Base Color"], N["em"].inputs[0])
            elif kind == "orm":
                N["orm"].inputs[0].default_value = 1
                feed(bsdf.inputs["Roughness"], N["orm"].inputs[1])
                feed(bsdf.inputs["Metallic"], N["orm"].inputs[2])
                L.new(N["orm"].outputs[0], N["em"].inputs[0])
            L.new((bsdf if kind == "normal" else N["em"]).outputs[0], end.inputs[0])
        bpy.ops.object.bake(type="NORMAL" if kind == "normal" else "EMIT")
        a = pixels(im)
        hit = a[..., 3] > .5
        if kind == "normal":
            a[~hit] = (.5, .5, 1, 1)
        else:
            fill(a, hit)
        a[..., 3] = 1
        im.pixels.foreach_set(a.ravel())
        im.filepath_raw, im.file_format = str(OUT / f"mine_{kind}.png"), "PNG"
        im.save()
        print(f"BAKED {kind} in {time.time() - t:.0f} s, reached {hit.mean():.2f}", flush=True)


# ---------------------------------------------------------------- the three models
def material(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    def picture(kind):
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(str(OUT / f"mine_{kind}.png"), check_existing=True)
        if kind != "color":
            n.image.colorspace_settings.name = "Non-Color"
        return n.outputs[0]
    tone, mix = nt.nodes.new("ShaderNodeVertexColor"), nt.nodes.new("ShaderNodeMix")
    tone.layer_name, mix.data_type, mix.blend_type = "Tone", "RGBA", "MULTIPLY"
    mix.inputs[0].default_value = 1
    nt.links.new(picture("color"), mix.inputs[6])
    nt.links.new(tone.outputs[0], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    sep, nm = nt.nodes.new("ShaderNodeSeparateColor"), nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(picture("orm"), sep.inputs[0])
    nt.links.new(sep.outputs[1], bsdf.inputs["Roughness"])
    nt.links.new(sep.outputs[2], bsdf.inputs["Metallic"])
    nt.links.new(picture("normal"), nm.inputs["Color"])
    nt.links.new(nm.outputs[0], bsdf.inputs["Normal"])
    return m


def factor(path, colour):
    """Write the owner's colour as the factor of the material `team`."""
    data = path.read_bytes()
    size = struct.unpack("<I", data[12:16])[0]
    doc, rest = json.loads(data[20:20 + size]), data[20 + size:]
    for m in doc["materials"]:
        if m["name"].startswith("team"):
            m["name"] = "team"
            m["pbrMetallicRoughness"]["baseColorFactor"] = [round(c / PAINT, 4) for c in colour] + [1]
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    path.write_bytes(data[:8] + struct.pack("<II", 20 + len(text) + len(rest), len(text)) + b"JSON" + text + rest)


if not SHAPE:
    k = np.arange(40) + .5
    z, turn = np.sqrt(1 - k / 40), k * math.pi * (1 + 5 ** .5)
    RAYS = np.stack([np.sqrt(1 - z * z) * np.cos(turn), np.sqrt(1 - z * z) * np.sin(turn), z], 1)
    both = [material("mine"), material("team")]
    report = {}
    for stage in (3, 1, 2):
        keep, tree = final[stage]
        V, F, UV, MAT = [], [], [], []
        for n, (u, co) in enumerate(placed[stage]):
            rows = u.borrow(places) if u.borrow else places[u.key]
            base = len(V)
            V += co
            for i, f in enumerate(u.faces):
                if (n, i) in keep:
                    F.append(tuple(base + j for j in f))
                    row = rows[i]
                    UV += list(reversed(row)) if u.flip[i] else list(row)
                    MAT.append(int(u.mat == "team"))
        used = sorted({i for f in F for i in f})
        to = {v: i for i, v in enumerate(used)}
        V, F = [V[i] for i in used], [tuple(to[i] for i in f) for f in F]
        o = mesh_of(MINE + NAMES[stage], V, F)
        me = o.data
        for m in both:
            me.materials.append(m)
        me.uv_layers.new(name="UVMap").uv.foreach_set("vector", np.array(UV, np.float32).ravel())
        me.polygons.foreach_set("material_index", MAT)
        for p in me.polygons:
            p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(38))
        # Shade of the pieces on each other, for every corner of a face.
        tone = np.ones((len(me.loops), 4), np.float32)
        for p in me.polygons:
            d = np.array(p.normal)
            x = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))
            x /= np.linalg.norm(x)
            rays = [Vector(r) for r in RAYS @ np.stack([x, np.cross(d, x), d])]
            for i in p.loop_indices:
                start = me.vertices[me.loops[i].vertex_index].co.lerp(p.center, .12) + p.normal * .03
                near = 0
                for r in rays:
                    hit = tree.ray_cast(start, r, 1.6)
                    near += 0 if hit[0] is None else (1 - hit[3] / 1.6) ** .8
                tone[i, :3] = 1 - .62 * min(1, max(0, near / len(rays) - .06))
        c = me.color_attributes.new("Tone", "BYTE_COLOR", "CORNER")
        c.data.foreach_set("color", tone.ravel())
        me.color_attributes.active_color = c
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        path = OUT / f"{MINE}{NAMES[stage]}.glb"
        bpy.ops.export_scene.gltf(filepath=str(path), use_selection=True, export_format="GLB", export_tangents=True, export_image_format="JPEG", export_image_quality=90)
        factor(path, TEAM[stage])
        me.calc_loop_triangles()
        q = np.array([tuple(v.co) for v in me.vertices])
        report[NAMES[stage]] = {"triangles": len(me.loop_triangles), "low": q.min(0).round(2).tolist(), "high": q.max(0).round(2).tolist()}
        print("STATS", NAMES[stage], report[NAMES[stage]], path.stat().st_size >> 20, "MB", flush=True)
    (OUT / "stats.json").write_text(json.dumps(report, indent=1))
print(f"DONE {time.process_time():.0f} s of work")
