"""Light Ore Mine and its two stages, baked from the solid of its approved views (T360).

    blender -b --factory-startup --python-exit-code 1 -P make_mine.py -- <out dir> [shape|keep|pieces] [pixels] [level-2|level-3]

pieces.py gives each piece of the finished mine, the ruin and the half restored mine, detailed and light. The pieces
are baked far apart onto one picture set (4096 px, the glow half that), so faces hidden in the finished mine are clean
when the ruin shows them; faces that no stage shows get no place. Writes ore-mine-{light,stage-1,stage-2}.glb with two
materials on the same pictures: `mine`, and `team`, grey paint times the owner's colour. The vertex colour Tone is the
shade of the pieces on each other. `shape` stops before the bake, `keep` uses the pictures of the last run.
`pieces` writes pieces.npz: every piece with its place in each stage, for coming_back.py (T365).
"""
import json
import math
import struct
import sys
import time
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
ARGS = sys.argv[sys.argv.index("--") + 1:]
import pieces as P  # noqa: E402

OUT = Path(ARGS[0])
OUT.mkdir(parents=True, exist_ok=True)
SHAPE, KEEP = "shape" in ARGS, "keep" in ARGS
LEVEL = next((n for n in (2, 3) if f"level-{n}" in ARGS), 1)
FILE = f"ore-mine-level-{LEVEL}-" if LEVEL > 1 else "ore-mine-"
SIZE = next((int(a) for a in ARGS[1:] if a.isdigit()), 4096)
LIMIT, AIM = json.load(open(P.ROOT / "content/art/building-standard.json"))["limits"]["triangles"], 14300 if LEVEL == 1 else 14850
NAMES = {3: "light", 1: "stage-1", 2: "stage-2"}
TEAM = {3: (.026, .098, .33), 1: (.125, .122, .116), 2: (.125, .122, .116)}  # as the Gold Mine
scene = bpy.context.scene

CELL = 7.0


def draped(p):
    """The filling in detail as its light twin cut fine; the steps of level 3 fold the detailed one. Its look is in the material."""
    me = bpy.data.meshes.new("filling")
    me.from_pydata([tuple(v) for v in p.verts], [], p.faces)
    b = bmesh.new()
    b.from_mesh(me)
    bmesh.ops.subdivide_edges(b, edges=b.edges, cuts=5, use_grid_fill=True)
    b.to_mesh(me)
    b.free()
    me.materials.append(p.obj.data.materials[0])
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    n, tone = len(me.vertices), p.obj.data.attributes["tone"].data[0].value
    for name, value in (("tone", tone), ("edge", 0.0)):
        me.attributes.new(name, "FLOAT", "POINT").data.foreach_set("value", [value] * n)
    return me


# ---------------------------------------------------------------- the three stages
placed, high = {}, {}
rivet = lambda p: p.group.startswith("hood-") and p.mat == "dark"  # too small for faces of their own
for stage in (3, 1, 2):
    names, whole = P.run(stage, level=LEVEL)
    placed[stage] = [p for p in whole if not rivet(p)]
    for p in placed[stage]:
        if p.sample or p.mat in P.SWATCH:
            continue
        if p.group in ("metal", "filling"):
            p.key = (stage, *p.key, p.group)  # looks different in each stage
        if p.key not in high:
            high[p.key] = p, P.give_home(P.detailed(p.obj, p.closed) if LEVEL == 1 or p.group != "filling" else draped(p))
    print("STAGE", stage, len(placed[stage]), flush=True)
stones = {}
for key in [k for k in P.STONES if len(k) == 3]:
    mat, n, _ = key
    me = P.STONES[key]
    r = .12  # small, so that the light stone lies near the detailed one for the bake
    me.transform(Matrix.Scale(r, 4))
    q = P.Piece(("stone", mat, n), "stone", mat, None, None, P.STONES[mat, n][1])
    q.verts = [v * r for v in P.STONES[mat, n][0]]
    stones[mat, n] = q
    high[q.key] = q, P.give_home(me, (0, 0, .5 if mat == "rock" else 1.1), 2)


# ---------------------------------------------------------------- what is seen
def seen(pieces):
    """Faces that light reaches; those inside or against others and on the ground are left out."""
    verts, faces, owner = [], [], []
    for n, p in enumerate(pieces):
        base = len(verts)
        verts += p.verts
        faces += [tuple(base + i for i in f) for f in p.faces]
        owner += [(n, i) for i in range(len(p.faces))]
    base = len(verts)
    ground = [Vector(p) for p in ((-30, -30, -.03), (30, -30, -.03), (30, 30, -.03), (-30, 30, -.03))]
    tree = BVHTree.FromPolygons(verts + ground, faces + [tuple(base + i for i in range(4))])
    rays = [Vector((math.cos(a) * math.sqrt(1 - h * h), math.sin(a) * math.sqrt(1 - h * h), h)) for j in range(6) for h in [.1 + .17 * j] for a in [math.tau * k / 12 + j for k in range(12)]]
    keep = set()
    for f, who in zip(faces, owner):
        p = [verts[i] for i in f]
        c = sum(p, Vector()) / len(p)
        if pieces[who[0]].group in ("core", "filling"):  # seen through the joints
            keep.add(who)
            continue
        n = sum(((p[i] - c).cross(p[(i + 1) % len(p)] - c) for i in range(len(p))), Vector())
        if n.length < 1e-9:
            continue
        n.normalize()
        turn = Vector((0, 0, 1)).rotation_difference(n)
        spots = [c] + [c.lerp(q, k) for q in p + [(a + b) / 2 for a, b in zip(p, p[1:] + p[:1])] for k in (.5, .85)]
        if any(tree.ray_cast(s + n * .004, turn @ r)[0] is None for s in spots for r in rays):
            keep.add(who)
    return keep, tree


count = lambda pieces, keep: sum(len(pieces[n].faces[i]) - 2 for n, i in keep)
final = {}
for stage in (3, 1, 2):
    keep, tree = seen(placed[stage])
    total = count(placed[stage], keep)
    crumbs = sorted((p.size, n) for n, p in enumerate(placed[stage]) if p.group == "crumbs")
    gone = 0
    while total > AIM and crumbs:  # the smallest crumbs first
        _, n = crumbs.pop(0)
        total -= sum(len(placed[stage][n].faces[i]) - 2 for m, i in keep if m == n)
        keep = {q for q in keep if q[0] != n}
        gone += 1
    if gone:
        left = {n for n, _ in keep}
        order = [n for n, p in enumerate(placed[stage]) if n in left]
        placed[stage] = [placed[stage][n] for n in order]
        keep, tree = seen(placed[stage])
    final[stage] = keep, tree
    by = {}
    for n, i in keep:
        p = placed[stage][n]
        k = p.group.split("-")[0]
        by[k] = by.get(k, 0) + len(p.faces[i]) - 2
    print("TRIANGLES", NAMES[stage], count(placed[stage], keep), "of", LIMIT, "| all", sum(len(f) - 2 for p in placed[stage] for f in p.faces), "| crumbs left out", gone, dict(sorted(by.items(), key=lambda q: -q[1])), flush=True)

# ---------------------------------------------------------------- one picture for all
# A face is known by its corners, because `outward` may start a ring elsewhere in another stage.
corners = lambda f: tuple(sorted(f))
wanted = {}
for stage in (3, 1, 2):
    for n, i in final[stage][0]:
        p = placed[stage][n]
        if not p.sample and p.mat not in P.SWATCH:
            wanted.setdefault(p.key, set()).add(corners(p.faces[i]))
for q in stones.values():
    wanted[q.key] = {corners(f) for f in q.faces}
order = [k for k in high if k in wanted]
verts, faces, where, finer, move = [], [], [], [], {}
for n, key in enumerate(order):
    p = high[key][0]
    move[key] = Vector(((n % 24 - 12) * CELL, (n // 24) * CELL, 0)) - sum(p.verts, Vector()) / len(p.verts)
    base = len(verts)
    verts += [v + move[key] for v in p.verts]
    for f in p.faces:
        if corners(f) in wanted[key]:
            faces.append(tuple(base + i for i in f))
            where.append((key, f))
            finer.append(1.8 if p.mat == "molten" else 2.4 if key[0] == "stone" else 1)
verts += [Vector((-90, 0, 0)), Vector((-89.9, 0, 0)), Vector((-89.9, .1, 0)), Vector((-90, .1, 0))]  # the swatch
faces.append(tuple(range(len(verts) - 4, len(verts))))
where.append(("swatch", (0, 1, 2, 3)))
finer.append(1)


def mesh_of(name, verts, faces):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    return o


low = mesh_of("atlas", verts, faces)
me = low.data
me.uv_layers.new(name="UVMap")
bpy.ops.object.select_all(action="DESELECT")
low.select_set(True)
bpy.context.view_layer.objects.active = low
bpy.context.tool_settings.mesh_select_mode = (False, False, True)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0)
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.average_islands_scale()
bpy.ops.object.mode_set(mode="OBJECT")
for p in me.polygons:
    if finer[p.index] != 1:
        for i in p.loop_indices:
            me.uv_layers[0].uv[i].vector = me.uv_layers[0].uv[i].vector * finer[p.index]
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=3 / 4096, shape_method="CONCAVE")
bpy.ops.object.mode_set(mode="OBJECT")
uv = np.empty(len(me.loops) * 2, np.float32)
me.uv_layers[0].uv.foreach_get("vector", uv)
uv = uv.reshape(-1, 2)


def flat_area(p):
    q = uv[list(p.loop_indices)]
    r = np.roll(q, -1, 0)
    return abs((q[:, 0] * r[:, 1] - r[:, 0] * q[:, 1]).sum()) / 2


area = sum(flat_area(p) for p in me.polygons)
print(f"PICTURE pieces {len(order)}, used {area:.2f}, {SIZE * math.sqrt(area / sum(p.area for p in me.polygons)):.0f} px a metre", flush=True)
places = {}
for p, (key, f) in zip(me.polygons, where):
    places[key, corners(f)] = dict(zip(f, (tuple(uv[i]) for i in p.loop_indices)))
spot = np.mean(list(places["swatch", (0, 1, 2, 3)].values()), 0)


def write_pieces(path):
    """Every light piece of every stage, with all its faces: a moving piece shows sides that no stage does. Such a side
    borrows the place of the most alike side of its piece. Crumbs keep only the faces that are seen where they lie."""
    rows = {k: [] for k in ("stage", "group", "key", "mat", "stone", "verts", "faces", "co", "sizes", "corner", "uv")}
    for stage in (1, 2, 3):
        keep = final[stage][0]
        # Crumbs over the limit and rivets have no light piece; a piece that is only hidden in this stage has.
        place = {q.key[1:3] if q.group in ("metal", "filling") else q.key: n for n, q in enumerate(placed[stage])}
        for p in P.run(stage, same=True, level=LEVEL)[1]:
            if p.key not in place and (p.group == "crumbs" or rivet(p)):
                continue
            n = place.get(p.key)
            faces = [f for i, f in enumerate(p.faces) if p.group != "crumbs" or (n, i) in keep]
            if not faces:
                continue
            key = stones[p.sample].key if p.sample else p.key if n is None else placed[stage][n].key
            area = lambda f: sum(((p.verts[a] - p.verts[f[0]]).cross(p.verts[b] - p.verts[f[0]]) for a, b in zip(f[1:], f[2:])), Vector()).length
            known = [] if p.mat in P.SWATCH else [f for f in p.faces if (key, corners(f)) in places]
            rows["stage"].append(stage)
            rows["group"].append(p.group)
            rows["key"].append(".".join(map(str, p.key)))
            rows["mat"].append(p.mat)
            rows["stone"].append(bool(p.sample))
            rows["verts"].append(len(p.verts))
            rows["faces"].append(len(faces))
            rows["co"] += [tuple(v) for v in p.verts]
            for f in faces:
                if p.mat in P.SWATCH:
                    at = [(spot[0] + math.cos(math.tau * j / len(f)) * 4 / 4096, spot[1] + math.sin(math.tau * j / len(f)) * 4 / 4096) for j in range(len(f))]
                elif (key, corners(f)) in places:
                    at = [places[key, corners(f)][j] for j in f]
                else:
                    twin = min(known, key=lambda q: (abs(len(q) - len(f)), abs(area(q) - area(f)))) if known else None
                    row = [places[key, corners(twin)][j] for j in twin] if twin else [tuple(spot)]
                    at = [row[min(j, len(row) - 1)] for j in range(len(f))]
                rows["sizes"].append(len(f))
                rows["corner"] += f
                rows["uv"] += at
    np.savez_compressed(path, **{k: np.array(v) for k, v in rows.items()})
    print("PIECES", len(rows["stage"]), "faces", len(rows["sizes"]), path, flush=True)


if "pieces" in ARGS:
    write_pieces(OUT / "pieces.npz")
    sys.exit()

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


def open_edges():
    """Attribute `open` of the detailed pieces: 1, less at the edges of blocks that touch others in the finished mine,
    so the dark joints of the approved pictures are on the picture although the pieces are baked apart."""
    v, f = [], []
    for key, (p, m) in high.items():
        if key[0] == 0 and p in placed[3]:
            base = len(v)
            v += [w.co.copy() for w in m.vertices]
            f += [tuple(base + i for i in q.vertices) for q in m.polygons]
    tree = BVHTree.FromPolygons(v, f)
    rays = [Vector(r) for r in RAYS[::2]]
    for key, (p, m) in high.items():
        o = np.ones(len(m.vertices), np.float32)
        if key[0] == 0 and p in placed[3] and p.mat in ("clay", "light", "cap", "jamb"):
            edge = m.attributes["edge"].data
            for w in m.vertices:
                if edge[w.index].value > .55:
                    n = w.normal
                    turn = Vector((0, 0, 1)).rotation_difference(n)
                    near = sum(1 for r in rays if tree.ray_cast(w.co + n * .004, turn @ r, .10)[0])
                    o[w.index] = 1 - near / len(rays)
        m.attributes.new("open", "FLOAT", "POINT").data.foreach_set("value", o)


k = np.arange(40) + .5
z, turn = np.sqrt(1 - k / 40), k * math.pi * (1 + 5 ** .5)
RAYS = np.stack([np.sqrt(1 - z * z) * np.cos(turn), np.sqrt(1 - z * z) * np.sin(turn), z], 1)
if not SHAPE and not KEEP:
    open_edges()
    print("JOINTS", flush=True)
    scene.render.engine, scene.cycles.device, scene.cycles.samples = "CYCLES", "CPU", 4
    scene.render.threads_mode, scene.render.threads = "FIXED", 12
    b = scene.render.bake
    b.use_selected_to_active, b.cage_extrusion, b.max_ray_distance, b.margin, b.use_clear = True, .045, .30, 6, True
    target = bpy.data.materials.new("target")
    target.use_nodes = True
    me.materials.append(target)
    node = target.node_tree.nodes.new("ShaderNodeTexImage")
    target.node_tree.nodes.active = node
    for key in order:
        high[key][1].transform(Matrix.Translation(move[key]))
    detail = P.join([high[key][1] for key in order], "high")
    used = {m for m in detail.data.materials if m}
    P.use_home(used, True)
    P.prepare(used)
    for o in scene.objects:
        o.hide_render = o not in (low, detail)
        o.hide_set(o.hide_render)
    bpy.ops.object.select_all(action="DESELECT")
    detail.select_set(True)
    low.select_set(True)
    bpy.context.view_layer.objects.active = low
    for kind in P.KINDS:
        t, size = time.time(), SIZE // 2 if kind == "glow" else SIZE
        im = bpy.data.images.new(kind, size, size, alpha=True)
        im.generated_color = (0, 0, 0, 0)
        im.colorspace_settings.name = "sRGB" if kind in ("color", "glow") else "Non-Color"
        node.image = im
        P.show(used, kind)
        bpy.ops.object.bake(type="NORMAL" if kind == "normal" else "EMIT")
        a = pixels(im)
        hit = a[..., 3] > .5
        if kind == "normal":
            a[~hit] = (.5, .5, 1, 1)
        elif kind == "glow":
            a[~hit] = 0
        else:
            fill(a, hit)
            if kind == "color":
                x, y = (int(c * size) for c in spot)
                a[y - 8:y + 9, x - 8:x + 9, :3] = (.012, .010, .009)
        a[..., 3] = 1
        im.pixels.foreach_set(a.ravel())
        im.filepath_raw, im.file_format = str(OUT / f"mine_{kind}.png"), "PNG"
        im.save()
        print(f"BAKED {kind} in {time.time() - t:.0f} s, reached {hit.mean():.2f}", flush=True)


# ---------------------------------------------------------------- the three models
def factor(path, colour):
    """Write the owner's colour as the factor of the material `team`."""
    data = path.read_bytes()
    size = struct.unpack("<I", data[12:16])[0]
    doc, rest = json.loads(data[20:20 + size]), data[20 + size:]
    for m in doc["materials"]:
        if m["name"].startswith("team"):
            m["name"] = "team"
            m["pbrMetallicRoughness"]["baseColorFactor"] = [round(c / P.PAINT, 4) for c in colour] + [1]
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    path.write_bytes(data[:8] + struct.pack("<II", 20 + len(text) + len(rest), len(text)) + b"JSON" + text + rest)


if not SHAPE:
    pictures = {}
    for kind in P.KINDS:
        pictures[kind] = bpy.data.images.load(str(OUT / f"mine_{kind}.png"))
        if kind in ("orm", "normal"):
            pictures[kind].colorspace_settings.name = "Non-Color"
    # The owner's paint does not glow, so `team` goes without that picture.
    both = [P.painted("mine", pictures, True), P.painted("team", {k: v for k, v in pictures.items() if k != "glow"}, True)]
    report = {}
    for stage in (3, 1, 2):
        keep, tree = final[stage]
        V, F, UV, MAT, soft = [], [], [], [], set()
        for n, p in enumerate(placed[stage]):
            base = len(V)
            V += p.verts
            if LEVEL > 1 and p.group == "filling":
                soft.update(range(base, len(V)))
            for i, f in enumerate(p.faces):
                if (n, i) not in keep:
                    continue
                F.append(tuple(base + j for j in f))
                MAT.append(int(p.mat in P.TEAM))
                if p.mat in P.SWATCH:
                    a = [math.tau * j / len(f) for j in range(len(f))]
                    UV += [(spot[0] + math.cos(t) * 4 / 4096, spot[1] + math.sin(t) * 4 / 4096) for t in a]
                else:
                    at = places[stones[p.sample].key if p.sample else p.key, corners(f)]
                    UV += [at[j] for j in f]
        used = sorted({i for f in F for i in f})
        to = {v: i for i, v in enumerate(used)}
        o = mesh_of(FILE + NAMES[stage], [V[i] for i in used], [tuple(to[i] for i in f) for f in F])
        me = o.data
        for m in both:
            me.materials.append(m)
        me.uv_layers.new(name="UVMap").uv.foreach_set("vector", np.array(UV, np.float32).ravel())
        me.polygons.foreach_set("material_index", MAT)
        b = bmesh.new()  # three corners each, so that the exporter can write tangents
        b.from_mesh(me)
        bmesh.ops.triangulate(b, faces=b.faces)
        b.to_mesh(me)
        b.free()
        for p in me.polygons:
            p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(38))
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
        at = np.array([v.vertex_index for v in me.loops])
        for i in {to[i] for i in soft if i in to}:  # one shade a corner, or the steps of the filling show as triangles
            tone[at == i, :3] = tone[at == i, :3].mean(0)
        c = me.color_attributes.new("Tone", "BYTE_COLOR", "CORNER")
        c.data.foreach_set("color", tone.ravel())
        me.color_attributes.active_color = c
        for q in scene.objects:
            q.hide_set(False)
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        path = OUT / f"{FILE}{NAMES[stage]}.glb"
        bpy.ops.export_scene.gltf(filepath=str(path), use_selection=True, export_format="GLB", export_tangents=True, export_image_format="JPEG", export_image_quality=90)
        factor(path, TEAM[stage])
        me.calc_loop_triangles()
        q = np.array([tuple(v.co) for v in me.vertices])
        report[NAMES[stage]] = {"triangles": len(me.loop_triangles), "low": q.min(0).round(2).tolist(), "high": q.max(0).round(2).tolist()}
        print("STATS", NAMES[stage], report[NAMES[stage]], path.stat().st_size >> 20, "MB", flush=True)
    (OUT / "stats.json").write_text(json.dumps(report, indent=1))
print(f"DONE {time.process_time():.0f} s of work")
