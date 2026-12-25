"""Final concept of the Crystal Mine, level 1, from option A: a detailed solid, rendered (T341).

    blender -b --factory-startup -t 8 -P character.py -- build <mine.blend> <checkout with unreal SourceArt> <warlords-media>
    blender -b <mine.blend> -t 8 -P character.py -- <front|high-front|high-back|game|corner|rear|side-front|side-left|side-back|side-right> <out.png> <checkout> <warlords-media> [scale of the picture, 1]

The image generators were at their limit, so the mine is modelled here, on the measures of
scale/blockout.py (metres, front -Y, right +X, ground 0) and rendered with Cycles. One seed:
every picture shows the same rocks. draw_character.sh renders and joins all of them. Corner,
rear and the four sides are square, with one size and one ground line for all stages (T346); stages.py makes the
ruin and the half restored mine out of the same <mine.blend>, render_stages.sh draws them.
"""
import math
import random
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

SHOT, OUT, ROOT, MEDIA = sys.argv[sys.argv.index("--") + 1:][:4]
SCALE = float(sys.argv[-1]) if len(sys.argv[sys.argv.index("--") + 1:]) > 4 else 1.0
SRC = Path(ROOT) / "unreal/WarlordsSpike/SourceArt"
DWARF = Path(MEDIA) / "art/dwarves/dwarf-infantry/animation"
MID = (.85, -1.9)  # as in blockout.py: middle of the ground the mine takes
SPOTS = [(-7.4, -2.6), (-6.0, -4.8), (-1.6, -5.4), (1.4, -5.2), (4.4, -4.0), (6.2, -1.6), (7.4, 1.6), (-8.0, .6)]
rnd = random.Random(341)
if SHOT == "build":
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    mine = bpy.data.objects.new("mine", None)
    bpy.context.collection.objects.link(mine)
else:
    mine = bpy.data.objects["mine"]


# ---------- noise on arrays of points ----------
def hashed(i, seed):
    n = (i[..., 0] * 374761393 + i[..., 1] * 668265263 + i[..., 2] * 2147483647 + seed * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFFFF) / 0xFFFFFF


TILT = np.array(Matrix.Rotation(.9, 3, "X") @ Matrix.Rotation(.7, 3, "Y") @ Matrix.Rotation(.5, 3, "Z")).T


def noise(p, seed=0):
    """Smooth value noise, 0 to 1, turned so that its cells never lie along the mine."""
    p = p @ TILT
    i = np.floor(p).astype(np.int64)
    f = p - i
    f = f * f * (3 - 2 * f)
    out = 0
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1):
                w = np.abs(1 - x - f[..., 0]) * np.abs(1 - y - f[..., 1]) * np.abs(1 - z - f[..., 2])
                out = out + w * hashed(i + np.array([x, y, z]), seed)
    return out


def fbm(p, octaves=4, seed=0):
    return sum(noise(p * 2 ** o, seed + o) * .5 ** o for o in range(octaves)) / sum(.5 ** o for o in range(octaves))


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (np.asarray(b) - a) * np.asarray(t)[..., None]


# ---------- meshes ----------
def add(name, verts, faces, mat, col=None, parent=mine, soft=True):
    mesh = bpy.data.meshes.new(name)
    if isinstance(faces, np.ndarray):  # large meshes: straight from the arrays, lists of points cost gigabytes
        n, k = faces.shape
        mesh.vertices.add(len(verts))
        mesh.vertices.foreach_set("co", np.asarray(verts, np.float32).ravel())
        mesh.loops.add(n * k)
        mesh.loops.foreach_set("vertex_index", faces.astype(np.int32).ravel())
        mesh.polygons.add(n)
        mesh.polygons.foreach_set("loop_start", np.arange(0, n * k, k, dtype=np.int32))
        mesh.update(calc_edges=True)
    else:
        mesh.from_pydata([tuple(v) for v in verts], [], faces)
    mesh.materials.append(mat)
    if col is not None:
        a = mesh.color_attributes.new("col", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", np.c_[col, np.ones(len(col))].astype(np.float32).ravel())
    if soft:
        mesh.polygons.foreach_set("use_smooth", np.ones(len(mesh.polygons), bool))
    o = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(o)
    o.parent = parent
    return o


def grid_faces(rows, cols):
    """Quads of a tube of rows x cols points."""
    i = np.arange(rows - 1)[:, None] * cols
    j = np.arange(cols)[None]
    k = (j + 1) % cols
    return np.stack([i + j, i + k, i + cols + k, i + cols + j], -1).reshape(-1, 4)


# ---------- materials ----------
def material(name, rough=.8, metal=0.0, **inputs):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    for k, v in inputs.items():
        b.inputs[k.replace("_", " ")].default_value = v
    return m, m.node_tree, b


def node(t, kind, **kw):
    n = t.nodes.new(kind)
    for k, v in kw.items():
        setattr(n, k, v)
    return n


def image(t, path, size, data=False, coord="Object"):
    """A texture laid from three sides, size metres wide."""
    n = node(t, "ShaderNodeTexImage", projection="BOX", projection_blend=.3)
    n.image = bpy.data.images.load(str(path), check_existing=True)
    if data:
        n.image.colorspace_settings.name = "Non-Color"
    m = node(t, "ShaderNodeMapping")
    m.inputs["Scale"].default_value = (1 / size,) * 3
    t.links.new(node(t, "ShaderNodeTexCoord").outputs[coord], m.inputs[0])
    t.links.new(m.outputs[0], n.inputs[0])
    return n


def blend(t, kind, fac, a, b):
    n = node(t, "ShaderNodeMix", data_type="RGBA", blend_type=kind)
    n.inputs[0].default_value = fac
    for s, v in ((6, a), (7, b)):
        if hasattr(v, "links"):
            t.links.new(v, n.inputs[s])
        else:
            n.inputs[s].default_value = v
    return n.outputs[2]


def bump(t, b, height, strength, distance):
    n = node(t, "ShaderNodeBump")
    n.inputs["Strength"].default_value = strength
    n.inputs["Distance"].default_value = distance
    t.links.new(height, n.inputs["Height"])
    t.links.new(n.outputs[0], b.inputs["Normal"])


def rock_material(name, scale, amount):
    """Colour painted on the points, a fine mineral grain on top."""
    m, t, b = material(name, .9)
    coord = node(t, "ShaderNodeTexCoord")
    tones = []
    for size, detail, low, high in ((scale, 12, 1 - amount, 1 + amount), (scale * 7, 6, 1 - amount * .6, 1 + amount * .6)):
        n = node(t, "ShaderNodeTexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Roughness"].default_value = size, detail, .68
        t.links.new(coord.outputs["Object"], n.inputs[0])
        level = node(t, "ShaderNodeMapRange")
        for i, v in zip((1, 2, 3, 4), (.33, .67, low, high)):
            level.inputs[i].default_value = v
        t.links.new(n.outputs[0], level.inputs[0])
        tones.append(level.outputs[0])
    both = node(t, "ShaderNodeMath", operation="MULTIPLY")
    t.links.new(tones[0], both.inputs[0])
    t.links.new(tones[1], both.inputs[1])
    tone = node(t, "ShaderNodeCombineColor")
    for i in range(3):
        t.links.new(both.outputs[0], tone.inputs[i])
    paint = node(t, "ShaderNodeVertexColor", layer_name="col")
    t.links.new(blend(t, "MULTIPLY", 1, paint.outputs[0], tone.outputs[0]), b.inputs["Base Color"])
    bump(t, b, both.outputs[0], .7, .02)
    return m


def wood_material(name, color, dark, axis, fine=26, contrast=.13):
    m, t, b = material(name, .78)
    c = node(t, "ShaderNodeTexCoord")
    p = node(t, "ShaderNodeMapping")
    s = [fine] * 3
    s[axis] = 1.6
    p.inputs["Scale"].default_value = s
    info = node(t, "ShaderNodeObjectInfo")
    shift = node(t, "ShaderNodeVectorMath", operation="SCALE")
    shift.inputs[0].default_value = (17, 31, 23)
    t.links.new(info.outputs["Random"], shift.inputs["Scale"])
    t.links.new(shift.outputs[0], p.inputs["Location"])
    t.links.new(c.outputs["Object"], p.inputs[0])
    n = node(t, "ShaderNodeTexNoise")
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Distortion"].default_value = 1, 8, .6
    t.links.new(p.outputs[0], n.inputs[0])
    r = node(t, "ShaderNodeValToRGB")
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .5 - contrast, .5 + contrast
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*dark, 1), (*color, 1)
    t.links.new(n.outputs[0], r.inputs[0])
    dirt = node(t, "ShaderNodeTexNoise")
    dirt.inputs["Scale"].default_value, dirt.inputs["Detail"].default_value = 3, 6
    t.links.new(c.outputs["Object"], dirt.inputs[0])
    level = node(t, "ShaderNodeMapRange")
    for i, v in zip((1, 2, 3, 4), (.3, .65, .6, 1.12)):
        level.inputs[i].default_value = v
    t.links.new(dirt.outputs[0], level.inputs[0])
    tone = node(t, "ShaderNodeMapRange")
    tone.inputs[3].default_value, tone.inputs[4].default_value = .8, 1.15
    t.links.new(info.outputs["Random"], tone.inputs[0])
    both = node(t, "ShaderNodeMath", operation="MULTIPLY")
    t.links.new(level.outputs[0], both.inputs[0])
    t.links.new(tone.outputs[0], both.inputs[1])
    grey = node(t, "ShaderNodeCombineColor")
    for i in range(3):
        t.links.new(both.outputs[0], grey.inputs[i])
    t.links.new(blend(t, "MULTIPLY", 1, r.outputs[0], grey.outputs[0]), b.inputs["Base Color"])
    bump(t, b, n.outputs[0], .5, .012)
    return m


def worn_material(name, color, under, rough, metal, amount):
    """Paint or iron with the material under it showing where it is worn."""
    m, t, b = material(name, rough, metal)
    c = node(t, "ShaderNodeTexCoord")
    n = node(t, "ShaderNodeTexNoise")
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = 9, 9
    t.links.new(c.outputs["Object"], n.inputs[0])
    r = node(t, "ShaderNodeValToRGB")
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = amount, amount + .05
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*under, 1), (*color, 1)
    t.links.new(n.outputs[0], r.inputs[0])
    t.links.new(r.outputs[0], b.inputs["Base Color"])
    bump(t, b, n.outputs[0], .3, .008)
    return m


def crystal_material():
    m, t, b = material("crystal", .10, Transmission_Weight=.30, IOR=1.5, Coat_Weight=.5, Coat_Roughness=.05)
    n = node(t, "ShaderNodeTexNoise")
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Distortion"].default_value = 2.2, 3, .3
    t.links.new(node(t, "ShaderNodeTexCoord").outputs["Object"], n.inputs[0])
    r = node(t, "ShaderNodeValToRGB")
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .36, .68
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (.085, .062, .47, 1), (.30, .25, .85, 1)
    t.links.new(n.outputs[0], r.inputs[0])
    paint = node(t, "ShaderNodeVertexColor", layer_name="col")
    t.links.new(blend(t, "MULTIPLY", 1, r.outputs[0], paint.outputs[0]), b.inputs["Base Color"])
    return m


BLUE = np.array([.021, .083, .30])  # looks like 2F5FA8 in daylight


# ---------- the standing stone ----------
PROFILE = np.array([(2.15, .10), (2.7, .74), (3.5, 1.02), (4.4, 1.12), (5.3, 1.07), (6.2, .97), (7.2, .85), (8.0, .73), (8.6, .60), (9.0, .46), (9.25, .31), (9.4, .02)])
RUNE = [(-.36, 6.62), (-.05, 6.52), (.22, 6.36), (.38, 6.08), (.24, 5.86), (.02, 5.72), (-.06, 5.40), (-.14, 5.02),
        (-.25, 5.40), (-.29, 5.80), (-.54, 6.36), (-.24, 6.20), (-.12, 6.32)]
DOTS = [(-.02, 7.12, .20), (.06, 7.72, .15)]
SIGN = math.radians(14)  # the sign looks a little to the right


def spline(z):
    """Catmull-Rom through PROFILE: no corners in the outline."""
    x, y = PROFILE.T
    slope = np.gradient(y, x)
    i = np.clip(np.searchsorted(x, z) - 1, 0, len(x) - 2)
    h = x[i + 1] - x[i]
    t = (z - x[i]) / h
    return ((2 * t**3 - 3 * t**2 + 1) * y[i] + (t**3 - 2 * t**2 + t) * h * slope[i]
            + (3 * t**2 - 2 * t**3) * y[i + 1] + (t**3 - t**2) * h * slope[i + 1])


def in_sign(u, z):
    inside = np.zeros(u.shape, bool)
    for (x0, y0), (x1, y1) in zip(RUNE, RUNE[1:] + RUNE[:1]):
        inside ^= ((y0 > z) != (y1 > z)) & (u < x0 + (z - y0) * (x1 - x0) / (y1 - y0 + 1e-9))
    for x, y, r in DOTS:
        inside |= (u - x) ** 2 + (z - y) ** 2 < r * r
    return inside


def facets(a, planes):
    """Distance from the axis to the nearest of some upright or slanted faces, and which one."""
    d = np.stack([dist / np.maximum(np.cos(a - math.radians(at)), .05) for at, dist in planes])
    return d.min(0), d.argmin(0)


def standing_stone():
    rows, cols = 720, 640
    s = np.linspace(0, 1, rows)
    z = (2.15 + 7.25 * (s - .055 * np.sin(2 * np.pi * s) / (2 * np.pi)))[:, None] * np.ones((1, cols))
    a = (np.linspace(0, 2 * np.pi, cols, endpoint=False) - np.pi / 2)[None] * np.ones((rows, 1))  # -90 degrees is the front
    r = np.maximum(spline(z), .01)
    # a soft upright edge between front and right, flat front and right faces
    edge, _ = facets(a, [(-100, r * .95), (-18, r * .94), (62, r * .97), (140, r * .96), (205, r * .97)])
    r = r + (np.minimum(edge, r) - r) * .75
    # the lower end: a few flat faces that meet in a blunt point
    up = z - 2.12
    cut, face = facets(a, [(-112, .14 + up * .66), (-50, .10 + up * .58), (6, .16 + up * .72), (66, .14 + up * .62), (128, .16 + up * .70), (196, .14 + up * .65)])
    cut_here = smooth(-.02, .05, r - cut)
    r = np.minimum(r, cut)
    p = np.stack([r * np.cos(a), r * np.sin(a), z], -1)
    rough = smooth(6.9, 5.3, z + (fbm(p * 1.3, 3, 5) - .5) * 1.6) * (1 - .75 * cut_here)
    along = np.array([1, 1, .16])
    grooves = fbm(p * 11 * along, 3, 11)
    q = p + .10 * np.stack([fbm(p * 6, 2, s) - .5 for s in (24, 25, 26)], -1)
    pits = smooth(.60, .88, noise(q * np.array([13, 13, 7]), 21)) + .8 * smooth(.60, .88, noise(q * np.array([24, 24, 13]), 22))
    pits = np.clip(pits * (.35 + 1.1 * smooth(.35, .6, fbm(p * 2.5, 2, 27))), 0, 1.2)
    chisel = fbm(p * np.array([7, 7, 4]), 3, 31)
    swell = fbm(p * .9, 3, 41) - .5
    r = r + swell * .16 + (grooves - .5) * .10 * (1 - .6 * rough) + rough * ((chisel - .5) * .15 - pits * .05)
    r = np.maximum(r, .004)
    t = .45 * np.maximum(0, z - 2.7) / 6.7 * .707  # leans to the right rear
    tip = .30 * np.clip((3.6 - z) / 1.45, 0, 1) ** 1.3  # the point comes down before the neck
    v = np.stack([r * np.cos(a) + t + tip * .72, r * np.sin(a) + t - tip * .72, z], -1)
    # colour: warm on the front, grey on the right and behind
    front = smooth(-.15, .75, np.cos(a + math.radians(112)))
    c = mix(np.broadcast_to([.205, .160, .122], (*r.shape, 3)), [.228, .130, .082], front * .85)
    c = c * (.72 + .56 * fbm(p * 1.7 * np.array([1, 1, .45]), 4, 51))[..., None] * (.55 + .9 * grooves)[..., None]
    c = mix(c, [.155, .088, .055], cut_here * .6)
    c = mix(c, [.040, .026, .019], np.clip(pits, 0, 1) * rough * .55)
    lichen = smooth(.60, .70, fbm(p * 3.1, 5, 61)) * smooth(6.5, 9, z)
    c = mix(c, [.33, .31, .22], lichen * .30)
    u = ((a - SIGN + 1.5 * np.pi) % (2 * np.pi) - np.pi) * spline(z)
    wob = (fbm(p * 16, 2, 71) - .5) * .02
    paint = in_sign(u + wob, z + wob) * smooth(.17, .27, fbm(p * 13, 4, 81)) * (1 - .25 * np.clip(pits, 0, 1) * rough)
    c = mix(c, BLUE, paint * .95)
    v[0], v[-1] = v[0].mean(0), v[-1].mean(0)  # closed at both ends
    add("standing stone", v.reshape(-1, 3), grid_faces(rows, cols), STONE, c.reshape(-1, 3))


def foot():
    rows, cols = 220, 420
    z = np.linspace(0, 2.80, rows)[:, None] * np.ones((1, cols))
    a = np.linspace(0, 2 * np.pi, cols, endpoint=False)[None] * np.ones((rows, 1))
    # angle, distance at the ground, how much it draws in per metre: faces of different sizes
    planes = [(-100, 1.42, .32), (-47, 1.38, .33), (-8, 1.62, .45), (45, 1.25, .24), (98, 1.50, .37), (150, 1.32, .29), (208, 1.55, .40)]
    r, face = facets(a, [(at, d - k * z) for at, d, k in planes])
    # a second row of faces, so that the light one is a long kite
    low, which = facets(a, [(-78, 1.22 + .02 * z), (-16, 1.24 + .02 * z), (70, 1.36), (180, 1.36)])
    face = np.where(low < r, 10 + which, face)
    r = np.minimum(r, low)
    p = np.stack([r * np.cos(a), r * np.sin(a), z], -1)
    # the light face: a long kite that stands a little out of the block
    turn = (a - math.radians(-47) + np.pi) % (2 * np.pi) - np.pi
    side = np.abs(r * np.sin(turn) + (fbm(p * 5, 3, 107) - .5) * .10) + 9 * (np.abs(turn) > 1.2)
    kite = smooth(.02, -.02, side - np.minimum((2.72 - z) * .40, (z + .25) * .42))
    r = r + kite * .03
    r = r + (fbm(p * 1.4, 3, 101) - .5) * .13 + (fbm(p * 7, 4, 102) - .5) * .06 - .03 * smooth(.62, .74, noise(p * 11, 103))
    v = np.stack([r * np.cos(a), r * np.sin(a), z], -1)
    c = np.broadcast_to([.215, .105, .062], (*r.shape, 3)) * (.65 + .7 * fbm(p * 2.2, 4, 104))[..., None]
    for k, tone in ((0, .92), (2, .8), (3, .9), (4, .75), (5, .95), (6, .7), (10, .85), (11, .78)):
        c = np.where((face == k)[..., None], c * tone, c)
    c = mix(c, np.array([.44, .225, .115]) * (.65 + .7 * fbm(p * 3, 4, 105))[..., None], kite * .85)
    c = mix(c, [.12, .085, .06], smooth(.9, .2, z + fbm(p * 2, 3, 106) * .5) * .6)
    add("foot", v.reshape(-1, 3), grid_faces(rows, cols), STONE, c.reshape(-1, 3))


# ---------- rubble ----------
_balls = {}


def ball(level):
    if level not in _balls:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=level, radius=1)
        o = bpy.context.object
        v = np.empty(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get("co", v)
        f = np.empty(len(o.data.polygons) * 3, int)
        o.data.polygons.foreach_get("vertices", f)
        bpy.data.objects.remove(o)
        _balls[level] = v.reshape(-1, 3), f.reshape(-1, 3)
    return _balls[level]


def rock(x, y, z, r, tone=1.0, count=[0]):
    """One broken rock: a ball cut by random flat faces, then weathered. z is its centre."""
    count[0] += 1
    seed = count[0]
    g = np.random.default_rng(seed)
    d, f = ball(6 if r > .4 else 5 if r > .12 else 3)
    n = g.normal(size=(13, 3))
    n /= np.linalg.norm(n, axis=1)[:, None]
    h = g.uniform(.60, .98, 13)
    k = 1 / np.maximum(d @ n.T / h, 1e-3)
    radius = -np.log(np.exp(-k * 38).sum(1) + math.exp(-38 * 1.06)) / 38  # soft minimum: edges slightly worn
    p = d * radius[:, None]
    q = p * r + seed * 7.3
    radius = radius + (fbm(p * 2.2 + seed * 3.1, 3, seed) - .5) * .20 + (fbm(q * 9, 4, seed) - .5) * .055 / r**.5 - .03 / r**.5 * smooth(.6, .75, noise(q * 17, seed))
    v = d * radius[:, None] * r * g.uniform([.95, .8, .72], [1.2, 1.05, .95])
    turn = g.uniform(0, 6.28)
    v = v @ np.array(Matrix.Rotation(turn, 3, "Z") @ Matrix.Rotation(g.uniform(-.35, .35), 3, "X")).T
    base = np.array([.175, .130, .098]) * g.uniform(.82, 1.18) * tone
    if g.random() < .3:
        base = base * [1.15, .92, .82]
    c = base * (.62 + .76 * fbm(q * 2.4, 4, seed + 1))[:, None]
    c = mix(c, [.24, .085, .05], smooth(.63, .74, fbm(q * 6, 3, seed + 2)) * .5)  # red specks
    c = mix(c, [.32, .30, .22], smooth(.62, .72, fbm(q * 4, 4, seed + 3)) * smooth(.2, .9, d[:, 2]) * .35)  # lichen on top
    v += (x, y, z)
    c = mix(c, [.075, .054, .037], smooth(.16, 0, v[:, 2]) * .7)
    v[:, 2] = np.maximum(v[:, 2], 0)
    add("rock", v, f, ROCK, c)


def heap(x, y):
    """Height of the earth between the rocks: a low ring, higher at the right rear."""
    d = np.hypot(x - .25, y + .10)
    rear = .5 + .5 * np.cos(np.arctan2(y, x) - math.radians(40))
    return np.maximum(0, (.52 + .42 * rear) * smooth(2.65 + .35 * rear, 1.15, d))


def rubble():
    rows, cols = 130, 420  # rings, so that the outer edge is a clean line on the ground
    t = np.linspace(0, 2 * np.pi, cols, endpoint=False)[None] * np.ones((rows, 1))
    k = np.linspace(1, .15, rows)[:, None]
    round_ = np.stack([np.cos(t), np.sin(t), np.zeros_like(t)], -1)
    d = k * (2.55 + .3 * np.cos(t - math.radians(40)) + (fbm(round_ * 2.2, 3, 203) - .5) * .7)
    x, y = .25 + d * np.cos(t), -.10 + d * np.sin(t)
    p = np.stack([x, y, np.zeros_like(x)], -1)
    z = np.maximum(heap(x, y) + (fbm(p * 2.6, 5, 201) - .45) * .42, .03) * smooth(1, .88, k)
    c = np.broadcast_to([.135, .098, .070], (*x.shape, 3)) * (.55 + .9 * fbm(p * 5, 4, 202))[..., None]
    add("earth", np.stack([x, y, z], -1).reshape(-1, 3), grid_faces(rows, cols), ROCK, c.reshape(-1, 3))
    big = [(-1.05, -.95, .74), (.55, -1.55, .66), (1.45, -1.0, .78), (1.85, .1, .86), (1.35, 1.35, .98), (0, 1.65, .82), (-1.3, .8, .74),
           (1.3, -1.95, .52), (2.25, -.75, .56), (.95, -2.45, .40), (2.45, .95, .50), (-1.6, -.1, .60), (2.0, -1.5, .46), (.75, 1.95, .55)]
    for bx, by, br in big:
        rock(bx, by, float(heap(np.array(bx), np.array(by))) * .62 + br * .18, br)
    taken = [(bx, by, br) for bx, by, br in big]
    placed = 0
    for _ in range(4000):
        d, t = rnd.uniform(1.0, 2.75), rnd.uniform(0, 6.283)
        bx, by = .25 + d * math.cos(t), -.10 + d * math.sin(t)
        br = rnd.choice((.13, .17, .22, .28, .36, .42)) * rnd.uniform(.85, 1.15)
        if by < -1.75 and abs(bx + .1) < .85:  # the crystals grow here
            continue
        if sum(math.hypot(bx - q[0], by - q[1]) < (br + q[2]) * .52 for q in taken) > 0:
            continue
        taken.append((bx, by, br))
        placed += 1
        rock(bx, by, float(heap(np.array(bx), np.array(by))) + br * .22, br)
        if placed == 130:
            break
    for bx, by, br, tone in ((-2.45, .55, .46, .62), (-2.85, .02, .34, .62),                       # left: the darker pair at the rear,
                             (-2.45, -1.05, .50, 1), (-2.95, -.80, .32, 1), (-2.15, -1.55, .30, 1),  # a larger group,
                             (-2.75, -2.15, .24, 1),                                                # one single rock
                             (3.20, .10, .48, 1), (3.62, .55, .32, 1), (3.55, -.35, .30, 1), (4.0, 1.25, .25, 1),  # right
                             (2.35, -2.55, .46, 1), (2.80, -2.15, .32, 1), (2.72, -3.05, .24, 1)):   # front right, left of the barrels
        rock(bx, by, br * .42, br, tone)
    for _ in range(34):  # chips on the ground
        d, t = rnd.uniform(2.5, 3.5), rnd.uniform(0, 6.283)
        br = rnd.uniform(.03, .08)
        rock(.3 + d * math.cos(t), -.2 + d * math.sin(t), br * .3, br)


# ---------- crystals ----------
def crystal(root, tip, r, seed, parent=mine):
    """A six-sided crystal: grows wider to the shoulder, ends in a point that is a little to one side."""
    g = random.Random(seed)
    root, tip = Vector(root), Vector(tip)
    axis = tip - root
    q = axis.to_track_quat("Z", "Y").to_matrix() @ Matrix.Rotation(g.uniform(0, 1), 3, "Z")
    side = [g.uniform(.86, 1.12) for _ in range(6)]
    turn = [math.radians(60 * i + g.uniform(-7, 7)) for i in range(6)]
    verts, L = [], axis.length
    for h, w in ((0, .62), (.30, .86), (g.uniform(.60, .68), 1.0)):
        for i in range(6):
            hh = h + (g.uniform(-.05, .05) if w == 1.0 else 0)
            verts.append(root + q @ Vector((r * w * side[i] * math.cos(turn[i]), r * w * side[i] * math.sin(turn[i]), L * hh)))
    verts.append(root + q @ Vector((g.uniform(-.12, .12) * r, g.uniform(-.12, .12) * r, L)))
    faces = [(k + i, k + (i + 1) % 6, k + 6 + (i + 1) % 6, k + 6 + i) for k in (0, 6) for i in range(6)]
    faces += [(12 + i, 12 + (i + 1) % 6, 18) for i in range(6)] + [tuple(range(5, -1, -1))]
    tone = g.uniform(.85, 1.15)
    col = np.array([[tone * .55] * 3] * 6 + [[tone * .9] * 3] * 6 + [[tone] * 3] * 6 + [[tone * 1.35] * 3])
    if parent == mine:
        for v in verts:
            v.z = max(v.z, 0)  # the front view would show what is under the ground
    o = add("crystal", [tuple(v) for v in verts], faces, CRYSTAL, col, parent, soft=False)
    b = o.modifiers.new("edge", "BEVEL")
    b.width, b.segments = r * .05, 1


def crystals():
    foot_at = (-.05, -2.35, .02)
    for i, (tip, r) in enumerate((((.08, -2.30, 2.45), .30), ((-1.08, -2.62, 1.55), .28), ((1.05, -2.35, 1.62), .25),
                                  ((-.42, -2.98, .72), .22), ((.42, -2.92, .58), .20), ((.60, -2.05, .95), .17), ((-.55, -2.05, 1.0), .18))):
        crystal(foot_at, tip, r, 300 + i)


# ---------- cart and barrels ----------
def bevel(o, w=.012):
    m = o.modifiers.new("edge", "BEVEL")
    m.width, m.segments = w, 2
    return o


def board(mat, size, at, turn=(0, 0, 0), parent=None, w=.012):
    """A box with its length along its own X, which is also the grain."""
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.data.transform(Matrix.Diagonal((*size, 1)))
    o.location, o.rotation_euler, o.parent = at, turn, parent
    o.data.materials.append(mat)
    return bevel(o, w)


def ring(mat, r0, r1, width, parent, at, sides=64):
    v, f = [], []
    for i in range(sides):
        t = 2 * math.pi * i / sides
        for r, y in ((r0, -width / 2), (r1, -width / 2), (r1, width / 2), (r0, width / 2)):
            v.append((r * math.cos(t), y, r * math.sin(t)))
        for k in range(4):
            f.append((4 * i + k, 4 * i + (k + 1) % 4, 4 * ((i + 1) % sides) + (k + 1) % 4, 4 * ((i + 1) % sides) + k))
    o = add("ring", v, f, mat, None, parent, soft=False)
    o.location = at
    return bevel(o, .008)


def cart():
    holder = bpy.data.objects.new("cart", None)
    bpy.context.collection.objects.link(holder)
    holder.parent = mine
    side = math.pi / 2
    for i in range(5):
        board(PLANK, (2.16, .215, .06), (0, -.44 + .22 * i, .46), parent=holder)
    for i in range(3):
        z = .55 + .185 * i
        for s in (-1, 1):
            j = rnd.uniform(-.006, .006)
            board(PLANK, (2.24, .07, .178), (rnd.uniform(-.008, .008), s * .565 + j, z), parent=holder)
            board(PLANK, (1.06, .07, .178), (s * 1.085 + j, 0, z), (0, 0, side), holder)
    for s in (-1, 1):
        board(PAINT, (2.40, .13, .10), (0, s * .575, 1.05), parent=holder, w=.015)
        board(PAINT, (1.02, .13, .10), (s * 1.135, 0, 1.05), (0, 0, side), holder, .015)
        board(PLANK, (2.0, .10, .10), (0, s * .36, .385), parent=holder)  # beams under the floor
        for x in (-.66, .66):
            wheel(holder, x, s * .70, s)
    for x in (-.66, .66):
        board(IRON, (1.5, .07, .07), (x, 0, .33), (0, 0, side), holder)
    for i in range(210):  # the load, heaped to the rim
        x, y = rnd.uniform(-.95, .95), rnd.uniform(-.43, .43)
        top = .98 + .22 * (1 - (x / 1.05) ** 2) * (1 - (y / .55) ** 2) + rnd.uniform(-.05, .05)
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(.15, 1.1))).normalized() * rnd.uniform(.16, .34)
        crystal(Vector((x, y, top)) - d * .5, Vector((x, y, top)) + d * .5, rnd.uniform(.045, .085), 400 + i, holder)
    board(PLANK, (1.95, 1.0, .05), (0, 0, .90), parent=holder)  # what one sees between the pieces is dark wood
    pole = Vector((.78, 0, -.17))
    board(HANDLE, (pole.length, .09, .08), Vector((1.10, 0, .47)) + pole / 2, (0, math.atan2(.17, .78), 0), holder)
    board(IRON, (.42, .10, .10), (1.90, 0, .29), (0, 0, side), holder, .02)
    holder.location = (.22, -4.55, 0)
    holder.rotation_euler.z = math.radians(-92)


def wheel(holder, x, y, s):
    R = .33
    at = bpy.data.objects.new("wheel", None)
    bpy.context.collection.objects.link(at)
    at.parent, at.location = holder, (x, y, R)
    at.rotation_euler.y = rnd.uniform(-.5, .5)
    rows = [-.21, -.07, .07, .21]
    for z in rows:  # four planks cut to a disc
        w, n, v = .068, 14, []
        line = [(math.sqrt(max(0, (R - .035) ** 2 - h * h)), h) for h in np.linspace(z - w, z + w, n)]
        outline = [(a, h) for a, h in line] + [(-a, h) for a, h in reversed(line)]
        m = len(outline)
        for yy in (-.05, .05):
            v += [(a, yy, h) for a, h in outline]
        f = [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(i, m + i, m + (i + 1) % m, (i + 1) % m) for i in range(m)]
        bevel(add("disc", v, f, PLANK, None, at, soft=False), .008)
    ring(IRON, R - .045, R, .125, at, (0, 0, 0))
    for h in (-.12, .12):  # two iron bands across
        length = 2 * math.sqrt((R - .04) ** 2 - h * h)
        board(IRON, (length, .02, .05), (0, s * .058, h), parent=at, w=.005)
    bpy.ops.mesh.primitive_cylinder_add(radius=.055, depth=.18, rotation=(math.pi / 2, 0, 0))
    hub = bpy.context.object
    hub.parent = at
    hub.data.materials.append(IRON)
    bevel(hub)


def barrel(x, y, r, h, turn):
    staves, per = 14, 10
    cols, rows = staves * per, 40
    z = np.linspace(0, 1, rows)[:, None] * np.ones((1, cols))
    a = np.linspace(0, 2 * np.pi, cols, endpoint=False)[None] * np.ones((rows, 1))
    gap = np.abs((np.arange(cols) % per) - 0)[None] == 0
    rr = r * (.80 + .20 * np.sin(np.pi * z)) - gap * .010
    v = np.stack([rr * np.cos(a), rr * np.sin(a), z * h], -1).reshape(-1, 3)
    f = grid_faces(rows, cols).tolist()
    # rim, then the lid a little lower
    inner = np.stack([.88 * v[-cols:, 0], .88 * v[-cols:, 1], v[-cols:, 2]], -1)
    lid = inner - [0, 0, .035]
    n = len(v)
    verts = np.concatenate([v, inner, lid])
    for j in range(cols):
        k = (j + 1) % cols
        f += [(n - cols + j, n - cols + k, n + k, n + j), (n + j, n + k, n + cols + k, n + cols + j)]
    f.append(tuple(range(n + cols, n + 2 * cols)))
    o = add("barrel", verts, f, BARREL, soft=False)
    o.location, o.rotation_euler.z = (x, y, 0), turn


if SHOT == "build":
    STONE, ROCK = rock_material("stone", 6, .30), rock_material("rock", 7, .36)
    CRYSTAL = crystal_material()
    PLANK = wood_material("plank", (.36, .155, .055), (.10, .038, .013), 0)
    BARREL = wood_material("barrel", (.40, .185, .07), (.20, .085, .028), 2, 45, .22)
    HANDLE = wood_material("handle", (.46, .27, .13), (.18, .09, .04), 0)
    IRON = worn_material("iron", (.055, .05, .048), (.13, .055, .025), .55, .7, .40)
    PAINT = worn_material("paint", BLUE, (.13, .06, .03), .7, 0, .385)
    standing_stone()
    foot()
    rubble()
    crystals()
    cart()
    barrel(3.62, -2.05, .25, .66, .4)
    barrel(4.12, -1.62, .32, .88, 1.9)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    sys.exit()


# ---------- the battle ----------
def dwarves():
    clips = [("idle/v002/Idle.glb", .2), ("walk", .1), ("idle-shield/v002/IdleShield.glb", .4), ("walk", .35),
             ("idle/v002/Idle.glb", .7), ("walk", .6), ("idle-shield/v002/IdleShield.glb", .8), ("walk", .85)]
    walk = sorted((DWARF / "walk").glob("v*/*.glb"))[-1]
    for i, ((x, y), (clip, at)) in enumerate(zip(SPOTS, clips)):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(walk if clip == "walk" else DWARF / clip))
        new = [o for o in bpy.data.objects if o not in before]
        rig = next(o for o in new if o.type == "ARMATURE")
        act = rig.animation_data.action if rig.animation_data else None
        lo, hi = act.frame_range if act else (1, 1)
        bpy.context.scene.frame_set(int(lo + (hi - lo) * at))
        deps = bpy.context.evaluated_depsgraph_get()
        root = bpy.data.objects.new(f"dwarf{i}", None)
        bpy.context.collection.objects.link(root)
        still, points = [], []
        for o in new:
            if o.type == "MESH" and not o.hide_render and len(o.data.polygons) > 100:
                e = o.evaluated_get(deps)
                mesh = bpy.data.meshes.new_from_object(e, depsgraph=deps)
                mesh.transform(e.matrix_world)
                s = bpy.data.objects.new("dwarf", mesh)
                bpy.context.collection.objects.link(s)
                s.parent = root
                still.append(s)
                points += [v.co.z for v in mesh.vertices]
        for o in new:
            bpy.data.objects.remove(o)
        low = min(points)
        k = 1.40 / (max(points) - low) if max(points) - low > .1 else 1
        root.scale = (k, k, k)
        root.location = (x, y, -low * k)
        root.rotation_euler.z = [2.0, .9, .3, -.8, -1.3, -2.3, 1.2, 1.5][i]


def battlefield():
    """Grass, trodden mud, a cart track and some stones, in the turned place of the game camera."""
    n = 800
    gx, gy = np.linspace(-32, 32, n), np.linspace(-16, 48, n)
    x, y = np.meshgrid(gx, gy)
    p = np.stack([x, y, np.zeros_like(x)], -1)
    # cart track: from the tongue of the cart to the lower left corner
    a, b = np.array([-4.0, -3.0]), np.array([-17.0, -10.0])
    d = (b - a) / np.linalg.norm(b - a)
    along = (x - a[0]) * d[0] + (y - a[1]) * d[1]
    across = -(x - a[0]) * d[1] + (y - a[1]) * d[0] + .5 * np.sin(along * .35)
    on = smooth(-.8, .4, along)
    ruts = np.maximum(np.exp(-((across - .6) / .16) ** 2), np.exp(-((across + .6) / .16) ** 2)) * on
    path = np.exp(-(across / 1.25) ** 2) * on
    near = smooth(6.2, 3.2, np.hypot(x, y * 1.1))
    mud = np.clip(np.maximum(near * .95, path) + (fbm(p * .55, 5, 501) - .56) * 1.7, 0, 1)
    z = (fbm(p * .5, 4, 502) - .5) * .10 * (1 - near) - ruts * .11 + (fbm(p * 3, 3, 503) - .5) * .05 * mud - .035
    i = np.arange(n * n).reshape(n, n)
    faces = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    m, t, bsdf = material("ground", .95)
    mask = node(t, "ShaderNodeVertexColor", layer_name="col")
    split = node(t, "ShaderNodeSeparateColor")
    t.links.new(mask.outputs[0], split.inputs[0])
    grass = image(t, SRC / "Terrain/Textures/T_Grass_A.png", 5.0)
    earth = image(t, SRC / "PolyHaven/dry_ground_rocks/dry_ground_rocks_diff_2k.jpg", 5.0)
    mixed = node(t, "ShaderNodeMix", data_type="RGBA")
    t.links.new(split.outputs[0], mixed.inputs[0])
    t.links.new(blend(t, "MULTIPLY", 1, grass.outputs[0], (.62, .66, .50, 1)), mixed.inputs[6])
    t.links.new(blend(t, "MULTIPLY", 1, earth.outputs[0], (.30, .26, .22, 1)), mixed.inputs[7])
    t.links.new(mixed.outputs[2], bsdf.inputs["Base Color"])
    g = node(t, "ShaderNodeRGBToBW")
    t.links.new(mixed.outputs[2], g.inputs[0])
    bump(t, bsdf, g.outputs[0], .6, .06)
    add("ground", np.stack([x, y, z], -1).reshape(-1, 3), faces, m, np.repeat(np.clip(mud * 1.25, 0, 1).reshape(-1, 1), 3, 1), None)
    # blades of grass where there is no mud
    blades, t, bsdf = material("blades", .8)
    info = node(t, "ShaderNodeObjectInfo")
    ramp = node(t, "ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (.050, .062, .018, 1), (.135, .130, .045, 1)
    t.links.new(info.outputs["Random"], ramp.inputs[0])
    t.links.new(ramp.outputs[0], bsdf.inputs["Base Color"])
    tufts = []
    for k in range(6):
        g, v, f = random.Random(k), [], []
        for _ in range(46):
            r, th = g.uniform(0, .20) , g.uniform(0, 6.283)
            bx, by, h = r * math.cos(th), r * math.sin(th), g.uniform(.05, .16)
            lx, ly, w = g.uniform(-.09, .09), g.uniform(-.09, .09), g.uniform(.005, .009)
            ww = g.uniform(0, 3.14)
            cx, cy = w * math.cos(ww), w * math.sin(ww)
            s = len(v)
            v += [(bx - cx, by - cy, 0), (bx + cx, by + cy, 0), (bx + lx * .4 + cx * .7, by + ly * .4 + cy * .7, h * .6), (bx + lx * .4 - cx * .7, by + ly * .4 - cy * .7, h * .6), (bx + lx, by + ly, h)]
            f += [(s, s + 1, s + 2, s + 3), (s + 3, s + 2, s + 4)]
        tufts.append(add("tuft", v, f, blades, None, None))
    spots = [[] for _ in tufts]
    while sum(map(len, spots)) < 30000:
        ix, iy = rnd.randrange(n), rnd.randrange(n)
        if mud[iy, ix] < rnd.uniform(.02, .45) and abs(x[iy, ix]) < 17 + .6 * max(0, y[iy, ix]) and y[iy, ix] < 40:
            rnd.choice(spots).append((x[iy, ix] + rnd.uniform(-.05, .05), y[iy, ix] + rnd.uniform(-.05, .05), z[iy, ix], rnd.uniform(0, 6.28), rnd.uniform(.8, 1.5)))
    for tuft, at in zip(tufts, spots):  # one small face for each tuft gives its place, turn and size
        v = [(px + k * .5 * math.cos(t + q), py + k * .5 * math.sin(t + q), pz) for px, py, pz, t, k in at for q in (.785, 2.356, 3.927, 5.498)]
        field = add("field", v, np.arange(len(v)).reshape(-1, 4), blades, None, None)
        field.instance_type, field.use_instance_faces_scale = "FACES", True
        field.instance_faces_scale = 1.41
        field.show_instancer_for_render = False
        tuft.parent = field


# ---------- light and camera ----------
s = bpy.context.scene
s.render.engine = "CYCLES"
s.cycles.device = "CPU"
s.cycles.use_denoising = True
s.cycles.adaptive_threshold = .03
s.cycles.max_bounces = 6
s.render.use_persistent_data = False
s.view_settings.view_transform = "Standard"
world = bpy.data.worlds.new("w")
s.world = world
world.use_nodes = True
back = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
sun = bpy.data.lights.new("sun", "SUN")
so = bpy.data.objects.new("sun", sun)
bpy.context.collection.objects.link(so)
cam = bpy.data.cameras.new("cam")
co = bpy.data.objects.new("cam", cam)
bpy.context.collection.objects.link(co)
s.camera = co


def shot(pitch, turn, target, dist, size):
    p, t = math.radians(pitch), math.radians(turn)
    co.location = Vector(target) + dist * Vector((math.sin(t) * math.cos(p), -math.cos(t) * math.cos(p), math.sin(p)))
    co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
    s.render.resolution_x, s.render.resolution_y = (int(v * SCALE) for v in size)
    s.render.filepath = OUT
    bpy.ops.render.render(write_still=True)


if SHOT == "game":
    s.cycles.samples = 96
    a = math.radians(-45)
    mine.rotation_euler.z = a
    mine.location = (-(MID[0] * math.cos(a) - MID[1] * math.sin(a)), -(MID[0] * math.sin(a) + MID[1] * math.cos(a)), 0)
    battlefield()
    dwarves()
    back.inputs[0].default_value, back.inputs[1].default_value = (.80, .88, 1, 1), .75
    sun.energy, sun.angle, sun.color = 2.15, math.radians(14), (1, .97, .93)
    so.rotation_euler = (math.radians(46), 0, math.radians(-42))
    cam.angle = math.radians(54)
    shot(38, 0, (0, 1.6, 2.2), 14 / math.tan(math.radians(27)), (2048, 1152))
else:
    s.cycles.samples = 128
    s.render.film_transparent = True
    pitch, turn = {"front": (0, 0), "high-front": (38, 45), "high-back": (38, 225),
                   "corner": (38, 45), "rear": (38, 225), "side-front": (0, 0), "side-left": (0, 90), "side-back": (0, 180), "side-right": (0, 270)}[SHOT]  # left: the mine's own
    back.inputs[0].default_value, back.inputs[1].default_value = (1, 1, 1, 1), .60
    sun.energy, sun.angle = 3.3, math.radians(16)
    so.rotation_euler = (math.radians(40), 0, math.radians(turn - 25))
    cam.type, cam.ortho_scale = "ORTHO", 11.4
    if SHOT.startswith("side"):
        shot(pitch, turn, (*MID, 4.6), 40, (2048, 2048))
    elif SHOT in ("corner", "rear"):  # square ones for the stages, whose pieces lie wider
        shot(pitch, turn, (*MID, 2.6), 40, (2048, 2048))
    else:
        shot(pitch, turn, (.8, -1.5, 3.8), 40, (1024, 1152))
