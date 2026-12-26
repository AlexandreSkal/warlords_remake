"""Light Crystal Mine and its two stages, baked from the solid of its approved views (T357).

    blender -b <work>/mine.blend --python-exit-code 1 -P make_mine.py -- <work> <out dir> [shape|keep|pieces] [pixels]
    blender -b <work>/level.blend --python-exit-code 1 -P make_mine.py -- <work> <out dir> level-3|level-2 [shape|keep|pieces] [pixels]

<work> holds mine.blend, stage-1.blend and stage-2.blend of art/concepts/common/crystal-mine
(draw_character.sh, render_stages.sh). Every piece gets a light twin once; the stages take the same twins
to where stages.py put the pieces, so foot, rubble and whatever stands line up. The standing stone is
always the three pieces it breaks into. Writes crystal-mine-{light,stage-1,stage-2}.glb: metres, front -Y,
ground 0, materials `mine` and `team` (sign on the stone and rim of the cart). `shape` stops before the
bake and prints the triangles, `keep` uses the pictures of the last run, `pieces` only writes pieces.npz:
every piece and its place in each stage, for coming_back.py (T374).
`level-3` (T406), `level-2` (T453): <work> holds level.blend, stage-1.blend and stage-2.blend of render_level.sh and
render_stages_level.sh; writes crystal-mine-level-<n>-{light,stage-1,stage-2}.glb.
"""
import json
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "content/art/building-standard.json").exists())
CONCEPT = ROOT / "art/concepts/common/crystal-mine"
sys.path.insert(0, str(HERE.parent))
import light_set as ls
from light_solid import ball, outward

args = sys.argv[sys.argv.index("--") + 1:]
WORK, OUT = Path(args[0]), Path(args[1])
SHAPE, KEEP, PIECES = "shape" in args, "keep" in args, "pieces" in args
LEVEL = next((n for n in (2, 3) if f"level-{n}" in args), 1)
FILE = f"crystal-mine-level-{LEVEL}" if LEVEL > 1 else "crystal-mine"
ROUND, KEG, SHARE = (12, 14, .88) if LEVEL == 3 else (16, 10, 1)  # sides of a wheel, step round a barrel, share of the rocks
SIZE = next((int(a) for a in args[2:] if a.isdigit()), 4096)
OUT.mkdir(parents=True, exist_ok=True)
LIMIT = json.load(open(ROOT / "content/art/building-standard.json"))["limits"]["triangles"]
NAMES = {3: "light", 1: "stage-1", 2: "stage-2"}
TEAM = {3: (.021, .083, .30), 1: (.150, .146, .138), 2: (.150, .146, .138)}
D = bpy.data.objects
ONE = Matrix()


def script(name, end, argv, *changes):
    """The functions of a concept script, up to a line of it."""
    text = (CONCEPT / name).read_text().split(end)[0]
    for a, b in changes:
        assert a in text, a
        text = text.replace(a, b)
    old, sys.argv = sys.argv, [name, "--", *argv]
    space = {"__name__": "part", "__file__": str(CONCEPT / name)}
    exec(compile(text, name, "exec"), space)
    sys.argv = old
    return space


def array(o, what="co"):
    n = len(o.data.vertices)
    if what == "co":
        a = np.empty(n * 3)
        o.data.vertices.foreach_get("co", a)
        return a.reshape(-1, 3)
    a = np.empty(n * 4)
    o.data.color_attributes["col"].data.foreach_get("color", a)
    return a.reshape(-1, 4)


# ---------------------------------------------------------------- the solid and its stages
bpy.context.view_layer.update()
finished = {o.name for o in D}
stand = {3: {o.name: o.matrix_world.copy() for o in D}}
extra = {}  # objects of the stages whose shape is not in the finished mine: (stage, name) -> object
aside = bpy.data.scenes.new("aside")
crystals = sorted(o.name for o in D if o.name.startswith("crystal") and o.parent == D["mine"])
for stage in (1, 2):
    with bpy.data.libraries.load(str(WORK / f"stage-{stage}.blend")) as (src, dst):
        names = list(src.objects)
        dst.objects = list(names)
    for o in dst.objects:
        aside.collection.objects.link(o)
    aside.view_layers[0].update()
    stand[stage] = {n: o.matrix_world.copy() for n, o in zip(names, dst.objects)}
    for n, o in zip(names, dst.objects):
        if n.startswith(("chip", "crystal point")) or (stage == 1 and n in crystals):
            extra[stage, n] = o

# The stone without its sign, then broken as in the stages.
ch = script("character.py", '\nif SHOT == "build":\n    STONE', ["x", "x", "x", "x"], ("c = mix(c, BLUE, paint * .95)", "pass"))
stone = D["standing stone"]
ch["STONE"] = stone.data.materials[0]
ch["standing_stone"]()
clean = next(o for o in D if o.name.startswith("standing stone.") and o.name not in finished)
stone.data.color_attributes["col"].data.foreach_set("color", array(clean, "col").astype(np.float32).ravel())
D.remove(clean)
signs = [ch["RUNE"]]
if LEVEL > 1:  # more signs over the first, and no dots
    signs += script("build_level.py", '\nrun("import math"', [str(LEVEL), "x"])["SIGNS"]
    ch["DOTS"] = []
grid = array(stone).reshape(720, 640, 3)
st = script("stages.py", "# ---------- small pieces", ["1", "x"])
parts = st["broken_stone"]()
st["foot_top"]()
print(f"SOLID {time.process_time():.0f} s", flush=True)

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


# ---------------------------------------------------------------- the standing stone
ROWS, COLS, STEP = 720, 640, 16
Z = grid[:, 0, 2]
WIDE = .0105  # metres of one column of the mesh, about
girth = np.linalg.norm(grid - grid.mean(1, keepdims=True), axis=2).mean(1)
along = np.r_[0, np.cumsum(np.hypot(np.diff(Z), np.diff(girth)))]
walls = [array(p) for p in parts]
rims = [walls[0].reshape(-1, COLS, 3)[299], walls[1].reshape(-1, COLS, 3)[-46]]  # the two breaks


def on_stone(j, z):
    """The point of the detailed stone at a column (any number) and a height."""
    i = np.clip(np.interp(z, Z, np.arange(ROWS)), 0, ROWS - 1.001)
    a, b, f, g = int(i), int(j // 1), i % 1, j % 1
    c = [grid[a + p, (b + q) % COLS] for p in (0, 1) for q in (0, 1)]
    return (c[0] * (1 - g) + c[1] * g) * (1 - f) + (c[2] * (1 - g) + c[3] * g) * f


def light_stone():
    """Triangles in the plane of column and height, with the breaks and the sign as edges."""
    pts, lines = [], []

    def line(points, closed=False):
        base = len(pts)
        pts.extend(points)
        n = len(points)
        lines.extend((base + k, base + (k + 1) % n) for k in range(n if closed else n - 1))
    # the seam (column 320) is behind
    cols = np.arange(320, 961, STEP)
    breaks = []
    for rim in rims:
        breaks.append([(j, float(rim[j % COLS, 2])) for j in cols])
        line(breaks[-1])
    column = lambda u, z: (u / ch["spline"](np.array(z)) + ch["SIGN"]) * COLS / (2 * math.pi) + COLS
    sign = [[(float(column(x, y)), y) for x, y in s] for s in signs]
    for x, y, r in ch["DOTS"]:
        sign.append([(float(column(x + r * math.cos(t), y + r * math.sin(t))), y + r * math.sin(t)) for t in np.arange(10) * math.pi / 5])
    for s in sign:
        line(s, True)
    fixed = np.array(pts) * (WIDE, 1)
    rows = [2.1503, 2.2, 2.36, 2.54, 2.72, 2.9, 3.1, *np.arange(3.35, 8.2, .29), 8.4, 8.66, 8.88, 9.06, 9.2, 9.3, 9.3985]
    for z in rows:
        end = z in (rows[0], rows[-1])
        for j in cols[::4 if end or z > 9.2 or z < 2.3 else 1]:
            if end or j in (320, 960) and np.abs(fixed[:, 1] - z)[np.abs(fixed[:, 0] / WIDE - j) < 1].min(initial=9) > .02 or np.hypot(*(fixed - (j * WIDE, z)).T).min() > .11:
                pts.append((float(j), z))
    flat, _, faces, *_ = delaunay_2d_cdt([Vector((x * WIDE, y)) for x, y in pts], lines, [], 0, 1e-5)
    flat = np.array([tuple(p) for p in flat]) / (WIDE, 1)

    def inside(poly, x, y):
        hit = False
        for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
            if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
                hit = not hit
        return hit
    verts, same, to = [], {}, []
    for j, z in flat:
        key = round(j % COLS, 2), round(z, 4)
        if key not in same:
            same[key] = len(verts)
            verts.append(Vector(on_stone(j, z)))
        to.append(same[key])
    axis = lambda z: grid[int(np.interp(z, Z, np.arange(ROWS)))].mean(0)
    got = {}
    for f in faces:
        x, z = flat[list(f)].mean(0)
        part = sum(z > np.interp(x, *zip(*b)) for b in breaks)
        team = sum(inside(s, x, z) for s in sign) % 2 == 1  # the eye has a hole
        v = [verts[to[i]] for i in f]
        if len({to[i] for i in f}) < 3 or (v[1] - v[0]).cross(v[2] - v[0]).length < 1e-7:
            continue
        if (v[1] - v[0]).cross(v[2] - v[0]).dot(sum(v, Vector()) / 3 - Vector(axis(z))) < 0:
            f = f[::-1]
        gore = int((x - 320) // 160)
        mid = 400 + 160 * gore
        r = lambda y: np.interp(y, Z, girth)
        draw = [(float((flat[i][0] - mid) * 2 * math.pi / COLS * r(flat[i][1]) + 4 * gore), float(np.interp(flat[i][1], Z, along))) for i in f]
        got.setdefault((part, team), []).append(([to[i] for i in f], draw))
    ring = []  # with the points where the edge of a sign crosses the break
    for b in breaks:
        on = np.flatnonzero((np.abs(flat[:, 1] - np.interp(flat[:, 0], *zip(*b))) < 1e-4) & (flat[:, 0] < 959.99))
        ring.append([to[i] for i in on[np.argsort(flat[on, 0])]])
        print("BREAK", len(b) - 1, "points,", len(ring[-1]), "with the crossings", flush=True)
    return verts, got, ring


verts, got, ring = light_stone()
grey = []
for p in parts:  # the same stone all in paint, for the sign
    q = p.copy()
    q.data = p.data.copy()
    c = array(q, "col")
    lum = c[:, :3].mean(1, keepdims=True)
    c[:, :3] = ls.PAINT * np.clip((lum / lum.mean()) ** .5, .5, 1.25)
    q.data.color_attributes["col"].data.foreach_set("color", c.astype(np.float32).ravel())
    bpy.context.scene.collection.objects.link(q)
    grey.append(q)
# One stone in the finished mine: its three walls share their points, so light runs over the breaks.
for (part, team), rows in sorted(got.items()):
    name = ("stone low", "stone middle", "stone tip")[part]
    some = sorted({i for f, _ in rows for i in f})
    to = {v: k for k, v in enumerate(some)}
    p = ls.Piece((name, team), [verts[i] for i in some], [tuple(to[i] for i in f) for f, _ in rows], [((grey if team else parts)[part], ONE)], team, [d for _, d in rows])
    pieces.append(p)
    where[3].append((p, ONE))
    for s in (1, 2):
        where[s].append((p, stand[s][name]))
for n, (part, up) in enumerate(((0, True), (1, False), (1, True), (2, False))):
    a = walls[part].reshape(-1, COLS, 3)
    face = a[-45:] if up else a[:45][::-1]  # from the edge to the middle
    edge = [verts[i] for i in ring[1 if n > 1 else 0]]
    inner = [Vector(face[k, (c + o) % COLS]) for k, count, o in ((14, 14, 0), (30, 7, 30)) for c in range(0, COLS - COLS % count, COLS // count)] + [Vector(face[-1, 0])]
    co = edge + inner
    m = len(edge)
    flat, _, faces, *_ = delaunay_2d_cdt([v.xy for v in co], [(i, (i + 1) % m) for i in range(m)], [], 1, 1e-6)
    assert len(flat) == len(co), "the edge of a break crosses itself"
    fix = lambda f: f if ((co[f[1]] - co[f[0]]).cross(co[f[2]] - co[f[0]]).z > 0) == up else f[::-1]
    faces = [tuple(fix(f)) for f in faces]
    name = ("stone low", "stone middle", "stone tip")[part]
    p = ls.Piece(("break", n), co, faces, [(parts[part], ONE)], flat=[[tuple(co[i].xy) for i in f] for f in faces])
    pieces.append(p)
    for s in (1, 2):
        where[s].append((p, stand[s][name]))


# ---------------------------------------------------------------- foot, earth, rocks
def fewer(o, count):
    """The object with about so many triangles."""
    m = o.modifiers.new("fewer", "DECIMATE")
    m.use_collapse_triangulate = True
    m.ratio = count / sum(len(p.vertices) - 2 for p in o.data.polygons)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.remove(m)
    out = [v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons]
    bpy.data.meshes.remove(me)
    return out


def lump(o):
    """Eight faces round a small stone."""
    co = array(o)
    dirs, faces = ball(8)
    v = [Vector(co[np.argmax(co @ np.array(d))]) for d in dirs]
    c = Vector(co.mean(0))
    v = [c + (p - c) * 1.08 for p in v]
    return v, [tuple(f) for f in turned(dirs, faces)]


bpy.context.view_layer.update()
foot = fewer(D["foot"], 700)
put(ls.Piece("foot", *foot, [(D["foot"], ONE)]), "foot")
top = array(D["foot top"]).reshape(50, 420, 3)  # rings from the edge to the middle
count = {}
for f in foot[1]:
    for e in zip(f, (*f[1:], f[0])):
        count[tuple(sorted(e))] = count.get(tuple(sorted(e)), 0) + 1
edge = sorted({i for e, n in count.items() if n == 1 for i in e if foot[0][i].z > 2.4}, key=lambda i: math.atan2(foot[0][i].y, foot[0][i].x))
edge = [foot[0][i] for i in edge]  # the open edge of the light foot itself, so that no gap is left
v = edge + [Vector(p) for k, step in ((12, 42), (30, 84)) for p in top[k, ::step]] + [Vector(top[-1, 0])]
flat, _, f, *_ = delaunay_2d_cdt([p.xy for p in v], [(i, (i + 1) % len(edge)) for i in range(len(edge))], [], 1, 1e-6)
assert len(flat) == len(v)
f = [tuple(q) if (v[q[1]] - v[q[0]]).cross(v[q[2]] - v[q[0]]).z > 0 else tuple(q[::-1]) for q in f]
put(ls.Piece("foot top", v, f, [(D["foot top"], ONE)]), stages=(1,))
put(ls.Piece("earth", *fewer(D["earth"], 700), [(D["earth"], ONE)]), "earth")
sample = {}  # kind of small stone or crystal -> pieces with a picture


def small(kind, o, shape, anchor, stages, most, soft):
    known = sample.setdefault(kind, [])
    like = known[len(where[stages[0]]) % most] if len(known) >= most else None
    p = ls.Piece((kind, stages[0], anchor), *shape, () if like else [(o, ONE)], like=like, soft=soft)
    if not like:
        known.append(p)
    put(p, anchor, stages)


for o in sorted((o for o in D if o.name.startswith("rock") and o.name in finished), key=lambda o: o.name):
    big = max(o.dimensions)
    if big < .2:
        small("pebble", o, lump(o), o.name, (3, 1, 2), 5, False)
    else:
        put(ls.Piece(o.name, *fewer(o, SHARE * (260 if big > 1.3 else 170 if big > .9 else 100 if big > .5 else 60 if big > .34 else 32)), [(o, ONE)]), o.name)
for (s, name), o in sorted(extra.items(), key=lambda q: q[0]):
    if name.startswith("chip"):
        small("fresh" if array(o, "col")[:, 0].mean() > .225 else "chip", o, lump(o), name, (s,), 5, False)


# ---------------------------------------------------------------- crystals
def needle(o):
    """A small crystal of the load: root, four shoulders, tip."""
    v = [Vector(p) for p in array(o)]
    root, c = sum(v[:6], Vector()) / 6, sum(v[12:18], Vector()) / 6
    co = [root, *(c + (v[i] - c) * 1.12 for i in (12, 14, 15, 17)), v[18]]
    faces = [(0, 1 + (i + 1) % 4, 1 + i) for i in range(4)] + [(5, 1 + i, 1 + (i + 1) % 4) for i in range(4)]
    return co, turned(co, faces)


def as_is(key, o, team=False):
    return ls.Piece(key, [v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons], [(o, ONE)], team, soft=False)


for name in crystals:
    put(as_is(name, D[name]), name, (3, 2))
for (s, name), o in sorted(extra.items(), key=lambda q: q[0]):
    if name.startswith("crystal"):
        put(as_is((s, name), o), name, (s,))
carts = [D[n] for n in ("cart", "cart.001", "cart.002") if n in finished]
for cart in carts:
    for o in sorted((o for o in cart.children if o.name.startswith("crystal")), key=lambda o: o.name):
        small(o.data.materials[0].name.replace("crystal", "load"), o, needle(o), o.name, (3, 1, 2), 8, False)


# ---------------------------------------------------------------- cart and kegs
def cylinder(r, y0, y1, n):
    v = [(r * math.cos(2 * math.pi * (i + .5) / n), y, r * math.sin(2 * math.pi * (i + .5) / n)) for y in (y0, y1) for i in range(n)]
    f = [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return v, turned(v, f)


paint = bpy.data.materials["paint"]
ramp = next(n for n in paint.node_tree.nodes if n.type == "VALTORGB").color_ramp
ramp.elements[0].color, ramp.elements[1].color = (.34, .27, .20, 1), (*(ls.PAINT,) * 3, 1)
first = {}  # parts of the first cart: the others are built alike and borrow their place on the picture


def alike(kind, o):
    """The same part of the first cart: same size, nearest place."""
    some = [(p, q) for p, q in first.get(kind, []) if (Vector(q.dimensions) - Vector(o.dimensions)).length < .02]
    return min(some, key=lambda s: (s[1].location - o.location).length)[0]


def part(kind, o, piece):
    if o.parent == carts[0]:
        first.setdefault(kind, []).append((piece, o))
    else:
        piece.like, piece.high = alike(kind, o), []
    put(piece, o.name)


for o in (o for cart in carts for o in sorted(cart.children, key=lambda o: o.name)):
    if o.type == "MESH" and not o.name.startswith("crystal"):
        part(o.data.materials[0].name, o, as_is(o.name, o, o.data.materials[0].name == "paint"))
    elif o.name.startswith("wheel"):
        inside = o.matrix_world.inverted()
        high = [(c, inside @ c.matrix_world) for c in o.children]
        part("wheel", o, ls.Piece(o.name, *cylinder(.33, -.0625, .0625, ROUND), high, soft=False))
        part("hub", o, ls.Piece((o.name, "hub"), *cylinder(.058, -.09, .09, 6), high, soft=False))
for o in (o for o in list(D) if o.name.startswith("barrel") and o.name in finished):
    a = array(o).reshape(42, 140, 3)[:, 5::KEG]
    n = a.shape[1]
    v = [Vector(p) for k in (0, 9, 20, 30, 39, 40, 41) for p in a[k]]
    f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(6) for i in range(n)]
    f += [tuple(range(n)), tuple(6 * n + i for i in range(n))]
    put(ls.Piece(o.name, v, turned(v, f), [(o, ONE)], soft=False), o.name)

# ---------------------------------------------------------------- one set for the three
placed, turns, kept, trees, ever = {}, {}, {}, {}, {p.key: set() for p in pieces}
for s in (3, 1, 2):
    placed[s] = [(p, [Vector((*(q := m @ v).xy, max(q.z, 0))) for v in p.verts]) for p, m in where[s]]
    turns[s] = [m for _, m in where[s]]
kept = ls.seen_in_all(placed)
for s in (3, 1, 2):
    trees[s] = ls.tree_of(placed[s])[0]
    by = {}
    for (p, _), k in zip(placed[s], kept[s]):
        ever[(p.like or p).key] |= k
        g = str(p.key[0] if isinstance(p.key, tuple) else p.key).split(".")[0]
        by[g] = by.get(g, 0) + ls.tris(p, k)
    print("TRIANGLES", NAMES[s], sum(by.values()), "of", LIMIT, dict(sorted(by.items(), key=lambda q: -q[1])), flush=True)
print(f"SHAPES {time.process_time():.0f} s", flush=True)


def write_pieces(path, places):
    """Every piece with all its faces: a moving piece shows sides that no stage does. Such a side borrows the
    place on the picture of the most alike side of its piece, and is flat."""
    rows = {k: [] for k in ("name", "team", "verts", "faces", "matrix", "co", "sizes", "corner", "uv", "normal")}
    at = {s: {id(p): m for p, m in where[s]} for s in (1, 2, 3)}
    for p in pieces:
        own = places.get((p.like or p).key)
        if not own:  # a stone inside the heap that no stage shows
            continue
        key = p.key if isinstance(p.key, tuple) else (p.key,)
        rows["name"].append(("stone low", "stone middle", "stone middle", "stone tip")[key[1]] if key[0] == "break" else key[0] if key[-1] in ("hub", True, False) else " ".join(map(str, key)))
        rows["team"].append(p.team)
        rows["verts"].append(len(p.verts))
        rows["faces"].append(len(p.faces))
        rows["matrix"].append([np.array(at[s][id(p)]) if id(p) in at[s] else np.full((4, 4), np.nan) for s in (1, 2, 3)])
        rows["co"] += [tuple(v) for v in p.verts]
        out = [sum(((p.verts[a] - p.verts[f[0]]).cross(p.verts[b] - p.verts[f[0]]) for a, b in zip(f[1:], f[2:])), Vector()) for f in p.faces]
        for i, f in enumerate(p.faces):
            if i in own:
                uv, no = own[i]
            else:
                twin = min(own, key=lambda k: (abs(len(p.faces[k]) - len(f)), abs(out[k].length - out[i].length)))
                uv, no = [own[twin][0][min(j, len(p.faces[twin]) - 1)] for j in range(len(f))], [None] * len(f)
            rows["sizes"].append(len(f))
            rows["corner"] += f
            rows["uv"] += uv
            rows["normal"] += [tuple(out[i].normalized()) if q is None or p.like else tuple(q) for q in no]
    np.savez_compressed(path, **{k: np.array(v) for k, v in rows.items()})
    print("PIECES", len(rows["name"]), "faces", len(rows["sizes"]), path, flush=True)


if not SHAPE:
    places = ls.bake([p for p in pieces if p.like is None and ever[p.key]], ever, OUT, SIZE, not KEEP and not PIECES)
    if PIECES:
        write_pieces(OUT / "pieces.npz", places)
        sys.exit()
    both = [ls.material("mine", OUT), ls.material("team", OUT)]
    report = {}
    for s in (3, 1, 2):
        path = OUT / f"{FILE}-{NAMES[s]}.glb"
        report[NAMES[s]] = ls.export(path, placed[s], turns[s], kept[s], trees[s], places, both, TEAM[s])
        print("STATS", NAMES[s], report[NAMES[s]], path.stat().st_size >> 20, "MB", flush=True)
    (OUT / "stats.json").write_text(json.dumps(report, indent=1))
print(f"DONE {time.process_time():.0f} s of work")
