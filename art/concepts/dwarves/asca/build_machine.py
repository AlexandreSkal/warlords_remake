"""Final concept of the Dwarf Catapult, modelled and rendered in Blender (T486),
its parts and their four sides (T494, render_parts.sh).

    blender -b --factory-startup -P build_machine.py -- <textures> <out_dir> [pictures] [pixels] [samples]

`pictures`: front, corner or rear of the whole machine, or a list like
`wheel:front,arm:left,all:back`; the parts are in PARTS, and `all:` shows the whole
machine with one size for its four sides. Left is the machine's own
left (its front points to the left of the picture). The front is the end of the
counterweight.

Option A (VA01) is built part by part from wbc2-details.md; the numbers in the comments
are its rows. Units are wheel diameters (0.70 m), front -Y, ground at 0, places from
scale/blockout.py. Parts that move are apart: arm, weight, sling, ball, winch, wheels.
Node tools, shapes and picture come from ../ballista/build_front.py (T301).
Textures (Poly Haven, CC0, 2k jpg): dark_wood_diff, dark_wood_rough, rough_wood_disp,
rusty_metal_02_diff.
"""
import math
import random
import sys

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

args = sys.argv[sys.argv.index("--") + 1:] + [None] * 3
TEX, OUT = args[0], args[1]
VIEW, PIXELS, SAMPLES = args[2] or "front", int(args[3] or 2048), int(args[4] or 192)
random.seed(4)
PART = "body"  # the part that the next shapes belong to
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


# ---------------------------------------------------------------- materials
class Nodes:
    """Short way to write a node tree."""

    def __init__(self, name):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.t = self.m.node_tree
        self.bsdf = next(n for n in self.t.nodes if n.type == "BSDF_PRINCIPLED")

    def put(self, socket, value):
        if isinstance(value, bpy.types.NodeSocket):
            self.t.links.new(value, socket)
        elif value is not None:
            socket.default_value = value

    def add(self, kind, inputs=(), out=0, **props):
        n = self.t.nodes.new(kind)
        for k, v in props.items():
            setattr(n, k, v)
        for k, v in dict(inputs).items():
            self.put(n.inputs[k], v)
        return n.outputs[out]

    def math(self, op, a, b=None, clamp=False):
        return self.add("ShaderNodeMath", {0: a} if b is None else {0: a, 1: b}, operation=op, use_clamp=clamp)

    def mix(self, f, a, b, mode="MIX"):
        n = self.t.nodes.new("ShaderNodeMix")
        n.data_type, n.blend_type = "RGBA", mode
        self.put(n.inputs[0], f)
        self.put(n.inputs[6], a)
        self.put(n.inputs[7], b)
        return n.outputs[2]

    def ramp(self, value, low, high):
        return self.add("ShaderNodeMapRange", {0: value, 1: low, 2: high}, interpolation_type="SMOOTHSTEP")

    def noise(self, scale, detail=4, stretch=None):
        where = self.add("ShaderNodeNewGeometry")
        if stretch:
            where = self.add("ShaderNodeMapping", {"Vector": where, "Scale": stretch})
        return self.add("ShaderNodeTexNoise", {"Vector": where, "Scale": scale, "Detail": detail})

    def image(self, name, scale, data=False, turn=0):
        uv = self.add("ShaderNodeMapping", {"Vector": self.add("ShaderNodeUVMap"), "Scale": (scale, scale, 1), "Rotation": (0, 0, math.radians(turn))})
        im = bpy.data.images.load(f"{TEX}/{name}_2k.jpg", check_existing=True)
        if data:
            im.colorspace_settings.name = "Non-Color"
        return self.add("ShaderNodeTexImage", {"Vector": uv}, image=im)

    def crease(self, distance):
        """1 in corners and gaps, 0 in the open."""
        return self.math("SUBTRACT", 1, self.add("ShaderNodeAmbientOcclusion", {"Distance": distance}, out=1, samples=8))

    def edge(self, radius):
        """1 on outer edges, where use rubs the surface."""
        round_ = self.add("ShaderNodeBevel", {"Radius": radius}, samples=6)
        flat = self.add("ShaderNodeNewGeometry", out=1)
        dot = self.add("ShaderNodeVectorMath", {0: round_, 1: flat}, out=1, operation="DOT_PRODUCT")
        return self.ramp(self.math("SUBTRACT", 1, dot), .02, .22)

    def finish(self, colour, rough, metal, height, strength, distance=.01):
        self.put(self.bsdf.inputs["Base Color"], colour)
        self.put(self.bsdf.inputs["Roughness"], rough)
        self.put(self.bsdf.inputs["Metallic"], metal)
        self.put(self.bsdf.inputs["Normal"], self.add("ShaderNodeBump", {"Height": height, "Strength": strength, "Distance": distance}))
        return self.m


MUD = (.115, .078, .047, 1)


def low(n, top):
    """1 near the ground: dry mud."""
    z = n.add("ShaderNodeSeparateXYZ", {0: n.add("ShaderNodeNewGeometry")}, out=2)
    z = n.math("ADD", z, n.math("MULTIPLY", n.math("SUBTRACT", n.noise(7), .5), .5))
    return n.math("SUBTRACT", 1, n.ramp(z, 0, top))


def wood(name, tint, scale=.42, pale=(.26, .135, .075, 1), plain=None):
    n = Nodes(name)
    grain = n.image("dark_wood_diff", scale)
    relief = n.image("rough_wood_disp", scale, data=True, turn=90)  # its grain runs upright
    c = n.mix(1, grain, tint, "MULTIPLY")
    if plain:
        c = n.mix(n.ramp(n.add("ShaderNodeRGBToBW", {0: grain}), .0, .12), tuple(v * .5 for v in plain[:3]) + (1,), plain)
    split = n.math("SUBTRACT", 1, n.ramp(n.add("ShaderNodeRGBToBW", {0: relief}), .22, .42))
    c = n.mix(n.math("MULTIPLY", split, .8), c, (.018, .009, .006, 1))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(2.3), .35, .7), .35), c, (.09, .035, .018, 1))
    c = n.mix(n.math("MULTIPLY", n.edge(.02), .55), c, pale)
    c = n.mix(n.math("MULTIPLY", n.ramp(n.crease(.10), .25, .85), .8), c, (.02, .012, .008, 1))
    c = n.mix(n.math("MULTIPLY", low(n, .55), .45), c, MUD)
    grey = n.add("ShaderNodeRGBToBW", {0: grain})
    h = n.math("ADD", n.math("MULTIPLY", grey, 1.2), n.math("MULTIPLY", n.add("ShaderNodeRGBToBW", {0: relief}), .5))
    return n.finish(c, n.add("ShaderNodeMapRange", {0: n.add("ShaderNodeRGBToBW", {0: n.image("dark_wood_rough", scale, True)}), 3: .5, 4: .8}), 0, h, .55)


def iron(name, dark, light, rust, tread=False, metal=.9):
    n = Nodes(name)
    broad = n.noise(2.6, 5)
    c = n.mix(n.ramp(broad, .3, .72), dark, light)
    fine = n.noise(60, 3, (1, .05, .05)) if not tread else n.noise(40, 3, (1, .04, .04))
    c = n.mix(n.math("MULTIPLY", n.ramp(fine, .5, .75), .22), c, light)
    # Rust: broad soft stains, broken up by a photograph of rusted plate.
    photo = n.add("ShaderNodeSeparateColor", {0: n.image("rusty_metal_02_diff", .55)}, out=1, mode="HSV")
    stain = n.math("MULTIPLY", n.ramp(n.noise(1.9 if tread else 3.1, 6), .42, .66), n.ramp(photo, .15, .6))
    stain = n.math("ADD", stain, n.math("MULTIPLY", n.ramp(n.crease(.05), .3, .9), .7), clamp=True)
    stain = n.math("MULTIPLY", stain, rust)
    rusty = n.mix(n.noise(14), (.075, .032, .016, 1), (.22, .095, .038, 1))
    worn = n.math("MULTIPLY", n.edge(.022), .8)
    c = n.mix(worn, c, (.50, .49, .47, 1))
    c = n.mix(stain, c, rusty)
    dirt = n.math("MULTIPLY", low(n, .42 if tread else .5), .75 if tread else .4)
    c = n.mix(dirt, c, MUD)
    dull = n.math("MAXIMUM", stain, dirt)
    rough = n.math("ADD", n.math("MULTIPLY", dull, .35), n.add("ShaderNodeMapRange", {0: broad, 3: .58, 4: .42}), clamp=True)
    dents = n.math("ADD", n.math("MULTIPLY", n.noise(9, 2), 1.4), n.math("MULTIPLY", stain, .25))
    return n.finish(c, rough, n.math("SUBTRACT", metal, n.math("MULTIPLY", dull, metal * .9)), dents, .45, .02)


def cord(name, colour, dark, turns):
    n = Nodes(name)
    uv = n.add("ShaderNodeUVMap")
    strands = n.add("ShaderNodeTexWave", {"Vector": n.add("ShaderNodeMapping", {"Vector": uv, "Scale": (1, 1.0, 1), "Rotation": (0, 0, .75)}), "Scale": turns, "Distortion": .6}, out=1)
    c = n.mix(n.math("MULTIPLY", strands, .5), dark, colour)
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(5), .4, .75), .35), c, (.12, .15, .2, 1))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.crease(.03), .35, .95), .75), c, (.006, .012, .03, 1))
    return n.finish(c, .85, 0, strands, .5, .004)


def paint(name, colour, dark):
    """Worn paint on iron: rubbed to the metal along the edges only."""
    n = Nodes(name)
    c = n.mix(n.ramp(n.noise(3, 5), .3, .75), dark, colour)
    bare = n.math("MULTIPLY", n.math("MULTIPLY", n.edge(.05), 4, clamp=True), n.ramp(n.noise(9, 5), .40, .52))
    chips = n.math("MULTIPLY", n.ramp(n.noise(6, 8), .64, .66), .8)
    bare = n.math("MAXIMUM", bare, chips)
    c = n.mix(n.math("MULTIPLY", n.ramp(n.crease(.06), .35, .9), .6), c, (.01, .02, .05, 1))
    c = n.mix(bare, c, (.26, .25, .24, 1))
    return n.finish(c, .55, n.math("MULTIPLY", bare, .7), n.math("ADD", n.math("MULTIPLY", n.noise(8, 2), .8), n.math("MULTIPLY", bare, -.25)), .3, .02)


def leather(name, colour, dark):
    n = Nodes(name)
    c = n.mix(n.ramp(n.noise(4, 6), .35, .75), colour, dark)
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(22, 5), .60, .70), .55), c, (.17, .085, .025, 1))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.crease(.10), .3, .95), .75), c, (.05, .026, .01, 1))
    return n.finish(c, .72, 0, n.math("ADD", n.noise(45, 4), n.math("MULTIPLY", n.noise(6, 3), 1.5)), .35, .012)


def stone(name, colour, dark):
    n = Nodes(name)
    c = n.mix(n.ramp(n.noise(7, 8), .3, .7), dark, colour)
    c = n.mix(n.math("MULTIPLY", n.ramp(n.crease(.08), .25, .9), .85), c, (.03, .027, .023, 1))
    return n.finish(c, .92, 0, n.noise(18, 10), .6, .02)


def worn_wood(name, colour, dark):
    """Pale bare wood of the roller, polished by the rope."""
    n = Nodes(name)
    c = n.mix(n.ramp(n.noise(9, 6, (.12, 1, 1)), .35, .7), colour, dark)
    c = n.mix(n.math("MULTIPLY", n.ramp(n.crease(.06), .3, .9), .8), c, (.05, .035, .02, 1))
    return n.finish(c, .6, 0, n.noise(30, 5, (.08, 1, 1)), .25, .008)


ORANGE = (.36, .125, .038, 1)
M = {
    "wood": wood("wood", (1, 1, 1, 1), .42, (.50, .27, .13, 1), ORANGE),
    "bright": wood("bright", (1, 1, 1, 1), .42, (.58, .32, .15, 1), (.45, .165, .046, 1)),
    "tower": wood("tower", (1, 1, 1, 1), .42, (.33, .17, .085, 1), (.185, .074, .032, 1)),
    "deep": wood("deep", (.8, .7, .66, 1)),
    "steel": iron("steel", (.085, .087, .092, 1), (.19, .19, .193, 1), .38),
    "tread": iron("tread", (.08, .082, .087, 1), (.18, .18, .183, 1), .48, True),
    "iron": iron("iron", (.062, .064, .07, 1), (.145, .147, .154, 1), .32),
    "stud": iron("stud", (.15, .15, .155, 1), (.27, .27, .27, 1), .3),
    "ball": iron("ball", (.09, .092, .1, 1), (.17, .172, .18, 1), .15),
    "blue": paint("blue", (.018, .068, .235, 1), (.011, .043, .155, 1)),
    "straw": leather("straw", (.62, .42, .155, 1), (.47, .285, .085, 1)),
    "stone": stone("stone", (.27, .262, .248, 1), (.135, .13, .122, 1)),
    "roller": worn_wood("roller", (.60, .50, .36, 1), (.44, .345, .23, 1)),
    "string": cord("string", (.16, .09, .05, 1), (.045, .026, .016, 1), 22),
}


# ---------------------------------------------------------------- shapes
def finish(name, verts, faces, mat, grain=None, uvs=None, bevel=0, uneven=0, smooth=True):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(v) for v in verts], [], faces)
    mesh.validate()
    o = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(o)
    o["part"] = PART
    mesh.materials.append(M[mat])
    if uvs is None:
        # Fix the outside, then lay the grain along `grain` on every face.
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.normals_make_consistent(inside=False)
        bpy.ops.object.mode_set(mode="OBJECT")
        o.select_set(False)
        g = Vector(grain or (1, 0, 0)).normalized()
        off = random.random() * 7, random.random() * 7
        layer = mesh.uv_layers.new()
        for p in mesh.polygons:
            u = g if abs(p.normal.dot(g)) < .8 else Vector((0, 0, 1)) if abs(g.z) < .7 else Vector((1, 0, 0))
            v = p.normal.cross(u).normalized()
            for i in p.loop_indices:
                q = mesh.vertices[mesh.loops[i].vertex_index].co
                layer.data[i].uv = (q.dot(u) + off[0], q.dot(v) + off[1])
    else:
        layer = mesh.uv_layers.new()
        for loop in mesh.loops:
            layer.data[loop.index].uv = uvs[loop.vertex_index]
    if smooth:
        for p in mesh.polygons:
            p.use_smooth = True
    if bevel:
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments, b.limit_method, b.angle_limit = bevel, 4, "ANGLE", math.radians(30)
        b.harden_normals = True
    if uneven:
        s = o.modifiers.new("s", "SUBSURF")
        s.subdivision_type, s.levels, s.render_levels = "SIMPLE", 3, 3
        t = bpy.data.textures.new(name, "CLOUDS")
        t.noise_scale = .22
        d = o.modifiers.new("d", "DISPLACE")
        d.texture, d.strength, d.texture_coords, d.mid_level = t, uneven, "GLOBAL", .5
    return o


def box(mat, x, y, z, grain=(1, 0, 0), bevel=.012, uneven=.012):
    v = [(a, b, c) for a in x for b in y for c in z]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return finish("box", v, f, mat, grain, bevel=bevel, uneven=uneven)


def plate(mat, x, outline, grain=(0, 1, 0), bevel=.012, uneven=.01):
    """A flat plate across x, its outline in (y, z)."""
    n = len(outline)
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    return finish("plate", [(s, y, z) for s in x for y, z in outline], f, mat, grain, bevel=bevel, uneven=uneven)


def band(mat, x, path, thick, bevel=.01, uneven=.006):
    """A flat strap of width x that follows a path in (y, z), thickness to its left."""
    pts = [Vector(p) for p in path]
    outer = []
    for i, p in enumerate(pts):
        a = (p - pts[i - 1]).normalized() if i else (pts[1] - p).normalized()
        b = (pts[i + 1] - p).normalized() if i < len(pts) - 1 else a
        t = (a + b).normalized()
        n = Vector((-t.y, t.x))
        outer.append(p + n * thick / max(.4, n.dot(Vector((-a.y, a.x)))))
    m = len(pts)
    v = [(s, *p) for s in x for p in pts + outer]
    f = []
    for i in range(m - 1):
        a, b, c, d = i, i + 1, i + m + 1, i + m
        k = 2 * m
        f += [(a, b, c, d), (a + k, d + k, c + k, b + k), (a, a + k, b + k, b), (d, c, c + k, d + k)]
    f += [(0, m, 3 * m, 2 * m), (m - 1, 3 * m - 1, 4 * m - 1, 2 * m - 1)]
    return finish("band", v, f, mat, (0, 0, 1), bevel=bevel, uneven=uneven)


def tube(mat, pts, radius, segs=24, axis=None, start=None):
    """A round bar along points; radius is a number or one per point. Closed ends.
    `axis` keeps the rings square to it, for turned shapes with steps; `start` is
    where the texture meets itself."""
    pts = [Vector(p) for p in pts]
    rs = radius if isinstance(radius, (list, tuple)) else [radius] * len(pts)
    verts, uvs, faces, along = [], [], [], random.random() * 5
    side = Vector(start) if start else None
    for i, p in enumerate(pts):
        t = Vector(axis) if axis else (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if side is None:
            side = t.cross(Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0))).normalized()
        side = (side - t * side.dot(t)).normalized()
        up = t.cross(side)
        along += (p - pts[i - 1]).length if i else 0
        for k in range(segs + 1):
            a = 2 * math.pi * k / segs
            verts.append(p + rs[i] * (math.cos(a) * side + math.sin(a) * up))
            uvs.append((along, k / segs * 2 * math.pi * max(rs)))
    w = segs + 1
    for i in range(len(pts) - 1):
        for k in range(segs):
            faces.append((i * w + k, i * w + k + 1, (i + 1) * w + k + 1, (i + 1) * w + k))
    faces += [tuple(range(segs - 1, -1, -1)), tuple((len(pts) - 1) * w + k for k in range(segs))]
    return finish("tube", verts, faces, mat, uvs=uvs)


def rod(mat, a, b, r, soft=None):
    """A straight round bar with rounded ends."""
    a, b = Vector(a), Vector(b)
    t, s = (b - a).normalized(), min(soft if soft is not None else r * .3, (b - a).length / 3)
    pts, rs = [], []
    for k in range(5):
        f = math.pi / 2 * k / 4
        pts.append(a + t * s * (1 - math.cos(f)))
        rs.append(max(.001, r - s + s * math.sin(f)))
    return tube(mat, pts + [b - (p - a) for p in reversed(pts)], rs + rs[::-1], 40)


def upright_grain(o):
    """Straight upright grain on the round faces of a wheel, across x."""
    layer = o.data.uv_layers[0].data
    for p in o.data.polygons:
        if abs(p.normal.x) > .7:
            for i in p.loop_indices:
                q = o.data.vertices[o.data.loops[i].vertex_index].co
                layer[i].uv = (q.z + 3.1, q.y)
    return o


def spline(points, steps):
    """Smooth curve through points of any size (Catmull-Rom)."""
    p = [Vector(points[0])] + [Vector(q) for q in points] + [Vector(points[-1])]
    out = []
    for i in range(1, len(p) - 2):
        for k in range(steps):
            t = k / steps
            out.append(.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t
                             + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    return out + [p[-2]]


def winding(mat, path, radii, thick, loose=.10):
    """Cord wound side by side round a path."""
    path = [Vector(p) for p in path]
    length = [0]
    for a, b in zip(path, path[1:]):
        length.append(length[-1] + (b - a).length)
    turns = round(length[-1] / (thick * 1.93))
    pts, side = [], None
    for k in range(turns * 28 + 1):
        s = length[-1] * k / (turns * 28)
        i = max(j for j in range(len(path) - 1) if length[j] <= s + 1e-9)
        f = (s - length[i]) / (length[i + 1] - length[i])
        c = path[i].lerp(path[i + 1], f)
        r = radii[i] + (radii[i + 1] - radii[i]) * f
        t = (path[i + 1] - path[i]).normalized()
        side = t.cross(Vector((0, 0, 1))).normalized()
        a = 2 * math.pi * k / 28
        wobble = 1 + loose * .5 * math.sin(k / 28 * 2.4) * math.sin(k / 28 * .7)
        pts.append(c + t * thick * .16 * math.sin(k / 28 * 3.1) + (r + thick * .8 * wobble) * (math.cos(a) * side + math.sin(a) * t.cross(side)))
    return tube(mat, pts, thick, 10)


def stud(mat, at, normal, r, high=.45):
    n = Vector(normal).normalized()
    steps = [math.pi / 2 * k / 6 for k in range(7)]
    return tube(mat, [Vector(at) - n * r * .3] + [Vector(at) + n * r * high * math.sin(f) for f in steps],
                [r] + [max(r * math.cos(f), .0005) for f in steps], 20)


def cut(outline, y0, y1):
    """The part of a convex (y, z) outline between two y."""
    for keep, at in ((lambda q: q[0] >= y0, y0), (lambda q: q[0] <= y1, y1)):
        out = []
        for a, b in zip(outline, outline[1:] + outline[:1]):
            if keep(a):
                out.append(a)
            if keep(a) != keep(b):
                f = (at - a[0]) / (b[0] - a[0])
                out.append((at, a[1] + f * (b[1] - a[1])))
        outline = out
    return outline


def rock(at, r, turn):
    """A rough stone: a ball pushed flat at random sides."""
    mesh = bpy.data.meshes.new("rock")
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)
    flats = [(Vector([random.gauss(0, 1) for _ in range(3)]).normalized(), random.uniform(.70, .92)) for _ in range(16)]
    shape = Vector((random.uniform(1.0, 1.25), random.uniform(.85, 1.05), random.uniform(.8, .95)))
    spin = Euler([random.uniform(-turn, turn) for _ in range(3)]).to_matrix()
    for v in bm.verts:
        for n, d in flats:
            over = v.co.dot(n) - d
            if over > 0:
                v.co -= n * over * .9
        v.co = Vector(at) + spin @ Vector([a * b * r for a, b in zip(v.co, shape)])
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new("rock", mesh)
    scene.collection.objects.link(o)
    o["part"] = PART
    mesh.materials.append(M["stone"])
    mesh.uv_layers.new()
    for p in mesh.polygons:
        p.use_smooth = True
    return o


def bolt(at, normal, r=.032):
    return stud("stud", at, normal, r, .8)


# ---------------------------------------------------------------- the machine
for side in (-1, 1):
    # 25-27 Wheels: wide drum, smooth steel tread, three planks in an iron rim, hub with a pointed pin.
    for y in (-1.38, 1.38):
        PART = "wheel" if side == 1 and y < 0 else "wheels"
        inner, outer = side * 1.27, side * 1.80
        prof = [(-.0, .40), (0, .47), (.004, .486), (.014, .496), (.03, .5), (.27, .502), (.51, .5), (.526, .496), (.536, .486), (.54, .47),
                (.54, .468), (.54, .412), (.54, .41), (.535, .402), (.525, .398), (.49, .398)]
        tread = tube("tread", [(inner + side * d, y, .5) for d, _ in prof], [r for _, r in prof], 128, (side, 0, 0), (0, .3, -1))
        for p in tread.data.polygons:  # the inner face lies flat on the texture
            if p.normal.x * side < -.7:
                for i in p.loop_indices:
                    q = tread.data.vertices[tread.data.loops[i].vertex_index].co
                    tread.data.uv_layers[0].data[i].uv = (q.y, q.z + 3.1)
        tilt = .35 if y < 0 else -.5
        c, s = math.cos(tilt), math.sin(tilt)
        round_ = [(.394 * math.cos(2 * math.pi * k / 72), .394 * math.sin(2 * math.pi * k / 72)) for k in range(72)]
        for lo, hi in ((-.40, -.137), (-.131, .131), (.137, .40)):
            piece = [(y + a * c - b * s, .5 + a * s + b * c) for a, b in cut(round_, lo, hi)]
            plate("bright", sorted((inner + side * .485, inner + side * (.518 + random.uniform(-.004, .004)))), piece, (0, -s, c), .007, 0)
        for i in range(12):
            a = math.pi / 12 + math.pi / 6 * i
            bolt((inner + side * .538, y + .44 * math.sin(a), .5 + .44 * math.cos(a)), (side, 0, 0), .024)
        rod("iron", (inner + side * .5, y, .5), (inner + side * .60, y, .5), .105, .02)
        pin = Vector((0, math.cos(.45), math.sin(.45)))
        mid = Vector((inner + side * .60, y, .5))
        tube("stud", [mid + pin * d for d in (-.215, -.19, -.12, -.05, 0, .05, .12, .19, .215)], [.004, .018, .034, .042, .044, .042, .034, .018, .004], 20)
        stud("stud", mid + Vector((side * .015, 0, 0)), (side, 0, 0), .05, .8)
        rod("iron", (inner + side * .02, y, .5), (inner - side * .03, y, .5), .15, .01)
        PART = "body"
        rod("iron", (side * .72, y, .5), (inner + side * .01, y, .5), .085)
        box("deep", sorted((side * .75, side * 1.0)), (y - .16, y + .16), (.38, .60), (0, 1, 0))
    PART = "body"
    # 19 Side beam.
    box("wood", sorted((side * .72, side * 1.02)), (-1.90, 1.90), (.55, .85), (0, 1, 0), .016)

    # 16 Half-moon plate: raised edge with rivets, a boss in four curved bars.
    cy, cz = -.45, .62
    moon = [(cy + .88 * math.cos(math.pi * i / 32), cz + .73 * math.sin(math.pi * i / 32)) for i in range(33)]
    X = lambda a, b: sorted((side * a, side * b))
    plate("iron", X(1.02, 1.12), [(cy + .88, .42)] + moon + [(cy - .88, .42)], bevel=.01, uneven=.004)
    path = [(cy + .88, .42)] + moon + [(cy - .88, .42)]
    band("iron", X(1.03, 1.165), path, .105, .012, .004)
    box("iron", X(1.04, 1.165), (cy - .87, cy + .87), (.42, .52), (0, 1, 0), .012, .004)
    for i in range(13):
        a = math.pi * (i + .15) / 12.3
        bolt((side * 1.162, cy + .828 * math.cos(a), cz + .678 * math.sin(a)), (side, 0, 0), .033)
    for i in range(5):
        bolt((side * 1.162, cy - .56 + .28 * i, .47), (side, 0, 0), .033)
    stud("stud", (side * 1.115, cy, .90), (side, 0, 0), .078, .85)
    for q in range(4):
        way = [math.radians(90 * q + 45 + d) for d in range(-33, 34, 3)]
        tube("stud", [(side * 1.128, cy + .20 * math.cos(a), .90 + .20 * math.sin(a)) for a in way], [.012] + [.026] * (len(way) - 2) + [.012], 14)

    # 14-15 Tower: a post that opens into four raking planks, two iron bands.
    tx = X(.73, 1.0)
    plate("tower", tx, [(-.72, 3.25), (-.28, 3.25), (-.22, 2.45), (-.16, 1.97), (-.82, 1.97), (-.78, 2.45)], (0, 0, 1), .014)
    for top, foot in (((-.82, -.66), (-1.30, -1.05)), ((-.645, -.50), (-.80, -.57)), ((-.48, -.335), (-.33, -.10)), ((-.32, -.16), (.15, .40))):
        plate("tower", [tx[0] + random.uniform(-.006, .006), tx[1] + random.uniform(-.006, .006)],
              [(top[0], 2.03), (top[1], 2.03), (foot[1], .84), (foot[0], .84)], (0, (foot[0] - top[0]) / 1.2, -1), .013)
    for z, lo, hi in ((1.95, -.905, -.07), (2.44, -.805, -.195)):
        box("iron", X(.70, 1.03), (lo, hi), (z - .055, z + .055), (0, 1, 0), .012, .005)
        for y in (lo + .07, (lo + hi) / 2, hi - .07):
            bolt((side * 1.028, y, z), (side, 0, 0), .026)
        bolt((side * .865, lo + .002, z), (0, -1, 0), .03)
        bolt((side * .865, hi - .002, z), (0, 1, 0), .03)
    # 1 Cap in the team colour, four round bolts on its outer side.
    plate("blue", X(.685, 1.045), [(-.80, 3.36), (-.745, 3.16), (-.255, 3.16), (-.20, 3.36), (-.285, 3.73), (-.715, 3.73)], (0, 0, 1), .014, .012)
    for y, z in ((-.635, 3.335), (-.365, 3.335), (-.60, 3.575), (-.40, 3.575)):
        stud("stud", (side * 1.04, y, z), (side, 0, 0), .062, .95)
    # 9 Ends of the main axle.
    rod("iron", (side * .99, -.5, 2.95), (side * 1.24, -.5, 2.95), .235, .03)
    rod("bright", (side * 1.2, -.5, 2.95), (side * 1.32, -.5, 2.95), .13, .015)

    # 18 Ends of the winch: bearing, disc, wooden end, lever pin.
    # The bearing is an open cradle: the disc turns in it with the levers.
    hollow = [(.68 + .194 * math.sin(a), 1.07 - .194 * math.cos(a)) for a in [math.radians(d) for d in range(-54, 55, 6)]]
    plate("iron", X(.78, .96), [(.52, .84)] + hollow + [(.84, .84)], (0, 1, 0), .006, 0)
    PART = "winch"
    rod("iron", (side * .77, .68, 1.07), (side * .97, .68, 1.07), .19, .025)
    rod("iron", (side * 1.0, .68, 1.07), (side * 1.25, .68, 1.07), .225, .03)
    rod("bright", (side * 1.22, .68, 1.07), (side * 1.36, .68, 1.07), .115, .015)
    rod("iron", (side * .87, .68, 1.2), (side * .87, .68, 1.84), .034)
    rod("iron", (side * .87, .68, 1.22), (side * .87, .68, 1.29), .058, .015)
    stud("stud", (side * .87, .68, 1.85), (0, 0, 1), .06, .9)
    stud("stud", (side * .87, .68, 1.86), (0, 0, -1), .06, .9)
    # 17 Roller in two pale halves with a gap.
    rod("roller", (side * .028, .68, 1.07), (side * .56, .68, 1.07), .172, .02)
    rod("iron", (side * .555, .68, 1.07), (side * .60, .68, 1.07), .182, .012)

PART = "winch"
rod("bright", (-1.3, .68, 1.07), (1.3, .68, 1.07), .11)  # one axle through roller, discs and ends
PART = "body"
# 8 Main axle with two iron collars.
rod("bright", (-1.0, -.5, 2.95), (1.0, -.5, 2.95), .118)
for x in (-.36, .36):
    rod("iron", (x - .065, -.5, 2.95), (x + .065, -.5, 2.95), .185, .02)
# 20 Three cross beams, open between them.
for y in (-1.10, -.36, .28):
    box("wood", (-.73, .73), (y - .11, y + .11), (.60, .83), bevel=.014)

# 21-24 End beams, armoured ends like a plough, corner plates, rings.
for s in (-1, 1):
    box("bright", (-.72, .72), sorted((s * 1.52, s * 1.84)), (.76, 1.12), bevel=.016)

    def face(z, y0, y1, z0, z1=.45):
        return y0 + (y1 - y0) * (z0 - z) / (z0 - z1)
    plate("steel", (-.72, .72), [(s * 1.80, 1.135), (s * 1.92, 1.135), (s * 1.99, .46), (s * 2.20, .30), (s * 2.16, .235), (s * 1.89, .40), (s * 1.82, .46)], (1, 0, 0), .014, .008)
    for z, xs in ((1.02, (-.54, -.27, 0, .27, .54)), (.81, (-.54, -.27, 0, .27, .54)), (.60, (-.54, -.27, 0, .27, .54))):
        for x in xs:
            bolt((x, s * (face(z, 1.92, 1.99, 1.135) - .002), z), (0, s, .1), .040)
    for side in (-1, 1):
        X = sorted((side * .69, side * 1.20))
        plate("steel", X, [(s * 1.50, 1.22), (s * 1.97, 1.22), (s * 2.07, .45), (s * 2.30, .285), (s * 2.255, .21), (s * 1.94, .37), (s * 1.50, .53)], (0, 0, 1), .022, .010)
        ring = s > 0 or side > 0  # in front only on the right of the picture
        for z in (.63, .50) if ring else (.98, .77, .56):
            for x in (.79, 1.10):
                bolt((side * x, s * (face(z, 1.97, 2.07, 1.22) - .002), z), (0, s, .12), .038)
        for y in (1.62, 1.86):
            bolt((side * 1.198, s * y, 1.02), (side, 0, 0), .034)
        if ring:
            x, y = side * .945, face(1.10, 1.97, 2.07, 1.22)
            box("iron", (x - .075, x + .075), sorted((s * (y - .03), s * (y + .03))), (1.02, 1.17), (0, 0, 1), .014, .004)
            for d in (-.045, .045):
                rod("stud", (x + d, s * (y + .01), 1.095), (x + d, s * (y + .105), 1.095), .024)
            rod("stud", (x - .06, s * (y + .095), 1.095), (x + .06, s * (y + .095), 1.095), .028)
            # Hangs from the staple and rests on the sloping plate.
            r, n = .155, 48
            tube("stud", [(x + r * math.sin(2 * math.pi * k / n), s * (y + .068 + .035 * (1 - math.cos(2 * math.pi * k / n)) / 2 + .02), 1.055 - r + r * math.cos(2 * math.pi * k / n)) for k in range(n + 1)], .036, 18)


# 2-4 Arm: wood, long iron plates over the axle, iron shoe with a raised hook and a ring.
PART = "arm"
along = Vector((0, 1, -.15)).normalized()
above = Vector((0, .15, 1)).normalized()


def arm(y):
    return 3.16 - .15 * (y + .5)


def beam(mat, y0, y1, w, h, bevel=.012):
    return plate(mat, (-w, w), [(y0, arm(y0) - h), (y1, arm(y1) - h), (y1, arm(y1) + h), (y0, arm(y0) + h)], along, bevel, .008)


beam("bright", -1.3, 2.45, .088, .100)
beam("iron", -1.45, .76, .120, .132, .014)
beam("iron", 2.20, 2.66, .120, .132, .014)
for i in range(9):
    y = -1.18 + .23 * i
    bolt((0, y, arm(y) + .130), above, .034)
    for s in (-1, 1):
        bolt((s * .118, y, arm(y)), (s, 0, 0), .032)
for s in (-1, 1):
    for y, d in ((2.28, .05), (2.43, -.05), (2.58, .05)):
        bolt((s * .118, y, arm(y) + d), (s, 0, 0), .030)
plate("iron", (-.065, .065), [(2.28, arm(2.28) + .10), (2.36, arm(2.36) + .25), (2.46, arm(2.46) + .315), (2.60, arm(2.60) + .30), (2.60, arm(2.60) + .235), (2.52, arm(2.52) + .21), (2.56, arm(2.56) + .10)], along, .016, .004)
for s in (-1, 1):
    bolt((s * .063, 2.44, arm(2.44) + .19), (s, 0, 0), .030)
plate("iron", (-.075, .075), [(2.60, arm(2.6) + .09), (2.80, arm(2.8) + .03), (2.86, arm(2.86) - .03), (2.80, arm(2.8) - .10), (2.60, arm(2.6) - .11)], along, .02, .004)
tip = Vector((0, 2.74, arm(2.74) - .10))
tube("stud", [tip + Vector((0, .055 * math.sin(a), -.045 + .055 * math.cos(a))) for a in [2 * math.pi * k / 32 for k in range(33)]], .018, 12)

# 10 Hinge: thick iron cross pin with wooden ends, two hangers.
P = Vector((0, -1.38, arm(-1.38) - .02))
rod("iron", P - Vector((.31, 0, 0)), P + Vector((.31, 0, 0)), .152, .025)
for x in (-.20, .20):
    rod("iron", P + Vector((x - .035, 0, 0)), P + Vector((x + .035, 0, 0)), .168, .012)
rod("bright", P - Vector((.40, 0, 0)), P + Vector((.40, 0, 0)), .085, .014)

PART = "weight"
# 11-13 Counterweight: wooden box, triangle over a round belly, iron along every edge, stones in front.
W, C = .56, Vector((-1.18, 2.52))
belly = [(C.x + .655 * math.cos(a), C.y + .60 * math.sin(a)) for a in [math.pi + math.pi * i / 24 for i in range(25)]]
outline = belly + [(-.53, 2.545), (-1.17, 2.965), (-1.18, 2.985), (-1.215, 2.985)]  # up into the boards of the slope: no gap
for lo, hi in ((-1.84, -1.52), (-1.515, -1.185), (-1.18, -.85), (-.845, -.52)):
    side_board = cut(outline, lo, hi)
    for s in (-1, 1):
        board = plate("bright", sorted((s * (W - .07), s * (W + random.uniform(-.004, .004)))), side_board, (0, 0, 1), .008, .006)
        if s < 0:  # away from a square dark stain of the photograph
            for q in board.data.uv_layers[0].data:
                q.uv.x += 1.1
state = random.getstate()  # the lining must not change the grain of later parts
for s in (-1, 1):  # a dark lining behind the side boards: no light through their joints
    plate("deep", sorted((s * (W - .10), s * (W - .068))), [(C.x + (y - C.x) * .97, C.y + (z - C.y) * .97) for y, z in belly] + outline[25:], (0, 0, 1), 0, 0)
random.setstate(state)
for i in range(0, 24, 3):  # boards across the belly
    pts = belly[i:i + 4]
    inside = [(C.x + (y - C.x) * .90, C.y + (z - C.y) * .90) for y, z in reversed(pts)]
    plate("bright", (-W + .012, W - .012), [(C.x + (y - C.x) * 1.002, C.y + (z - C.y) * 1.002) for y, z in pts] + inside, (1, 0, 0), .007, .006)
plate("deep", (-W + .06, W - .06), [(C.x + (y - C.x) * .93, C.y + (z - C.y) * .93) for y, z in belly] + [(-.56, 2.52), (-1.165, 2.935), (-1.20, 2.90)], (1, 0, 0), 0, 0)
for o in [o for o in scene.objects if o["part"] == "weight"]:  # the belly narrows downwards
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for z in (2.42, 2.34, 2.26, 2.18, 2.10, 2.02, 1.96):
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1))
    for v in bm.verts:
        v.co.x *= 1 - .24 * (max(0, 2.46 - v.co.z) / .54) ** 2.4
    bm.to_mesh(o.data)
    bm.free()
low_, high_ = Vector((0, -1.90, 2.50)), Vector((0, -1.235, 2.975))
up = (high_ - low_).normalized()
out = Vector((0, -up.z, up.y))
size = (high_ - low_).length


def slab(mat, x, lo, hi, d0, d1, bevel=.012):
    q = [low_ + up * lo + out * d0, low_ + up * hi + out * d0, low_ + up * hi + out * d1, low_ + up * lo + out * d1]
    return plate(mat, x, [(p.y, p.z) for p in q], (1, 0, 0), bevel, .005)


F = W + .055
slab("iron", (-F, F), -.02, .13, -.07, .055)
slab("iron", (-F, F), size - .11, size + .02, -.07, .055)
for s in (-1, 1):
    slab("iron", sorted((s * (F - .15), s * F)), .0, size, -.065, .062)
    for d in (.06, .24, .42, .60, .76):
        bolt(low_ + up * d + out * .06 + Vector((s * (F - .075), 0, 0)), out, .030)
for x in (-.28, 0, .28):
    bolt(low_ + up * .055 + out * .053 + Vector((x, 0, 0)), out, .030)
    if x:
        bolt(low_ + up * (size - .045) + out * .053 + Vector((x * .55, 0, 0)), out, .027)
slab("stone", (-W + .05, W - .05), .1, size - .08, -.10, -.06)
for row, (d, n) in enumerate(((.215, 4), (.40, 3), (.58, 4))):
    for i in range(n):
        x = (i - (n - 1) / 2) * .232 + random.uniform(-.014, .014)
        rock(low_ + up * (d + random.uniform(-.012, .012)) + out * random.uniform(-.05, -.015) + Vector((x, 0, 0)), random.uniform(.122, .138), .5)
# Rear slope: boards with an iron edge.
for lo, hi in ((0, .5), (.5, 1)):
    a, b = Vector((-.53, 2.53)).lerp(Vector((-1.16, 2.95)), lo), Vector((-.53, 2.53)).lerp(Vector((-1.16, 2.95)), hi)
    n = Vector((.55, .83)) * .035
    plate("bright", (-W + .01, W - .01), [tuple(a), tuple(b), tuple(b + n), tuple(a + n)], (1, 0, 0), .008, .005)
# The hangers close round the cross pin of the arm, over its collars.
hook = [(P.y + .176 * math.cos(a), P.z + .176 * math.sin(a)) for a in [math.radians(d) for d in range(200, -61, -10)]]
for s in (-1, 1):
    X = sorted((s * (W - .03), s * (W + .045)))
    plate("iron", X, [(-1.88, 2.465), (-.49, 2.465), (-.49, 2.565), (-1.88, 2.565)], bevel=.01, uneven=.004)  # where triangle and belly meet
    band("iron", X, [(-.49, 2.54), (-1.13, 2.965), (-1.22, 2.965)], -.085, .01, .004)
    for y in (-1.72, -1.45, -1.18, -.91, -.62):
        bolt((s * (W + .043), y, 2.515), (s, 0, 0), .028)
    for f in (.25, .6):
        q = Vector((-.49, 2.54)).lerp(Vector((-1.13, 2.965)), f)
        bolt((s * (W + .043), q.x - .02, q.y - .035), (s, 0, 0), .024)
    rod("iron", (s * (W - .02), -1.18, 2.80), (s * (W + .085), -1.18, 2.80), .125, .018)  # peg in its ring
    rod("bright", (s * W, -1.18, 2.80), (s * (W + .135), -1.18, 2.80), .078, .012)
    band("iron", sorted((s * .165, s * .235)), [(-1.365, 2.955), (-1.45, 3.07)] + hook, .028, .007, 0)
    bolt((s * .20, -1.415, 3.035), out, .024)
box("iron", (-F, F), (-.55, -.46), (2.465, 2.565), (1, 0, 0), .01, .004)

PART = "sling"
# 5 Cord: two strands twisted, from the ring to the neck of the pouch.
top, neck = tip + Vector((0, 0, -.085)), tip + Vector((0, 0, -.56))
for phase in (0, math.pi):
    tube("string", [top.lerp(neck, k / 60) + .015 * Vector((math.cos(k * .42 + phase), math.sin(k * .42 + phase), 0)) for k in range(61)], .0185, 10)
tube("string", [top + Vector((0, .03 * math.sin(a), .025 + .035 * math.cos(a))) for a in [2 * math.pi * k / 24 for k in range(25)]], .015, 10)
winding("string", [neck + Vector((0, .0, .05)), neck + Vector((.0001, 0, -.05))], [.036, .046], .013)
# 6 Sling: teardrop pouch, open behind.
H, R = 1.36, .345


def drop(t):
    """Radius of the pouch, t = 0 at the neck, 1 at the bottom."""
    return R * max(.0, math.sin(math.pi * t ** 1.62)) ** .80 + .035 * (1 - t) ** 3


rows, cols = 64, 72
verts, uvs, faces = [], [], []
def gap(t):
    f = (t - .17) / (.945 - .17)
    return 0 if not 0 < f < 1 else 1.12 * math.sin(math.pi * f ** 1.1) ** .55
for i in range(rows + 1):
    t = i / rows * .995
    w = max(gap(t), .012)
    for j in range(cols + 1):
        a = math.pi / 2 + w + (2 * math.pi - 2 * w) * j / cols
        r = drop(t)
        verts.append(neck + Vector((r * math.cos(a), r * math.sin(a), -H * t)))
        uvs.append((a * R, t * H))
for i in range(rows):
    for j in range(cols):
        q = i * (cols + 1) + j
        faces.append((q, q + cols + 1, q + cols + 2, q + 1))
pouch = finish("pouch", verts, faces, "straw", uvs=uvs)
thick = pouch.modifiers.new("t", "SOLIDIFY")
thick.thickness, thick.offset = .035, 0
edge_l, edge_r = ([Vector(verts[i * (cols + 1) + j]) for i in range(rows + 1) if .15 < i / rows * .995 < .955] for j in (0, cols))
tube("straw", edge_l + edge_r[::-1] + edge_l[:1], .030, 14)  # rolled hem
for k in range(17):  # seam in front
    t = .08 + .86 * k / 16
    at = neck + Vector((0, -drop(t) - .016, -H * t))
    tube("string", [at + Vector((-.026, .004, .008)), at + Vector((0, -.008, 0)), at + Vector((.026, .004, -.008))], .0075, 8)
seam = [neck + Vector((0, -drop(.03 + .93 * k / 60) - .014, -H * (.03 + .93 * k / 60))) for k in range(61)]
tube("string", seam, .006, 8)

PART = "ball"  # 7
centre = neck + Vector((0, .055, -H * .735))
r = .272
steps = [math.pi * k / 48 for k in range(49)]
tube("ball", [centre + Vector((0, 0, r * math.cos(f))) for f in steps], [max(r * math.sin(f), .0008) for f in steps], 72, (0, 0, -1))

# ---------------------------------------------------------------- picture
world = bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = True
t = world.node_tree
t.nodes.clear()
sky = t.nodes.new("ShaderNodeTexGradient")
co = t.nodes.new("ShaderNodeTexCoord")
mp = t.nodes.new("ShaderNodeMapping")
mp.inputs["Rotation"].default_value = (0, math.radians(90), 0)
mp.inputs["Location"].default_value = (.5, 0, 0)
mp.inputs["Scale"].default_value = (.5, .5, .5)
bg, outw = t.nodes.new("ShaderNodeBackground"), t.nodes.new("ShaderNodeOutputWorld")
ramp = t.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].color = (.16, .155, .15, 1)
ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
for a, b in ((co.outputs["Generated"], mp.inputs[0]), (mp.outputs[0], sky.inputs[0]), (sky.outputs[0], ramp.inputs[0]), (ramp.outputs[0], bg.inputs[0]), (bg.outputs[0], outw.inputs[0])):
    t.links.new(a, b)
bg.inputs[1].default_value = .7

PARTS = ("body", "winch", "wheel", "arm", "weight", "sling", "ball")
WHOLE = {"front": ((0, 0, 1.86), 4.36), "corner": ((0, .38, 1.62), 5.9), "rear": ((0, .38, 1.62), 5.9)}
TURNS = {"front": (0, 0), "left": (0, 90), "back": (0, 180), "right": (0, 270), "corner": (38, 35), "rear": (38, 215)}

lights = []
for angle, high, size in ((-.75, .85, 4), (.8, .5, 5), (0, .05, 6)):
    light = bpy.data.lights.new("soft", "AREA")
    light.size = size
    o = bpy.data.objects.new("soft", light)
    scene.collection.objects.link(o)
    lights.append((o, angle, high))
cam = bpy.data.cameras.new("cam")
cam.type = "ORTHO"
eye = bpy.data.objects.new("cam", cam)
scene.collection.objects.link(eye)
scene.camera = eye


def aim(part, view):
    """Show one part and put camera and lights round it; one size for all its sides."""
    frame = Matrix.Identity(3)
    shown = [o for o in scene.objects if o.type == "MESH" and (part in ("", "all") or o["part"] == part)]
    for o in scene.objects:
        if o.type == "MESH":
            o.hide_render = o not in shown
    if not part and view in WHOLE:
        middle, ortho = WHOLE[view]
        middle = Vector(middle)
    else:
        deps = bpy.context.evaluated_depsgraph_get()
        corners = [frame.inverted() @ (o.matrix_world @ Vector(c)) for o in shown for c in o.evaluated_get(deps).bound_box]
        lo, hi = (Vector([f(c[i] for c in corners) for i in range(3)]) for f in (min, max))
        middle, ortho = frame @ ((lo + hi) / 2), max(hi - lo) / .88
        if view in ("corner", "rear"):
            ortho = (hi - lo).length / .92
    pitch, turn = (math.radians(a) for a in TURNS[view])

    def place(o, angle, high, dist):
        a = turn + angle
        spot = Vector((math.sin(a) * math.cos(high), -math.cos(a) * math.cos(high), math.sin(high)))
        look = (-spot).to_track_quat("-Z", "Y").to_matrix()
        o.matrix_world = Matrix.LocRotScale(middle + frame @ spot * dist, frame @ look, None)

    flat = part not in ("", "all")  # even light on the parts: Tripo reads shadows as shape
    ramp.color_ramp.elements[0].color = (.62, .61, .60, 1) if flat else (.16, .155, .15, 1)
    for (o, angle, high), power in zip(lights, (430, 260, 200) if flat else (760, 300, 120)):
        o.data.energy = power
        place(o, angle, high, 7)
    place(eye, 0, pitch, 20)
    cam.ortho_scale = ortho


scene.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
for kind in ("OPTIX", "HIP", "CUDA"):
    try:
        prefs.compute_device_type = kind
        prefs.get_devices()
        if any(d.type == kind for d in prefs.devices):
            for d in prefs.devices:
                d.use = d.type == kind
            scene.cycles.device = "GPU"
            break
    except TypeError:
        continue
print("DEVICE", scene.cycles.device)
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
scene.render.film_transparent = True
scene.render.resolution_x = scene.render.resolution_y = PIXELS
scene.view_settings.view_transform = "Standard"
for picture in VIEW.split(","):
    part, _, view = picture.rpartition(":")
    aim(part, view)
    scene.render.filepath = f"{OUT}/{part + '-' if part else ''}{view}.png"
    bpy.ops.render.render(write_still=True)
