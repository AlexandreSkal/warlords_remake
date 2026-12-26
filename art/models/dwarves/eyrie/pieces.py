"""Every piece of the Dwarf Eyrie at one of its three levels, detailed and light (T451).

`load(level)` takes the solids of the approved views (art/concepts/dwarves/eyrie/character/eyrie.py, kept in PARTS by
solid.sh) and makes a light twin of every shape; level 1 also gives its two building stages, whose timber, crane and stock
are made by art/concepts/dwarves/eyrie/stages/stages.py and get their twins from the Armory and the Tower.
A Piece has a group (wall, works, crane, stock) and a chart, its place on the picture. Rocks are one mesh made light by
joining points, drawn in flat sheets as the crag of the Foundry. Straw and most roots are only on the picture.
Nothing is cut: the foundation is the whole crag, and levels 2 and 3 share theirs. Metres, front -Y, up +Z, ground 0.
"""
import importlib.util
import json
import math
import os
import random
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

HERE = Path(__file__).resolve().parent
PARTS = Path(os.environ.get("EYRIE_PARTS", Path.home() / ".cache/warlords-eyrie"))


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


foundry = module("foundry_pieces", HERE.parent / "foundry/pieces.py")
armory, corners, look_out, alive = foundry.armory, foundry.corners, foundry.look_out, foundry.alive
Piece, ROOT, UPWARD = armory.Piece, armory.ROOT, armory.UPWARD
lumps, flat_sheets, drawing = (getattr(foundry.Maker, n) for n in ("lumps", "flat_sheets", "drawing"))
CONCEPT = ROOT / "art/concepts/dwarves/eyrie"
TEAM = ("paint",)  # the stripe round the stones, blue as approved: the game dyes it
SHEETS = HERE / "rocks.json"  # the light rocks. Keep it: made again they come out a hair different
ROCKS = {"crag-1": 5400, "crag": 3600, "teeth": 3000, "point": 700, "hood": 2300, "ledge": 700}  # triangles
TINTS = {}  # colour of a material on the light model, where a picture cannot shade the relief
UP = Vector((0, 0, 1))
STONES = ((1.35, 0), (1.75, 1), (1.45, 0), (1.55, 0))  # height, square; standing_stones() of eyrie.py


def points(o):
    co = np.empty(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get("co", co)
    return co.reshape(-1, 3).astype(float)


def turned_out(o):
    """A shape wound inwards bakes an upside down relief."""
    me = o.data
    me.calc_loop_triangles()
    t = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", t)
    p = points(o)
    p = (p - p.mean(0))[t.reshape(-1, 3)]
    if (np.cross(p[:, 0], p[:, 1]) * p[:, 2]).sum() < 0:
        me.flip_normals()
        print("turned", o.name)


# ---------------------------------------------------------------- the building
class Twins:
    def __init__(self, level):
        self.level, self.out = level, []

    def add(self, chart, mat, verts, faces, high, flat=None, away=None, part="body"):
        p = Piece(chart, mat, verts, armory.tower_pieces.outward([Vector(v) for v in verts], faces, away), high, flat)
        p.part = part
        self.out.append(p)
        return p

    def rock(self, o, high):
        """Flat sheets from rocks.json; made there from the solid when it is missing."""
        name = "crag-1" if o.name == "crag" and self.level == 1 else o.name
        kept = json.loads(SHEETS.read_text()) if SHEETS.exists() else {}
        if name not in kept:
            kept[name] = self.light_rock(o, ROCKS[name])
            SHEETS.write_text(json.dumps(kept, separators=(",", ":")))
        verts, sheets = [Vector(v) for v in kept[name]["verts"]], kept[name]["sheets"]
        way = [Vector() for _ in verts]
        for a, b, c in (f for s in sheets for f in s):
            n = (verts[b] - verts[a]).cross(verts[c] - verts[a])
            for i in (a, b, c):
                way[i] += n
        for n, sheet in enumerate(sheets):
            used = sorted({i for f in sheet for i in f})
            at = {v: i for i, v in enumerate(used)}
            co, faces = [verts[i].copy() for i in used], [tuple(at[i] for i in f) for f in sheet]
            p = Piece((name, n), "rock", co, faces, high, drawing(co, faces))
            p.part, p.lift = "body", [way[i].normalized() * .15 for i in used]  # only for the bake: rays start over the crests
            self.out.append(p)

    @staticmethod
    def light_rock(o, count):
        b = bmesh.new()
        b.from_mesh(o.data)
        for v in b.verts:
            v.co.z = max(v.co.z, 0)
        size = {}
        for s in lumps(b):  # crumbs, and hollows shut in the rock, which look inwards
            volume = sum(f.verts[0].co.dot(f.verts[1].co.cross(f.verts[2].co)) for f in s)
            if volume < 0 or len(s) < .01 * len(b.faces):
                size[len(size)] = s
        bmesh.ops.delete(b, geom=[f for s in size.values() for f in s], context="FACES")
        for _ in range(7):  # the cracks go to the picture
            bmesh.ops.smooth_vert(b, verts=[v for v in b.verts if not v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        me = bpy.data.meshes.new("light")
        full = sum(len(f.verts) - 2 for f in b.faces)
        b.to_mesh(me)
        b.free()
        q = bpy.data.objects.new("light", me)
        bpy.context.scene.collection.objects.link(q)
        k = q.modifiers.new("fewer", "DECIMATE")
        k.ratio = count / full
        light = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(q)
        b = bmesh.new()
        b.from_mesh(light)
        b.normal_update()
        co = points(o)
        tree = KDTree(len(co))
        for i, v in enumerate(co):
            tree.insert(v, i)
        tree.balance()
        for v, far in [(v, sum((c - v.co).dot(v.normal) for c, *_ in tree.find_n(v.co, 25)) / 25) for v in b.verts]:
            v.co += v.normal * max(-.12, min(.12, far))  # smoothing drew it in: back to the middle of the relief
        for v in b.verts:
            v.co.z = 0 if v.is_boundary and v.co.z < .2 else max(v.co.z, 0)
        bmesh.ops.triangulate(b, faces=b.faces)
        b.normal_update()
        for v in [v for v in b.verts if not v.link_faces]:
            b.verts.remove(v)
        b.verts.index_update()
        b.faces.index_update()
        out = {"verts": [[round(q, 4) for q in v.co] for v in b.verts], "sheets": [[[v.index for v in f.verts] for f in s] for s in flat_sheets(b)]}
        b.free()
        print("ROCK", o.name, sum(map(len, out["sheets"])), "triangles in", len(out["sheets"]), "sheets", flush=True)
        return out

    def wrapped(self, chart, mat, o, dirs, faces, k):
        """Points where rays from the middle of a closed shape leave it."""
        co = points(o)
        mid = Vector((co.min(0) + co.max(0)) / 2)
        tree = BVHTree.FromPolygons([Vector(v) for v in co], [tuple(p.vertices) for p in o.data.polygons])
        far = float(np.linalg.norm(co.max(0) - co.min(0)))
        verts, way = [], co - np.array(mid)
        way /= np.maximum(np.linalg.norm(way, axis=1), 1e-6)[:, None]
        for d in dirs:
            hit = tree.ray_cast(mid + d.normalized() * far, -d)[0]
            if hit is None or (hit - mid).dot(d) < 0:  # stones are open below: the nearest point of the edge
                hit = Vector(co[(way @ np.array(d.normalized())).argmax()])
            v = mid + (hit - mid) * k
            v.z = max(v.z, 0) if mat != "shell" else v.z
            verts.append(v)
        return self.add(chart, mat, verts, faces, [o], away=lambda c: c - mid)

    def ball(self, chart, o, level, k):
        b = bmesh.new()
        bmesh.ops.create_icosphere(b, subdivisions=level, radius=1)
        b.verts.index_update()
        dirs, faces = [v.co.copy() for v in b.verts], [tuple(v.index for v in f.verts) for f in b.faces]
        b.free()
        return self.wrapped(chart, "rock", o, dirs, faces, k)

    def egg(self, o):
        n, rows = 16, 7
        dirs = [UP] + [Vector((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t))) for t in (math.pi * j / rows for j in range(1, rows)) for a in (math.tau * i / n for i in range(n))] + [-UP]
        at = lambda j, i: 1 + j * n + i % n  # noqa: E731
        faces = [(0, at(0, i), at(0, i + 1)) for i in range(n)] + [(at(j, i), at(j + 1, i), at(j + 1, i + 1), at(j, i + 1)) for j in range(rows - 2) for i in range(n)]
        faces += [(len(dirs) - 1, at(rows - 2, i + 1), at(rows - 2, i)) for i in range(n)]
        self.wrapped((o.name,), "shell", o, dirs, faces, 1.025).open = range(n * (rows - 1))  # seen between its neighbours

    def nest(self, name, get):
        """The ring under the straw is a grid of 220 x 900; its light twin lies in the middle of the straw. Its seam is below."""
        ring, count, n = points(get(name + "-ring")).reshape(220, 900, 3), 80, 16
        mid = ring[:-1].mean(0)
        k = 1 + .035 + .5 * (1 / math.cos(math.pi / n) - 1)
        rows, cols = [(164 + round(219 * j / n)) % 219 for j in range(n + 1)], [round(900 * i / count) for i in range(count + 1)]
        smooth = lambda j, i: ring[j, np.arange(i - 7, i + 8) % 900].mean(0)  # noqa: E731
        verts, flat, run = [], [], 0
        for r, j in enumerate(rows):
            for i in cols:
                verts.append(Vector(mid[i % 900] + (smooth(j, i % 900) - mid[i % 900]) * k))
            run += np.linalg.norm(ring[j, 0] - ring[rows[r - 1], 0]) if r else 0
            flat += [(i / 900 * math.tau * (2.3 if name == "nest" else 1.9), run) for i in cols]
        m = count + 1
        faces = [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(n) for i in range(count)]
        axis = Vector(mid.mean(0))

        def away(c):
            d = Vector((c.x - axis.x, c.y - axis.y, 0)).normalized()
            return c - (axis + d * float(np.linalg.norm(mid[0][:2] - mid.mean(0)[:2])))
        self.add(name, "straw", verts, faces, [get(name + "-straw"), get(name + "-ring")], flat, away)
        low, seg = points(get(name + "-bottom")).reshape(40, 160, 3), 16
        verts = [Vector(low[0].mean(0))] + [Vector(low[j, i * 10]) for j in (18, 39) for i in range(seg)]
        faces = [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)] + [(1 + i, 1 + seg + i, 1 + seg + (i + 1) % seg, 1 + (i + 1) % seg) for i in range(seg)]
        self.add(name + "-bottom", "straw", verts, faces, [get(name + "-bottom")], [(v.x, v.y) for v in verts], UPWARD)
        self.out[-1].scale, self.out[-1].open = .6, range(len(faces))

    def stone(self, i, o):
        """A grid of 300 x 420: the stripe has rows of its own, for the material the game dyes."""
        high, square = STONES[i]
        grid = points(o).reshape(300, 420, 3)
        half = .112 / high + .016
        z = [0, .22, .60 - half, .60 + half] + ([.70, .86, .985] if square else [.80, .91, .985])
        rows = [min(299, round(299 * (q if not square else q / .70 * .78 if q <= .70 else .78 + (q - .70) / .30 * .22))) for q in z]
        cols = sorted(round(420 * (45 + 90 * q + d) / 360) % 420 for q in range(4) for d in (-7, 7, 45)) if square else [30 * k for k in range(14)]
        n, k = len(cols), .5 * (1 + 1 / math.cos(math.pi / len(cols))) if not square else 1.0
        axis = grid[150].mean(0)

        def at(j, c):
            q = grid[np.clip(np.arange(j - 6, j + 7, 3), 0, 299)][:, np.arange(c - 8, c + 9, 4) % 420].mean((0, 1)) if 0 < j < 290 else grid[j, c].copy()
            q[:2] = axis[:2] + (q[:2] - axis[:2]) * k
            return Vector(q)
        line = [[at(j, c) for c in cols + cols[:1]] for j in rows]
        around = np.cumsum([0] + [(a - b).length for a, b in zip(line[1], line[1][1:])])
        up = np.cumsum([0] + [(a[0] - b[0]).length for a, b in zip(line, line[1:])])
        away = lambda c: Vector((c.x - axis[0], c.y - axis[1], .2))  # noqa: E731
        for name, a, b, mat in (("low", 0, 2, "rock"), ("stripe", 2, 3, "paint"), ("top", 3, 6, "rock")):
            verts, flat = [v.copy() for r in line[a:b + 1] for v in r], [(float(x), float(y)) for y in up[a:b + 1] for x in around]
            faces = [(j * (n + 1) + q, j * (n + 1) + q + 1, (j + 1) * (n + 1) + q + 1, (j + 1) * (n + 1) + q) for j in range(b - a) for q in range(n)]
            self.add(("stone", i, name), mat, verts, faces, [o], flat, away)
        tip = Vector(grid[299].mean(0))
        verts = [tip] + [v.copy() for v in line[6][:-1]]
        self.add(("stone", i, "tip"), "rock", verts, [(0, 1 + q, 1 + (q + 1) % n) for q in range(n)], [o], [(v.x, v.y) for v in verts], UPWARD)

    def roots(self, o, one_of):
        """All are on the picture of the rock; some of the thick ones also stand out from it."""
        co, strands = points(o).reshape(-1, 22, 6, 3), []
        colour = np.empty(len(o.data.vertices) * 4, np.float32)
        o.data.color_attributes["col"].data.foreach_get("color", colour)
        colour = colour.reshape(-1, 22 * 6, 4)
        for n, line in enumerate(co[::3][::one_of]):
            mid = line.mean(1)
            rows, verts = (0, 6, 13, 21), []
            for r in rows:
                verts += [Vector(mid[r] + (line[r, q] - mid[r]) * 1.9) for q in (0, 2, 4)]
            faces = [(j * 3 + i, j * 3 + (i + 1) % 3, (j + 1) * 3 + (i + 1) % 3, (j + 1) * 3 + i) for j in range(3) for i in range(3)]
            middle = [Vector(mid[r]) for r in rows]
            if n < 12:  # each sample is baked from its own strand alone
                me = bpy.data.meshes.new(f"strand-{n}")
                me.from_pydata([tuple(v) for v in line.reshape(-1, 3)], [], [(j * 6 + i, j * 6 + (i + 1) % 6, j * 6 + 6 + (i + 1) % 6, j * 6 + 6 + i) for j in range(21) for i in range(6)])
                me.materials.append(o.data.materials[0])
                me.color_attributes.new("col", "FLOAT_COLOR", "POINT").data.foreach_set("color", colour[n * one_of * 3].ravel())
                alone = bpy.data.objects.new(f"strand-{n}", me)
                alone["part"] = "body"
                bpy.context.scene.collection.objects.link(alone)
                strands.append(alone)
            self.add(("root", n % 12), "root", verts, faces, [strands[n % 12]], away=lambda c, middle=middle: c - min(((middle[j] + middle[j + 1]) / 2 for j in range(3)), key=lambda q: (q - c).length))

    def build(self, objects):
        get = {o.name: o for o in objects}.__getitem__
        names = [o.name for o in objects]
        for n in ("crag", "teeth", "point", "hood", "ledge"):
            if n in names:
                self.rock(get(n), [get(n), get("roots")] if n in ("crag", "teeth", "point") else [get(n)])
        chips = 0
        for o in objects:
            if o.name.startswith("block"):
                if len(o.data.vertices) > 2000:
                    self.ball((o.name, "boulder"), o, 3, 1.02)
                else:
                    self.ball(("chip", chips % 9), o, 1, 1.12)
                    chips += 1
        for i in range(4):
            self.stone(i, get(f"stone-{i + 1}"))
        self.roots(get("roots"), 4 if self.level == 1 else 3)
        for n in ("nest", "nest-2"):
            if n + "-ring" in names:
                self.nest(n, get)
        for o in objects:
            if "-egg-" in o.name:
                self.egg(o)
        return self.out

    # ------------------------------------------------------------ what waits or is under work
    def cushion(self, get):
        body, rows, count = points(get("cushion-body")).reshape(80, 300, 3), (10, 22, 36, 50, 64, 79), 24
        mid = Vector(body[40].mean(0))
        k = 1.045
        at = lambda j, i: mid + (Vector(body[j, i]) - mid) * k  # noqa: E731
        verts = [at(0, 0)] + [at(j, round(300 * i / count) % 300) for j in rows for i in range(count)]
        run = [sum(float(np.linalg.norm(body[a, 0] - body[a - 1, 0])) for a in range(1, j + 1)) for j in rows]
        flat = [(0, 0)] + [(r * math.sin(math.tau * i / count), -r * math.cos(math.tau * i / count)) for r in run for i in range(count)]
        w = lambda j, i: 1 + j * count + i % count  # noqa: E731
        faces = [(0, w(0, i + 1), w(0, i)) for i in range(count)] + [(w(j, i), w(j, i + 1), w(j + 1, i + 1), w(j + 1, i)) for j in range(len(rows) - 1) for i in range(count)]
        self.add("cushion", "straw", verts, faces, [get("cushion-straw"), get("cushion-body")], flat, lambda c: c - mid + UP * .3)

    def patterns(self, get):
        """The light twin of what copy() of stages.py repeats: {name of its data: piece}."""
        twins, n = Twins(1), 9
        lines = [(.17 + .62 * abs(h - .48) ** 1.7 + .10 * h + (.035 if h == .48 else .012), h * 1.24) for h in (0, .22, .48, .76, 1.0)]
        verts = [Vector((r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n), z)) for r, z in lines for i in range(n)]
        faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(4) for i in range(n)]
        twins.add("sheaf", "straw", verts, faces, [get("sheaf-straw"), get("sheaf-tie")], away=lambda c: Vector((c.x, c.y, 0)))
        twins.add("sheaf top", "straw", [Vector((0, 0, 1.2))] + [v.copy() for v in verts[-n:]], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], [get("sheaf-straw")], away=UPWARD)
        out = {get("sheaf-straw").data.name: twins.out[:]}
        verts = [Vector((x, y, z)) for z in (0, .19) for x, y in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))]
        first = len(twins.out)
        twins.add("litter", "straw", verts[4:], [(0, 1, 2, 3)], [get("litter")], [(v.x, v.y) for v in verts[4:]], UPWARD)
        out[get("litter").data.name] = twins.out[first:]
        for i in range(7):
            o = get(f"slab-{i}")
            out[o.data.name] = [twins.ball((o.name,), o, 2, 1.04)]
        return out


# ---------------------------------------------------------------- the site
class Maker(armory.Maker):
    """Twins of the timber, ropes and crane that stages.py makes."""

    def __init__(self, ST):
        super().__init__(vars(ST.A))
        ST.bar, ST.pole = self.S.bar, self.S.pole


def concept(stage=3, media="", level=1):
    """stages.py of the approved views as a module, without its pictures. Empties the scene."""
    argv = sys.argv
    sys.argv = ["stages.py", "--", str(stage) if level == 1 else f"level-{level}", "none", "none", str(media), str(PARTS), "1"]
    ST = module("eyrie_stages", CONCEPT / "stages/stages.py")
    sys.argv = argv
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    return ST


def rock_tree(o):
    return BVHTree.FromPolygons([v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])


def tinted():
    """Darker or lighter colours for the light model."""
    for m in bpy.data.materials:
        kind = m.name.split(".")[0]
        if kind in TINTS and m.use_nodes:
            t = m.node_tree
            b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
            mix = t.nodes.new("ShaderNodeMixRGB")
            mix.blend_type, mix.inputs[0].default_value, mix.inputs[2].default_value = "MULTIPLY", 1, (*TINTS[kind], 1)
            t.links.new(b.inputs["Base Color"].links[0].from_socket, mix.inputs[1])
            t.links.new(mix.outputs[0], b.inputs["Base Color"])


def solids(ST, *files):
    ST.load(*files)
    out = [o for o in bpy.data.objects if o.type == "MESH"]
    for o in out:
        turned_out(o)
    return out


def load(level=1):
    """{3: finished, 1: foundation, 2: half built} as lists of pieces; from level 2 on only the finished one."""
    ST = concept(1 if level == 1 else 3, level=level)
    whole = solids(ST, "rock", "stones", "nests", *(["stock"] if level == 1 else []))
    tinted()
    get = {o.name: o for o in whole}.__getitem__
    twins = Twins(level)
    finished = twins.build([o for o in whole if o["part"] == "body"])
    stages = {3: finished}
    if level > 1:
        for p in finished:
            p.group = "wall"
        return stages, None
    S, T = ST.S, ST.T
    twins.out = []
    patterns = twins.patterns(get)
    twins.cushion(get)
    pad = twins.out
    m = Maker(ST)
    ST.ROCK = rock_tree(get("crag"))
    for stage in (1, 2):
        ST.STAGE = ST.A.STAGE = S.STAGE = m.stage = stage
        m.out = []
        for o in whole:
            waits = o.name.startswith("nest-egg") or o.name.split("-")[0] in ("slab", "sheaf", "litter")
            o["part"] = "waits" if waits else "body"
        before = set(bpy.data.objects)
        random.seed(439)
        T.PART = "works"
        ST.works()
        bpy.context.view_layer.update()
        ST.crane()
        ST.stock()
        bpy.context.view_layer.update()
        site = []
        for p in m.out:
            if alive(p.high[0]):
                p.part, p.matrix_world = p.high[0]["part"], p.high[0].matrix_world.copy()
                look_out(p.high[0])
                site.append(p)
        for o in [o for o in bpy.data.objects if o not in before and o.name.startswith("copy")]:
            for q in patterns.get(o.data.name, []):
                site.append(again(q, o["part"], o.matrix_world))
            bpy.data.objects.remove(o)
        for p in finished:
            if not p.high[0].name.startswith("nest"):
                site.append(again(p, "body", Matrix()))
            elif p.high[0]["part"] == "stock":  # the eggs in their trays
                site.append(again(p, "stock", p.high[0].matrix_world))
        for o in whole:
            o.matrix_world = Matrix()
        stages[stage] = site + (pad if stage == 2 else [])
    for pieces in stages.values():
        for p in pieces:
            p.group = p.part if p.part in ("works", "crane", "stock") else "wall"
    return stages, T.M


def again(p, part, matrix):
    q = Piece(p.chart, p.mat, p.verts, p.faces, p.high, p.flat, p.smooth)
    q.part, q.matrix_world = part, matrix.copy()
    for k in ("lift", "scale", "open"):
        if hasattr(p, k):
            setattr(q, k, getattr(p, k))
    return q
