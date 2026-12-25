"""Every piece of the Dwarf Tower and its building site, detailed and light (T361).

`load()` runs the solid of the approved views (art/concepts/dwarves/tower-dwarf: character/tower.py and
stages/site.py) and makes a light twin of each shape from the same numbers. A Piece belongs to a
group (wall, works, crane, stock) and to a chart, its place on the picture. Pieces of one chart have
the same faces: posts, planks and poles of one size share a few samples, and a wall under work uses
the place of the finished wall. Metres, front -Y, up +Z, ground 0.
"""
import math
import random
import sys
from pathlib import Path

from mathutils import Matrix, Vector, noise

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "content/art/building-standard.json").exists())
CONCEPT = ROOT / "art/concepts/dwarves/tower-dwarf"
SEG = 60             # sides of a round wall; 6 degrees each
SAMPLES = 3          # timbers of one size share this many places on the picture
CLAY = (.585, .605, .65)  # the relief of the clay is deeper than a normal picture can shade: measured on the approved front


class Piece:
    def __init__(self, chart, mat, verts, faces, high=(), flat=None, smooth=True):
        self.chart, self.mat, self.verts, self.faces = chart, mat, [Vector(v) for v in verts], [tuple(f) for f in faces]
        self.high, self.flat, self.smooth = list(high), flat, smooth
        self.group, self.part, self.matrix_world = "wall", "", Matrix()  # `move` of site.py sets the matrix

    def placed(self):
        return [self.matrix_world @ v for v in self.verts]


class Maker:
    """Wraps the shape functions: the outermost call gives one twin (or several)."""

    def __init__(self, T, site):
        self.T, self.site, self.depth, self.made, self.out, self.count = T, site, 0, [], [], {}
        real = T.mesh

        def mesh(*a, **k):
            o = real(*a, **k)
            self.made.append(o)
            return o
        T.mesh = mesh
        for name in ("wall", "band", "block", "windows", "revolve"):
            self.wrap(T.__dict__, name)
        for name in ("open_wall", "disc", "bar", "pole", "ring", "lashing", "heap"):
            self.wrap(site, name)
        self.wrap_fresh()

    def wrap(self, where, name):
        fn, twin = where[name], getattr(self, "twin_" + name)
        names = fn.__code__.co_varnames[:fn.__code__.co_argcount]
        defaults = dict(zip(names[len(names) - len(fn.__defaults__ or ()):], fn.__defaults__ or ()))

        def shape(*a, **k):
            if self.depth:
                return fn(*a, **k)
            self.depth, self.made = 1, []
            out = fn(*a, **k)
            self.depth = 0
            twin(**{**defaults, **dict(zip(names, a)), **k})
            return out
        where[name] = shape

    def wrap_fresh(self):
        """The clay under the rammer is a bare mesh inside `shutter`."""
        inner = self.T.mesh

        def mesh(name, verts, faces, mat, *a, **k):
            o = inner(name, verts, faces, mat, *a, **k)
            if not self.depth and name == "fresh":
                pick = [i * 9 + j for i in range(0, 25, 6) for j in (0, 4, 8)]
                self.add(self.sample("fresh"), mat, [verts[i] for i in pick], [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(4) for j in range(2)], [o], away=lambda c: Vector((0, 0, 1)))
            return o
        self.T.mesh = mesh

    def sample(self, *key, n=SAMPLES):
        i = self.count[key] = self.count.get(key, -1) + 1
        return (*key, i % n)

    def add(self, chart, mat, verts, faces, high=None, flat=None, smooth=True, away=None):
        """`away(centre of a face)`: where an open piece must look; a closed one finds it alone."""
        p = Piece(chart, mat, verts, outward(verts, faces, away), self.made if high is None else high, flat, smooth)
        p.part = self.T.PART
        self.out.append(p)
        return p

    # ------------------------------------------------------------ the tower
    def skin(self, chart, mat, line, seg=SEG, wobble=0.0, flat=True):
        """Revolve a few (radius, z); the drawing is the wall rolled out, in metres."""
        verts, uv = [], []
        run, last = 0.0, None
        k = .5 * (1 + 1 / math.cos(math.pi / seg))
        for r, z in line:
            run += 0 if last is None else math.dist(last, (r, z))
            last = (r, z)
            for i in range(seg + 1):
                a = 2 * math.pi * i / seg - math.pi
                verts.append(self.T.around(a, r * k + (wave(self.T.around(a, r, z)) if wobble and i % seg else 0), z))
                uv.append((a * line[0][0], run))
        n = seg + 1
        faces = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(line) - 1) for i in range(seg)]
        return self.add(chart, mat, verts, faces, flat=uv if flat else None, away=radial)

    def twin_wall(self, name, z0, z1, r0, r1, streak_top):
        rows = {"foot": (-.15, .45, .95, 1.30, 1.54), "middle": (2.0, 2.7, 3.25, 3.8, 4.37, 5.0, 5.5, 5.84),
                "upper": (6.2, 6.8, 7.4, 8.0, 8.6, 9.1, 9.45, 9.64)}[name]
        self.skin(name, "clay", [(r0 + (r1 - r0) * (z - z0) / (z1 - z0), z) for z in rows], wobble=1)

    def twin_band(self, z0, z1, r):
        hoop, rivets = self.made[0], self.made[1:]
        self.made = [hoop]
        name = self.T.PART
        b = .018
        self.skin(name, "paint", [(r - .10, z0), (r - b, z0), (r, z0 + b), (r, z1 - b), (r - b, z1), (r - .10, z1)], 48)
        for i, o in enumerate(rivets):
            a, mid, c = 2 * math.pi * (i + .5) / len(rivets), (z0 + z1) / 2, 8
            ring = [self.T.around(a + w * math.cos(q) / r, r + up, mid + w * math.sin(q)) for w, up in ((.050, .031), (.070, 0)) for q in (2 * math.pi * k / c for k in range(c))]
            faces = [(0, 1 + k, 1 + (k + 1) % c) for k in range(c)] + [(1 + k, 1 + c + k, 1 + c + (k + 1) % c, 1 + (k + 1) % c) for k in range(c)]
            self.add(("rivet", i % 4), "iron", [self.T.around(a, r + .042, mid), *ring], faces, [o], away=radial)

    def twin_block(self, a, centre, size, lean, mat, rough, twist, tone, top_narrow, bow):
        """A hewn post or its pale block: a box with its two outer edges cut off."""
        w, d, h = size
        ca, sa, cl, sl = math.cos(a), math.sin(a), math.cos(lean), math.sin(lean)
        cut = .030
        inset = .022 if mat == "cap" else .012
        plan = [(-.5, .5), (.5, .5), (.5, -.5 + cut / d), (.5 - cut / w, -.5), (-.5 + cut / w, -.5), (-.5, -.5 + cut / d)]
        verts, rows = [], ((0, 1, 0), (1, 1, -inset), (1, 1 - 2 * inset / w, 0))
        for k, shrink, down in rows:
            narrow = 1 + (top_narrow - 1) * (.5 - k)
            for px, py in plan:
                x, y, z = px * (w - .012) * narrow * shrink, py * (d - .012) * (shrink if k else 1), (k - .5) * h + down
                tx, ty = x * math.cos(twist) - y * math.sin(twist), x * math.sin(twist) + y * math.cos(twist)
                ly, lz = ty * cl - z * sl, ty * sl + z * cl
                verts.append(Vector((tx * ca - ly * sa, tx * sa + ly * ca, lz)) + centre)
        faces = [(j * 6 + i, j * 6 + (i + 1) % 6, j * 6 + 6 + (i + 1) % 6, j * 6 + 6 + i) for j in range(2) for i in range(6)] + [(12, 13, 14, 15, 16, 17), (5, 4, 3, 2, 1, 0)]
        self.add(self.sample(self.T.PART, mat, n=12), mat, verts, faces)

    def twin_windows(self, z0, z1, radius, w):
        h, mid, n, made = z1 - z0, (z0 + z1) / 2, 14, self.made
        T = self.T
        for q in range(T.WINDOWS):
            a, verts = 2 * math.pi * q / T.WINDOWS, []
            for s, bump in ((0, -.02), (.22, .098), (.62, .100), (1, .040)):
                for i in range(n):
                    (x0, y0), (x1, y1) = T.almond(i / n, w, h), T.almond(i / n, w * .42, h * .62)
                    x, y = x0 + (x1 - x0) * s, y0 + (y1 - y0) * s
                    verts.append(T.around(a + x / radius(mid + y), radius(mid + y) + bump, mid + y))
            faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)]
            self.add((T.PART, q % 4), "copper", verts, faces + [tuple(3 * n + i for i in range(n))], made[2 * q:2 * q + 2], away=radial)

    def twin_revolve(self, name, profile, mat, wobble, **values):
        T = self.T
        if name == "joint":
            self.skin("joint", mat, [(1.64, 9.58), (1.64, 9.70)], 30)
            return
        low, n, seg = math.asin(-.13 / T.R), 8, 48
        k = .5 * (1 + 1 / math.cos(math.pi / seg))
        line = [(T.R * math.cos(t), T.C + T.R * math.sin(t)) for t in (low + (math.pi / 2 - low) * i / n for i in range(n))]
        verts, flat = [Vector((0, 0, T.C + T.R))], [(0, 0)]
        for (r, z), far in [((r, z), T.R * (math.pi / 2 - low) * (1 - i / n)) for i, (r, z) in enumerate(line)] + [((T.R - .10, 9.66), T.R * (math.pi / 2 - low) + .10)]:
            for i in range(seg):
                a = 2 * math.pi * i / seg
                verts.append(T.around(a, r * k, z))
                flat.append((far * math.sin(a), -far * math.cos(a)))
        row = lambda j, i: 1 + j * seg + i % seg
        faces = [(0, row(n - 1, i), row(n - 1, i + 1)) for i in range(seg)]
        faces += [(row(j, i), row(j, i + 1), row(j + 1, i + 1), row(j + 1, i)) for j in range(n - 1) for i in range(seg)]
        faces += [(row(n, i), row(n, i + 1), row(0, i + 1), row(0, i)) for i in range(seg)]
        self.add("dome", mat, verts, faces, flat=flat, away=lambda c: c - Vector((0, 0, T.C)))

    # ------------------------------------------------------------ the wall under work
    def twin_open_wall(self, name, radius, z0):
        """The finished wall cut at top_at(): same points, same place on the picture up to where rain never came."""
        T, s = self.T, self.site
        stage, thick, high = s["STAGE"], s["THICK"], self.made
        whole, r0 = ("foot", 2.10) if stage == 1 else ("middle", 2.055)
        share = (-.15, .06) if stage == 1 else (2.0, 2.7, 3.25, 3.8, 4.37)
        slope = math.hypot(1, radius(1) - radius(0))  # the drawing is measured along the wall
        k, turns = .5 * (1 + 1 / math.cos(math.pi / SEG)), []
        for i in range(SEG + 1):
            a = 2 * math.pi * i / SEG - math.pi
            if i % (SEG // 4) == 0 and 0 < i < SEG:  # the layers step here: two columns, one for each height
                turns.append((a - .008, a - .02))
            turns.append((a, a + .02 if i < SEG else a - .02))
        rows = {"low": [], "raw": [], "top": [], "in": []}
        for a, look in turns:
            top = s["top_at"](math.degrees(look)) + .035 * noise.noise(T.around(a, 3.0, 7)) + .02 * noise.noise(T.around(a, 14.0, 3))
            out = lambda z: (T.around(a, radius(z) * k + (wave(T.around(a, radius(z), z)) if abs(abs(a) - math.pi) > .001 else 0), z), (a * r0, (z - z0) * slope))
            rows["low"].append([out(z) for z in share])
            rows["raw"].append([out(z) for z in ((share[-1], .45, top - .012) if stage == 1 else (share[-1], top - .012))])
            edge, r1 = rows["raw"][-1][-1][0], radius(top)
            ring = [edge]
            for f in (.5, 1):
                r = r1 - .02 - (thick - .02) * f
                v = T.around(a, r, top)
                v.z += .05 * noise.noise(v * 4.5) + .03 * noise.noise(v * 12)
                ring.append(v)
            rows["top"].append([(v, (v.x, v.y)) for v in ring])
            down = (top, .45, 0) if stage == 1 else (top, 4.3, 2.2, 0)
            rows["in"].append([(ring[-1] if j == 0 else T.around(a, (radius(max(z, z0)) - thick) * k, z), (a * 1.5, z)) for j, z in enumerate(down)])
        steps = [i for i in range(len(turns) - 1) if turns[i + 1][0] - turns[i][0] < .01]
        for n, i in enumerate(steps):  # the upright end of a layer: its drawing is the wall from the side
            (v0, v1), m = (rows["top"][i], rows["top"][i + 1]), 3
            verts = [q[0] for q in (*v0, *v1)]
            p = Piece(f"{whole}-step-{n}", "clay", verts, [(j, m + j, m + j + 1, j + 1) for j in range(m - 1)], high,
                      [(math.hypot(v.x, v.y), v.z) for v in verts])
            p.part = "open"
            self.out.append(p)
        # Every drawing stays in one piece, so the top is one for each height of the layers.
        cuts = [0, *(i + 1 for i in steps), len(turns)]
        sheets = [(whole if k == "low" else f"{whole}-{k}", rows[k]) for k in ("low", "raw", "in")]
        sheets += [(f"{whole}-top-{n}", rows["top"][i:j]) for n, (i, j) in enumerate(zip(cuts, cuts[1:]))]
        for chart, cols in sheets:
            m = len(cols[0])
            verts, flat = [c[0] for col in cols for c in col], [c[1] for col in cols for c in col]
            faces = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(len(cols) - 1) for j in range(m - 1)]
            p = Piece(chart, "clay", verts, faces, high, flat)
            p.part = "open"
            self.out.append(p)

    # ------------------------------------------------------------ the site
    def twin_disc(self, mat, z, r, rough):
        n = 20
        verts = [self.T.around(2 * math.pi * i / n, r * 1.02, z) for i in range(n)]
        self.add("floor", mat, verts, [tuple(range(n))], flat=[(v.x, v.y) for v in verts], away=lambda c: Vector((0, 0, 1)))

    def twin_bar(self, mat, a, b, w, t, across, rough, tone):
        a, b = Vector(a), Vector(b)
        d = (b - a).normalized()
        s = Vector(across) - d * Vector(across).dot(d)
        s.normalize()
        u = d.cross(s)
        verts = [p + s * x * w / 2 + u * y * t / 2 for p in (a, b) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        faces = [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(3, 2, 1, 0), (4, 5, 6, 7)]
        self.add(self.sample("bar", mat, *size(w, t, (b - a).length)), mat, verts, faces, smooth=False)

    def tube(self, chart, mat, rows, seg, caps=(True, True)):
        """Rows of (centre, radius) along one direction."""
        d = (rows[-1][0] - rows[0][0]).normalized()
        s = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized()
        u, k = d.cross(s), .5 * (1 + 1 / math.cos(math.pi / seg))
        verts = [c + (s * math.cos(2 * math.pi * i / seg) + u * math.sin(2 * math.pi * i / seg)) * r * k for c, r in rows for i in range(seg)]
        m = len(rows)
        faces = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(m - 1) for i in range(seg)]
        faces += [tuple(range(seg))] * caps[0] + [tuple((m - 1) * seg + i for i in range(seg))] * caps[1]
        middle = (rows[0][0] + rows[-1][0]) / 2
        self.add(chart, mat, verts, faces, away=None if all(caps) else lambda c: (c - middle) - d * (c - middle).dot(d))

    def twin_pole(self, mat, a, b, r, segs, r2):
        a, b = Vector(a), Vector(b)
        seg = 7 if r > .08 else 6 if r > .055 else 5 if r > .04 else 4
        rope = mat == "rope"  # a rope hangs in the air: no ends
        self.tube(self.sample("pole", mat, seg, *size(r, r, (b - a).length)), mat, [(a, r), (b, r2 or r)], seg, (not rope,) * 2)

    def twin_ring(self, at, axis, r, thick, mat, n, m):
        at, axis = Vector(at), Vector(axis)
        if thick > .03:  # a pulley: one full wheel, the pin hides its middle
            self.tube(self.sample("pulley", n=1), mat, [(at - axis * thick, r + thick * .7), (at + axis * thick, r + thick * .7)], 10)
        else:
            self.tube(self.sample("hoop", mat, round(r, 1), n=1), mat, [(at - axis * thick, r + thick), (at + axis * thick, r + thick)], 12, (False, False))

    def twin_lashing(self, at, axis, r):
        at, axis = Vector(at), Vector(axis).normalized()
        self.tube(self.sample("lashing"), "rope", [(at - axis * .072, r * .82), (at, r + .024), (at + axis * .072, r * .82)], 6, (False, False))

    def twin_heap(self, at, radius, height, mat):
        o, n = self.made[0], 90
        big = radius > .6
        step, rings = (6, (0, 6, 12, 18, 24)) if big else (10, (0, 12, 24))
        co = [v.co.copy() for v in o.data.vertices]
        index = lambda i, k: 0 if i == 0 else 1 + (i - 1) * n + k % n
        seg, verts = n // step, [co[0]]
        for i in rings[1:]:
            verts += [co[index(i, k * step)] for k in range(seg)]
        faces = [(0, 1 + k, 1 + (k + 1) % seg) for k in range(seg)]
        faces += [(1 + i * seg + k, 1 + (i + 1) * seg + k, 1 + (i + 1) * seg + (k + 1) % seg, 1 + i * seg + (k + 1) % seg) for i in range(len(rings) - 2) for k in range(seg)]
        self.add("heap" if big else self.sample("small heap", n=1), mat, verts, faces, flat=[(v.x - at[0], v.y - at[1]) for v in verts], away=lambda c: Vector((0, 0, 1)))


def radial(c):
    return Vector((c.x, c.y, 0))


def wave(v):
    """The unevenness of a hand-made wall, as revolve() in tower.py."""
    return .028 * (noise.noise(v * .9) + .45 * noise.noise(v * 2.7))


def size(w, t, length):
    return round(w / .04), round(t / .04), max(1, round(math.log2(max(length, .3) / .3) * 1.5))


def outward(verts, faces, away):
    """The same faces in the same order, wound to look away from the piece."""
    if away:
        def turn(f):
            p = [Vector(verts[i]) for i in f]
            c, n = sum(p, Vector()) / len(p), Vector()
            for q, w in zip(p, p[1:] + p[:1]):
                n += (q - c).cross(w - c)
            return n.dot(away(c))
        # Faces of one skin turn together; the narrow edges of a frame may look aside.
        flip = sum(turn(f) for f in faces) < 0
        return [(f[0], *reversed(f[1:])) if flip else tuple(f) for f in faces]
    import bmesh
    b = bmesh.new()
    vs = [b.verts.new(v) for v in verts]
    fs = [b.faces.new([vs[i] for i in f]) for f in faces]
    b.verts.index_update()
    b.normal_update()
    bmesh.ops.recalc_face_normals(b, faces=fs)
    out = [tuple(v.index for v in f.verts) for f in fs]
    b.free()
    # Start at the same corner, so that pieces of one chart agree.
    return [f[f.index(o[0]):] + f[:f.index(o[0])] for f, o in zip(out, faces)]


def concept(stage=3, smiths=()):
    """The names of stages/site.py (and of tower.py as T) without its pictures. Empties the scene."""
    sys.path.insert(0, str(CONCEPT / "character"))
    argv = sys.argv
    sys.argv = ["site.py", "--", str(stage), "none", "none", "1", *smiths]
    code = (CONCEPT / "stages/site.py").read_text().rstrip()
    assert code.endswith("\nmain()")
    site = {"__name__": "site", "__file__": str(CONCEPT / "stages/site.py")}
    exec(compile(code[:-len("main()")], "site.py", "exec"), site)
    sys.argv = argv
    return site


def load():
    """{3: finished, 1: foundation, 2: half built} as lists of pieces, and the materials."""
    site = concept()
    T = site["T"]
    clay = T.M["clay"].node_tree
    bsdf = next(n for n in clay.nodes if n.type == "BSDF_PRINCIPLED")
    tint = clay.nodes.new("ShaderNodeMixRGB")
    tint.blend_type, tint.inputs[0].default_value, tint.inputs[2].default_value = "MULTIPLY", 1, (*CLAY, 1)
    clay.links.new(bsdf.inputs["Base Color"].links[0].from_socket, tint.inputs[1])
    clay.links.new(tint.outputs[0], bsdf.inputs["Base Color"])
    # A black metal gives back no light at all: the slot of a window stays black without a second material.
    next(n for n in T.M["black"].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Metallic"].default_value = 1
    m = Maker(T, site)
    random.seed(340)  # the seed of tower.py: the pieces of the approved tower
    T.finished()
    tower, stages = m.out, {}
    stages[3] = tower
    for stage in (1, 2):
        site["STAGE"], m.out, m.count = stage, [], dict(m.count)
        random.seed(354)
        T.PART = "wall"
        site["open_wall"]("open", *(site["FOOT"] if stage == 1 else site["MIDDLE"]))
        site["disc"]("earth", .03, 1.62, .05)
        T.PART = "works"
        for d in site["FORMS"]:
            site["shutter"](d, (site["FOOT"] if stage == 1 else site["MIDDLE"])[0])
        if stage == 2:
            site["scaffold"]()
        site["crane"]()
        waits = {}
        for p in tower:
            here = p.part in site["HAVE"][stage]
            band = p.part == ("lower-band" if stage == 1 else "upper-band")
            laid = stage == 2 and p.part in ("dome", "upper-windows")
            if here or band or laid and not (p.part == "upper-windows" and len(waits.get(p.part, [])) == 4):
                q = Piece(p.chart, p.mat, p.verts, p.faces, p.high, p.flat, p.smooth)
                q.part, q.group = p.part, "wall" if here else "stock"
                m.out.append(q)
                if not here:
                    waits.setdefault(p.part, []).append(q)
        site["stock"](waits)
        for p in m.out:
            if p.part in ("works", "crane", "stock"):
                p.group = p.part
        stages[stage] = m.out
    return stages, T.M

