"""Final concept of the Dwarf Ballista, modelled and rendered in Blender (T301), and
its parts, each from four sides (T305).

    blender -b --factory-startup -P build_front.py -- <textures> <out_dir> [pictures] [pixels] [samples]

`pictures`: front, corner or rear of the whole machine, or a list like
`wheel:front,wheel:left,all:back,body:corner`; the parts are in PARTS. Left is the
machine's own left (its front points to the left of the picture).

The picture tool refused the strict front of this weapon, so the machine of option A
(VA01) is built here part by part from wbc2-details.md; the numbers in the comments
are its rows. Units are wheel diameters (0.75 m), front -Y, ground at 0, places
from scale/blockout.py. `corner` and `rear` are the views of the option sheet.
Textures (Poly Haven, CC0, 2k jpg): dark_wood_diff, dark_wood_rough,
rough_wood_disp, rusty_metal_02_diff.
"""
import math
import random
import sys

import bpy
from mathutils import Matrix, Vector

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


M = {
    "wood": wood("wood", (1.15, 1.0, .95, 1)),
    "deep": wood("deep", (.8, .7, .66, 1)),
    "bow": wood("bow", (.85, .72, .66, 1), .5),
    "pale": wood("pale", (1, 1, 1, 1), .5, (.55, .36, .2, 1), (.62, .40, .21, 1)),
    "steel": iron("steel", (.085, .085, .087, 1), (.225, .222, .218, 1), .9),
    "tread": iron("tread", (.08, .08, .082, 1), (.215, .212, .207, 1), .95, True),
    "iron": iron("iron", (.055, .056, .06, 1), (.15, .15, .155, 1), .6),
    "head": iron("head", (.07, .071, .075, 1), (.21, .21, .215, 1), .5, metal=.45),
    "blue": cord("blue", (.030, .105, .34, 1), (.012, .042, .15, 1), 22),
    "string": cord("string", (.13, .10, .075, 1), (.04, .03, .022, 1), 22),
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


# ---------------------------------------------------------------- the machine
for side in (-1, 1):
    # 17-19 Wheels: wide drum, steel tread, sunken disc, plank, studs, hub.
    for y in (-1.12, 1.13):
        PART = "wheel" if side == 1 and y < 0 else "wheels"
        inner, outer = side * .80, side * 1.30
        prof = [(0, .40), (0, .486), (.012, .5), (.05, .5), (.25, .503), (.45, .5), (.488, .5), (.5, .486), (.5, .43)]
        a0 = -math.pi / 2 + side * .16 + (.5 if y > 0 else 0)  # the seam of the tread, turned a little to the front
        lap = a0 - .06
        tube("tread", [(inner + side * d, y, .5) for d, _ in prof], [r for _, r in prof], 128, (side, 0, 0), (0, math.sin(lap), math.cos(lap)))
        upright_grain(rod("wood", (outer - side * .1, y, .5), (outer + side * .018, y, .5), .468, .012))
        tube("wood", [(outer + side * d, y, .5) for d in (0, .03, .036, .036, .03, 0)], [.465, .465, .455, .40, .39, .385], 96, (side, 0, 0))
        box("wood", sorted((outer, outer + side * .042)), (y - .085, y + .085), (.12, .88), (0, 0, 1))
        rod("iron", (outer - side * .1, y, .5), (outer + side * .115, y, .5), .105, .018)
        rod("iron", (outer, y, .5), (outer + side * .05, y, .5), .135, .012)
        for i in range(12):
            a = math.pi / 12 + math.pi / 6 * i
            stud("iron", (outer + side * .032, y + .425 * math.sin(a), .5 + .425 * math.cos(a)), (side, 0, 0), .026, .8)
        for k in range(4):
            stud("steel", (inner + side * (.07 + .12 * k), y + .5 * math.sin(a0), .5 + .5 * math.cos(a0)), (0, math.sin(a0), math.cos(a0)), .016)
    PART = "body"
    rod("iron", (side * .60, -1.12, .5), (side * .84, -1.12, .5), .07)
    rod("iron", (side * .60, 1.13, .5), (side * .84, 1.13, .5), .07)

    PART = "body"
    # 11-13 Side beam, its straps, the pale peg.
    beam = sorted((side * .62, side * .78))
    box("wood", beam, (-1.50, 1.70), (.60, 1.10), (0, 1, 0))
    for y, w in ((-1.33, .13), (-.60, .26), (.18, .13), (.55, .13), (1.62, .14)):
        box("iron", (beam[0] - .022, beam[1] + .022), (y - w / 2, y + w / 2), (.575, 1.125), (0, 0, 1), .01, .006)
        for z in (.68, 1.0):
            stud("iron", (side * .802, y, z), (side, 0, 0), .018)
    rod("pale", (side * .76, -.94, 1.02), (side * .89, -.94, 1.02), .062, .012)

    # 7-9 Cheek: wooden plate, broad steel strap up the front edge and over the top, pivot.
    cheek = sorted((side * .34, side * .50))
    plate("wood", cheek, [(-1.27, .8), (-.908, 1.508), (-.857, 1.611), (-.803, 1.657), (-.741, 1.68), (-.518, 1.68), (-.436, 1.648), (-.355, 1.578), (.12, 1.2), (.12, .8)])
    band("steel", (cheek[0] - .028, cheek[1] + .028),
         [(-1.262, .8), (-.90, 1.505), (-.85, 1.605), (-.80, 1.65), (-.74, 1.672), (-.52, 1.672), (-.44, 1.64), (-.36, 1.575)], .036)
    for q in ((-1.15, 1.02), (-.955, 1.40)):
        for dx in (-.055, .055):
            stud("steel", (side * .42 + dx, q[0] - .035, q[1] + .018), (0, -.89, .46), .019)
    rod("iron", (cheek[0] - .015, -.55, 1.36), (cheek[1] + .015, -.55, 1.36), .13, .01)
    rod("steel", (cheek[0] - .03, -.55, 1.36), (cheek[1] + .03, -.55, 1.36), .07, .01)

    # 16 Bearing and crank of the winch.
    box("wood", (beam[0] - .01, beam[1] + .01), (1.28, 1.56), (1.09, 1.25), (0, 1, 0))
    box("iron", (beam[0] - .03, beam[1] + .03), (1.35, 1.49), (1.08, 1.285), (0, 1, 0), .012, .004)
    PART = "winch"
    rod("iron", (side * .93, 1.42, 1.16), (side * .93, 1.40, 1.36), .038)
    rod("iron", (side * .93, 1.40, 1.355), (side * 1.03, 1.40, 1.36), .034)
    rod("iron", (side * .885, 1.42, 1.16), (side * .975, 1.42, 1.16), .062, .012)

    PART = "bow"
    # 2-3 Bow limb and its binding.
    limb = spline([(0, -1.66, 2.305, .098), (.13, -1.655, 2.302, .104), (.50, -1.59, 2.27, .100),
                   (.78, -1.42, 2.175, .086), (1.0, -1.17, 2.045, .068), (1.13, -.98, 1.945, .052), (1.175, -.90, 1.935, .05)], 12)
    pts = [Vector((side * p[0], p[1], p[2])) for p in limb]
    end = pts[-1] + (pts[-1] - pts[-3]).normalized() * .02
    if side == 1:  # one piece from tip to tip
        whole, thick = pts + [end], [p[3] for p in limb] + [.028]
        tube("bow", [Vector((-p.x, p.y, p.z)) for p in whole[:0:-1]] + whole, thick[:0:-1] + thick, 40)
    tube("deep", pts[-14:-9], [limb[i][3] + .004 for i in range(-14, -9)], 32)
    bound = [i for i, p in enumerate(limb) if .145 <= p[0] <= .53]
    winding("blue", [pts[i] for i in bound], [limb[i][3] for i in bound], .0125)
    # 4 String: from the notch at the tip to the lock.
    notch, hook = pts[-6], Vector((side * .03, .36, 1.40))
    winding("string", [notch - Vector((side * .02, 0, 0)), notch + Vector((side * .022, .01, -.012))], [.054, .052], .011)
    way = [notch.lerp(hook, k / 160) + Vector((0, .05 * (1 - k / 160), 0)) for k in range(161)]
    for phase in (0, math.pi):
        tube("string", [p + .0085 * Vector((0, math.cos(k * .55 + phase), math.sin(k * .55 + phase))) for k, p in enumerate(way)], .0105, 8)

PART = "body"
# 10 Front wall: five planks, four straps folded over the top edge, rivets.
box("deep", (-.75, .75), (-1.56, -1.49), (.40, 1.085), bevel=.004, uneven=0)
edges = [.385, .53, .672, .815, .957, 1.10]
for a, b in zip(edges, edges[1:]):
    box("wood", (-.785, .785), (-1.66 + random.uniform(-.006, .006), -1.50), (a + .004, b - .004), (1, 0, 0), .011, .016)
for x in (-.70, -.235, .235, .70):
    band("steel", (x - .088, x + .088), [(-1.668, .355), (-1.668, 1.06), (-1.655, 1.092), (-1.625, 1.108), (-1.53, 1.108), (-1.50, 1.09), (-1.492, 1.05), (-1.492, .7)], .034, .008, .007)
    for z in (.42, .74, 1.02):
        for dx in ((-.05, .05) if z != .74 else (0,)):
            stud("steel", (x + dx, -1.70, z), (0, -1, 0), .02)
# 14 Floor.
box("deep", (-.62, .62), (.42, .60), (.66, .84))
for y in (.85, 1.18, 1.62):
    box("wood", (-.62, .62), (y - .10, y + .10), (.76, .92))

PART = "winch"
# 15 Winch.
rod("steel", (-.92, 1.42, 1.16), (.92, 1.42, 1.16), .048)
rod("deep", (-.52, 1.42, 1.16), (.52, 1.42, 1.16), .085)
winding("blue", [(-.47, 1.42, 1.16), (0, 1.42, 1.16), (.47, 1.42, 1.16)], [.085, .09, .085], .0145)
for s in (-1, 1):
    rod("steel", (s * .48, 1.42, 1.16), (s * .56, 1.42, 1.16), .125, .012)

PART = "stock"
# 5 Stock: wedge with two rails that leave the groove for the bolt.
slope = Vector((0, -2.2, 1.15)).normalized()
over = Vector((0, slope.z, -slope.y))
rear = Vector((0, .45, 1.24))
for x in ((-.125, -.001), (.001, .125)):  # two halves
    plate("wood", x, [(.45, 1.12), (.45, 1.20), (-1.735, 2.342), (-1.75, 2.10), (-1.15, 1.48), (-.35, 1.30)], slope, .014, .012)
for s in (-1, 1):
    a, b = rear - over * .06, rear + slope * 2.482 - over * .06
    x = sorted((s * .045, s * .128))
    plate("wood", x, [(q.y, q.z) for q in (a, b, b + over * .085, a + over * .085)], slope, .012, .008)
# 6 Lock: block, forks, ring, levers, post.
box("iron", (-.165, .165), (.36, .60), (1.08, 1.36), (0, 1, 0), .02, .01)
PART = "body"  # the post stays on the floor
rod("wood", (0, .50, .84), (0, .50, 1.10), .075)
PART = "stock"
for s in (-1, 1):
    tube("iron", spline([(s * .13, .50, 1.30), (s * .20, .50, 1.32), (s * .245, .50, 1.39), (s * .25, .50, 1.47)], 8), .034, 20)
    stud("iron", (s * .25, .50, 1.47), (0, 0, 1), .046, .9)
    tube("iron", spline([(s * .07, .42, 1.34), (s * .075, .36, 1.44), (s * .06, .28, 1.47)], 8), .022, 16)
tube("iron", [(.06 * math.cos(a), .64, 1.13 + .06 * math.sin(a)) for a in [2 * math.pi * k / 40 for k in range(41)]], .014, 12)

PART = "bolt"
# 1 Bolt: shaft, socket, head with a middle ridge and two barbs.
lift = over * .045
shaft_end = rear + slope * 3.05 + lift
rod("bow", rear + slope * .1 + lift, shaft_end, .046)
tube("head", [shaft_end - slope * .10, shaft_end - slope * .085, shaft_end + slope * .10, shaft_end + slope * .2], [.052, .06, .056, .04], 28)
base = shaft_end + slope * .02


def head(outline, ridge):
    """Flat blade in the plane of x and the bolt, thick in the middle line."""
    n = len(outline)
    v = [base + Vector((x, 0, 0)) + slope * d for x, d in outline]
    v += [base + slope * d + over * h for d, h in ridge] + [base + slope * d - over * h for d, h in ridge]
    r = len(ridge)
    f = []
    for off, flip in ((n, False), (n + r, True)):
        for (i, j), (p, q) in zip(((0, 1), (1, 2), (2, 3)), ((0, 1), (1, 2), (2, 3))):
            for quad in ((i, j, off + q, off + p), (n - 1 - i, off + p, off + q, n - 1 - j)):
                f.append(quad[::-1] if flip else quad)
    return finish("head", v, f, "head", tuple(slope), smooth=False, bevel=.004)


# Right edge from the barb to the point, then the left edge back.
right = [(.052, .13), (.175, -.17), (.098, .24), (.004, .76)]
head(right + [(-x, d) for x, d in reversed(right)], [(.12, .060), (.15, .064), (.26, .060), (.76, .004)])

# What holds the machine together and the approved front hides (T305, ours: WBC2 does
# not show the underside). Made last, so the random grain of the rest stays the same.
PART = "body"
for y in (-1.10, -.02):  # beams that carry the cheeks
    box("deep", (-.63, .63), (y - .11, y + .11), (.62, .81))
for y in (-1.12, 1.13):  # axle beams
    box("deep", (-.70, .70), (y - .10, y + .10), (.42, .63))
for side in (-1, 1):  # inner face of the wheels
    for y in (-1.12, 1.13):
        PART = "wheel" if side == 1 and y < 0 else "wheels"
        upright_grain(rod("deep", (side * .81, y, .5), (side * .792, y, .5), .45, .004))
        rod("iron", (side * .80, y, .5), (side * .775, y, .5), .13, .01)
PART = "body"  # fills the slits between the planks and the straps, seen from the side
for x in (-.70, -.235, .235, .70):
    box("deep", (x - .07, x + .07), (-1.669, -1.50), (.40, 1.10), bevel=.004, uneven=0)
PART = "stock"  # and the one between its two halves
plate("deep", (-.012, .012), [(.44, 1.13), (.44, 1.19), (-1.715, 2.31), (-1.725, 2.115), (-1.14, 1.50), (-.35, 1.32)], slope, 0, 0)
# 9 Pivot: the axle between the cheeks and its iron shoe under the stock
rod("iron", (-.345, -.55, 1.36), (.345, -.55, 1.36), .055, .01)
box("iron", (-.15, .15), (-.66, -.44), (1.29, 1.45), (1, 0, 0), .015, .006)
tube("iron", spline([(0, .57, 1.20), (0, .625, 1.21), (0, .655, 1.19), (0, .64, 1.165)], 8), .016, 12)  # staple of the ring
PART = "bow"  # the string goes round the hook of the lock in one piece
tube("string", spline([(-.03, .36, 1.40), (-.015, .372, 1.394), (.015, .372, 1.394), (.03, .36, 1.40)], 8), .019, 12)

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

PARTS = ("body", "stock", "bow", "winch", "wheel", "bolt")
WHOLE = {"front": ((0, 0, 1.46), 3.5), "corner": ((0, -.35, 1.2), 5.3), "rear": ((0, -.6, 1.4), 5.3)}
TURNS = {"front": (0, 0), "left": (0, 90), "back": (0, 180), "right": (0, 270), "corner": (38, 35), "rear": (38, 215)}
# The bolt is seen upright, its flat blade to the front; every other part as it sits.
UPRIGHT = Matrix((-Vector((1, 0, 0)), -over, slope)).transposed()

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
    frame = UPRIGHT if part == "bolt" else Matrix.Identity(3)
    shown = [o for o in scene.objects if o.type == "MESH" and (part == "all" or o["part"] == part)]
    for o in scene.objects:
        if o.type == "MESH":
            o.hide_render = o not in shown
    if part == "all" and view in WHOLE:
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

    flat = part != "all"  # even light on the parts: Tripo reads shadows as shape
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
    aim(part or "all", view)
    scene.render.filepath = f"{OUT}/{part + '-' if part else ''}{view}.png"
    bpy.ops.render.render(write_still=True)
