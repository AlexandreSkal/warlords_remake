"""Light Quarry and its two stages, baked from the solid of its approved views (T363).

    blender -b --factory-startup <work>/quarry.blend --python-exit-code 1 -P make_mine.py -- <work> <out dir> [shape|keep|pieces] [pixels]
    blender -b --factory-startup <work>/level-3.blend --python-exit-code 1 -P make_mine.py -- <work> <out dir> level-3 [shape|keep|pieces] [pixels]
    (level 2, T448: the same with level-2.blend and level-2)

<work> holds quarry.blend, stage-1.blend and stage-2.blend of art/concepts/common/quarry (render_stages.sh).
Every piece gets a light twin once and the stages take the same twins to where stages.py put the pieces.
The hill of a stage is the light hill of the finished quarry wherever the rock did not change, and a patch
of its own where the brow came down; the edge of the patch dives under the shared rock. Writes
quarry-{light,stage-1,stage-2}.glb (levels 2 and 3, T448 and T405: from render_level_sides.sh, quarry-level-N-*.glb): metres, front -Y, ground 0, materials `mine` and `team` (panel of the
sign and rim of the cart). `shape` stops before the bake and prints the triangles, `keep` uses the pictures
of the last run, `pieces` writes pieces.npz for coming_back.py (T379) and nothing else.
"""
import ast
import json
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils.geometry import tessellate_polygon

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "content/art/building-standard.json").exists())
sys.path[:0] = [str(HERE.parent), str(HERE)]
import light_set as ls
from light_solid import ball, outward
from quarry_level import level_source

args = sys.argv[sys.argv.index("--") + 1:]
WORK, OUT = Path(args[0]), Path(args[1])
SHAPE, KEEP = "shape" in args, "keep" in args
LEVEL = next((n for n in (2, 3) if f"level-{n}" in args), 1)
SIZE = next((int(a) for a in args[2:] if a.isdigit()), 4096)
OUT.mkdir(parents=True, exist_ok=True)
LIMIT = json.load(open(ROOT / "content/art/building-standard.json"))["limits"]["triangles"]
NAMES = {3: "light", 1: "stage-1", 2: "stage-2"}
TEAM = {3: (.021, .083, .30), 1: (.150, .146, .138), 2: (.150, .146, .138)}  # as the Crystal Mine
HILL, PATCH = {1: (5000, 4600), 2: (4600, 4000), 3: (4200, 3500)}[LEVEL]  # triangles of a whole hill
# More carts and kegs share the same limit at levels 2 and 3: boulder, slab of a cart, sides of wheel and keg, rows of a keg.
ROCKS, SLAB, ROUND, STAVES, ROWS = {
    1: (560, 48, 18, 14, (0, 9, 20, 30, 39, 40, 41)), 2: (530, 42, 16, 10, (0, 11, 28, 39, 40, 41)), 3: (500, 36, 16, 10, (0, 11, 28, 39, 40, 41))}[LEVEL]
ls.CELL = 9.0  # the hill is 7 m wide
D = bpy.data.objects
CARTS = [D["cart"]] if LEVEL == 1 else [D[f"cart-{i + 1}"] for i in range(LEVEL)]
gentle = ls.shade


def shade(me, soft):
    """Rock is smooth, but not over a sharp lip: there the smooth light would face away and turn black."""
    gentle(me, soft)
    hard = np.zeros(len(me.edges), bool)
    me.attributes["sharp_edge"].data.foreach_get("value", hard)
    faces_of = {}
    for p in me.polygons:
        for e in p.edge_keys:
            faces_of.setdefault(e, []).append(p.normal)
    for e in me.edges:
        n = faces_of[e.key]
        if len(n) == 2 and n[0].dot(n[1]) < math.cos(math.radians(62)):
            hard[e.index] = True
    me.attributes["sharp_edge"].data.foreach_set("value", hard)
    me.update()


def gentler(path, steep=48):
    """No slope of the normal picture over `steep` degrees: beyond it the light turns black in the creases (as T211)."""
    im = bpy.data.images.load(str(path))
    im.colorspace_settings.name = "Non-Color"
    a = np.empty(len(im.pixels), np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(-1, 4)
    n = a[:, :3] * 2 - 1
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-6)[:, None]
    side, most = np.hypot(n[:, 0], n[:, 1]), math.sin(math.radians(steep))
    over = (side > most) | (n[:, 2] < 0)
    print(f"SLOPES limited {over.mean():.3f}", flush=True)
    n[over, :2] *= (most / np.maximum(side[over], 1e-6))[:, None]
    n[over, 2] = math.cos(math.radians(steep))
    a[:, :3] = n / 2 + .5
    im.pixels.foreach_set(a.ravel())
    im.filepath_raw, im.file_format = str(path), "PNG"
    im.save()
    bpy.data.images.remove(im)


ls.shade = shade
ONE = Matrix()


def array(o, what="co"):
    a = np.empty(len(o.data.vertices) * (3 if what == "co" else 4))
    if what == "co":
        o.data.vertices.foreach_get("co", a)
        return a.reshape(-1, 3)
    o.data.color_attributes["col"].data.foreach_get("color", a)
    return a.reshape(-1, 4)


# ---------------------------------------------------------------- where the pieces stand in each stage
for o in D:
    o.hide_viewport = False
bpy.context.view_layer.update()
stand = {3: {o.name: o.matrix_world.copy() for o in D}}
load = sorted((o for c in CARTS for o in c.children if o.name.startswith("block")), key=lambda o: o.name)
fallen = {1: [], 2: []}  # (stone of the cart it is made of, matrix)
aside = bpy.data.scenes.new("aside")
for stage in (1, 2):
    with bpy.data.libraries.load(str(WORK / f"stage-{stage}.blend")) as (src, dst):
        names = list(src.objects)
        dst.objects = list(names)
    for o in dst.objects:
        aside.collection.objects.link(o)
    aside.view_layers[0].update()
    stand[stage] = {n: o.matrix_world.copy() for n, o in zip(names, dst.objects)}
    shapes = [(q, array(q)) for q in load]
    for n, o in zip(names, dst.objects):
        if n.split(".")[0] == "fallen":
            a = array(o)
            like = [q for q, b in shapes if len(a) == len(b) and np.median(np.abs(a - b).max(1)) < 1e-4]
            assert len(like) == 1, (n, len(like))
            fallen[stage].append((like[0], o.matrix_world.copy()))
    for o in dst.objects:
        bpy.data.objects.remove(o)
print(f"STAGES {time.process_time():.0f} s, fallen {[len(v) for v in fallen.values()]}", flush=True)

pieces, where = [], {1: [], 2: [], 3: []}  # where: (piece, matrix) in each stage


def put(piece, anchor=None, stages=(3, 1, 2)):
    """The piece stands where its object (`anchor`) is, in the stages that have it."""
    pieces.append(piece)
    for s in stages:
        if anchor is None:
            where[s].append((piece, ONE))
        elif anchor in stand[s]:
            where[s].append((piece, stand[s][anchor]))


def turned(verts, faces):
    return [tuple(reversed(f)) if t else tuple(f) for f, t in zip(faces, outward(verts, faces, None))]


def threes(verts, faces):
    """Faces of more than four corners in triangles: the exporter writes no tangents for them."""
    out = []
    for f in faces:
        if len(f) < 5:
            out.append(f)
            continue
        co = [Vector(verts[i]) for i in f]
        way = sum(((a - co[0]).cross(b - co[0]) for a, b in zip(co[1:], co[2:])), Vector())
        for a, b, c in tessellate_polygon([co]):
            q = (f[a], f[b], f[c])
            out.append(q if (co[b] - co[a]).cross(co[c] - co[a]).dot(way) > 0 else q[::-1])
    return out


def fewer(o, count):
    """The object with about so many triangles."""
    m = o.modifiers.new("fewer", "DECIMATE")
    m.use_collapse_triangulate = True
    m.ratio = min(1, count / sum(len(p.vertices) - 2 for p in o.data.polygons))
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.remove(m)
    out = [v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons]
    bpy.data.meshes.remove(me)
    return out


# ---------------------------------------------------------------- the hill
def tree(verts, faces):
    return BVHTree.FromPolygons(verts, faces)


def dense(o):
    return tree(*fewer(o, 60000))


def patches(faces, bad, smallest):
    """Groups of joined faces of `bad` with fewer than `smallest` go to the other side."""
    by = {}
    for i, f in enumerate(faces):
        for v in f:
            by.setdefault(v, []).append(i)
    bad, seen = set(bad), set()
    for i in sorted(bad):
        if i in seen:
            continue
        group, todo = {i}, [i]
        while todo:
            for v in faces[todo.pop()]:
                for j in by[v]:
                    if j in bad and j not in group:
                        group.add(j)
                        todo.append(j)
        seen |= group
        if len(group) < smallest:
            yield group


verts, faces = fewer(D["hill"], HILL)
own = dense(D["hill"])
where_same = {}  # stage -> faces of the finished hill that also stand in it
for s in (1, 2):
    now = dense(D[f"hill {s}"])
    off = [now.find_nearest(v)[3] - own.find_nearest(v)[3] for v in verts]
    same = {i for i, f in enumerate(faces) if max(off[v] for v in f) < .035}
    for g in list(patches(faces, same, 60)):
        same -= g
    for g in list(patches(faces, set(range(len(faces))) - same, 12)):
        same |= g
    where_same[s] = same
# The finished hill in up to four parts, by the stages that share them: each part keeps its place on the picture.
parts = {}
for i in range(len(faces)):
    parts.setdefault(tuple(s for s in (1, 2) if i in where_same[s]), []).append(i)
for shared, some in sorted(parts.items()):
    put(ls.Piece(("hill", *shared), verts, [faces[i] for i in some], [(D["hill"], ONE)]), stages=(3, *shared))
for s in (1, 2):
    v, f = fewer(D[f"hill {s}"], PATCH)
    shared = tree(verts, [faces[i] for i in sorted(where_same[s])])
    spots = lambda q: [v[q[a]] * k + v[q[b]] * m + v[q[c]] * (1 - k - m) for a, b, c in ((0, 1, 2), (1, 2, 0), (2, 0, 1)) for k, m in ((1, 0), (.5, .5), (.6, .2))]
    near = [all(shared.find_nearest(p)[3] < .045 for p in spots(q)) for q in f]
    open_ = {i for q, n in zip(f, near) if not n for i in q}  # the edge: one row of faces more
    keep = [q for q, n in zip(f, near) if not n or any(i in open_ for i in q)]
    normal = {}
    for q in f:
        n = (v[q[1]] - v[q[0]]).cross(v[q[2]] - v[q[0]])
        for i in q:
            normal[i] = normal.get(i, Vector()) + n
    for i in {i for q in keep for i in q} - open_:
        v[i] = v[i] - normal[i].normalized() * .07
    some = sorted({i for q in keep for i in q})
    to = {i: k for k, i in enumerate(some)}
    put(ls.Piece(("patch", s), [v[i] for i in some], [tuple(to[i] for i in q) for q in keep], [(D[f"hill {s}"], ONE)]), stages=(s,))
    print("HILL", NAMES[s], len(where_same[s]), "of", len(faces), "shared, patch", len(keep), flush=True)


# ---------------------------------------------------------------- boulders, floor, stones
def lump(o):
    """Eight faces round a small stone."""
    co = array(o)
    dirs, tris = ball(8)
    v = [Vector(co[np.argmax(co @ np.array(d))]) for d in dirs]
    c = Vector(co.mean(0))
    return [c + (p - c) * 1.08 for p in v], [tuple(f) for f in turned(dirs, tris)]


sample = {}
for o in sorted((o for o in D if o.type == "MESH" and o.parent == D["mine"]), key=lambda o: o.name):
    kind, big = o.name.split(".")[0], max(o.dimensions)
    if kind == "boulder":
        put(ls.Piece(o.name, *fewer(o, ROCKS), [(o, ONE)]), o.name)
    elif kind == "floor":
        put(ls.Piece(o.name, *fewer(o, 260), [(o, ONE)]), o.name)
    elif kind == "block" and big < .2:
        c = array(o, "col")
        known = sample.setdefault(bool(c[:, 0].mean() > .2), [])
        like = known[len(pieces) % 8] if len(known) >= 8 else None
        p = ls.Piece(o.name, *lump(o), () if like else [(o, ONE)], like=like, soft=False)
        like or known.append(p)
        put(p, o.name)
    elif kind == "block":
        put(ls.Piece(o.name, *fewer(o, 100 if big > .7 else 64 if big > .5 else 36 if big > .3 else 18), [(o, ONE)]), o.name)
for o in load:
    big = max(o.dimensions)
    p = ls.Piece(o.name, *(lump(o) if big < .25 else fewer(o, SLAB)), [(o, ONE)], soft=big >= .25)
    put(p, o.name)
    for s in (1, 2):
        where[s] += [(p, m) for q, m in fallen[s] if q == o]


# ---------------------------------------------------------------- wood, iron and paint
def as_is(o):
    team = o.data.materials[0].name == "paint"
    v = [v.co for v in o.data.vertices]
    return ls.Piece(o.name, v, threes(v, [tuple(p.vertices) for p in o.data.polygons]), [(o, ONE)], team, soft=False)


def cylinder(r, y0, y1, n):
    v = [(r * math.cos(2 * math.pi * (i + .5) / n), y, r * math.sin(2 * math.pi * (i + .5) / n)) for y in (y0, y1) for i in range(n)]
    f = [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return v, threes(v, turned(v, f))


ramp = next(n for n in bpy.data.materials["paint"].node_tree.nodes if n.type == "VALTORGB").color_ramp
ramp.elements[0].color, ramp.elements[1].color = (.34, .27, .20, 1), (*(ls.PAINT,) * 3, 1)
for o in sorted([*(o for c in CARTS for o in c.children), *(o for o in D if o.name.split(".")[0].split("-")[0] in ("ladder", "sign"))], key=lambda o: o.name):
    if o.name.startswith("wheel"):
        inside = o.matrix_world.inverted()
        high = [(c, inside @ c.matrix_world) for c in o.children]
        put(ls.Piece(o.name, *cylinder(.33, -.0625, .0625, ROUND), high, soft=False), o.name)
        put(ls.Piece((o.name, "hub"), *cylinder(.058, -.09, .09, 6), high, soft=False), o.name)
    elif not o.name.startswith("block"):
        put(as_is(o), o.name)
for o in (o for o in list(D) if o.name.split(".")[0] == "barrel"):
    a = array(o).reshape(42, 140, 3)[:, 5::140 // STAVES]
    n = a.shape[1]
    v = [Vector(p) for k in ROWS for p in a[k]]
    f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(ROWS) - 1) for i in range(n)]
    f += [tuple(range(n)), tuple((len(ROWS) - 1) * n + i for i in range(n))]
    put(ls.Piece(o.name, v, threes(v, turned(v, f)), [(o, ONE)], soft=False), o.name)

# ---------------------------------------------------------------- one set for the three
placed, turns, trees, ever = {}, {}, {}, {p.key: set() for p in pieces}
for s in (3, 1, 2):
    placed[s] = [(p, [Vector((*(q := m @ v).xy, max(q.z, 0))) for v in p.verts]) for p, m in where[s]]
    turns[s] = [m for _, m in where[s]]
kept = ls.seen_in_all(placed)
for s in (3, 1, 2):  # rock has deep creases: a face beside a seen one stays
    for (p, _), k in zip(placed[s], kept[s]):
        if p.key[0] in ("hill", "patch"):
            touch = {v for i in k for v in p.faces[i]}
            k |= {i for i, f in enumerate(p.faces) if touch.intersection(f)}
for s in (3, 1, 2):
    trees[s] = ls.tree_of(placed[s])[0]
    by = {}
    for (p, _), k in zip(placed[s], kept[s]):
        ever[(p.like or p).key] |= k
        g = str(p.key[0] if isinstance(p.key, tuple) else p.key).split(".")[0]
        by[g] = by.get(g, 0) + ls.tris(p, k)
    print("TRIANGLES", NAMES[s], sum(by.values()), "of", LIMIT, dict(sorted(by.items(), key=lambda q: -q[1])), flush=True)
print(f"SHAPES {time.process_time():.0f} s", flush=True)


# ---------------------------------------------------------------- for the return (T379)
def write_pieces(path):
    """Every light piece in its own space, with all its sides, and its matrix in each stage; the ground of the hill in
    each stage as heights on a grid, and the spot of that ground each corner of the hill sits on."""
    places = ls.bake([p for p in pieces if p.like is None and ever[p.key]], ever, OUT, SIZE, False)
    text = (ROOT / "art/concepts/common/quarry/character.py").read_text()
    if LEVEL > 1:
        text = level_source(ROOT / "art/concepts/common/quarry", LEVEL)
    need = {"hashed", "TILT", "noise", "fbm", "smooth", "FOOT", "BITE", "hill_height"}
    names = {"np": np, "math": math, "Matrix": Matrix}
    for n in ast.parse(text).body:
        got = {n.name} if isinstance(n, ast.FunctionDef) else {q.id for t in n.targets for q in ast.walk(t) if isinstance(q, ast.Name)} if isinstance(n, ast.Assign) else set()
        if got & need:
            exec(compile(ast.Module([n], []), "character.py", "exec"), names)
    gx, gy = np.arange(-3, 5.61, .02), np.arange(-2.4, 5.31, .02)
    x, y = np.meshgrid(gx, gy)
    ground = np.stack([np.maximum(names["hill_height"](x, y, s)[0], -.35) for s in (1, 2, 3)])
    near = {}
    for s in (1, 2, 3):
        near[s] = KDTree(x.size)
        for i, c in enumerate(zip(x.ravel(), y.ravel(), ground[s - 1].ravel())):
            near[s].insert(c, i)
        near[s].balance()

    def normal(p, f):
        q = [p.verts[i] for i in f]
        c = sum(q, Vector()) / len(q)
        return sum(((a - c).cross(b - c) for a, b in zip(q, q[1:] + q[:1])), Vector()).normalized()

    def kind(p):
        name = str(p.key[0] if isinstance(p.key, tuple) else p.key)
        if name in ("hill", "patch"):
            return name + "".join(map(str, p.key[1:]))
        o = D[name]
        return ("load" if o in load else "wheel" if name.startswith("wheel") else "cart") if o.parent in CARTS else name.split(".")[0]

    def cart_of(p):
        """1 to 3: the cart it belongs to in the finished quarry; 0: none."""
        o = D.get(str(p.key[0] if isinstance(p.key, tuple) else p.key))
        return CARTS.index(o.parent) + 1 if o and o.parent in CARTS else 0
    kinds = {p.key: kind(p) for p in pieces}
    rows = {k: [] for k in ("kind", "key", "team", "soft", "verts", "faces", "co", "base", "sizes", "corner", "uv", "at_piece", "at_stage", "at")}
    borrowed = 0
    for n, p in enumerate(pieces):
        own = places.get((p.like or p).key)
        if not own:  # no stage shows it: it looks like another of its kind
            own = next(places[q.key] for q in pieces if q.key in places and places[q.key] and kinds[q.key] == kinds[p.key])
            looks = {i: Vector((0, 0, 1)) for i in own}
        else:
            looks = {i: normal(p, p.faces[i]) for i in own}
        used = sorted({i for f in p.faces for i in f})
        to = {i: k for k, i in enumerate(used)}
        for i, f in enumerate(p.faces):
            j = i
            if i not in own or len(own[i][0]) != len(f):
                no = normal(p, f)
                j = max(own, key=lambda q: (len(own[q][0]) == len(f), looks[q].dot(no)))
                borrowed += 1
            rows["sizes"].append(len(f))
            rows["corner"] += [to[k] for k in f]
            rows["uv"] += [own[j][0][k % len(own[j][0])] for k in range(len(f))]
        rows["co"] += [tuple(p.verts[i]) for i in used]
        stage = {"hill": 3, "patch": p.key[1] if len(p.key) > 1 else 3}.get(p.key[0]) if isinstance(p.key, tuple) else None
        rows["base"] += [near[stage].find(p.verts[i])[0][:2] for i in used] if stage else [(0, 0)] * len(used)
        for k, v in (("kind", kinds[p.key]), ("key", str(p.key)), ("team", p.team), ("soft", p.soft), ("verts", len(used)), ("faces", len(p.faces))):
            rows[k].append(v)
        for s in (1, 2, 3):
            for q, m in where[s]:
                if q is p:
                    rows["at_piece"].append(n)
                    rows["at_stage"].append(s)
                    rows["at"].append(np.array(m))
    carts = np.array([[np.array(stand[s][c.name]) for c in CARTS] for s in (1, 2, 3)])  # stage, cart
    more = {"cart_of": np.array([cart_of(p) for p in pieces])} if LEVEL > 1 else {}
    np.savez_compressed(path, ground=ground, gx=gx, gy=gy, cart=carts if LEVEL > 1 else carts[:, 0], **more, **{k: np.array(v) for k, v in rows.items()})
    print("PIECES", len(pieces), "faces", len(rows["sizes"]), "borrowed", borrowed, path, flush=True)


if "pieces" in args:
    write_pieces(OUT / "pieces.npz")
    sys.exit()
if not SHAPE:
    places = ls.bake([p for p in pieces if p.like is None and ever[p.key]], ever, OUT, SIZE, not KEEP)
    gentler(OUT / "mine_normal.png")
    both = [ls.material("mine", OUT), ls.material("team", OUT)]
    report = {}
    for s in (3, 1, 2):
        path = OUT / f"quarry-{f'level-{LEVEL}-' if LEVEL > 1 else ''}{NAMES[s]}.glb"
        report[NAMES[s]] = ls.export(path, placed[s], turns[s], kept[s], trees[s], places, both, TEAM[s])
        print("STATS", NAMES[s], report[NAMES[s]], path.stat().st_size >> 20, "MB", flush=True)
    (OUT / "stats.json").write_text(json.dumps(report, indent=1))
print(f"DONE {time.process_time():.0f} s of work")
