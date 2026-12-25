"""Final concept of the Ore Mine (T343): option A (VA01) built as a solid in real materials.

    blender -b --factory-startup -t 8 -P character.py -- <views> <out_dir> [scale 0..1] [dwarf.glb or -] [stage] [samples]

views: front, high, back and game for the concept; side-front, side-left, side-back and side-right
are the four sides (T353), all in one scale with one ground line. Left is the mine's own left: its
front points to the left of the picture, as units do. stage: 1 the ruin, 2 half restored, 3
finished; stages.py takes the finished mine apart, so pieces, places and materials are the same.

Codex and Antigravity had no image quota, so the pictures are rendered, not drawn. Numbers in
brackets are the parts of wbc2-details.md. Sizes, places and cameras are those of
scale/blockout.py: front -Y, right +X, ground at 0, numbers before K. compose.sh joins the views.
"""
import math
import random
import sys
from pathlib import Path
from types import SimpleNamespace

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

VIEWS, OUT, *rest = sys.argv[sys.argv.index("--") + 1:]
Q = float(rest[0]) if rest else 1.0
DWARF = rest[1] if len(rest) > 1 and rest[1] != "-" else None
STAGE = int(rest[2]) if len(rest) > 2 else 3
SAMPLES = int(rest[3]) if len(rest) > 3 else max(20, int(80 * Q))
GROUNDS = Path.home() / "Projects/warlords/unreal/WarlordsSpike/SourceArt/PolyHaven"  # CC0, not in git
K, HEIGHT = .82, 1.40
SPOTS = [(-7.6, -.8), (-6.6, -4.4), (-2.4, -6.6), (1.4, -5.9), (4.6, -4.6), (6.8, -2.2), (8.4, 1.2), (-6.0, 2.6)]
rnd = random.Random(343)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()
scene = bpy.context.scene
root = bpy.data.objects.new("ore-mine", None)
scene.collection.objects.link(root)
root.scale = (K, K, K)
GROUP = "all"


def group(name):
    """The name of the pieces that follow; stages.py finds them by it."""
    global GROUP
    GROUP = name


# ---------------------------------------------------------------- materials
class Graph:
    """A material written as expressions. Attributes of a part: grain (vector), tone, edge."""

    def __init__(self, name):
        self.mat = bpy.data.materials.new(name)
        self.mat.use_nodes = True
        self.nodes, self.links = self.mat.node_tree.nodes, self.mat.node_tree.links
        self.bsdf = next(n for n in self.nodes if n.type == "BSDF_PRINCIPLED")
        self.p = self.new("ShaderNodeNewGeometry").outputs["Position"]
        self.grain = self.attr("grain").outputs["Vector"]
        self.tone, self.edge = self.attr("tone").outputs["Fac"], self.attr("edge").outputs["Fac"]

    def new(self, kind):
        return self.nodes.new(kind)

    def attr(self, name):
        n = self.new("ShaderNodeAttribute")
        n.attribute_name = name
        return n

    def put(self, socket, value):
        if hasattr(value, "is_output"):
            self.links.new(value, socket)
        elif isinstance(value, tuple) and socket.type == "RGBA":
            socket.default_value = (*value, 1)
        else:
            socket.default_value = value

    def math(self, op, a, b=0.0):
        n = self.new("ShaderNodeMath")
        n.operation = op
        self.put(n.inputs[0], a)
        self.put(n.inputs[1], b)
        return n.outputs[0]

    def mul(self, a, b):
        return self.math("MULTIPLY", a, b)

    def add(self, a, b):
        return self.math("ADD", a, b)

    def step(self, x, lo, hi):
        n = self.new("ShaderNodeMapRange")
        n.interpolation_type = "SMOOTHSTEP"
        self.put(n.inputs["Value"], x)
        n.inputs["From Min"].default_value, n.inputs["From Max"].default_value = sorted((lo, hi))
        n.inputs["To Min"].default_value, n.inputs["To Max"].default_value = (1, 0) if lo > hi else (0, 1)
        return n.outputs["Result"]

    def place(self, source, scale):
        n = self.new("ShaderNodeVectorMath")
        n.operation = "MULTIPLY"
        self.put(n.inputs[0], source)
        n.inputs[1].default_value = scale
        return n.outputs[0]

    def noise(self, scale, detail=5.0, rough=.55, at=None):
        n = self.new("ShaderNodeTexNoise")
        self.put(n.inputs["Vector"], self.p if at is None else at)
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = scale, detail
        n.inputs["Roughness"].default_value = rough
        return n.outputs[0]

    def mix(self, factor, a, b):
        n = self.new("ShaderNodeMixRGB")
        self.put(n.inputs[0], factor)
        self.put(n.inputs[1], a)
        self.put(n.inputs[2], b)
        return n.outputs[0]

    def z(self):
        n = self.new("ShaderNodeSeparateXYZ")
        self.put(n.inputs[0], self.p)
        return n.outputs[2]

    def near(self, point, inner, outer):
        """1 within inner of a point (before K), 0 beyond outer."""
        n = self.new("ShaderNodeVectorMath")
        n.operation = "DISTANCE"
        self.put(n.inputs[0], self.p)
        n.inputs[1].default_value = [v * K for v in point]
        return self.step(n.outputs["Value"], outer * K, inner * K)

    def foot(self, c, dust, amount=.6, top=.55):
        """Ore dust and dried mud at the foot, a ragged edge."""
        h = self.add(self.z(), self.mul(self.math("SUBTRACT", self.noise(2.6), .5), .8))
        return self.mix(self.mul(self.step(h, top, -.05), amount), c, dust)

    def crevice(self, c, distance=.12, amount=.8):
        n = self.new("ShaderNodeAmbientOcclusion")
        n.samples = 6
        n.inputs["Distance"].default_value = distance
        return self.mix(self.mul(self.step(n.outputs["AO"], .72, .15), amount), c, (.018, .013, .010))

    def finish(self, color, rough, height, depth, metal=0.0):
        self.put(self.bsdf.inputs["Base Color"], color)
        self.put(self.bsdf.inputs["Roughness"], rough)
        self.put(self.bsdf.inputs["Metallic"], metal)
        b = self.new("ShaderNodeBump")
        b.inputs["Distance"].default_value = depth
        self.put(b.inputs["Height"], height)
        self.links.new(b.outputs[0], self.bsdf.inputs["Normal"])
        return self.mat


def clay(name, dark, light, chip, soot):
    g = Graph(name)
    broad, lumps, fine = g.noise(1.6, 4), g.noise(9, 6, .65), g.noise(46, 5, .7)
    c = g.mix(g.add(g.mul(g.tone, .72), g.mul(g.step(broad, .35, .68), .28)), dark, light)
    c = g.mix(g.mul(g.step(lumps, .50, .72), .42), c, tuple(v * .42 for v in dark))
    c = g.mix(g.mul(g.step(fine, .56, .72), .30), c, chip)
    c = g.mix(g.mul(g.step(g.add(g.edge, g.mul(lumps, .9)), 1.18, 1.42), .55), c, chip)
    pits = g.step(g.noise(17, 3, .6), .36, .29)
    c = g.mix(g.mul(pits, .6), c, (.045, .022, .013))
    if soot:
        s = g.math("MAXIMUM", g.step(g.z(), 3.75, 4.5), g.near((0, -2.1, 2.9), .3, 1.5))
        s = g.math("MAXIMUM", s, g.near((2.0, 3.0, 1.2), .3, 1.6))
        c = g.mix(g.mul(g.mul(s, g.step(g.add(broad, g.mul(lumps, .5)), .55, .95)), .85), c, (.030, .022, .019))
    c = g.foot(c, (.075, .050, .036))
    h = g.math("SUBTRACT", g.add(g.mul(lumps, .7), g.mul(fine, .35)), g.mul(pits, .5))
    return g.finish(g.crevice(c), .92, h, .028)


def stone(name, dark, light, warm):
    g = Graph(name)
    broad, lumps, fine = g.noise(1.9, 5), g.noise(8, 7, .68), g.noise(40, 4, .7)
    c = g.mix(g.add(g.mul(g.tone, .55), g.mul(g.step(broad, .3, .7), .45)), dark, light)
    c = g.mix(g.mul(g.step(lumps, .5, .7), .5), c, tuple(v * .5 for v in dark))
    c = g.mix(g.mul(g.step(g.noise(3.1, 5), .55, .68), .45), c, warm)
    c = g.mix(g.mul(g.step(g.add(g.edge, g.mul(lumps, .8)), 1.1, 1.45), .4), c, tuple(v * 1.5 for v in light))
    c = g.foot(c, (.065, .048, .036), .5, .4)
    return g.finish(g.crevice(c), .9, g.add(lumps, g.mul(fine, .3)), .035)


def wood(name, dark, light):
    g = Graph(name)
    fibre = g.noise(1, 6, .6, g.place(g.grain, (38, 38, 1.7)))
    split = g.step(g.noise(1, 3, .5, g.place(g.grain, (12, 12, .8))), .36, .32)
    c = g.mix(g.add(g.mul(g.step(fibre, .34, .66), .65), g.mul(g.tone, .35)), dark, light)
    c = g.mix(g.mul(g.step(g.noise(3, 5), .5, .7), .45), c, tuple(v * .4 for v in dark))
    c = g.mix(g.mul(split, .85), c, (.020, .012, .007))
    c = g.foot(c, (.060, .044, .032), .55, .3)
    return g.finish(g.crevice(c, .08), .82, g.math("SUBTRACT", g.mul(fibre, .5), g.mul(split, .8)), .014)


def metal(name, dark, light, rusty, green=False):
    """rusty: 0 clean .. 1 all rust."""
    g = Graph(name)
    cloud, fine = g.noise(1.7, 6, .6), g.noise(15, 6, .66)
    c = g.mix(g.step(cloud, .35, .66), dark, light)
    c = g.mix(g.mul(g.step(fine, .5, .7), .4), c, tuple(v * .5 for v in dark))
    amount = g.add(g.mul(cloud, .5), g.mul(fine, .5))
    if green:  # rust runs down from the rim
        run = g.noise(1, 4, .6, g.place(g.p, (5, 5, .35)))
        amount = g.add(amount, g.mul(g.mul(g.step(g.z(), 1.2, 2.3), g.step(run, .45, .7)), .16))
    line = .72 - .30 * rusty
    rust = g.step(amount, line, line + .07)
    c = g.mix(g.mul(rust, .85), c, g.mix(g.step(fine, .4, .62), (.085, .032, .014), (.27, .098, .034)))
    c = g.mix(g.mul(g.step(g.add(g.edge, g.mul(fine, .6)), 1.1, 1.35), .5), c, tuple(v * 2.0 for v in light))
    c = g.foot(c, (.060, .044, .032), .5, .4)
    return g.finish(g.crevice(c), g.add(.42, g.mul(rust, .4)), g.add(fine, g.mul(rust, .4)), .010,
                    g.math("SUBTRACT", .45 if green else .75, g.mul(rust, .45 if green else .7)))


def paint(name, under):
    """[10, 14] The colour of the owner, scraped off at the edges."""
    g = Graph(name)
    cloud, fine = g.noise(1.8, 4), g.noise(10, 7, .68)
    dark, light, worn = (.018, .070, .250), (.032, .112, .350), (.014, .040, .130)
    if STAGE < 3:  # grey while nobody owns the mine
        dark, light, worn = (.105, .102, .097), (.150, .146, .139), (.060, .058, .055)
    c = g.mix(g.step(cloud, .35, .65), dark, light)
    c = g.mix(g.mul(g.step(fine, .52, .72), .4), c, worn)
    off = g.step(g.add(fine, g.mul(g.edge, .20)), .70, .725)
    c = g.mix(off, c, under)
    return g.finish(g.crevice(c, .08, .6), .62, g.math("SUBTRACT", g.mul(fine, .4), g.mul(off, .5)), .010)


def ore():
    """[15] Dark iron ore with small violet and rust glints."""
    g = Graph("ore")
    lumps, fine = g.noise(9, 6, .65), g.noise(34, 4, .7)
    c = g.mix(g.add(g.mul(g.tone, .5), g.mul(lumps, .5)), (.030, .025, .026), (.100, .082, .080))
    c = g.mix(g.mul(g.step(g.noise(13, 3), .60, .68), .6), c, (.105, .060, .125))
    c = g.mix(g.mul(g.step(g.noise(11, 4, .6, g.place(g.p, (1.3, .9, 1.1))), .60, .68), .7), c, (.24, .085, .034))
    return g.finish(g.crevice(c, .1, .7), .48, g.add(lumps, g.mul(fine, .4)), .03, .25)


def molten():
    """[20] The one bright warm spot: glowing metal under a broken skin."""
    g = Graph("molten")
    skin = g.step(g.add(g.mul(g.noise(3.2, 5, .6), .7), g.mul(g.noise(9, 5, .6), .3)), .50, .60)
    c = g.mix(skin, (1.0, .30, .030), (.80, .085, .006))
    c = g.mix(g.step(g.noise(4.2, 4), .52, .66), c, (1.0, .52, .10))
    if STAGE < 3:  # a black crust; the fire only shows in its cracks
        crack = g.step(g.math("ABSOLUTE", g.math("SUBTRACT", g.noise(2.6, 3, .5), .5)), *((.022, .006) if STAGE == 1 else (.060, .022)))
        g.put(g.bsdf.inputs["Emission Color"], (1.0, .16, .012) if STAGE == 1 else (1.0, .26, .025))
        g.put(g.bsdf.inputs["Emission Strength"], g.mul(crack, .55 if STAGE == 1 else 1.4))
        rough = g.noise(7, 6, .65)
        return g.finish(g.mix(rough, (.030, .026, .025), (.095, .080, .074)), .6, g.math("SUBTRACT", rough, crack), .03)
    g.put(g.bsdf.inputs["Emission Color"], c)
    g.bsdf.inputs["Emission Strength"].default_value = 1.7
    return g.finish((.2, .04, .01), .5, skin, .02)


def plain(name, color):
    g = Graph(name)
    g.bsdf.inputs["Specular IOR Level"].default_value = .1
    return g.finish(color, 1.0, 0.0, .001)


M = {
    "clay": clay("clay", (.205, .047, .016), (.470, .138, .042), (.54, .19, .085), True),
    "light": clay("light", (.480, .175, .062), (.640, .270, .105), (.74, .40, .20), False),
    "cap": stone("cap", (.075, .071, .068), (.180, .172, .164), (.16, .115, .080)),
    "jamb": stone("jamb", (.095, .086, .092), (.200, .184, .190), (.14, .105, .085)),
    "rock": stone("rock", (.100, .086, .070), (.230, .200, .165), (.15, .100, .065)),
    "wood": wood("wood", (.200, .078, .026), (.420, .178, .062)),
    "keg": wood("keg", (.300, .095, .024), (.560, .205, .055)),
    "vat": metal("vat", (.050, .062, .048), (.115, .135, .105), .42, True),
    "iron": metal("iron", (.075, .066, .060), (.165, .145, .130), .60),
    "dark": metal("dark", (.026, .025, .024), (.070, .067, .064), .30),
    "tube": metal("tube", (.022, .022, .019), (.060, .060, .050), .24),
    "ring": metal("ring", (.200, .080, .030), (.340, .140, .055), .55),
    "copper": metal("copper", (.420, .145, .042), (.680, .270, .085), .22),
    "blue": paint("blue", (.115, .105, .100)), "bluewood": paint("bluewood", (.130, .066, .030)),
    "ore": ore(), "molten": molten(), "gap": plain("gap", (.030, .018, .012)), "hole": plain("hole", (.006, .005, .004)),
}


# ---------------------------------------------------------------- shapes
def link(name, verts, faces, mat, grain=None, edge=None, smooth=True):
    m = bpy.data.meshes.new(name)
    m.from_pydata(verts, [], faces)
    m.materials.append(M[mat])
    m.polygons.foreach_set("use_smooth", [smooth] * len(m.polygons))
    n, tone = len(verts), rnd.random()
    m.attributes.new("tone", "FLOAT", "POINT").data.foreach_set("value", [tone] * n)
    m.attributes.new("edge", "FLOAT", "POINT").data.foreach_set("value", edge or [0.0] * n)
    m.attributes.new("grain", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", [c for v in (grain or verts) for c in v])
    o = bpy.data.objects.new(name, m)
    o["group"] = GROUP
    scene.collection.objects.link(o)
    o.parent = root
    return o


def block(size, where, mat, r=.035, rough=.010, step=.14, along=0):
    """A box with soft chipped edges and uneven faces. where maps metres in the box to the mine."""
    r = min(r, min(size) / 3.2)
    lines = []
    for length in size:
        n = max(1, round((length - 2 * r) / step))
        lines.append([0, r * .45, *(r + (length - 2 * r) * i / n for i in range(n + 1)), length - r * .45, length])
    count = [len(v) - 1 for v in lines]
    seed = Vector([rnd.uniform(0, 90) for _ in range(3)])
    index, verts, faces, grain, edge = {}, [], [], [], []

    def vert(key):
        if key not in index:
            p = Vector([lines[a][key[a]] for a in range(3)])
            to_edge = sorted(min(p[a], size[a] - p[a]) for a in range(3))[1]
            rr = min(r * (1 + 1.6 * max(0, noise.noise(p * 5 + seed) + .1)), min(size) / 3)
            q = Vector([min(max(p[a], rr), size[a] - rr) for a in range(3)])
            d = p - q
            if d.length > 1e-6:
                p = q + d.normalized() * rr
            p += noise.noise_vector(p * 3.2 + seed) * rough
            index[key] = len(verts)
            verts.append(Vector(where(*p)))
            g = p + seed
            grain.append((g[(along + 1) % 3], g[(along + 2) % 3], g[along]))
            edge.append(max(0.0, 1 - to_edge / .07))
        return index[key]

    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        for i in range(count[b]):
            for j in range(count[c]):
                for end in (0, count[a]):
                    quad = []
                    for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        key = [0, 0, 0]
                        key[a], key[b], key[c] = end, i + di, j + dj
                        quad.append(vert(tuple(key)))
                    faces.append(quad if end else quad[::-1])
    return link(mat, verts, faces, mat, grain, edge)


def box(mat, x, y, z, **more):
    size = [r[1] - r[0] for r in (x, y, z)]
    long = max(range(3), key=lambda a: size[a])
    return block(size, lambda a, b, c: (x[0] + a, y[0] + b, z[0] + c), mat, along=long, **more)


def beam(mat, a, b, w, t, side=(1, 0, 0), **more):
    """A squared beam from a to b; w is measured along side."""
    a, b = Vector(a), Vector(b)
    up = (b - a).normalized()
    s = (Vector(side) - up * up.dot(Vector(side))).normalized()
    d = up.cross(s)
    return block((w, t, (b - a).length), lambda x, y, z: a + s * (x - w / 2) + d * (y - t / 2) + up * z, mat, along=2, **more)


def lathe(mat, profile, at=(0, 0, 0), axis=(0, 0, 1), seg=64, wobble=0.0, shape=None, sharp=35):
    """Turn (radius, height) round an axis. shape(angle) scales the radius."""
    turn = Vector(axis).to_track_quat("Z", "Y").to_matrix()
    verts, grain, at = [], [], Vector(at)
    for r, z in profile:
        for i in range(seg):
            a = math.tau * i / seg
            k = shape(a) if shape else 1
            v = Vector((math.cos(a), math.sin(a), z))
            rr = r * k + (wobble * noise.noise(Vector((v.x * 1.3, v.y * 1.3, z * .8)) + at) if wobble else 0)
            verts.append(turn @ Vector((v.x * rr, v.y * rr, z)) + at)
            grain.append((v.x * r + at.x, v.y * r + at.y, z))
    faces = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i)
             for j in range(len(profile) - 1) for i in range(seg)]
    o = link(mat, verts, faces, mat, grain)
    o.data.set_sharp_from_angle(angle=math.radians(sharp))
    return o


def rod(mat, a, b, r, seg=24, wobble=.006):
    a, b = Vector(a), Vector(b)
    n, length, c = 14, (b - a).length, r * .18
    line = [(0, 0), (r - c, 0), (r, c), *((r, c + (length - 2 * c) * i / n) for i in range(1, n)), (r, length - c), (r - c, length), (0, length)]
    return lathe(mat, line, a, b - a, seg, wobble)


def lump(mat, at, r, flat=.8, points=16):
    """A broken stone: the hull of a few random points, edges a little worn."""
    bm = bmesh.new()
    turn = Matrix.Rotation(rnd.uniform(0, 6), 3, "Z")
    for _ in range(points):
        v = Vector([rnd.gauss(0, 1) for _ in range(3)]).normalized() * rnd.uniform(.82, 1.08) * r
        bm.verts.new(turn @ Vector((v.x * 1.12, v.y * .92, v.z * flat)))
    hull = bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=list({g for g in hull["geom_interior"] + hull["geom_unused"] if isinstance(g, bmesh.types.BMVert)}), context="VERTS")
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=r * .05, segments=1, affect="EDGES", clamp_overlap=True)
    bm.verts.index_update()
    verts, faces = [v.co + Vector(at) for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    return link(mat, verts, faces, mat, smooth=False)


# ---------------------------------------------------------------- the mine
W, D, TOP, CAP, COURSES, THICK, JOINT = 3.6, 3.0, 5.9, 5.4, 11, .55, .014
half = lambda z: (W - (W - 1.1) * z / TOP, D - (D - .76) * z / TOP)
tunnel = lambda z: 1.42 - .62 * z / 2.35


def frustum(mat, low, high, z, name):
    v = [(sx * h[0], sy * h[1], zz) for h, zz in ((low, z[0]), (high, z[1])) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return link(name, v, [(3, 2, 1, 0), (4, 5, 6, 7), *((i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4))], mat, smooth=False)


def pyramid():
    """[7] Eleven courses of long flat blocks that run round the corners, over a dark core."""
    group("core")
    core = frustum("gap", [v - .09 for v in half(0)], [v - .09 for v in half(CAP)], (0, CAP), "core")
    cut = [(s * tunnel(z), y, z) for y in (-4, -.6) for z in (-.2, 1.95) for s in (-1, 1)]
    group("cutter")
    cutter = link("cutter", cut, [(0, 1, 3, 2), (5, 4, 6, 7), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], "hole", smooth=False)
    b = core.modifiers.new("tunnel", "BOOLEAN")
    b.object, b.solver, b.operation = cutter, "EXACT", "DIFFERENCE"
    cutter.hide_render = True
    before = {}
    for i in range(COURSES):
        z0, z1 = CAP * i / COURSES + JOINT / 2, CAP * (i + 1) / COURSES - JOINT / 2
        mid = (z0 + z1) / 2
        for side in range(4):  # front, right, back, left
            length, deep = (0, 1) if side % 2 == 0 else (1, 0)
            whole = (i + side) % 2 == 0  # this side owns the corners in this course
            end = lambda z, k=length, w=whole: half(z)[k] - (0 if w else THICK + JOINT)
            total = 2 * end(mid)
            n = max(2, round(total / 2.35))
            for _ in range(60):
                cuts = [end(mid) * (2 * j / n - 1) + rnd.uniform(-.34, .34) * total / n for j in range(1, n)]
                if all(abs(c - o) > .28 for c in cuts for o in before.get(side, [])):
                    break
            before[side] = cuts
            edges = [lambda z, e=end: -e(z), *((lambda z, c=c: c) for c in cuts), end]
            spans = list(zip(edges, edges[1:]))
            if side == 0 and i < 4:  # the tunnel is open here
                hole = lambda z: tunnel(z)
                left = [lambda z, e=end: -e(z)] + [(lambda z, c=c: c) for c in cuts if c < -tunnel(mid) - .35] + [lambda z: -hole(z)]
                right = [hole] + [(lambda z, c=c: c) for c in cuts if c > tunnel(mid) + .35] + [end]
                spans = list(zip(left, left[1:])) + list(zip(right, right[1:]))
            c, s = (1, 0, -1, 0)[side], (0, 1, 0, -1)[side]
            for a, b in spans:
                size, out = (b(mid) - a(mid) - JOINT, THICK, z1 - z0), rnd.uniform(-.018, .018)

                def where(x, y, z, a=a, b=b, w=size[0], out=out):
                    zz = z0 + z
                    u = a(zz) + JOINT / 2 + (b(zz) - a(zz) - JOINT) * x / w
                    v = -(half(zz)[deep] + out - y)
                    return (u * c - v * s, u * s + v * c, zz)
                group(f"course-{i}")
                block(size, where, "clay", r=.024, rough=.022)


def cap():
    """[6] Closed cap of four grey slabs with a slanted border."""
    for i in range(2):
        for j in range(2):
            size = (half(CAP)[0] - .02, half(CAP)[1] - .02, TOP - CAP + rnd.uniform(-.02, .02))

            def where(x, y, z):
                h = [v + .06 for v in half(CAP + z)]
                return (h[0] * (2 * (i + .01 + .98 * x / size[0]) / 2 - 1), h[1] * (j + .01 + .98 * y / size[1] - 1), CAP + z)
            group(f"cap-{i}{j}")
            block(size, where, "cap", r=.05, rough=.022, step=.10)


def gate():
    """[8, 9, 10] Leaning jambs of narrow stones, three blue pointed stones above."""
    face = lambda z, out=0.0: -half(z)[1] - out
    for s in (-1, 1):
        foot, head = Vector((s * 1.50, face(0, .08), .06)), Vector((s * .90, face(2.35, .08), 2.35))
        for i in range(9):
            group(f"jamb-{'lr'[s > 0]}{i}")
            a, b = foot.lerp(head, i / 9 + .004), foot.lerp(head, (i + 1) / 9 - .004)
            beam("jamb", a, b, .36 + rnd.uniform(-.02, .03), .66 + rnd.uniform(-.02, .03), r=.035, rough=.014, step=.08)
    for x, low, high, lean in ((-.57, 1.80, 2.78, -.05), (0, 1.86, 3.28, 0), (.57, 1.80, 2.78, .05)):
        group(f"stone-{'lmr'[(x > 0) + (x >= 0)]}")
        base, tip = Vector((x, face(low, .20), low)), Vector((x + lean, face(high, .14), high))
        up, h = (tip - base).normalized(), (tip - base).length
        side = Vector((1, 0, 0)) - up * up.x
        out = side.cross(up).normalized()
        ring = [(-.27, 0), (.27, 0), (.30, .34 * h), (0, h), (-.30, .34 * h)]
        v = [base + side * u + up * w + out * d for d in (-.22, .10) for u, w in ring]
        v += [base + up * w + out * .24 for w in (.02 * h, .36 * h)]  # the ridge of the face
        f = [(4, 3, 2, 1, 0), *((i, (i + 1) % 5, (i + 1) % 5 + 5, i + 5) for i in range(5)), (5, 6, 10), (6, 7, 11, 10), (7, 8, 11), (8, 9, 11), (9, 5, 10, 11)]
        o = link("blue", v, f, "blue", smooth=False)
        m = o.modifiers.new("worn", "BEVEL")
        m.width, m.segments = .022, 2
    group("dark")
    box("hole", (-1.25, 1.25), (-.75, -.62), (0, 2.1))


def stacks():
    """[17, 18] Both sides: two clay buttresses and four rows of black tubes between them."""
    for s in (-1, 1):
        for y in (-1.45, .95):
            for i in range(3):
                z0, z1 = .4 * i + .006, .4 * (i + 1) - .006

                def where(x, v, z):
                    zz = z0 + z
                    k = zz / 1.2
                    inner, outer = 2.85 + .17 * k, 4.35 - .61 * k
                    w = .36 - .09 * k
                    px = inner + (outer - inner) * x / 1.3
                    return (s * px, y + s * (2 * w * v / .66 - w), zz)
                group(f"buttress-{'lr'[s > 0]}{'fb'[y > 0]}{i}")
                block((1.3, .66, z1 - z0), where, "clay", r=.032, rough=.014)
            group(f"buttress-{'lr'[s > 0]}{'fb'[y > 0]}3")
            block((.80, .60, .13), lambda x, v, z: (s * (2.98 + x), y + s * (v - .30), 1.20 + z), "light", r=.03, rough=.010)
        for row in range(4):
            for i in range(5 - row % 2):
                y = -.89 + .32 * i + .16 * (row % 2)
                end = 4.15 - .22 * row + rnd.uniform(-.05, .05)
                long = end - 2.4
                line = [(.148, 0), (.148, long - .012), (.138, long), (.104, long), (.096, long - .012), (.092, long - .55), (0, long - .56)]
                group(f"tube-{'lr'[s > 0]}{row}{i}")
                lathe("tube", line, (s * 2.4, y, .155 + .272 * row), (s, 0, 0), 28, .004)


def hoist():
    """[1-5] The round vat and the open four-legged hoist over it, roller from left to right."""
    y0, rim, axle = 4.0, 2.8, 6.3
    wall = [(1.77, 0), (1.77, .35), (1.775, .9), (1.77, 1.5), (1.77, 2.1), (1.77, rim - .05), (1.73, rim), (1.34, rim), (1.29, rim - .05), (1.28, 1.9), (1.28, 1.0), (0, .98)]
    group("vat")
    lathe("vat", wall, (0, y0, 0), seg=128, wobble=.022)
    group("vat-dark")
    lathe("hole", [(1.279, 1.55), (0, 1.55)], (0, y0, 0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            top, knee = Vector((sx * .56, y0 + sy * .10, axle)), Vector((sx * 1.31, y0 + sy * 1.31, rim + .10))
            foot = Vector((sx * 1.36, y0 + sy * 1.36, 0))
            group("upper-" + "fb"[sy > 0] + "lr"[sx > 0])
            rod("iron", top, knee, .13)
            group("lower-" + "fb"[sy > 0] + "lr"[sx > 0])
            rod("iron", knee, foot, .13)
            lump("iron", knee, .15, 1, 40)
            up = (top - knee).normalized()
            rod("ring", knee - Vector((0, 0, .26)), knee - Vector((0, 0, .10)), .175)
            rod("ring", foot, foot + Vector((0, 0, .10)), .20)
    for sy in (-1, 1):
        group("bars-" + "fb"[sy > 0])
        for t in (.42, .80):
            p = Vector((.56 + .75 * t, y0 + sy * (.10 + 1.21 * t), axle - (axle - rim - .10) * t))
            rod("iron", (-p.x, p.y, p.z), p, .065)
    group("roller")
    rod("dark", (-.86, y0, axle), (.86, y0, axle), .155)
    rod("copper", (-.27, y0, axle), (.27, y0, axle), .26, 40)
    tooth = lambda a: 1.0 if (a * 20 / math.tau) % 1 < .5 else .86
    for s in (-1, 1):
        lathe("dark", [(0, 0), (.35, 0), (.37, .02), (.37, .16), (.35, .18), (0, .18)], (s * .25, y0, axle), (s, 0, 0), 160, 0, tooth)
    group("line")
    rod("copper", (.05, y0 - .24, axle), (.05, y0 - .24, 1.5), .06)


def crucible():
    """[19, 20, 21] Light clay tub in three rings of blocks and a thick rim, full of metal; rocks round it."""
    x0, y0 = 2.55, 5.55
    outer = lambda z: 1.27 - .27 * z / 1.02
    for i, (z0, z1, inner, n) in enumerate(((0, .33, .55, 7), (.34, .67, .55, 7), (.68, 1.00, .55, 6), (1.01, 1.17, .66, 8))):
        for j in range(n):
            a0, lip = math.tau * (j + .37 * i) / n, .05 if i == 3 else 0
            arc = math.tau / n

            def where(x, y, z):
                r = outer(z0 + z) + lip - (outer(z0) + lip - inner) * y / (outer(z0) - inner)
                a = a0 + arc * (.006 + .988 * x / size[0])
                return (x0 + r * math.sin(a), y0 - r * math.cos(a), z0 + z)
            size = (arc * outer(z0), outer(z0) - inner, z1 - z0)
            group(f"tub-{i}{j}")
            block(size, where, "light", r=.03, rough=.012, step=.09)
    group("metal")
    lathe("molten", [(.70, 1.075), (0, 1.075)], (x0, y0, 0))
    group("rocks")
    for x, y, r in ((2.2, 3.55, .42), (2.78, 3.75, .38), (3.0, 3.25, .30), (3.35, 4.12, .25), (3.75, 4.5, .23), (4.02, 4.98, .21), (4.12, 5.5, .27),
                    (4.0, 6.1, .29), (3.75, 6.6, .22), (3.85, 2.55, .29), (4.1, 2.12, .24), (4.5, 1.6, .26), (-3.3, 3.2, .30), (-2.7, 3.5, .36)):
        lump("rock", (x, y, r * .62), r)


def cart():
    """[11-16] The track out of the tunnel, the plank cart with its blue rim and dark ore, two kegs."""
    for i in range(10):
        y = -6.35 + .56 * i
        group(f"sleeper-{i}")
        box("wood", (-1.0 + rnd.uniform(-.05, .05), 1.0 + rnd.uniform(-.05, .05)), (y - .14, y + .14), (0, .13), r=.025)
    for s in (-1, 1):
        group("rail-" + "lr"[s > 0])
        box("dark", sorted((s * .63, s * .81)), (-6.65, -.7), (.12, .30), r=.02, rough=.004)
        keg = [(0, .80), (.20, .80), (.205, .85), (.235, .85), *((.235 + .085 * math.cos(math.pi * (t / 10 - .5)), .85 - .085 * t) for t in range(1, 10)), (.235, 0)]
        group("keg-" + "lr"[s > 0])
        lathe("keg", keg, (s * 1.95, -3.55, 0), seg=112, wobble=.006, shape=lambda a: 1 - .035 * max(0, 1 - abs((a * 14 / math.tau) % 1 - .5) / .07))
    group("cart")
    c, low, high = -4.35, .62, 1.27
    wide = lambda z: (.50 + .13 * (z - low) / (high - low), 1.10 + .13 * (z - low) / (high - low))
    for i in range(3):
        z0, z1 = low + (high - low) * i / 3 + .005, low + (high - low) * (i + 1) / 3 - .005
        for s in (-1, 1):
            block((2.3, .09, z1 - z0), lambda x, y, z: (s * (wide(z0 + z)[0] - .09 + y), c + s * wide(z0 + z)[1] * (2 * x / 2.3 - 1) * -1, z0 + z), "wood", r=.014, rough=.006, along=0)
            block((1.0, .09, z1 - z0), lambda x, y, z: (s * wide(z0 + z)[0] * (2 * x - 1), c + s * (wide(z0 + z)[1] - .09 + y), z0 + z), "wood", r=.014, rough=.006, along=0)
    box("wood", (-.48, .48), (c - 1.05, c + 1.05), (low - .06, low + .06), r=.02)
    for s in (-1, 1):
        box("bluewood", sorted((s * .53, s * .70)), (c - 1.32, c + 1.32), (1.25, 1.39), r=.018, rough=.005)
        box("bluewood", (-.54, .54), sorted((c + s * 1.15, c + s * 1.32)), (1.25, 1.39), r=.018, rough=.005)
    for y in (c - .62, c + .62):
        rod("dark", (-.84, y, .635), (.84, y, .635), .065)
        for s in (-1, 1):
            lathe("dark", [(.27, -.055), (.325, -.055), (.335, -.045), (.335, .045), (.325, .055), (.27, .055), (.262, .045), (.262, -.045), (.27, -.055)], (s * .74, y, .635), (s, 0, 0), 48)
            for q in range(6):
                a = math.tau * q / 6 + y
                rod("dark", (s * .74, y, .635), (s * .74, y + .28 * math.cos(a), .635 + .28 * math.sin(a)), .032, 10, 0)
            rod("dark", (s * .68, y, .635), (s * .86, y, .635), .10)
    group("ore-fill")
    box("ore", (-.50, .50), (c - 1.12, c + 1.12), (1.0, 1.24))
    group("ore")
    for layer, (n, wx, wy, z, r) in enumerate(((46, .44, 1.04, 1.30, .17), (26, .30, .80, 1.45, .17), (10, .14, .50, 1.58, .16))):
        for i in range(n):
            t = (i + .5) / n
            x = wx * (2 * ((i * .618) % 1) - 1)
            lump("ore", (x + rnd.uniform(-.03, .03), c + wy * (2 * t - 1), z + rnd.uniform(-.05, .05)), r * rnd.uniform(.72, 1.25), .85, 13)


pyramid(), cap(), gate(), stacks(), hoist(), crucible(), cart()
group("all")
if STAGE < 3:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import stages
    stages.take_apart(STAGE, SimpleNamespace(**globals()))
mine = [o for o in scene.objects if o.type == "MESH" and not o.hide_render]
bpy.context.view_layer.update()
for label, some in (("vat", [o for o in mine if o["group"] == "vat"]), ("foot", [o for o in mine if o["group"] == "course-0"]), ("all", mine)):
    points = [o.matrix_world @ v.co for o in some for v in o.data.vertices]
    print(f"SIZE {label} " + " ".join(f"{f(q[i] for q in points):.2f}" for i in range(3) for f in (min, max)))
print("PIECES", len(mine))


# ---------------------------------------------------------------- the field, only for `game`
def field():
    """Trodden mud and grass; the mine keeps its place and the camera turns, so all is turned by 45 degrees."""
    turn = Matrix.Rotation(math.radians(45), 4, "Z")
    nx, ny, size = 300, 300, 120.0
    verts, muddy = [], []

    def mud(x, y):
        d = math.hypot(x, y - .8)
        v = 1 - (d - 5.2) / 3.2 + 1.5 * noise.noise(Vector((x * .32, y * .32, 3))) + .5 * noise.noise(Vector((x * 1.1, y * 1.1, 8)))
        path = 1.25 - abs(x + 1.1 * math.sin(y * .22)) / 1.5 + .5 * noise.noise(Vector((x * .8, y * .8, 1)))
        return min(1, max(0, v, path if y < -4 else 0))

    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = size * (i / nx - .5), size * (j / ny - .5)
            m = mud(x, y)
            ruts = sum(math.exp(-((x + 1.1 * math.sin(y * .22) - s * .6) / .13) ** 2) for s in (-1, 1)) if y < -5.3 else 0
            flat = min(1, max(0, (math.hypot(x, y) - 5) / 6))
            z = .20 * flat * noise.noise(Vector((x * .22, y * .22, 0))) + .035 * noise.noise(Vector((x * 1.4, y * 1.4, 5))) - .06 * ruts - .025
            verts.append((x, y, z))
            muddy.append(m)
    n = nx + 1
    faces = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(ny) for i in range(nx)]
    g = Graph("field")

    def photo(name, kind, scale):
        t = g.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(str(GROUNDS / name / f"{name}_{kind}_2k.jpg"), check_existing=True)
        g.put(t.inputs["Vector"], g.place(g.p, (scale, scale, 1)))
        return t.outputs["Color"]
    is_mud = g.step(g.add(g.edge, g.mul(g.math("SUBTRACT", g.noise(5, 5, .65), .5), .9)), .35, .62)
    grass = g.mix(.35, photo("sparse_grass", "diff", .23), (.060, .075, .028))
    grass = g.mix(g.mul(g.step(g.noise(.35, 4), .4, .65), .4), grass, (.105, .095, .042))
    earth = g.mix(.30, photo("brown_mud_03", "diff", .27), (.080, .058, .040))
    earth = g.mix(g.mul(g.near((0, -5, 0), 1.2, 4.5), .5), earth, (.040, .032, .027))  # ore dust round the track
    c = g.mix(is_mud, grass, earth)
    M["field"] = g.finish(c, .92, g.mix(is_mud, photo("sparse_grass", "arm", .23), photo("brown_mud_03", "arm", .27)), .05)
    o = link("field", verts, faces, "field", edge=muddy)
    o.parent = None
    tuft = []
    blades = []
    for q in range(16):
        a, r, h, w = rnd.uniform(0, 6.3), rnd.uniform(0, .09), rnd.uniform(.07, .17), .010
        x, y, lean = r * math.cos(a), r * math.sin(a), rnd.uniform(.02, .09)
        k = len(tuft)
        tuft += [(x - w * math.sin(a), y + w * math.cos(a), -.02), (x + w * math.sin(a), y - w * math.cos(a), -.02), (x + lean * math.cos(a), y + lean * math.sin(a), h)]
        blades.append((k, k + 1, k + 2))
    b = Graph("blade")
    info = b.new("ShaderNodeObjectInfo").outputs["Random"]
    M["blade"] = b.finish(b.mix(info, (.055, .075, .022), (.170, .150, .062)), .8, 0.0, .001)
    seedling = link("tuft", tuft, blades, "blade")
    seedling.parent = None
    seedling.hide_render = True
    for _ in range(16000):
        x, y = rnd.uniform(-26, 26), rnd.uniform(-26, 26)
        if mud(x, y) + .5 * noise.noise(Vector((x, y, 2))) < .32:
            t = bpy.data.objects.new("tuft", seedling.data)
            scene.collection.objects.link(t)
            t.location, t.rotation_euler.z = (x, y, -.02), rnd.uniform(0, 6.3)
            t.scale = [rnd.uniform(.7, 1.4)] * 3
    for _ in range(46):
        a, d, r = rnd.uniform(0, 6.3), rnd.uniform(6.5, 17), rnd.uniform(.04, .15)
        s = lump("rock", (d * math.cos(a) / K, d * math.sin(a) / K, 0), r / K)
    if not DWARF:
        return
    old = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=DWARF)
    new = [o for o in bpy.data.objects if o not in old]
    rig = next((o for o in new if o.type == "ARMATURE"), None)
    actions = sorted((a for a in bpy.data.actions), key=lambda a: a.name)
    print("DWARF", [o.name for o in new], [(a.name, tuple(a.frame_range)) for a in actions])
    lead = [o for o in new if o.parent is None]
    skins = [o for o in new if o.type == "MESH" and len(o.data.vertices) > 100]
    k = None
    for i, (x, y) in enumerate(SPOTS):
        if rig and rig.animation_data and rig.animation_data.action:
            a, b = rig.animation_data.action.frame_range
            scene.frame_set(int(a + (b - a) * ((i * .37) % 1)))
        deps = bpy.context.evaluated_depsgraph_get()
        shapes = [(bpy.data.meshes.new_from_object(o.evaluated_get(deps)), o.matrix_world.copy()) for o in skins]
        zs = [(m @ v.co).z for s, m in shapes for v in s.vertices]
        k = k or HEIGHT / (max(zs) - min(zs))
        spot = turn @ Vector((x, y, 0))
        put = Matrix.Translation(spot + Vector((0, 0, -min(zs) * k - .02))) @ Matrix.Rotation(math.radians(45) + (2.2 * math.sin(i * 7 + 1)), 4, "Z") @ Matrix.Scale(k, 4)
        for s, m in shapes:
            o = bpy.data.objects.new(f"dwarf{i}", s)
            scene.collection.objects.link(o)
            o.matrix_world = put @ m
    for o in new:
        o.hide_render = True


# ---------------------------------------------------------------- light and cameras
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples, scene.cycles.adaptive_threshold = SAMPLES, .03
scene.cycles.use_denoising, scene.cycles.max_bounces = True, 4
scene.view_settings.view_transform = "Standard"
scene.render.image_settings.file_format, scene.render.image_settings.color_mode = "PNG", "RGBA"
world = bpy.data.worlds.new("sky")
scene.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (.90, .95, 1.05, 1)
sun = bpy.data.lights.new("sun", "SUN")
so = bpy.data.objects.new("sun", sun)
cam = bpy.data.cameras.new("cam")
co = bpy.data.objects.new("cam", cam)
scene.collection.objects.link(so)
scene.collection.objects.link(co)
scene.camera = co


def shot(name, pitch, turn, target, dist, size):
    """turn: degrees round the mine, 0 = front, 45 = front right corner."""
    p, t = math.radians(pitch), math.radians(turn)
    co.location = Vector(target) + dist * Vector((math.sin(t) * math.cos(p), -math.cos(t) * math.cos(p), math.sin(p)))
    co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
    so.rotation_euler = (math.radians(48), 0, math.radians(turn - 38))
    scene.render.resolution_x, scene.render.resolution_y = (int(v * Q) for v in size)
    scene.render.filepath = f"{OUT}/{name}.png"
    bpy.ops.render.render(write_still=True)


for view in VIEWS.split(","):
    if view == "game":
        field()
        scene.render.film_transparent = False
        bg.inputs["Strength"].default_value, sun.energy, sun.angle = .55, 2.6, math.radians(10)
        cam.type, cam.angle = "PERSP", math.radians(54)
        a = Matrix.Rotation(math.radians(45), 3, "Z") @ Vector((0, .4, 1.2))
        shot("game", 38, 45, a, 14 / math.tan(math.radians(27)), (1920, 1080))
    else:
        scene.render.film_transparent = True
        bg.inputs["Strength"].default_value, sun.energy, sun.angle = .62, 2.9, math.radians(20)
        cam.type, cam.ortho_scale = "ORTHO", 11.0
        if view.startswith("side-"):
            cam.ortho_scale = 12.2
            shot(view, 0, {"front": 0, "left": 90, "back": 180, "right": 270}[view[5:]], (0, .1, 4.6), 40, (2048, 2048))
            continue
        pitch, turn = {"front": (0, 0), "high": (38, 45), "back": (38, 225)}[view]
        cam.ortho_scale = 11.0 if STAGE == 3 else 15.0
        middle = (.6, .6, 2.3) if STAGE == 3 else (0, 0, 1.7)  # the stages lie lower and wider
        shot(view, pitch, turn, middle if turn else (0, 0, 2.3), 40, (1350, 1140))
