"""Light twins of the shapes in art/concepts/common/solid.py (T347), for every common building.

`watch(solid)` wraps the shape functions: each call still makes its detailed object and also a
light one with few faces, in the same group. The stages of the building script hide, move and
break groups, so the light pieces follow by themselves and every stage lines up with the finished
building. Each light piece has a key (group, number in the group); pieces with the same key share
one place on the picture in all stages.

A light piece carries: `key`, `faces` in a fixed order, and for some a flat drawing in metres
(`flat`). Broken timber borrows its place from the whole one; loose stones use five samples.
"""
import inspect
import math
import random

import bpy
from mathutils import Euler, Matrix, Vector, noise

UNITS = {}        # name of the light object -> Unit
STATE = {"round": 48, "winding": 18, "standing": 120, "depth": 0, "count": {}, "stage": "", "made": []}
SAMPLES = 5
TINY = {"stud"}   # only on the picture of the piece they sit on


class Unit:
    def __init__(self, key, verts, faces, flat=None, borrow=None, smooth=40, hide_ground=False):
        self.key, self.verts, self.faces, self.flat, self.borrow, self.smooth = key, [Vector(v) for v in verts], [tuple(f) for f in faces], flat, borrow, smooth
        self.mat = self.obj = None
        self.lift = 0  # raised for the bake only, so that rays start above the stones on it
        self.high = []


# ---------------------------------------------------------------- few faces
def rings(rows, segs, closed=(True, True), turn=.5):
    """Rings (centre, axis, radius) joined to a skin."""
    k = .5 * (1 + 1 / math.cos(math.pi / segs))
    verts, side = [], None
    for c, t, r in rows:
        t = Vector(t).normalized()
        side = side or t.cross(Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0)))
        side = (side - t * side.dot(t)).normalized()
        up = t.cross(side)
        verts += [Vector(c) + k * r * (math.cos(2 * math.pi * (i + turn) / segs) * side + math.sin(2 * math.pi * (i + turn) / segs) * up) for i in range(segs)]
    m = len(rows)
    faces = [(a * segs + i, a * segs + (i + 1) % segs, (a + 1) * segs + (i + 1) % segs, (a + 1) * segs + i) for a in range(m - 1) for i in range(segs)]
    if closed[0]:
        faces.append(tuple(range(segs - 1, -1, -1)))
    if closed[1]:
        faces.append(tuple((m - 1) * segs + i for i in range(segs)))
    return verts, faces


def fewer(points, tol):
    """Leave out points of a line that lie nearly straight (Douglas-Peucker)."""
    if len(points) < 3:
        return list(range(len(points)))
    keep = {0, len(points) - 1}

    def cut(a, b):
        p, q = points[a], points[b]
        d = q - p
        far, at = 0, None
        for i in range(a + 1, b):
            v = points[i] - p
            k = max(0, min(1, v.dot(d) / d.length_squared)) if d.length_squared > 1e-12 else 0
            e = (v - d * k).length
            if e > far:
                far, at = e, i
        if at is not None and far > tol:
            keep.add(at)
            cut(a, at)
            cut(at, b)
    if (points[0] - points[-1]).length < tol:
        keep.add(len(points) // 2)
        cut(0, len(points) // 2)
        cut(len(points) // 2, len(points) - 1)
    else:
        cut(0, len(points) - 1)
    return sorted(keep)


def around(r):
    return STATE["round"] if r > 1 else 14 if r > .24 else 10 if r > .12 else 6 if r > .045 else 4


def low_tube(a):
    pts = [Vector(p) for p in a["pts"]]
    rs = a["radius"] if isinstance(a["radius"], (list, tuple)) else [a["radius"]] * len(pts)
    keep = fewer(pts, .022)
    rows = []
    for i in keep:
        t = Vector(a["axis"]) if a["axis"] else pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        rows.append((pts[i], t, rs[i]))
    ends = (pts[0] - pts[-1]).length > .02
    return rings(rows, around(max(rs)), (ends and a["caps"],) * 2)


def low_lathe(a):
    c, t = Vector(a["centre"]), Vector(a["axis"]).normalized()
    keep = fewer([Vector((d, r, 0)) for d, r in a["profile"]], .024)
    rows = [(c + t * a["profile"][i][0], t, a["profile"][i][1]) for i in keep]
    big = max(r for _, r in a["profile"])
    segs = 8 if a["segs"] == 8 else around(big)
    open_ = a["open_"]
    # A turned ring with a hub: the last point only closes the drawing.
    return rings(rows, segs, (not open_, not open_), 0 if segs == 8 else .5)


def low_rod(a):
    p, q = Vector(a["a"]), Vector(a["b"])
    return rings([(p, q - p, a["r"]), (q, q - p, a["r"])], around(a["r"]))


def low_winding(a):
    p, q = Vector(a["a"]), Vector(a["b"])
    n, rows = a["turns"] * 2, []
    for i in range(n + 1):
        rows.append((p.lerp(q, i / n), q - p, a["radius"] + a["thick"] * (1.9 if i % 2 == 0 else 1.15)))
    return rings(rows, STATE["winding"])


def low_rope(a):
    pts = [Vector(p) for p in a["pts"]]
    keep = fewer(pts, .035)
    rows = [(pts[i], pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)], a["r"] * 1.0) for i in keep]
    loop = (pts[0] - pts[-1]).length < .02
    return rings(rows, 4 if a["r"] < .045 else 6, (not loop, not loop))


def low_disc(a, solid):
    """The plate with its holes, without the rim that the ring round it hides."""
    curve = bpy.data.curves.new("low", "CURVE")
    curve.dimensions, curve.fill_mode, curve.extrude = "2D", "BOTH", a["thick"] / 2
    for x, z, r in [(0, 0, a["radius"]), *a["holes"]]:
        n = STATE["round"] if r == a["radius"] else 12
        wide = r if r == a["radius"] else 1.02 * r / math.cos(math.pi / n)  # round the real hole, not across it
        line = curve.splines.new("POLY")
        line.points.add(n - 1)
        for k, p in enumerate(line.points):
            p.co = (x + wide * math.cos(2 * math.pi * (k + .5) / n), z + wide * math.sin(2 * math.pi * (k + .5) / n), 0, 1)
        line.use_cyclic_u = True
    tmp = bpy.data.objects.new("low", curve)
    mesh = bpy.data.meshes.new_from_object(tmp)
    c = Vector(a["centre"])
    verts = [Vector((v.co.x, v.co.z, v.co.y)) for v in mesh.vertices]
    faces = [tuple(p.vertices) for p in mesh.polygons]
    rim = lambda f: all(Vector((verts[i].x, verts[i].z)).length > a["radius"] * .97 for i in f) and max(verts[i].y for i in f) - min(verts[i].y for i in f) > .01
    faces = [f for f in faces if not rim(f)]
    bpy.data.objects.remove(tmp)
    return [c + v for v in verts], faces


def low_barrel(a):
    c, r, h = Vector(a["at"]), a["r"], a["h"]
    wide = lambda f: r * (1 - a["bulge"] + a["bulge"] * math.sin(math.pi * f) + a["taper"] * (f - .5))
    z, floor = Vector((0, 0, 1)), .94 if a["lid"] else .55
    rows = [(c + z * h * f, z, wide(f) + .008) for f in ((0, .2, .5, .8, 1) if a["bulge"] else (0, 1))]
    rows += [(c + z * h, z, wide(1) - .045), (c + z * h * floor, z, wide(floor) - .05)]
    return rings(rows, 12, (False, True))


def low_mound(a, top):
    cx, cy = a["centre"]
    R, H, n, segs = a["radius"], a["height"], 14, 34
    slope = math.hypot(R, H)
    verts, flat = [(cx, cy, top(cx, cy) + .02)], [(0, 0)]
    for i in range(1, n + 1):
        for k in range(segs + 1):
            t = 2 * math.pi * k / segs
            q = R * 1.05 * i / n
            x, y = cx + q * math.cos(t), cy + q * math.sin(t)
            verts.append((x, y, top(x, y) + .035 if i < n else -.03))
            s, turn = 3.8 * i / n, t * .49
            flat.append((s * math.cos(turn), s * math.sin(turn)))
    w = segs + 1
    faces = [(0, 1 + k, 2 + k) for k in range(segs)]
    faces += [(1 + i * w + k, 1 + (i + 1) * w + k, 2 + (i + 1) * w + k, 2 + i * w + k) for i in range(n - 1) for k in range(segs)]
    # The tip has one place for each of its faces.
    return verts, faces, [[flat[v] for v in f] for f in faces]


ICO = None


def ball(detail):
    """20 faces, or 8 for small earth."""
    if detail == 8:
        v = [Vector(p) for p in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
        return v, [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
    import bmesh
    b = bmesh.new()
    bmesh.ops.create_icosphere(b, subdivisions=1, radius=1)
    out = [v.co.copy() for v in b.verts], [tuple(v.index for v in f.verts) for f in b.faces]
    b.free()
    return out


KIND = {"clod": 8, "rock": 20, "gold": 20}


def sample_shape(mat, k):
    """The light shape of one sample stone, radius 1."""
    verts, faces = ball(KIND[mat])
    seed = Vector((k * 7.3, k * 3.1, 11))
    grow = 1.12 if KIND[mat] == 8 else 1.0
    return [v * grow * (1 + .5 * noise.noise(v * 1.3 + seed)) for v in verts], faces


def low_lumps(a, unit_key, share=1.0):
    """Every stone is one of the samples, turned and stretched; small ones may be left out."""
    rnd = random.Random(str(unit_key))
    items = sorted(a["items"], key=lambda q: -q[1])[:max(1, round(len(a["items"]) * share))]
    verts, faces, refs = [], [], []
    for at, r in items:
        k = rnd.randrange(SAMPLES)
        shape, tris = sample_shape(a["mat"], k)
        m = Euler([rnd.uniform(0, 6.28) for _ in range(3)]).to_matrix()
        s, base = [rnd.uniform(.8, 1.1) for _ in range(3)], len(verts)
        verts += [Vector(at) + m @ Vector([v[i] * s[i] * r for i in range(3)]) for v in shape]
        for i, f in enumerate(tris):
            faces.append(tuple(base + j for j in f))
            refs.append((k, i))
    key = ("sample", a["mat"])

    def borrow(places):
        return [places[(*key, k)][i] for k, i in refs]
    return verts, faces, borrow


def low_broken(solid, a, objs, key):
    """Two halves with the raw ends of the detailed ones; sides from the whole timber."""
    p, q = Vector(a["a"]), Vector(a["b"])
    d, s, u = solid.frame_of(p, q, a["across"])
    n, w, t = a["n"], a["w"], a["t"]
    length = (q - p).length
    grid = [v.co.copy() for v in objs[0].data.vertices][:n * n]
    pick = (0, 2, 4, 6)
    g = [grid[j * n + i] for j in pick for i in pick]
    corner = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    edge = [[0, 1, 2, 3], [3, 7, 11, 15], [15, 14, 13, 12], [12, 8, 4, 0]]
    out = []
    for low_end in (True, False):
        end = p if low_end else q
        verts = g + [end + s * i * w / 2 + u * j * t / 2 for i, j in corner]
        faces, where = [(16, 17, 18, 19)], [("cap", 0)]
        for k in range(4):
            faces.append((16 + (k + 1) % 4, 16 + k, *edge[k]))
            where.append(("side", k))
        for j in range(3):
            for i in range(3):
                b = j * 4 + i
                faces += [(b, b + 1, b + 5), (b, b + 5, b + 4)]
                where += [("raw", 0)] * 2

        def borrow(places, verts=verts, faces=faces, where=where, low_end=low_end):
            whole, raw = places[key], places[("sample", "raw", 0)]
            # Corners of the whole timber on the picture: face order of solid.HEXA.
            got = []
            for f, (what, k) in zip(faces, where):
                if what == "cap":
                    got.append(list(whole[0 if low_end else 1]))
                elif what == "side":
                    lo0, hi0, hi1, lo1 = whole[2 + k]
                    side = []
                    for v in f:
                        x = verts[v] - p
                        along = max(0, min(1, x.dot(d) / length))
                        across = {0: x.dot(s) / w + .5, 1: x.dot(u) / t + .5, 2: .5 - x.dot(s) / w, 3: .5 - x.dot(u) / t}[k]
                        l = [lo0[i] + (lo1[i] - lo0[i]) * across for i in (0, 1)]
                        h = [hi0[i] + (hi1[i] - hi0[i]) * across for i in (0, 1)]
                        side.append(tuple(l[i] + (h[i] - l[i]) * along for i in (0, 1)))
                    got.append(side)
                else:
                    c = raw[0]
                    pt = []
                    for v in f:
                        i, j = (v % 4) / 3, (v // 4) / 3
                        pt.append(tuple((c[0][z] * (1 - i) + c[1][z] * i) * (1 - j) + (c[3][z] * (1 - i) + c[2][z] * i) * j for z in (0, 1)))
                    got.append(pt)
            return got
        out.append((verts, faces, borrow))
    return out


# ---------------------------------------------------------------- watching the building script
SHAPES = ("hexa", "box", "beam", "broken", "tube", "rod", "stud", "winding", "rope", "lathe", "disc", "lumps", "barrel", "mound", "finish")
RULES = {}  # (group, number) -> "skip" or a share of the stones; filled by the building


def outward(verts, faces, mat):
    """Same faces in the same order, turned outwards."""
    import bmesh
    me = bpy.data.meshes.new("low")
    me.from_pydata([tuple(v) for v in verts], [], faces)
    b = bmesh.new()
    b.from_mesh(me)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.faces.ensure_lookup_table()
    turned = []
    for f, old in zip(b.faces, faces):
        new = [v.index for v in f.verts]
        i = new.index(old[0])
        turned.append(new[(i + 1) % len(new)] != old[1])
    b.free()
    bpy.data.meshes.remove(me)
    return turned


def add(group, key, mat, verts, faces, flat=None, borrow=None, high=(), closed=True):
    """Make the light object; `turned` faces are wound the other way, their places with them."""
    flip = outward(verts, faces, mat) if closed else [False] * len(faces)
    u = Unit(key, verts, [tuple(reversed(f)) if t else f for f, t in zip(faces, flip)], flat, borrow)
    u.flip, u.mat, u.stage = flip, mat, STATE["stage"]
    me = bpy.data.meshes.new("light")
    me.from_pydata([tuple(v) for v in u.verts], [], u.faces)
    o = bpy.data.objects.new(f"LIGHT.{len(UNITS):05d}", me)
    bpy.context.scene.collection.objects.link(o)
    o["group"], u.obj, u.high = group, o, list(high)
    UNITS[o.name] = u
    return u


def watch(solid):
    real = {n: getattr(solid, n) for n in SHAPES}
    made = STATE["made"]

    def wrap(name):
        fn, sig = real[name], inspect.signature(real[name])

        def shape(*args, **kw):
            if STATE["depth"]:
                out = fn(*args, **kw)
                if name == "finish":
                    made.append(out)
                return out
            STATE["depth"] = 1
            made.clear()
            group = solid.GROUP
            out = fn(*args, **kw)
            if name == "finish":
                made.append(out)
            STATE["depth"] = 0
            b = sig.bind(*args, **kw)
            b.apply_defaults()
            twin(solid, name, group, b.arguments, out, list(made))
            return out
        return shape
    for n in SHAPES:
        setattr(solid, n, wrap(n))


def twin(solid, name, group, a, out, high):
    n = STATE["count"].get(group, 0)
    STATE["count"][group] = n + 1
    key = (group, n)
    mat = a.get("mat") or a.get("wood_")
    if group == "debris" and name == "beam":
        key = ("debris", "beam", n % 4)
    rule = RULES.get(key) or RULES.get((group, name)) or RULES.get(name)
    if rule == "skip":
        return
    if rule == "paint" or name in TINY or (name == "lumps" and len(a["items"]) > 1000):
        STATE.setdefault("loose", []).append((group, STATE["stage"], high))
        if name != "lumps":
            return
        rule = STATE["standing"] / len(a["items"])  # the largest also stand out of the heap
    if name in ("hexa", "box", "beam", "finish"):
        o = high[0]  # the points before bevel and unevenness are those of the light piece
        add(group, key, mat, [v.co.copy() for v in o.data.vertices], a["faces"] if name == "finish" else solid.HEXA, high=high)
    elif name == "broken":
        for end, (verts, faces, borrow) in zip((group, group + "-top"), low_broken(solid, a, high, key)):
            add(end, key, mat, verts, faces, borrow=borrow)
        if ("sample", "raw", 0) not in STATE["samples"]:
            STATE["samples"][("sample", "raw", 0)] = None
    elif name == "lumps":
        verts, faces, borrow = low_lumps(a, (STATE["stage"], *key), rule or 1.0)
        add(group, key, mat, verts, faces, borrow=borrow)
        for k in range(SAMPLES):
            STATE["samples"][("sample", mat, k)] = None
    elif name == "mound":
        verts, faces, flat = low_mound(a, out)
        add(group, key, mat, verts, faces, flat=flat, high=high, closed=False).lift = .06
    else:
        make = {"tube": low_tube, "rod": low_rod, "winding": low_winding, "rope": low_rope, "lathe": low_lathe, "barrel": low_barrel}.get(name)
        verts, faces = make(a) if make else low_disc(a, solid)
        add(group, key, mat, verts, faces, high=high)


def samples(solid):
    """The five sample stones of each kind and one raw end of broken timber, detailed and light."""
    group, STATE["depth"] = solid.GROUP, 1
    solid.group("sample")
    done = []
    for key in list(STATE["samples"]):
        STATE["made"].clear()
        if key[1] == "raw":
            real = random.getstate()
            random.seed(3)
            solid.broken("oak", (0, 0, 1.0), (0, 0, 3.0), .44, .44, .5, rough=.10)
            random.setstate(real)
            high = [STATE["made"][0]]
            bpy.data.objects.remove(STATE["made"][1])
            verts = [(-.22, -.22, 2), (.22, -.22, 2), (.22, .22, 2), (-.22, .22, 2)]
            s = solid.frame_of(Vector((0, 0, 1)), Vector((0, 0, 3)), (1, 0, 0))
            grid = high[0].data.vertices
            verts = [grid[i].co.copy() for i in (0, 6, 48, 42)]
            flat_z = sum(v.z for v in verts) / 4
            verts = [Vector((v.x, v.y, flat_z)) for v in verts]
            done.append(add("sample", key, "fresh", verts, [(0, 1, 2, 3)], high=high, closed=False))
            continue
        verts, faces = sample_shape(key[1], key[2])
        r = .24
        rough, detail = {"clod": (.25, 2), "rock": (.22, 3), "gold": (.12, 2)}[key[1]]
        seed = Vector((key[2] * 7.3, key[2] * 3.1, 11))
        import bmesh
        b = bmesh.new()
        bmesh.ops.create_icosphere(b, subdivisions=detail, radius=1)
        pts = [v.co * r * (1 + .5 * noise.noise(v.co * 1.3 + seed) + rough * noise.noise(v.co * 3 + seed)) + Vector((0, 0, 1.5)) for v in b.verts]
        tris = [tuple(v.index for v in f.verts) for f in b.faces]
        b.free()
        solid.finish(pts, tris, key[1], smooth=False)
        done.append(add("sample", key, key[1], [v * r * 1.15 + Vector((0, 0, 1.5)) for v in verts], faces, high=list(STATE["made"])))
    STATE["depth"] = 0
    solid.group(group)
    return done


def alive(o):
    """False for a piece that the building script has taken away (`drop`)."""
    try:
        return bool(o.name)
    except ReferenceError:
        return False


def seat_loose():
    """Give studs and small stones to the light piece of their group that they sit on."""
    from mathutils.bvhtree import BVHTree
    trees = {}
    for group, stage, high in STATE.get("loose", []):
        high = [o for o in high if alive(o)]
        if not high:
            continue
        if group not in trees or trees[group][0] != stage:
            trees[group] = stage, [(u, BVHTree.FromPolygons(u.verts, u.faces)) for u in UNITS.values() if u.stage == stage and u.key[0] == group and u.high and alive(u.obj)]
        found = trees[group][1]
        if not found:
            continue
        co = [v.co for o in high for v in o.data.vertices]
        c = sum(co, Vector()) / len(co)
        best = min(found, key=lambda q: q[1].find_nearest(c)[3])
        best[0].high += high
    STATE["loose"] = []


def one_mesh(objects, name):
    """Join detailed pieces into one object, much faster to bake than hundreds. Each piece keeps the
    number that gives it its own shade (`Nodes.each`), as an attribute of the points."""
    deps = bpy.context.evaluated_depsgraph_get()
    own = {i.object.original.name: i.random_id / 0xFFFFFFFF for i in deps.object_instances}
    bpy.ops.object.select_all(action="DESELECT")
    copies, mats = [], set()
    for o in objects:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(deps), depsgraph=deps)
        a = me.attributes.new("each", "FLOAT", "POINT")
        a.data.foreach_set("value", [own.get(o.name, .5)] * len(me.vertices))
        c = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(c)
        c.matrix_world = o.matrix_world
        c.select_set(True)
        copies.append(c)
        mats |= {m for m in me.materials if m}
    bpy.context.view_layer.objects.active = copies[0]
    if len(copies) > 1:
        bpy.ops.object.join()
    out = bpy.context.object
    out.data.uv_layers[0].name = "grain"
    for m in mats:
        N, L = m.node_tree.nodes, m.node_tree.links
        for n in list(N):
            if n.type == "UVMAP":
                n.uv_map = "grain"
            if n.type == "OBJECT_INFO":
                a = N.new("ShaderNodeAttribute")
                a.attribute_name = "each"
                for link in list(n.outputs[5].links):
                    L.new(a.outputs[2], link.to_socket)
    return out, mats
