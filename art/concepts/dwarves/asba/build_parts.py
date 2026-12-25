"""The parts of the Battering Ram, modelled and rendered in Blender, each from four sides (T337).

    blender -b --factory-startup -P build_parts.py -- <textures> <out_dir> [pictures] [pixels] [samples]

`pictures` is a list like `body:front,wheel:left,all:corner`; the parts are in PARTS.
Left is the machine's own left (its front points to the left of the picture). `face` is
the front filling the picture; the four sides of a part share one size.

VA02 (`concept/character`) is rebuilt part by part; the numbers in the comments are the
rows of wbc2-details.md. Units are wheel diameters (0.68 m), front -Y, ground at 0.
The beast head is not here: it is drawn (head-*-prompt.txt). Materials, shapes and
picture come from ../ballista/build_front.py (T301).
Textures (Poly Haven, CC0, 2k jpg): dark_wood_diff, dark_wood_rough, rough_wood_disp,
rusty_metal_02_diff, bark_brown_02_diff, bark_brown_02_disp.
"""
import math
import random
import sys

import bpy
import numpy as np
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
    dents = n.math("ADD", n.math("ADD", n.math("MULTIPLY", n.noise(9, 2), 1.4), n.math("MULTIPLY", n.noise(30, 3), .5)), n.math("MULTIPLY", stain, .25))
    return n.finish(c, rough, n.math("SUBTRACT", metal, n.math("MULTIPLY", dull, metal * .9)), dents, .45, .02)


def cord(name, colour, dark):
    """Twisted fibres along the strand."""
    n = Nodes(name)
    uv = n.add("ShaderNodeMapping", {"Vector": n.add("ShaderNodeUVMap"), "Scale": (1.2, 9, 1), "Rotation": (0, 0, .5)})
    fibre = n.add("ShaderNodeTexNoise", {"Vector": uv, "Scale": 26, "Detail": 3})
    c = n.mix(n.ramp(fibre, .35, .65), dark, colour)
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(4), .45, .75), .3), c, (.20, .12, .05, 1))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.crease(.04), .35, .95), .8), c, (.035, .02, .009, 1))
    return n.finish(c, .9, 0, fibre, .6, .006)


def paint(name, colour, under):
    """Worn flat paint: the team colour, or the white half of the shields."""
    n = Nodes(name)
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(5, 5), .35, .75), .3), colour, tuple(v * .6 for v in colour[:3]) + (1,))
    chips = n.math("MULTIPLY", n.ramp(n.noise(22, 5), .63, .70), .75)
    c = n.mix(n.math("ADD", chips, n.math("MULTIPLY", n.edge(.015), .5), clamp=True), c, under)
    c = n.mix(n.math("MULTIPLY", n.ramp(n.crease(.04), .3, .9), .6), c, (.03, .025, .02, 1))
    return n.finish(c, .62, 0, n.noise(9, 3), .3, .01)


def bark(name):
    n = Nodes(name)
    high = n.add("ShaderNodeRGBToBW", {0: n.image("bark_brown_02_disp", 1, True)})
    photo = n.add("ShaderNodeRGBToBW", {0: n.image("bark_brown_02_diff", 1)})
    c = n.mix(n.ramp(high, BARK_LOW, BARK_HIGH), (.020, .009, .006, 1), (.25, .098, .054, 1))
    c = n.mix(.55, c, n.mix(1, c, n.mix(n.ramp(photo, .02, .22), (.35, .35, .35, 1), (1.5, 1.5, 1.5, 1)), "MULTIPLY"))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(2.5), .45, .75), .35), c, (.12, .055, .035, 1))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.crease(.05), .35, .95), .7), c, (.012, .006, .004, 1))
    return n.finish(c, .88, 0, high, .6, .02)


def sawn(name):
    """End grain: rings round the axis of the log."""
    n = Nodes(name)
    p = n.add("ShaderNodeSeparateXYZ", {0: n.add("ShaderNodeNewGeometry")})
    z = n.math("SUBTRACT", p.node.outputs[2], LOG_Z + .01)
    r = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", p, p), n.math("MULTIPLY", z, z)))
    r = n.math("ADD", r, n.math("MULTIPLY", n.noise(3, 4), .11))
    ring = n.math("ADD", n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", r, 210)), .5), .5)
    c = n.mix(n.math("MULTIPLY", ring, .55), (.52, .29, .13, 1), (.27, .125, .05, 1))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(4, 4), .4, .75), .35), c, (.22, .10, .045, 1))
    return n.finish(c, .8, 0, ring, .25, .004)


LOG_Z, LOG_R, POLE_Z = 1.42, .285, 2.57
# Height of the bark, also used as real relief on the trunk.
relief = bpy.data.images.load(f"{TEX}/bark_brown_02_disp_2k.jpg")
relief.colorspace_settings.name = "Non-Color"
TILE = relief.size[0]
deep = np.empty(TILE * TILE * relief.channels, "f")
relief.pixels.foreach_get(deep)
deep = deep.reshape(TILE, TILE, -1)[..., 0]
wave = np.hypot(*np.meshgrid(np.fft.fftfreq(TILE, 1 / TILE), np.fft.fftfreq(TILE, 1 / TILE)))
fine = np.fft.ifft2(np.fft.fft2(deep) * (1 - .85 * np.exp(-(wave / 7) ** 2)) * np.exp(-(wave / 90) ** 2)).real  # plates, without the broad swell of the trunk and the finest splinters
BARK_LOW, BARK_HIGH = (float(v) for v in np.percentile(deep, (4, 93)))
M = {
    "wood": wood("wood", (1.75, 1.65, 1.0, 1)),
    "post": wood("post", (1.85, 1.8, 1.05, 1)),
    "bare": wood("bare", (2.1, 2.1, 1.25, 1), .5),
    "pale": wood("pale", (1, 1, 1, 1), .5, (.62, .42, .22, 1), (.66, .43, .22, 1)),
    "iron": iron("iron", (.055, .062, .073, 1), (.21, .232, .262, 1), .55, metal=.6),
    "tread": iron("tread", (.060, .068, .080, 1), (.22, .243, .275, 1), .6, True, metal=.6),
    "steel": iron("steel", (.24, .24, .24, 1), (.46, .455, .44, 1), .25, metal=.7),
    "rope": cord("rope", (.42, .27, .11, 1), (.20, .115, .04, 1)),
    "blue": paint("blue", (.021, .080, .285, 1), (.10, .10, .11, 1)),
    "white": paint("white", (.50, .485, .43, 1), (.25, .20, .15, 1)),
    "bark": bark("bark"),
    "sawn": sawn("sawn"),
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


def stud(mat, at, normal, r, high=.45):
    n = Vector(normal).normalized()
    steps = [math.pi / 2 * k / 6 for k in range(7)]
    return tube(mat, [Vector(at) - n * r * .3] + [Vector(at) + n * r * high * math.sin(f) for f in steps],
                [r] + [max(r * math.cos(f), .0005) for f in steps], 20)


def beam(mat, a, b, across, wide, thick, bevel=.014, uneven=.014):
    """A squared timber from a to b: `wide` along `across`, `thick` square to both."""
    a, b, u = Vector(a), Vector(b), Vector(across).normalized()
    t = (b - a).normalized()
    v = t.cross(u)
    corners = [p + u * wide / 2 * i + v * thick / 2 * j for p in (a, b) for i in (-1, 1) for j in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return finish("beam", corners, f, mat, tuple(t), bevel=bevel, uneven=uneven)


def rope(path, r, lay=5.2):
    """Three strands twisted together along a path; `lay` = length of one turn in thicknesses."""
    path = [Vector(p) for p in path]
    frames, side, s = [], None, 0
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        if side is None:
            side = t.cross(Vector((.3, 1, .2))).normalized()
        side = (side - t * side.dot(t)).normalized()
        s += (p - path[i - 1]).length if i else 0
        frames.append((p, side.copy(), t.cross(side), s))
    for k in range(3):
        ph = 2 * math.pi * k / 3
        tube("rope", [p + r * .5 * (math.cos(ph + 2 * math.pi * s / (2 * r * lay)) * u + math.sin(ph + 2 * math.pi * s / (2 * r * lay)) * v)
                      for p, u, v, s in frames], r * .56, 12)


def coil(y, z, radius, r, turns, start, step=1.9):
    """Path of a rope wound round a bar along y."""
    count = round(turns * 90)
    return [Vector((math.sin(a) * radius, y + r * step * (k / 90 - turns / 2) + r * .25 * math.sin(a * 1.3), z + math.cos(a) * radius))
            for k in range(count + 1) for a in [start + 2 * math.pi * k / 90]]


def fray(at, count, length):
    """The loose end of a rope: a bunch of fibres."""
    for _ in range(count):
        dx, dy = random.gauss(0, .022), random.gauss(0, .022)
        far = length * random.uniform(.65, 1.1)
        tube("rope", spline([Vector(at) + Vector((dx * .4, dy * .4, 0)), Vector(at) + Vector((dx, dy, -far * .5)),
                             Vector(at) + Vector((dx * 2.2 + random.gauss(0, .012), dy * 2.2 + random.gauss(0, .012), -far))], 6), .0065, 6)


def half_disc(mat, centre, up, along, normal, r, thick, front):
    """Half of a domed shield face; the line between the halves is wavy."""
    verts, faces = [], []
    for i in range(33):
        h = -r * math.cos(math.pi * i / 32)
        rim = math.sqrt(max(r * r - h * h, 0))
        wave = min(rim, .04 * math.sin(2.5 * math.pi * (h / r + 1) / 2 + .5))
        for j in range(13):
            d = wave + (front * rim - wave) * j / 12
            verts.append(centre + up * h + along * d + normal * thick * (1 - (h * h + d * d) / (r * r)))
    for i in range(32):
        for j in range(12):
            q = (i * 13 + j, i * 13 + j + 1, i * 13 + j + 14, i * 13 + j + 13)
            faces.append(q)
    return finish("half", verts, faces, mat, uvs=[(v.dot(up), v.dot(along)) for v in verts])


def ring(mat, y, r, w, inner):
    """A forged hoop round the log or the pole."""
    e = .012
    return tube(mat, [(0, y - w / 2, LOG_Z), (0, y - w / 2, LOG_Z), (0, y - w / 2 + e, LOG_Z), (0, y + w / 2 - e, LOG_Z), (0, y + w / 2, LOG_Z), (0, y + w / 2, LOG_Z)],
                [inner, r - e, r, r, r - e, inner], 96, (0, 1, 0))


# ---------------------------------------------------------------- the machine
FRAMES = (-1.65, -.16, 1.74)
WHEELS = (-1.79, -.68, 1.51)
for side in (-1, 1):
    # 17-19 Wheels: iron tyre, three planks, eight studs, hub with a pale peg.
    for y in WHEELS:
        PART = "wheel" if side == 1 and y == WHEELS[0] else "wheels"
        inner, outer = side * .92, side * 1.18
        wide = .26
        prof = [(.03, .41), (0, .415), (0, .488), (.012, .5), (.13, .503), (wide - .012, .5), (wide, .488), (wide, .415), (wide - .03, .41)]
        tube("tread", [(inner + side * d, y, .5) for d, _ in prof], [r for _, r in prof], 128, (side, 0, 0), (0, 0, -1))
        for face, out in ((outer, side), (inner, -side)):
            edges = [-.42, -.172, .172, .42]
            for lo, hi in zip(edges, edges[1:]):  # planks, cut round
                lo, hi = lo + .006 * (lo > -.4), hi - .006 * (hi < .4)
                zs = [lo + (hi - lo) * k / 14 for k in range(15)]
                rim = [(math.sqrt(max(.42 ** 2 - z * z, 0)), z) for z in zs]
                outline = rim + [(-c, z) for c, z in reversed(rim)]
                outline = [q for i, q in enumerate(outline) if i == 0 or (Vector(q) - Vector(outline[i - 1])).length > 1e-4]
                n = len(outline)
                f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
                xs = (face - out * .10, face - out * .012)
                finish("plank", [(x, y + c, .5 + z) for x in xs for c, z in outline], f, "wood", (0, 1, 0), bevel=.007, uneven=0)
            for i in range(8):
                a = math.pi / 8 + math.pi / 4 * i
                stud("iron", (face - out * .012, y + .31 * math.sin(a), .5 + .31 * math.cos(a)), (out, 0, 0), .034, .8)
            rod("iron", (face - out * .05, y, .5), (face + out * .035, y, .5), .135, .012)
        rod("wood", (inner + side * .022, y, .5), (outer - side * .022, y, .5), .405, .004)  # core
        upright_grain(rod("bare", (outer, y, .5), (outer + side * .05, y, .5), .108, .01))
        upright_grain(rod("pale", (outer, y, .5), (outer + side * .16, y, .5), .082, .014))

        # Hanger and stub axle: the front of VA02 shows them, the rest is ours.
        PART = "body"
        rod("iron", (side * .66, y, .5), (side * .90, y, .5), .062, .01)
        rod("iron", (side * .70, y, .5), (side * .83, y, .5), .105, .014)
        box("iron", sorted((side * .73, side * .80)), (y - .085, y + .085), (.46, .74), (0, 0, 1), .01, .004)

    PART = "body"
    # 13-14 Side beam and its three iron blocks.
    box("wood", sorted((side * .62, side * .86)), (-2.18, 2.18), (.72, .98), (0, 1, 0), .016, .014)
    for y in (-2.05, .30, 2.05):
        x = sorted((side * .575, side * .905))
        box("iron", x, (y - .165, y + .165), (.675, 1.025), (0, 0, 1), .014, .008)
        for dy in (-.115, .115):
            for z in (.735, .965):
                stud("iron", (side * .905, y + dy, z), (side, 0, 0), .020, .7)
            for px in (.625, .855):
                stud("iron", (side * px, y + dy, 1.025), (0, 0, 1), .020, .7)
        if y != .30:
            end = math.copysign(1, y)
            for px in (.625, .855):
                for z in (.735, .965):
                    stud("iron", (side * px, y + end * .165, z), (0, end, 0), .020, .7)
        stud("iron", (side * .905, y, .85), (side, 0, 0), .05, .7)

    # 3-5 Frames: broad posts, domed bolts, a round shield half way up.
    for y in FRAMES:
        foot, top = Vector((side * .77, y, .80)), Vector((side * .148, y, 2.525))
        d = (top - foot).normalized()
        n = Vector((side * d.z, 0, -side * d.x))
        beam("post", foot, top, (0, 1, 0), .27, .19, .016, .018)
        for k in (.17, .90):
            p = foot + (top - foot) * k + n * .095
            rod("iron", p - n * .02, p + n * .012, .062, .006)
            stud("iron", p + n * .008, n, .05, .85)
        p = foot + (top - foot) * .53 + n * .09
        rod("iron", p - n * .01, p + n * .055, .252, .014)
        torus = [p + n * .055 + (math.cos(a) * d + math.sin(a) * Vector((0, 1, 0))) * .232 for a in [2 * math.pi * k / 96 for k in range(99)]]
        tube("iron", torus, .024, 14)
        for mat, front in (("blue", -1), ("white", 1)):
            half_disc(mat, p + n * .058, d, Vector((0, 1, 0)), n, .222, .055, front)

PART = "body"
# 15 Cross beams, open between them.
for y in (-2.05, -.68, .30, 1.45, 2.05):
    box("wood", (-.64, .64), (y - .125, y + .125), (.73, .955), (1, 0, 0), .014, .016)
# 16 Six spikes: socket, team colour band, steel point.
for x in (-.74, -.50, -.26, .26, .50, .74):
    y0 = -2.215 if abs(x) > .6 else -2.175
    rod("iron", (x, y0 + .03, .85), (x, y0 - .045, .85), .098, .012)
    rod("iron", (x, y0 - .03, .85), (x, -2.36, .85), .078, .008)
    rod("blue", (x, -2.35, .85), (x, -2.56, .85), .090, .006)
    rod("iron", (x, -2.55, .85), (x, -2.62, .85), .078, .010)
    tube("steel", [(x, -2.60, .85), (x, -2.62, .85), (x, -2.70, .85), (x, -3.04, .85), (x, -3.05, .85)], [.070, .074, .068, .007, .002], 40, (0, -1, 0))

# 1-2 Ridge pole with a grapnel at each end.
rod("post", (0, -2.24, POLE_Z), (0, 2.14, POLE_Z), .118, .01)
for s, end in ((-1, -2.24), (1, 2.14)):
    out = Vector((0, s, 0))
    c = Vector((0, end, POLE_Z))
    rod("iron", c - out * .20, c + out * .04, .148, .012)
    rod("iron", c - out * .20, c - out * .15, .162, .012)
    rod("iron", c + out * .0, c + out * .10, .152, .03)
    stud("iron", c + out * .10, tuple(out), .062, .8)
    for m in (-1, 1):
        big = [(.10, .06, .02), (.21, .08, .055), (.285, .11, .13), (.285, .15, .215), (.225, .19, .275), (.165, .21, .29)]
        path = spline([c + Vector((m * x, 0, z)) + out * o for x, o, z in big], 10)
        size = [.058, .054, .048, .038, .023, .006]
        tube("iron", path, [size[min(i // 10, 4)] + (size[min(i // 10, 4) + 1] - size[min(i // 10, 4)]) * (i % 10 / 10 if i < 50 else 1) for i in range(51)], 24)
        low = spline([c + Vector((m * x, 0, z)) + out * o for x, o, z in ((.05, .06, -.09), (.095, .11, -.16), (.105, .15, -.235), (.085, .17, -.29))], 10)
        tube("iron", low, [.045 - .041 * i / 30 for i in range(31)], 20)

PART = "log"
# 7 Trunk with real relief in the bark; 2 x 2 tiles round it, so the pattern closes.
low_, high_ = np.percentile(fine, (4, 95))
deep = np.clip((fine - low_) / (high_ - low_), 0, 1.15)
START, STOP, ROUND = -3.02, 1.64, 720
rows = round((STOP - START) / (2 * math.pi * LOG_R / ROUND))
tile = math.pi * LOG_R  # length of one tile
verts, uvs = [], []
for i in range(rows + 1):
    y = START + (STOP - START) * i / rows
    v = y / tile
    j = int((v % 1) * TILE) % TILE
    for k in range(ROUND + 1):
        a = 2 * math.pi * k / ROUND
        u = 2 * k / ROUND + .15 * v  # turned a little on every tile, so its knots do not stand in a row
        h = float(deep[j, int((u % 1) * TILE) % TILE])
        r = LOG_R - .040 + .055 * h + .007 * math.sin(3 * a + 1.7 * y) + .005 * math.sin(5 * a - 2.6 * y)
        verts.append((math.cos(a) * r, y, LOG_Z + math.sin(a) * r))
        uvs.append((u, v))
w = ROUND + 1
faces = [(i * w + k, i * w + k + 1, (i + 1) * w + k + 1, (i + 1) * w + k) for i in range(rows) for k in range(ROUND)]
faces += [tuple(range(ROUND)), tuple(rows * w + k for k in reversed(range(ROUND)))]
finish("trunk", verts, faces, "bark", uvs=uvs)
# 8 Team colour band between two iron rings.
tube("blue", [(0, 1.60, LOG_Z), (0, 1.60, LOG_Z), (0, 1.95, LOG_Z), (0, 1.95, LOG_Z)], [.2, LOG_R + .012, LOG_R + .012, .2], 96, (0, 1, 0))
for y in (1.585, 1.955):
    ring("iron", y, LOG_R + .042, .085, .2)
    for k in range(6):
        a = math.pi / 6 + math.pi / 3 * k
        stud("iron", (math.sin(a) * (LOG_R + .040), y, LOG_Z + math.cos(a) * (LOG_R + .040)), (math.sin(a), 0, math.cos(a)), .017, .7)
# 9 Bare end, sawn round.
tube("bare", [(0, y, LOG_Z) for y in (1.9, 1.96, 2.2, 2.415, 2.432)], [.255, .255, .247, .240, .228], 96, (0, 1, 0))
rod("sawn", (0, 2.40, LOG_Z), (0, 2.436, LOG_Z), .229, .004)
rod("sawn", (0, START - .004, LOG_Z), (0, START + .05, LOG_Z), LOG_R - .05, .008)  # inside the collar of the head

# 6 Slings: turns round the pole, two ropes down, a lashing, turns round the log, loose ends.
for y in (-1.07, .98):
    PART = "sling" if y < 0 else "slings"
    R = .036
    top, low = .118 + R * .95, LOG_R + .012 + R * .9
    rope(coil(y, POLE_Z, top, R, 4, .4), R)
    rope(coil(y, LOG_Z, low, R, 4, -.3), R)
    for s in (-1, 1):
        rope(spline([(s * .10, y + s * .10, POLE_Z - .08), (s * .055, y + s * .062, POLE_Z - .22), (s * .012, y + s * .044, POLE_Z - .42),
                     (s * .012, y + s * .044, LOG_Z + low + .10), (s * .05, y + s * .09, LOG_Z + low - .005)], 14), R * 1.08)
    knot = LOG_Z + low + .115
    turn = [Vector((math.cos(a) * .066, y + math.sin(a) * .105, knot + R * 1.8 * (k / 60 - 1.0))) for k in range(121) for a in [2 * math.pi * k / 60]]
    rope(turn, R * .85)
    for x, dy, long in ((.155, .12, .17), (-.14, -.12, .13)):
        z = LOG_Z - math.sqrt(low ** 2 - x ** 2)
        rope(spline([(x * 1.5, y + dy * .6, z + .07), (x * 1.1, y + dy, z - .02), (x, y + dy, z - .08), (x * .98, y + dy, z - .15)], 10), R * .8)
        fray((x * .98, y + dy, z - .14), 46, long)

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

PARTS = ("body", "wheel", "log", "sling")
TURNS = {"front": (0, 0), "face": (0, 0), "left": (0, 90), "back": (0, 180), "right": (0, 270), "corner": (38, 35), "rear": (38, 215)}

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
    shown = [o for o in scene.objects if o.type == "MESH" and (part == "all" or o["part"] == part)]
    for o in scene.objects:
        if o.type == "MESH":
            o.hide_render = o not in shown
    deps = bpy.context.evaluated_depsgraph_get()
    corners = [o.matrix_world @ Vector(c) for o in shown for c in o.evaluated_get(deps).bound_box]
    lo, hi = (Vector([f(c[i] for c in corners) for i in range(3)]) for f in (min, max))
    middle, ortho = (lo + hi) / 2, max(hi - lo) / .88
    if view in ("corner", "rear"):
        ortho = (hi - lo).length / .92
    elif view == "face":
        ortho = max(hi.x - lo.x, hi.z - lo.z) / .88
    print("PICTURE", part, view, "middle", tuple(round(v, 4) for v in middle), "width", round(ortho, 4))
    pitch, turn = (math.radians(a) for a in TURNS[view])

    def place(o, angle, high, dist):
        a = turn + angle
        spot = Vector((math.sin(a) * math.cos(high), -math.cos(a) * math.cos(high), math.sin(high)))
        look = (-spot).to_track_quat("-Z", "Y").to_matrix()
        o.matrix_world = Matrix.LocRotScale(middle + spot * dist, look, None)

    flat = part != "all"  # even light on the parts: Tripo reads shadows as shape
    ramp.color_ramp.elements[0].color = (.62, .61, .60, 1) if flat else (.16, .155, .15, 1)
    for (o, angle, high), power in zip(lights, (430, 260, 200) if flat else (760, 300, 120)):
        o.data.energy = power
        place(o, angle, high, 7)
    place(eye, 0, pitch, 20)
    cam.ortho_scale = ortho


wanted = {p.rpartition(":")[0] or "all" for p in VIEW.split(",")}
if "all" not in wanted:  # less memory: keep only what the pictures show
    for o in [o for o in scene.objects if o.type == "MESH" and o["part"] not in wanted]:
        bpy.data.objects.remove(o)
    bpy.data.orphans_purge()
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
