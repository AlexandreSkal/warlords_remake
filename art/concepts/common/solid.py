"""Materials and shapes for the Blender solids of the common buildings (T342).

Taken from the Dwarf Ballista (art/concepts/dwarves/ballista/build_front.py), in metres,
with the weathered oak, cast iron, stone, earth and gold of the four mines. Every shape is
made where it stands in the FINISHED building and belongs to the group named by `group()`;
a stage then hides, moves or lays down whole groups (`lay`), so all stages are made of the
same pieces. Textures (Poly Haven, CC0, 2k jpg): dark_wood_diff, dark_wood_rough,
rough_wood_disp, rusty_metal_02_diff.
"""
import math
import random

import bpy
from mathutils import Euler, Matrix, Vector, noise

TEX = None
GROUP = "all"
M = {}


def group(name):
    global GROUP
    GROUP = name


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

    def noise(self, scale, detail=4):
        return self.add("ShaderNodeTexNoise", {"Vector": self.add("ShaderNodeNewGeometry"), "Scale": scale, "Detail": detail})

    def image(self, name, scale, data=False, turn=0):
        uv = self.add("ShaderNodeMapping", {"Vector": self.add("ShaderNodeUVMap"), "Scale": (scale, scale, 1), "Rotation": (0, 0, math.radians(turn))})
        im = bpy.data.images.load(f"{TEX}/{name}_2k.jpg", check_existing=True)
        if data:
            im.colorspace_settings.name = "Non-Color"
        return self.add("ShaderNodeTexImage", {"Vector": uv}, image=im)

    def grey(self, c):
        return self.add("ShaderNodeRGBToBW", {0: c})

    def crease(self, distance):
        """1 in corners and gaps, 0 in the open."""
        return self.math("SUBTRACT", 1, self.add("ShaderNodeAmbientOcclusion", {"Distance": distance}, out=1, samples=4))

    def edge(self, radius):
        """1 on outer edges, where use rubs the surface."""
        round_ = self.add("ShaderNodeBevel", {"Radius": radius}, samples=3)
        flat = self.add("ShaderNodeNewGeometry", out=1)
        dot = self.add("ShaderNodeVectorMath", {0: round_, 1: flat}, out=1, operation="DOT_PRODUCT")
        return self.ramp(self.math("SUBTRACT", 1, dot), .02, .22)

    def each(self):
        """A number of its own for every piece."""
        return self.add("ShaderNodeObjectInfo", out=5)

    def low(self, top):
        """1 near the ground: dry mud."""
        z = self.add("ShaderNodeSeparateXYZ", {0: self.add("ShaderNodeNewGeometry")}, out=2)
        z = self.math("ADD", z, self.math("MULTIPLY", self.math("SUBTRACT", self.noise(5), .5), .5))
        return self.math("SUBTRACT", 1, self.ramp(z, 0, top))

    def finish(self, colour, rough, metal, height, strength, distance=.01):
        self.put(self.bsdf.inputs["Base Color"], colour)
        self.put(self.bsdf.inputs["Roughness"], rough)
        self.put(self.bsdf.inputs["Metallic"], metal)
        self.put(self.bsdf.inputs["Normal"], self.add("ShaderNodeBump", {"Height": height, "Strength": strength, "Distance": distance}))
        return self.m


MUD = (.115, .078, .047, 1)


def wood(name, dark, light, pale, scale=.42, mud=.45):
    """Weathered timber: only the drawing of the grain comes from the photograph."""
    n = Nodes(name)
    grain, relief = n.grey(n.image("dark_wood_diff", scale)), n.grey(n.image("rough_wood_disp", scale, True, 90))
    c = n.mix(n.ramp(grain, .0, .13), dark, light)
    c = n.mix(1, c, n.add("ShaderNodeCombineColor", {0: (v := n.add("ShaderNodeMapRange", {0: n.each(), 3: .74, 4: 1.2})), 1: v, 2: v}), "MULTIPLY")
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(1.6), .4, .75), .35), c, tuple(v * .55 for v in dark[:3]) + (1,))
    c = n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1, n.ramp(relief, .22, .42)), .8), c, (.016, .011, .008, 1))
    c = n.mix(n.math("MULTIPLY", n.edge(.022), .6), c, pale)
    c = n.mix(n.math("MULTIPLY", n.ramp(n.crease(.14), .25, .9), .75), c, (.018, .013, .009, 1))
    if mud:
        c = n.mix(n.math("MULTIPLY", n.low(.6), mud), c, MUD)
    h = n.math("ADD", n.math("MULTIPLY", grain, 1.2), n.math("MULTIPLY", relief, .6))
    return n.finish(c, .78, 0, h, .7, .014)


def iron(name, dark, light, rust, metal=.8):
    n = Nodes(name)
    broad = n.noise(2.2, 5)
    c = n.mix(n.ramp(broad, .3, .72), dark, light)
    photo = n.add("ShaderNodeSeparateColor", {0: n.image("rusty_metal_02_diff", .55)}, out=1, mode="HSV")
    stain = n.math("MULTIPLY", n.ramp(n.noise(2.4, 6), .45, .68), n.ramp(photo, .15, .6))
    stain = n.math("ADD", stain, n.math("MULTIPLY", n.ramp(n.crease(.08), .3, .9), .7), clamp=True)
    stain = n.math("MULTIPLY", stain, rust)
    c = n.mix(n.math("MULTIPLY", n.edge(.025), .7), c, (.42, .41, .39, 1))
    c = n.mix(stain, c, n.mix(n.noise(14), (.06, .028, .015, 1), (.17, .078, .034, 1)))
    dirt = n.math("MULTIPLY", n.low(.5), .5)
    c = n.mix(dirt, c, MUD)
    dull = n.math("MAXIMUM", stain, dirt)
    rough = n.math("ADD", n.math("MULTIPLY", dull, .35), n.add("ShaderNodeMapRange", {0: broad, 3: .6, 4: .46}), clamp=True)
    dents = n.math("ADD", n.math("MULTIPLY", n.noise(8, 3), 1.2), n.math("MULTIPLY", stain, .25))
    return n.finish(c, rough, n.math("SUBTRACT", metal, n.math("MULTIPLY", dull, metal * .9)), dents, .4, .02)


def paint(name, colour):
    """Painted cast iron, scraped at the edges."""
    n = Nodes(name)
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(2.5), .35, .7), .35), colour, tuple(v * .5 for v in colour[:3]) + (1,))
    bare = n.math("MULTIPLY", n.ramp(n.math("ADD", n.math("MULTIPLY", n.edge(.03), .55), n.noise(9, 6)), .60, .74), .85)
    c = n.mix(bare, c, (.13, .10, .085, 1))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.crease(.08), .35, .95), .6), c, (.02, .018, .018, 1))
    return n.finish(c, .62, 0, n.math("SUBTRACT", n.math("MULTIPLY", n.noise(8, 3), .8), bare), .35, .012)


def stone(name, dark, light, scale=3.0):
    n = Nodes(name)
    fine = n.noise(scale * 5, 8)
    c = n.mix(n.ramp(n.noise(scale, 6), .3, .7), dark, light)
    c = n.mix(1, c, n.add("ShaderNodeCombineColor", {0: (v := n.add("ShaderNodeMapRange", {0: fine, 1: .3, 2: .7, 3: .7, 4: 1.2})), 1: v, 2: v}), "MULTIPLY")
    c = n.mix(n.math("MULTIPLY", n.ramp(n.crease(.10), .3, .9), .75), c, (.02, .016, .012, 1))
    c = n.mix(n.math("MULTIPLY", n.low(.5), .5), c, MUD)
    return n.finish(c, .92, 0, n.math("ADD", fine, n.noise(scale, 6)), .8, .03)


def earth(name):
    n = Nodes(name)
    fine, broad = n.noise(9, 10), n.noise(1.6, 5)
    c = n.mix(n.ramp(fine, .3, .7), (.045, .027, .016, 1), (.17, .098, .055, 1))
    c = n.mix(n.math("MULTIPLY", n.ramp(broad, .4, .7), .5), c, (.085, .045, .026, 1))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.crease(.12), .3, .9), .6), c, (.02, .012, .008, 1))
    return n.finish(c, .97, 0, n.math("ADD", fine, n.noise(28, 6)), 1, .05)


def gold(name):
    n = Nodes(name)
    fine = n.noise(6, 6)
    c = n.mix(n.ramp(fine, .3, .7), (.62, .30, .035, 1), (.95, .60, .12, 1))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.crease(.10), .3, .95), .7), c, (.14, .06, .01, 1))
    return n.finish(c, .38, .85, fine, .35, .02)


def cord(name, colour, dark):
    n = Nodes(name)
    strands = n.add("ShaderNodeTexWave", {"Vector": n.add("ShaderNodeMapping", {"Vector": n.add("ShaderNodeUVMap"), "Rotation": (0, 0, .8)}), "Scale": 9, "Distortion": .8}, out=1)
    c = n.mix(n.math("MULTIPLY", strands, .55), colour, dark)
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(4), .4, .75), .4), c, dark)
    c = n.mix(n.math("MULTIPLY", n.ramp(n.crease(.06), .35, .95), .8), c, (.03, .018, .009, 1))
    return n.finish(c, .92, 0, n.math("SUBTRACT", 1, strands), .7, .012)


def flat(name, colour):
    n = Nodes(name)
    return n.finish(colour, 1, 0, None, 0)


def materials(textures, team):
    global TEX
    TEX = textures
    M.update({
        "oak": wood("oak", (.050, .034, .023, 1), (.25, .172, .115, 1), (.42, .31, .215, 1)),
        "plank": wood("plank", (.075, .048, .030, 1), (.32, .212, .135, 1), (.48, .35, .24, 1), .5),
        "tar": wood("tar", (.012, .010, .009, 1), (.066, .053, .045, 1), (.17, .135, .11, 1)),
        "fresh": wood("fresh", (.26, .155, .075, 1), (.60, .40, .22, 1), (.72, .52, .32, 1), .5, .15),
        "barrel": wood("barrel", (.10, .055, .028, 1), (.33, .195, .105, 1), (.46, .32, .2, 1), .8),
        "cast": iron("cast", (.024, .021, .020, 1), (.075, .064, .058, 1), .55),
        "iron": iron("iron", (.055, .056, .06, 1), (.16, .16, .163, 1), .6),
        "worn": iron("worn", (.13, .13, .13, 1), (.30, .295, .285, 1), .25),
        "team": paint("team", team),
        "stone": stone("stone", (.17, .155, .125, 1), (.42, .39, .32, 1)),
        "rock": stone("rock", (.10, .085, .07, 1), (.27, .235, .20, 1)),
        "clod": stone("clod", (.050, .029, .017, 1), (.175, .10, .055, 1)),
        "earth": earth("earth"),
        "gold": gold("gold"),
        "rope": cord("rope", (.52, .355, .19, 1), (.20, .12, .055, 1)),
        "void": flat("void", (.002, .002, .002, 1)),
    })


# ---------------------------------------------------------------- shapes
def finish(verts, faces, mat, grain=None, uvs=None, bevel=0, uneven=0, smooth=True, ends=None):
    """`ends`: (first face, material) for faces of another material, such as broken wood."""
    mesh = bpy.data.meshes.new(mat)
    mesh.from_pydata([tuple(v) for v in verts], [], faces)
    o = bpy.data.objects.new(f"{GROUP}.{mat}", mesh)
    bpy.context.scene.collection.objects.link(o)
    o["group"] = GROUP
    mesh.materials.append(M[mat])
    if ends:
        mesh.materials.append(M[ends[1]])
        for p in mesh.polygons[ends[0]:]:
            p.material_index = 1
    layer = mesh.uv_layers.new()
    if uvs is None:
        import bmesh
        b = bmesh.new()
        b.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
        b.to_mesh(mesh)
        b.free()
        g = Vector(grain or (1, 0, 0)).normalized()
        off = random.random() * 7, random.random() * 7
        layer = mesh.uv_layers[0]
        for p in mesh.polygons:
            u = g if abs(p.normal.dot(g)) < .8 else Vector((0, 0, 1)) if abs(g.z) < .7 else Vector((1, 0, 0))
            v = p.normal.cross(u).normalized()
            for i in p.loop_indices:
                q = mesh.vertices[mesh.loops[i].vertex_index].co
                layer.data[i].uv = (q.dot(u) + off[0], q.dot(v) + off[1])
    else:
        for loop in mesh.loops:
            layer.data[loop.index].uv = uvs[loop.vertex_index]
    if smooth:
        for p in mesh.polygons:
            p.use_smooth = p.material_index == 0
    if bevel:
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments, b.limit_method, b.angle_limit = bevel, 2, "ANGLE", math.radians(30)
        b.harden_normals = True
    if uneven:
        s = o.modifiers.new("s", "SUBSURF")
        s.subdivision_type, s.levels, s.render_levels = "SIMPLE", 2, 2
        t = bpy.data.textures.get("clouds") or bpy.data.textures.new("clouds", "CLOUDS")
        t.noise_scale = .45
        d = o.modifiers.new("d", "DISPLACE")
        d.texture, d.strength, d.texture_coords, d.mid_level = t, uneven, "GLOBAL", .5
    return o


HEXA = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]


def hexa(mat, low, high, grain=(1, 0, 0), bevel=.018, uneven=.02):
    """A solid between two rings of four points."""
    return finish(list(low) + list(high), HEXA, mat, grain, bevel=bevel, uneven=uneven)


def box(mat, x, y, z, grain=None, bevel=.018, uneven=.02):
    size = [abs(r[1] - r[0]) for r in (x, y, z)]
    if grain is None:
        k = size.index(max(size))
        grain = tuple(float(i == k) for i in range(3))
    ring = [(x[0], y[0]), (x[1], y[0]), (x[1], y[1]), (x[0], y[1])]
    return hexa(mat, [(*p, z[0]) for p in ring], [(*p, z[1]) for p in ring], grain, bevel, uneven)


def frame_of(a, b, across):
    t = (b - a).normalized()
    side = Vector(across)
    side = (side - t * side.dot(t)).normalized()
    return t, side, t.cross(side)


def beam(mat, a, b, w, t, across=(1, 0, 0), bevel=.022, uneven=.025):
    """A squared timber from a to b: w along `across`, t the other way."""
    a, b = Vector(a), Vector(b)
    d, s, u = frame_of(a, b, across)
    ring = [s * i * w / 2 + u * j * t / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return hexa(mat, [a + r for r in ring], [b + r for r in ring], tuple(d), bevel, uneven)


def broken(mat, a, b, w, t, cut, across=(1, 0, 0), rough=.30, n=7):
    """The same timber broken at `cut` (0 to 1): the lower piece stays in the group, the
    upper one goes to `<group>-top`. The two ends fit each other."""
    a, b = Vector(a), Vector(b)
    d, s, u = frame_of(a, b, across)
    length = (b - a).length
    rnd = random.Random(round(cut * 1000) + round(a.x * 10))
    lean = rnd.uniform(-.5, .5), rnd.uniform(-.5, .5)
    grid = []
    for j in range(n):
        for i in range(n):
            x, y = i / (n - 1) - .5, j / (n - 1) - .5
            grid.append(a + d * (cut * length + rough * (rnd.uniform(-.8, .8) + lean[0] * 2 * x + lean[1] * 2 * y)) + s * x * w + u * y * t)
    edge = [[i for i in range(n)], [n * j + n - 1 for j in range(n)], [n * n - 1 - i for i in range(n)], [n * (n - 1 - j) for j in range(n)]]
    here, out = GROUP, []
    for end, name in ((a, here), (b, here + "-top")):
        ring = [end + s * i * w / 2 + u * j * t / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        k = len(grid)
        faces = [(k, k + 1, k + 2, k + 3)] + [(k + (q + 1) % 4, k + q, *edge[q]) for q in range(4)]
        first = len(faces)
        for j in range(n - 1):
            for i in range(n - 1):
                p = j * n + i
                faces += [(p, p + 1, p + n + 1), (p, p + n + 1, p + n)]
        group(name)
        out.append(finish(grid + ring, faces, mat, tuple(d), smooth=False, ends=(first, "fresh")))
    group(here)
    return out


def tube(mat, pts, radius, segs=24, axis=None, smooth=True, caps=True):
    """A round bar along points; radius is a number or one per point. Closed ends."""
    pts = [Vector(p) for p in pts]
    rs = radius if isinstance(radius, (list, tuple)) else [radius] * len(pts)
    verts, uvs, faces, along, side = [], [], [], random.random() * 5, None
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
    if caps:
        faces += [tuple(range(segs - 1, -1, -1)), tuple((len(pts) - 1) * w + k for k in range(segs))]
    return finish(verts, faces, mat, uvs=uvs, smooth=smooth)


def rod(mat, a, b, r, soft=None, segs=40):
    """A straight round bar with rounded ends."""
    a, b = Vector(a), Vector(b)
    t, s = (b - a).normalized(), min(soft if soft is not None else r * .2, (b - a).length / 3)
    pts, rs = [a - t * 0], [max(.001, r - s)]
    for k in range(1, 4):
        f = math.pi / 2 * k / 3
        pts.append(a + t * s * (1 - math.cos(f)))
        rs.append(r - s + s * math.sin(f))
    return tube(mat, pts + [b - (p - a) for p in reversed(pts)], rs + rs[::-1], segs)


def stud(mat, at, normal, r, high=.5):
    n = Vector(normal).normalized()
    steps = [math.pi / 2 * k / 4 for k in range(5)]
    return tube(mat, [Vector(at) - n * r * .3] + [Vector(at) + n * r * high * math.sin(f) for f in steps],
                [r] + [max(r * math.cos(f), .0005) for f in steps], 12)


def winding(mat, a, b, radius, thick, turns):
    """Rope wound side by side round a straight core."""
    a, b = Vector(a), Vector(b)
    t = (b - a).normalized()
    side = t.cross(Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0))).normalized()
    up, pts = t.cross(side), []
    for k in range(turns * 32 + 1):
        f, g = 2 * math.pi * k / 32, k / (turns * 32)
        r = radius + thick * (1 + .12 * math.sin(g * 31))
        pts.append(a.lerp(b, g) + r * (math.cos(f) * side + math.sin(f) * up))
    return tube(mat, pts, thick, 12)


def rope(mat, pts, r):
    """Three strands twisted along points."""
    pts, out, d = [Vector(p) for p in pts], [], 0
    fine = [p.lerp(q, k / 6) for p, q in zip(pts, pts[1:]) for k in range(6)] + [pts[-1]]
    for phase in range(3):
        line, d = [], 0
        for i, p in enumerate(fine):
            t = (fine[min(i + 1, len(fine) - 1)] - fine[max(i - 1, 0)]).normalized()
            s = t.cross(Vector((0, 1, 0)) if abs(t.y) < .9 else Vector((1, 0, 0))).normalized()
            d += (p - fine[i - 1]).length if i else 0
            f = d / (r * 7) * 2 * math.pi + phase * 2 * math.pi / 3
            line.append(p + r * .48 * (math.cos(f) * s + math.sin(f) * t.cross(s)))
        out.append(tube(mat, line, r * .56, 8))
    return out


def lathe(mat, centre, axis, profile, segs=96, open_=False):
    """A turned solid: (distance along the axis, radius), first and last on the axis side."""
    c, t = Vector(centre), Vector(axis).normalized()
    return tube(mat, [c + t * d for d, _ in profile], [r for _, r in profile], segs, tuple(t), caps=not open_)


def disc(mat, centre, radius, thick, holes, bevel=.012):
    """A flat round plate, its face to the front (-Y), with real holes: (x, z, radius)."""
    curve = bpy.data.curves.new("disc", "CURVE")
    curve.dimensions, curve.fill_mode = "2D", "BOTH"
    curve.extrude, curve.bevel_depth, curve.bevel_resolution = thick / 2 - bevel, bevel, 1
    for x, z, r in [(0, 0, radius), *holes]:
        n = 96 if r == radius else 32
        line = curve.splines.new("POLY")
        line.points.add(n - 1)
        for k, q in enumerate(line.points):
            q.co = (x + (r - bevel) * math.cos(2 * math.pi * k / n) if r == radius else x + (r + bevel) * math.cos(2 * math.pi * k / n),
                    z + (r - bevel if r == radius else r + bevel) * math.sin(2 * math.pi * k / n), 0, 1)
        line.use_cyclic_u = True
    tmp = bpy.data.objects.new("disc", curve)
    mesh = bpy.data.meshes.new_from_object(tmp)
    c = Vector(centre)
    verts = [c + Vector((v.co.x, v.co.z, v.co.y)) for v in mesh.vertices]
    faces = [tuple(p.vertices) for p in mesh.polygons]
    bpy.data.objects.remove(tmp)
    return finish(verts, faces, mat, (1, 0, 0), smooth=False)


def lumps(mat, items, rough=.28, detail=1, bevel=0):
    """Many rough stones in one shape: (place, radius) each."""
    import bmesh
    verts, faces = [], []
    b = bmesh.new()
    bmesh.ops.create_icosphere(b, subdivisions=detail, radius=1)
    shape, tris = [v.co.copy() for v in b.verts], [[v.index for v in f.verts] for f in b.faces]
    b.free()
    for at, r in items:
        turn = Euler([random.uniform(0, 6.28) for _ in range(3)]).to_matrix()
        stretch = Vector([random.uniform(.72, 1.15) for _ in range(3)])
        seed, k = Vector([random.uniform(0, 90) for _ in range(3)]), len(verts)
        for v in shape:
            q = v * (1 + rough * noise.noise(v * 1.3 + seed) * 2)
            verts.append(Vector(at) + turn @ (Vector([q[i] * stretch[i] for i in range(3)]) * r))
        faces += [[k + i for i in f] for f in tris]
    return finish(verts, faces, mat, smooth=False, bevel=bevel)


def barrel(at, r, h, bulge=.17, staves=14, lid=True, wood_="barrel", hoops=(.09, .30, .70, .91), taper=0):
    """Staves with gaps, iron hoops, and a sunk lid."""
    c = Vector(at)
    wide = lambda f: r * (1 - bulge + bulge * math.sin(math.pi * f) + taper * (f - .5))
    rows = [k / 8 for k in range(9)]
    for i in range(staves):
        a0, a1 = (2 * math.pi * (i + e) / staves for e in (.025, .975))
        verts = [c + Vector((math.cos(a) * q, math.sin(a) * q, h * f)) for f in rows for a, q in
                 ((a0, wide(f)), ((a0 + a1) / 2, wide(f) * 1.012), (a1, wide(f)), (a1, wide(f) - .045), (a0, wide(f) - .045))]
        faces = [(k * 5 + j, k * 5 + (j + 1) % 5, k * 5 + 5 + (j + 1) % 5, k * 5 + 5 + j) for k in range(8) for j in range(5)]
        finish(verts, faces + [(4, 3, 2, 1, 0), (40, 41, 42, 43, 44)], wood_, (0, 0, 1), bevel=.006)
    for f in hoops:
        q = wide(f) + .018
        lathe("iron", c + Vector((0, 0, h * f)), (0, 0, 1), [(-.036, q - .03), (-.036, q), (.036, q), (.036, q - .03)], 40, open_=True)
    rod("tar", c + Vector((0, 0, .02)), c + Vector((0, 0, .05)), wide(0) - .03, .005)
    if lid:
        q, n = wide(1) - .035, 4
        for i in range(n):
            x0, x1 = (-q + 2 * q * (i + e) / n for e in (.02, .98))
            ring = [(x, (1 if s else -1) * math.sqrt(max(q * q - x * x, .0004))) for s, xs in ((0, (x0, (x0 + x1) / 2, x1)), (1, (x1, (x0 + x1) / 2, x0))) for x in xs]
            v = [c + Vector((x, y, h * z)) for z in (.90, .955) for x, y in ring]
            finish(v, [(5, 4, 3, 2, 1, 0), (6, 7, 8, 9, 10, 11)] + [(j, (j + 1) % 6, 6 + (j + 1) % 6, 6 + j) for j in range(6)], wood_, (0, 1, 0), bevel=.006)


def mound(mat, centre, radius, height, seed=0, rings=56, segs=150, sharp=1.0):
    """A heap of loose earth; returns the function that gives its height at a place."""
    cx, cy = centre

    def top(x, y):
        d = math.hypot(x - cx, y - cy)
        a = math.atan2(y - cy, x - cx)
        rim = radius * (1 + .07 * noise.noise(Vector((math.cos(a) * 1.4, math.sin(a) * 1.4, seed))))
        f = max(0, 1 - d / rim)
        z = height * (f ** sharp if f < .9 else (.9 ** sharp + (1 - .9 ** sharp) * math.sin((f - .9) / .1 * 1.2)))
        return z + (.10 * noise.noise(Vector((x * 1.7, y * 1.7, seed))) + .05 * noise.noise(Vector((x * 5, y * 5, seed)))) * min(1, f * 6)

    verts = [(cx, cy, top(cx, cy))]
    for i in range(1, rings + 1):
        for k in range(segs):
            a = 2 * math.pi * k / segs
            r = radius * 1.05 * i / rings
            x, y = cx + r * math.cos(a), cy + r * math.sin(a)
            verts.append((x, y, top(x, y) if i < rings else -.02))
    faces = [(0, 1 + k, 1 + (k + 1) % segs) for k in range(segs)]
    for i in range(rings - 1):
        for k in range(segs):
            p, q = 1 + i * segs + k, 1 + i * segs + (k + 1) % segs
            faces.append((p, p + segs, q + segs, q))
    finish(verts, faces, mat)
    return top


# ---------------------------------------------------------------- stages
def pieces(*names):
    return [o for o in bpy.context.scene.objects if o.type == "MESH" and o.get("group") in names]


def drop(*names):
    for o in pieces(*names):
        bpy.data.objects.remove(o)


def lay(names, pivot, turn, to, rest=None):
    """Turn groups round `pivot` (degrees, xyz), bring the pivot to `to`; `rest` puts their
    lowest point at that height, so that nothing floats."""
    names = [names] if isinstance(names, str) else names
    found = pieces(*names)
    assert found, names
    m = Matrix.Translation(Vector(to)) @ Euler([math.radians(v) for v in turn]).to_matrix().to_4x4() @ Matrix.Translation(-Vector(pivot))
    if rest is not None:
        deps = bpy.context.evaluated_depsgraph_get()
        low = min((m @ o.matrix_world @ v.co).z for o in found for v in o.evaluated_get(deps).data.vertices)
        m = Matrix.Translation((0, 0, rest - low)) @ m
    for o in found:
        o.matrix_world = m @ o.matrix_world
