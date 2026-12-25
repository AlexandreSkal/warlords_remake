"""Final concept of the Dwarf Tower (T340): option A (VA02) built as a solid in real materials.

    blender -b --factory-startup -t 8 -P tower.py -- <views: front,high,back,game> <out_dir> [scale 0..1]

Codex and Antigravity had no image quota, so the pictures are rendered, not drawn: the
numbers in brackets are the parts of wbc2-details.md. Metres, front -Y, ground at 0,
sizes and cameras of scale/blockout.py. `game` has a transparent ground that only keeps
the shadow; compose.py puts it on the drawn battlefield and joins the three views.
../stages/site.py imports this file: the sides and the stages are made of the same pieces.
"""
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector, noise

PRIMARY = Path.home() / "Projects/warlords"  # SourceArt is not in git
TEX = PRIMARY / "unreal/WarlordsSpike/SourceArt/TestBuildings/ue/textures"
POSTS, WINDOWS, SEG = 24, 8, 384
PART = ""  # every object keeps the name of its part, for the stages
random.seed(340)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()


class Graph:
    """Small helper to write a material as expressions."""

    def __init__(self, name):
        self.mat = bpy.data.materials.new(name)
        self.mat.use_nodes = True
        self.nodes, self.links = self.mat.node_tree.nodes, self.mat.node_tree.links
        self.bsdf = next(n for n in self.nodes if n.type == "BSDF_PRINCIPLED")

    def put(self, socket, value):
        if hasattr(value, "is_output"):
            self.links.new(value, socket)
        elif isinstance(value, tuple) and len(value) == 3 and socket.type == "RGBA":
            socket.default_value = (*value, 1)
        else:
            socket.default_value = value

    def math(self, op, a, b=0.0, clamp=False):
        n = self.nodes.new("ShaderNodeMath")
        n.operation, n.use_clamp = op, clamp
        self.put(n.inputs[0], a)
        self.put(n.inputs[1], b)
        return n.outputs[0]

    def step(self, x, lo, hi):
        """0 at lo, 1 at hi (lo may be the larger), smooth between."""
        n = self.nodes.new("ShaderNodeMapRange")
        n.interpolation_type = "SMOOTHSTEP"
        flip = lo > hi
        self.put(n.inputs["Value"], x)
        n.inputs["From Min"].default_value, n.inputs["From Max"].default_value = sorted((lo, hi))
        n.inputs["To Min"].default_value, n.inputs["To Max"].default_value = (1, 0) if flip else (0, 1)
        return n.outputs["Result"]

    def attr(self, name):
        n = self.nodes.new("ShaderNodeAttribute")
        n.attribute_name = name
        return n

    def place(self, source, scale):
        n = self.nodes.new("ShaderNodeVectorMath")
        n.operation = "MULTIPLY"
        self.put(n.inputs[0], source)
        n.inputs[1].default_value = scale
        return n.outputs[0]

    def noise(self, vector, scale, detail=5.0, rough=0.55):
        n = self.nodes.new("ShaderNodeTexNoise")
        self.put(n.inputs["Vector"], vector)
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = scale, detail
        n.inputs["Roughness"].default_value = rough
        return n.outputs[0]

    def image(self, file, vector):
        n = self.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(str(TEX / file), check_existing=True)
        self.put(n.inputs["Vector"], vector)
        bw = self.nodes.new("ShaderNodeRGBToBW")
        self.links.new(n.outputs["Color"], bw.inputs[0])
        return bw.outputs[0]

    def mix(self, factor, a, b, kind="MIX"):
        n = self.nodes.new("ShaderNodeMixRGB")
        n.blend_type = kind
        self.put(n.inputs[0], factor)
        self.put(n.inputs[1], a)
        self.put(n.inputs[2], b)
        return n.outputs[0]

    def crevice(self, distance):
        n = self.nodes.new("ShaderNodeAmbientOcclusion")
        n.samples = 8
        n.inputs["Distance"].default_value = distance
        return n.outputs["AO"]

    def finish(self, color, rough, height=None, depth=0.02, metal=0.0, strength=1.0):
        self.put(self.bsdf.inputs["Base Color"], color)
        self.put(self.bsdf.inputs["Roughness"], rough)
        self.put(self.bsdf.inputs["Metallic"], metal)
        if height is not None:
            b = self.nodes.new("ShaderNodeBump")
            b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = strength, depth
            self.put(b.inputs["Height"], height)
            self.links.new(b.outputs[0], self.bsdf.inputs["Normal"])
        return self.mat


def clay():
    """Rammed clay: grain of real plaster, faint layers, rain streaks, worn patches, damp foot."""
    g = Graph("clay")
    metres, p = g.attr("metres").outputs["Vector"], g.attr("position").outputs["Vector"]
    below, z = g.attr("below").outputs["Fac"], g.attr("height").outputs["Fac"]
    grain = g.image("T_Plaster_diff.png", g.place(metres, (0.42, 0.42, 1)))
    grain2 = g.image("T_Plaster_diff.png", g.place(metres, (0.171, 0.193, 1)))
    layers = g.noise(g.place(p, (0.5, 0.5, 5.5)), 1.0, 4)
    big = g.noise(p, 0.75, 4)
    lumps = g.noise(p, 9, 6, 0.65)
    c = g.mix(g.step(big, 0.32, 0.68), (0.375, 0.180, 0.060), (0.600, 0.310, 0.110))
    c = g.mix(g.math("MULTIPLY", g.step(layers, 0.45, 0.62), 0.42), c, (0.235, 0.115, 0.045))
    c = g.mix(g.math("MULTIPLY", g.step(grain, 0.56, 0.30), 0.75), c, (0.115, 0.056, 0.022))
    c = g.mix(g.math("MULTIPLY", g.step(grain2, 0.52, 0.68), 0.28), c, (0.56, 0.335, 0.155))
    pit = g.noise(p, 30, 5, 0.7)
    c = g.mix(g.math("MULTIPLY", g.step(pit, 0.46, 0.33), 0.55), c, (0.085, 0.043, 0.019))
    c = g.mix(g.math("MULTIPLY", g.step(pit, 0.56, 0.68), 0.35), c, (0.62, 0.37, 0.165))
    straw = g.noise(g.place(p, (24, 24, 95)), 1.0, 2)
    c = g.mix(g.math("MULTIPLY", g.step(straw, 0.70, 0.76), 0.35), c, (0.52, 0.37, 0.19))
    # patches where the outer skin has come off
    patch = g.math("ADD", g.noise(p, 1.05, 2), g.math("MULTIPLY", g.math("SUBTRACT", lumps, 0.5), 0.22))
    bare = g.step(patch, 0.685, 0.70)
    c = g.mix(g.math("MULTIPLY", bare, 0.65), c, (0.52, 0.37, 0.22))
    # rain runs down from the dome and from under the bands
    run = g.noise(g.place(metres, (6.5, 0.22, 1)), 1.0, 4, 0.62)
    reach = g.math("ADD", g.math("MULTIPLY", g.step(run, 0.42, 0.80), 1.30), 0.12)
    wet = g.math("SUBTRACT", 1.0, g.math("DIVIDE", below, reach), clamp=True)
    c = g.mix(g.math("MULTIPLY", g.math("POWER", wet, 0.9), 0.82), c, (0.045, 0.030, 0.020))
    damp = g.math("ADD", z, g.math("MULTIPLY", g.math("SUBTRACT", g.noise(p, 2.2, 5), 0.5), 1.1))
    c = g.mix(g.math("MULTIPLY", g.step(damp, 0.95, 0.05), 0.88), c, (0.060, 0.043, 0.026))
    c = g.mix(g.step(g.crevice(0.35), 0.75, 0.15), c, g.mix(0.75, c, (0.03, 0.02, 0.014)))
    height = g.math("ADD", g.math("MULTIPLY", grain, 0.8), g.math("MULTIPLY", lumps, 0.55))
    height = g.math("SUBTRACT", g.math("ADD", height, g.math("MULTIPLY", pit, 0.5)), g.math("MULTIPLY", bare, 0.35))
    return g.finish(c, 0.93, height, 0.05)


def wood(name, pale):
    """Hewn oak: grain and splits along the post, sun-bleached at the top, dark at the foot."""
    g = Graph(name)
    p, tone = g.attr("grain").outputs["Vector"], g.attr("tone").outputs["Fac"]
    up = g.attr("up").outputs["Fac"]
    fibre = g.noise(g.place(p, (48, 48, 1.9)), 1.0, 6, 0.6)
    split = g.noise(g.place(p, (13, 13, 0.75)), 1.0, 3)
    broad = g.noise(g.place(p, (4, 4, 0.9)), 1.0, 3)
    dark, light = ((0.24, 0.130, 0.060), (0.46, 0.275, 0.138)) if pale else ((0.055, 0.025, 0.011), (0.190, 0.090, 0.038))
    c = g.mix(g.step(fibre, 0.34, 0.66), dark, light)
    c = g.mix(g.math("MULTIPLY", g.step(broad, 0.4, 0.7), 0.35), c, dark)
    c = g.mix(g.math("MULTIPLY", tone, 0.38), c, (0.14, 0.085, 0.045) if pale else (0.075, 0.042, 0.022))
    c = g.mix(g.math("MULTIPLY", g.step(up, 0.55, 1.0), 0.22), c, (0.38, 0.225, 0.115))
    crack = g.step(split, 0.355, 0.325)
    c = g.mix(g.math("MULTIPLY", crack, 0.85), c, (0.018, 0.011, 0.007))
    c = g.mix(g.step(g.crevice(0.22), 0.72, 0.15), c, g.mix(0.7, c, (0.016, 0.010, 0.007)))
    height = g.math("SUBTRACT", g.math("MULTIPLY", fibre, 0.5), g.math("MULTIPLY", crack, 0.8))
    return g.finish(c, 0.85, height, 0.02)


def iron(name="iron", rusty=0.5):
    g = Graph(name)
    p = g.attr("position").outputs["Vector"]
    cloud, fine = g.noise(p, 1.5, 6, 0.6), g.noise(p, 14, 6, 0.65)
    c = g.mix(g.step(cloud, 0.35, 0.68), (0.095, 0.097, 0.105), (0.185, 0.187, 0.195))
    c = g.mix(g.math("MULTIPLY", g.step(fine, 0.52, 0.7), 0.35), c, (0.055, 0.052, 0.052))
    # rust gathers at the upper left of the front, as in WBC2, and in thin runs near the rim
    spot = g.attr("rust").outputs["Fac"]
    r = g.math("ADD", g.math("MULTIPLY", spot, 0.17), g.math("ADD", g.math("MULTIPLY", cloud, 0.45), g.math("MULTIPLY", fine, 0.55)))
    rust = g.step(r, 0.605, 0.665)
    c = g.mix(g.math("MULTIPLY", rust, 0.85), c, g.mix(g.step(fine, 0.4, 0.62), (0.085, 0.032, 0.014), (0.21, 0.080, 0.030)))
    rough = g.math("ADD", g.math("MULTIPLY", rust, 0.35), g.math("ADD", 0.36, g.math("MULTIPLY", fine, 0.16)))
    return g.finish(c, rough, fine, 0.006, g.math("SUBTRACT", 0.92, g.math("MULTIPLY", rust, 0.8)))


def paint():
    """Blue paint on iron, scraped at both edges, rust under it."""
    g = Graph("paint")
    p, edge = g.attr("position").outputs["Vector"], g.attr("edge").outputs["Fac"]
    fine, cloud = g.noise(p, 11, 7, 0.68), g.noise(p, 1.7, 4)
    c = g.mix(g.step(cloud, 0.35, 0.65), (0.016, 0.054, 0.170), (0.031, 0.095, 0.260))
    c = g.mix(g.math("MULTIPLY", g.step(g.noise(g.place(p, (9, 9, 1.0)), 1, 4), 0.5, 0.72), 0.45), c, (0.014, 0.032, 0.085))
    worn = g.math("ADD", fine, g.math("ADD", g.math("MULTIPLY", g.step(edge, 0.07, 0.0), 0.20), g.math("MULTIPLY", g.math("SUBTRACT", cloud, 0.5), 0.25)))
    off = g.step(worn, 0.615, 0.635)
    c = g.mix(off, c, g.mix(g.step(fine, 0.6, 0.74), (0.060, 0.045, 0.040), (0.17, 0.066, 0.028)))
    c = g.mix(g.step(g.crevice(0.12), 0.7, 0.2), c, g.mix(0.6, c, (0.02, 0.016, 0.014)))
    return g.finish(c, 0.58, g.math("SUBTRACT", g.math("MULTIPLY", fine, 0.3), off), 0.006, g.math("MULTIPLY", off, 0.3))


def copper():
    g = Graph("copper")
    p = g.attr("position").outputs["Vector"]
    a, b = g.noise(p, 7, 5), g.noise(p, 38, 4)
    c = g.mix(g.step(a, 0.35, 0.65), (0.42, 0.145, 0.038), (0.70, 0.285, 0.085))
    c = g.mix(g.math("MULTIPLY", g.step(b, 0.55, 0.7), 0.45), c, (0.20, 0.070, 0.024))
    c = g.mix(g.step(g.crevice(0.10), 0.72, 0.2), c, g.mix(0.75, c, (0.07, 0.025, 0.012)))
    return g.finish(c, 0.48, g.math("ADD", a, g.math("MULTIPLY", b, 0.4)), 0.012, 0.45)


def black():
    g = Graph("black")
    g.bsdf.inputs["Specular IOR Level"].default_value = 0
    return g.finish((0.002, 0.0015, 0.001), 1.0)


M = {"clay": clay(), "post": wood("post", False), "cap": wood("cap", True), "iron": iron(), "paint": paint(),
     "copper": copper(), "black": black()}


def mesh(name, verts, faces, mat, smooth=True, **attributes):
    """An object with one value (or vector) per vertex for the materials."""
    m = bpy.data.meshes.new(name)
    m.from_pydata(verts, [], faces)
    m.materials.append(M[mat])
    if smooth:
        m.polygons.foreach_set("use_smooth", [True] * len(m.polygons))
    for key, values in attributes.items():
        vector = isinstance(values[0], (tuple, Vector))
        a = m.attributes.new(key, "FLOAT_VECTOR" if vector else "FLOAT", "POINT")
        a.data.foreach_set("vector" if vector else "value", [x for v in values for x in v] if vector else values)
    o = bpy.data.objects.new(name, m)
    o["part"] = PART
    bpy.context.collection.objects.link(o)
    return o


def around(a, r, z):
    return Vector((math.sin(a) * r, -math.cos(a) * r, z))


def revolve(name, profile, mat, wobble=0.0, **values):
    """Turn a list of (radius, z) round the axis; hand-made walls are never quite round."""
    verts, uv, high = [], [], []
    for r, z in profile:
        for i in range(SEG + 1):
            a = 2 * math.pi * i / SEG - math.pi  # the seam is at the back
            v = around(a, r, z)
            if wobble and i not in (0, SEG):
                k = wobble * (noise.noise(v * 0.9) + 0.45 * noise.noise(v * 2.7))
                v = around(a, r + k, z)
            verts.append(v)
            uv.append((a * profile[0][0], z, 0.0))
            high.append(z)
    n = SEG + 1
    faces = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(profile) - 1) for i in range(SEG)]
    extra = {k: [f(v) for v in verts] for k, f in values.items()}
    return mesh(name, verts, faces, mat, metres=uv, height=high, **extra)


def wall(name, z0, z1, r0, r1, streak_top):
    n = 60
    line = [(r0 + (r1 - r0) * i / n, z0 + (z1 - z0) * i / n) for i in range(n + 1)]
    revolve(name, line, "clay", 0.028, below=lambda v: max(streak_top - v.z, 0.0))


def band(z0, z1, r):
    """[7, 12] Painted iron hoop with one row of rivets."""
    b = 0.018
    line = [(r - 0.10, z0), (r - b, z0), (r, z0 + b)] + [(r, z0 + b + (z1 - z0 - 2 * b) * i / 8) for i in range(1, 9)] + [(r - b, z1), (r - 0.10, z1)]
    revolve("band", line, "paint", edge=lambda v: min(v.z - z0, z1 - v.z))
    for i in range(POSTS):
        a = 2 * math.pi * (i + 0.5) / POSTS
        verts, faces, rings, n = [], [], 6, 20
        for j in range(rings + 1):
            t = math.pi / 2 * j / rings
            for q in range(n):
                s = 2 * math.pi * q / n
                off, up = 0.068 * math.cos(t) * math.cos(s), 0.068 * math.cos(t) * math.sin(s)
                verts.append(around(a + off / r, r + 0.042 * math.sin(t) - 0.004, (z0 + z1) / 2 + up))
        for j in range(rings):
            faces += [(j * n + q, j * n + (q + 1) % n, (j + 1) * n + (q + 1) % n, (j + 1) * n + q) for q in range(n)]
        mesh("rivet", verts, faces, "iron", rust=[0.25 + 0.4 * random.random()] * len(verts))


def block(a, centre, size, lean, mat, rough, twist, tone, top_narrow=1.0, bow=0.0):
    """A hewn timber: a box with uneven faces, soft edges and its own grain."""
    w, d, h = size
    nx, ny, nz = 8, 6, max(4, int(h / 0.06))
    index, verts, faces = {}, [], []
    seed = Vector((random.random() * 90, random.random() * 90, random.random() * 90))
    grain, up = [], []
    ca, sa, cl, sl = math.cos(a), math.sin(a), math.cos(lean), math.sin(lean)

    def vert(i, j, k):
        if (i, j, k) not in index:
            x, y, z = (i / nx - 0.5) * w, (j / ny - 0.5) * d, (k / nz - 0.5) * h
            edge = [abs(2 * i / nx - 1), abs(2 * j / ny - 1), abs(2 * k / nz - 1)]
            at_edge = sorted(edge)[1] >= 0.999  # two faces meet
            narrow = 1 + (top_narrow - 1) * (0.5 - k / nz)
            x, y = x * narrow, y
            q = Vector((x, y, z))
            shake = noise.noise_vector(q * 5.5 + seed) * rough
            q += shake
            if at_edge:
                q *= 1 - (0.022 + 0.05 * max(0, noise.noise(q * 9 + seed))) * min(1, 0.3 / max(w, h) * 1.6)
                q.x -= math.copysign(0.012, x) * (edge[0] > 0.99)
                q.y -= math.copysign(0.012, y) * (edge[1] > 0.99)
            q.y += bow * (1 - (2 * k / nz - 1) ** 2)
            tx, ty = q.x * math.cos(twist) - q.y * math.sin(twist), q.x * math.sin(twist) + q.y * math.cos(twist)
            ly, lz = ty * cl - q.z * sl, ty * sl + q.z * cl  # lean the top outwards (local -y)
            index[i, j, k] = len(verts)
            verts.append(Vector((tx * ca - ly * sa, tx * sa + ly * ca, lz)) + centre)
            grain.append(Vector((x, y, z)) + seed)
            up.append(k / nz)
        return index[i, j, k]

    def quad(*c):
        faces.append(tuple(vert(*x) for x in c))

    for i in range(nx):
        for k in range(nz):
            quad((i, 0, k), (i + 1, 0, k), (i + 1, 0, k + 1), (i, 0, k + 1))
            quad((i + 1, ny, k), (i, ny, k), (i, ny, k + 1), (i + 1, ny, k + 1))
    for j in range(ny):
        for k in range(nz):
            quad((0, j + 1, k), (0, j, k), (0, j, k + 1), (0, j + 1, k + 1))
            quad((nx, j, k), (nx, j + 1, k), (nx, j + 1, k + 1), (nx, j, k + 1))
    for i in range(nx):
        for j in range(ny):
            quad((i, j + 1, 0), (i + 1, j + 1, 0), (i + 1, j, 0), (i, j, 0))
            quad((i, j, nz), (i + 1, j, nz), (i + 1, j + 1, nz), (i, j + 1, nz))
    o = mesh("timber", verts, faces, mat, grain=grain, tone=[tone] * len(verts), up=up)
    o.data.set_sharp_from_angle(angle=math.radians(42))
    m = o.modifiers.new("soft", "BEVEL")
    m.width, m.segments, m.limit_method, m.angle_limit = 0.014, 2, "ANGLE", math.radians(42)


def crown(z0, z1, r0, r1):
    """[5, 6, 10, 11] Broad posts, nearly touching, each with one small paler block."""
    lean = math.atan2(r1 - r0, z1 - z0)
    for i in range(POSTS):
        a = 2 * math.pi * i / POSTS
        drop = random.uniform(-0.02, 0.02)
        block(a + random.uniform(-.008, .008), around(a, (r0 + r1) / 2 - 0.12, (z0 + z1) / 2 + drop),
              (0.47 * random.uniform(0.95, 1.03), 0.28, z1 - z0), lean + random.uniform(-.015, .015),
              "post", 0.011, random.uniform(-.03, .03), random.random(), 0.90, 0.02)
        block(a, around(a, r1 - 0.11 + 0.10 * math.tan(lean), z1 + 0.10 + drop), (0.33, 0.30, 0.22), lean,
              "cap", 0.009, random.uniform(-.07, .07), random.random())


def almond(t, w, h):
    """Point t (0..1) of an outline with sharp ends: two arcs that meet at top and bottom."""
    side = 1 if t < 0.5 else -1
    s = (t * 2) % 1.0
    z = -math.cos(math.pi * s) * h / 2 * side
    return side * w / 2 * (1 - (2 * z / h) ** 2) ** 0.85, z


def windows(z0, z1, radius, w):
    """[4, 9] Eight slim almonds: thick copper frame round a black slot."""
    h, mid, n, prof = z1 - z0, (z0 + z1) / 2, 72, 10
    for q in range(WINDOWS):
        a = 2 * math.pi * q / WINDOWS
        verts, faces = [], []
        for i in range(n):
            (x0, y0), (x1, y1) = almond(i / n, w, h), almond(i / n, w * 0.42, h * 0.62)
            for j in range(prof + 1):
                s = j / prof
                bump = -0.03 if j == 0 else 0.105 * math.sin(math.pi * s) ** 0.6 if s < 0.5 else 0.105 - 0.065 * (2 * s - 1) ** 3
                x, y = x0 + (x1 - x0) * s, y0 + (y1 - y0) * s
                v = Vector((x, y, q * 3.0))
                bump += 0.012 * noise.noise(v * 8)
                verts.append(around(a + x / radius(mid + y), radius(mid + y) + bump, mid + y))
        p = prof + 1
        faces = [(i * p + j, i * p + j + 1, ((i + 1) % n) * p + j + 1, ((i + 1) % n) * p + j) for i in range(n) for j in range(prof)]
        mesh("frame", verts, faces, "copper")
        hole = [around(a, radius(mid) + 0.036, mid)]
        for i in range(n):
            x, y = almond(i / n, w * 0.50, h * 0.70)
            hole.append(around(a + x / radius(mid + y), radius(mid + y) + 0.036, mid + y))
        mesh("slot", hole, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], "black", False)


R, C = 1.71, 9.80                                                           # [1]
LEFT = Vector((-0.50, -0.62, 0.60)).normalized()


def rust(v):
    d = (v - Vector((0, 0, C))).normalized()
    return max(0.0, 1 - (d - LEFT).length / 0.62) + 0.28 * max(0.0, 1 - (v.z - 9.66) / 0.35)


def finished():
    """All 13 parts, always in this order: the pieces stay the same in every stage."""
    global PART
    PART = "foot"
    wall("foot", -0.15, 2.2, 2.10, 2.08, 1.50)                                   # [13]
    PART = "lower-band"
    band(1.50, 2.05, 2.17)                                                      # [12]
    PART = "lower-crown"
    crown(2.06, 3.25, 2.15, 2.42)                                               # [10, 11]
    PART = "middle"
    wall("middle", 2.0, 6.4, 2.055, 1.91, 5.80)                                 # [8]
    PART = "lower-windows"
    windows(3.62, 4.82, lambda z: 2.055 - (z - 2.0) * 0.145 / 4.4, 0.48)        # [9]
    PART = "upper-band"
    band(5.80, 6.30, 1.99)                                                      # [7]
    PART = "upper-crown"
    crown(6.31, 7.35, 1.95, 2.20)                                               # [5, 6]
    PART = "upper"
    wall("upper", 6.2, 9.64, 1.878, 1.68, 9.60)                                 # [3]
    PART = "upper-windows"
    windows(7.70, 8.70, lambda z: 1.878 - (z - 6.2) * 0.198 / 3.44, 0.43)       # [4]
    PART = "joint"
    revolve("joint", [(1.60, 9.58), (1.64, 9.58), (1.64, 9.70), (1.5, 9.70)], "black")  # [2]
    PART = "dome"
    line = [(R - 0.10, 9.66), (R - 0.012, 9.66)] + [(R * math.cos(t), C + R * math.sin(t)) for t in
            [math.asin(-0.13 / R) + (math.pi / 2 - math.asin(-0.13 / R)) * i / 90 for i in range(91)]]
    revolve("dome", line, "iron", 0.006, rust=rust)


def studio(samples):
    """Overcast sky and a large soft sun from the upper left of the camera."""
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples, s.cycles.adaptive_threshold = samples, 0.03
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 5
    s.view_settings.view_transform = "Standard"
    s.render.film_transparent = True
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGBA"
    world = bpy.data.worlds.new("sky")
    s.world = world
    world.use_nodes = True
    wn, wl = world.node_tree.nodes, world.node_tree.links
    bg = next(n for n in wn if n.type == "BACKGROUND")
    coord, split, ramp = wn.new("ShaderNodeTexCoord"), wn.new("ShaderNodeSeparateXYZ"), wn.new("ShaderNodeValToRGB")
    wl.new(coord.outputs["Generated"], split.inputs[0])
    wl.new(split.outputs["Z"], ramp.inputs[0])
    wl.new(ramp.outputs[0], bg.inputs["Color"])
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (.30, .28, .25, 1), (.95, .98, 1.05, 1)
    sun = bpy.data.lights.new("sun", "SUN")
    sun.angle = math.radians(35)
    so = bpy.data.objects.new("sun", sun)
    bpy.context.collection.objects.link(so)
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    bpy.context.collection.objects.link(co)
    s.camera = co
    return s, bg, sun, so, cam, co


if __name__ == "__main__":
    VIEWS, OUT, *rest = sys.argv[sys.argv.index("--") + 1:]
    K = float(rest[0]) if rest else 1.0
    finished()
    s, bg, sun, so, cam, co = studio(max(24, int(56 * K)))

    def shot(name, pitch, back, target, dist, size):
        p, side = math.radians(pitch), 1 if back else -1
        co.location = Vector(target) + Vector((0, side * dist * math.cos(p), dist * math.sin(p)))
        co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
        so.rotation_euler = (math.radians(48), 0, math.radians(28) + (math.pi if back else 0))
        s.render.resolution_x, s.render.resolution_y = (int(x * K) for x in size)
        s.render.filepath = f"{OUT}/{name}.png"
        bpy.ops.render.render(write_still=True)

    for view in VIEWS.split(","):
        if view == "game":
            bpy.ops.mesh.primitive_plane_add(size=60)
            ground = bpy.context.object
            ground.is_shadow_catcher = True
            bg.inputs["Strength"].default_value, sun.energy = 0.46, 1.35
            cam.type, cam.angle = "PERSP", math.radians(54)
            shot("game", 38, False, (0, 4.5, 0), 20.0 / math.tan(math.radians(27)), (1672, 941))
            bpy.data.objects.remove(ground)
        else:
            bg.inputs["Strength"].default_value, sun.energy = 0.95, 2.3
            cam.type, cam.ortho_scale = "ORTHO", 13.0
            shot(view, 0 if view == "front" else 38, view == "back", (0, 0, 5.75), 60, (1024, 2048))
