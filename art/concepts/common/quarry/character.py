"""Final concept of the Quarry, level 1, from option A: a detailed solid, rendered (T344).

    blender -b --factory-startup -t 8 -P character.py -- build <quarry.blend> <checkout with unreal SourceArt> <warlords-media>
    blender -b <quarry.blend> -t 8 -P character.py -- <front|high-front|high-back|game|side-front|side-left|side-back|side-right> <out.png> <checkout> <warlords-media> [scale of the picture, 1]

The image generators were at their limit, so the quarry is modelled here, on the measures of
scale/blockout.py (metres, front -Y, right +X, ground 0) and rendered with Cycles. Numbers in
brackets are the parts of wbc2-details.md. One seed: every picture shows the same rocks.
Wood, cart, barrels, meadow and dwarves come from the Crystal Mine (T341), so the mines are one
family. render_character.sh renders and joins all pictures.
The file also keeps, hidden, the hill of the ruin and of the half restored quarry (T358): stages.py
makes the stages with them, render_stages.sh draws the stages and the four sides.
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
MIDDLE = 1.0  # as in blockout.py: depth of the middle of the ground the quarry takes
SPOTS = [(-6.6, -1.6), (-5.0, -3.8), (-3.1, -5.7), (.8, -5.4), (3.6, -4.8), (5.9, -3.0), (7.2, -.2), (-7.4, 1.2)]
rnd = random.Random(344)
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




BLUE = np.array([.021, .083, .30])  # looks like 2F5FA8 in daylight


# ---------- broken stone ----------
def broken(p, size, seed):
    """Broken faces: each cell of the stone has a flat face of its own. Returns height, crack (1 in the joint) and a tone."""
    q = p / size
    i = np.floor(q).astype(np.int64)
    best, second = np.full(len(p), 9.0), np.full(len(p), 9.0)
    height, tone = np.zeros(len(p)), np.zeros(len(p))
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            for z in (-1, 0, 1):
                c = i + np.array([x, y, z])
                off = q - c - np.stack([hashed(c, seed + k) for k in range(3)], -1)
                d = (off ** 2).sum(-1)
                tilt = np.stack([hashed(c, seed + 3 + k) - .5 for k in range(3)], -1)
                near = d < best
                second = np.where(near, best, np.minimum(second, d))
                height = np.where(near, (off * tilt).sum(-1) * 2.4 + (hashed(c, seed + 6) - .5) * .9, height)
                tone = np.where(near, hashed(c, seed + 7), tone)
                best = np.where(near, d, best)
    return height, smooth(.045, 0, np.sqrt(second) - np.sqrt(best)), tone


STONE_TONE = np.array([.205, .140, .098])
SCAR = np.array([.47, .285, .20])
VIOLET = np.array([.150, .102, .090])


def stone_colour(p, up, seed, tone=1.0):
    """Brown-grey rock, a little violet in the shade, pale grit and dust on what lies flat."""
    c = mix(np.broadcast_to(STONE_TONE, (len(p), 3)), VIOLET, smooth(.45, .62, fbm(p * .9, 3, seed + 80)) * .8)
    c = c * tone * (.62 + .76 * fbm(p * 2.4, 4, seed + 81))[:, None]
    c = mix(c, [.30, .222, .160], smooth(.55, .95, up) * smooth(.45, .62, fbm(p * 3.2, 4, seed + 82)) * .45)
    return c


# ---------- the hill (1 to 5) ----------
FOOT, RADII, TOP, HEIGHT = (1.3, 1.45), (3.35, 2.95), (.55, 2.45), 3.2
BITE, BITE_R = (-.35, .25), 1.52


def hill_height(x, y, stage=3):
    """scale/blockout.py on arrays: a mound with a round bite out of its front left. Second: the mound without the bite.
    Third: how much of the point is fallen rock. Stage 1: the brow came down and lies as a fan in the cut; 2: half cleared."""
    dx, dy = x - TOP[0], y - TOP[1]
    ex, ey = (TOP[0] - FOOT[0]) / RADII[0], (TOP[1] - FOOT[1]) / RADII[1]
    ux, uy = dx / RADII[0], dy / RADII[1]
    a, b, c = ux * ux + uy * uy + 1e-9, 2 * (ex * ux + ey * uy), ex * ex + ey * ey - 1
    k = 2 * a / (-b + np.sqrt(b * b - 4 * a * c))
    whole = HEIGHT * (1 - np.minimum(k, 1.2) ** 1.75)
    t = np.arctan2(y - BITE[1], x - BITE[0])
    d = np.hypot(x - BITE[0], y - BITE[1]) - BITE_R + .12 * np.sin(5 * t)
    d = np.where((y < BITE[1]) & (x < BITE[0] + 1.0), -1, d)
    if stage == 3:
        return np.minimum(whole, d * 6.5), whole, np.zeros_like(whole)
    p = np.stack([x, y, np.zeros_like(x)], -1)
    wild = fbm(p * 1.3, 3, 301) - .5
    crest, back, wall, high, fall = ((2.12, .42, 3.2, 1.90, .70), (2.62, .14, 6.5, 1.40, .74))[stage - 1]
    crest = crest + wild * .9 - .10 * (x - TOP[0])
    whole = np.where(whole > 0, -.16 * np.logaddexp(-whole / .16, -crest / .16), whole)  # only the top is lower, the foot stays
    rock = np.minimum(whole, (d - back - wild * .5) * wall)
    fan = high + wild * .55 - fall * np.hypot(x - .15, (y - 1.85) * .92)
    fan = np.minimum(fan, whole - .02)
    return np.maximum(rock, fan), whole, smooth(-.12, .12, fan - rock)


def solid(name, verts, faces, voxel):
    """An even skin of small triangles over a closed shape."""
    o = add(name, verts, faces, ROCK, None, None)
    m = o.modifiers.new("skin", "REMESH")
    m.mode, m.voxel_size = "VOXEL", voxel
    mesh = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    v, n = np.empty(len(mesh.vertices) * 3), np.empty(len(mesh.vertices) * 3)
    mesh.vertices.foreach_get("co", v)
    mesh.vertices.foreach_get("normal", n)
    mesh.calc_loop_triangles()
    f = np.empty(len(mesh.loop_triangles) * 3, int)
    mesh.loop_triangles.foreach_get("vertices", f)
    return v.reshape(-1, 3), n.reshape(-1, 3), f.reshape(-1, 3)


def on_ground(v, f):
    """Cut a rock flat at the ground: what is wholly under it goes, so that no underside shows."""
    keep = (v[f][:, :, 2] > 0).any(1)
    v[:, 2] = np.maximum(v[:, 2], 0)
    return f[keep]


def eased(values, f, times):
    """Average each point with its neighbours, so that a step in the rock does not stretch one row of triangles."""
    a = np.concatenate([f[:, 0], f[:, 1], f[:, 2]])
    b = np.concatenate([f[:, 1], f[:, 2], f[:, 0]])
    count = np.bincount(a, minlength=len(values)) + 1
    for _ in range(times):
        values = (values + np.bincount(a, values[b], len(values))) / count
    return values


def hill(stage=3):
    n = 260
    gx, gy = np.meshgrid(np.linspace(-2.6, 5.2, n), np.linspace(-2.0, 4.9, n))
    z = np.maximum(hill_height(gx, gy, stage)[0], -.35)
    top = np.stack([gx, gy, z], -1).reshape(-1, 3)
    low = top * [1, 1, 0] + [0, 0, -.6]
    i = np.arange(n * n).reshape(n, n)
    q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    edge = np.concatenate([i[0], i[1:, -1], i[-1, -2::-1], i[-2:0:-1, 0]])
    wall = np.stack([edge, edge + n * n, np.roll(edge, -1) + n * n, np.roll(edge, -1)], -1)
    v, nor, f = solid("hill", np.concatenate([top, low]), np.concatenate([q, q[:, ::-1] + n * n, wall]), .021)
    keep = (v[f][:, :, 2] > -.12).any(1)
    f = f[keep]
    used, f = np.unique(f, return_inverse=True)
    v, nor, f = v[used], nor[used], f.reshape(-1, 3)
    x, y, z = v.T
    _, whole, fallen = hill_height(x, y, stage)
    t = np.arctan2(y - BITE[1], x - BITE[0])
    cut = smooth(.10, .42, whole - z) * smooth(2.5, 2.2, np.hypot(x - BITE[0], y - BITE[1])) * (1 - fallen)  # the wall of the cut [2]
    wob = (fbm(v * 2.3, 3, 11) - .5)
    # fresh scar [3]: down the right side of the cut and over its lip
    lip = smooth(2.45, 2.05, np.hypot(x - BITE[0], y - BITE[1]) + wob * .8)
    scar = smooth(-.50, -.25, t + wob * .8) * smooth(.80, .50, t + wob * .8) * lip * smooth(1.50, 1.78, np.hypot(x - BITE[0], y - BITE[1]) + wob * .5) * (z > -.2)
    if stage < 3:  # the rock broke anew all along the brow
        brow = smooth(2.75, 2.35, np.hypot(x - BITE[0], y - BITE[1]) + wob * .9) * smooth(.10, .35, whole - z) * smooth(.35, .55, fbm(v * 1.6, 3, 305))
        scar = np.maximum(scar, brow * (.95 if stage == 1 else .55)) * (1 - fallen)
    bed = v + np.stack([fbm(v * 1.1, 2, s) - .5 for s in (21, 22, 23)], -1) * .5
    h1, k1, t1 = broken(bed * [1, 1, 1.5], .95, 31)
    h2, k2, t2 = broken(bed * [1, 1, 1.3], .36, 41)
    h3, k3, t3 = broken(v, .13, 51)
    out = h1 * .155 + h2 * .085 + h3 * .030 - k1 * .015 - k2 * .008 + (fbm(v * 7, 4, 61) - .5) * .07
    # deep upright grooves of the picks
    groove = fbm(np.stack([t * 9, np.hypot(x, y) * .8, z * .55], -1) + wob[:, None] * .5, 3, 71)
    fine = fbm(np.stack([t * 26, np.hypot(x, y), z * 1.1], -1), 2, 72)
    inside = (groove - .5) * .46 + (fine - .5) * .12 + h2 * .07 + h3 * .03 - k2 * .015
    if stage < 3:  # no knob on the lower brow
        out = out - h1 * .155 * smooth(1.6, 2.0, v[:, 2])
    out = out + fallen * (h2 * .16 + h3 * .07 - k2 * .05 - h1 * .10)  # heaped pieces, no bedding
    push = eased(out + (inside - out) * cut, f, 1)
    v = v + nor * push[:, None]
    c = stone_colour(v, nor[:, 2], 90, .90) * (.80 + .20 * t1 + .16 * t2 + .10 * t3)[:, None]
    c = c * (1 - .22 * np.maximum(k1, k2 * .8) * (1 - cut))[:, None]
    c = mix(c, c * [.56, .52, .50], cut * .95)
    c = c * (1 + cut * (smooth(.32, .62, groove) - .62) * .9)[:, None]
    pale = SCAR * (.62 + .40 * t2 + .20 * t3 + .35 * (fbm(v * 4, 3, 95) - .5))[:, None]
    c = mix(c, pale, scar * .85)
    c = mix(c, np.array([.30, .205, .150]) * (.55 + .55 * t2 + .35 * t3)[:, None] * (1 - .45 * k2)[:, None], fallen * .6)
    c = mix(c, [.27, .215, .17], smooth(.40, .02, v[:, 2] + wob * .5) * .45)  # dust at the foot
    f = on_ground(v, f)
    o = add("hill" if stage == 3 else f"hill {stage}", v, f, ROCK, c)
    o.hide_render = o.hide_viewport = stage < 3


def floor():
    """Trodden stone dust in the cut [5], with a ragged edge."""
    rows, cols = 90, 360
    t = np.linspace(0, 2 * np.pi, cols, endpoint=False)[None] * np.ones((rows, 1))
    k = np.linspace(1, .02, rows)[:, None]
    round_ = np.stack([np.cos(t), np.sin(t), np.zeros_like(t)], -1)
    d = k * (1.55 + (fbm(round_ * 2.6, 4, 203) - .5) * .9)
    x, y = -.45 + d * np.cos(t) * 1.05, .25 + d * np.sin(t) * 1.15
    p = np.stack([x, y, np.zeros_like(x)], -1)
    z = (.035 + (fbm(p * 2.6, 5, 201) - .5) * .06) * smooth(1, .9, k)
    c = np.broadcast_to([.245, .190, .148], (*x.shape, 3)) * (.6 + .8 * fbm(p * 5, 4, 202))[..., None]
    add("floor", np.stack([x, y, np.maximum(z, 0)], -1).reshape(-1, 3), grid_faces(rows, cols), ROCK, c.reshape(-1, 3))


# ---------- loose stone (8 to 13, 16) ----------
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


def block(at, size, turn=(0, 0, 0), tone=1.0, pale=None, parent=mine, count=[0]):
    """A broken block or slab: six uneven faces, corners knocked off. `size`: half length, width, height."""
    count[0] += 1
    seed = count[0]
    g = np.random.default_rng(seed + 900)
    big = max(size)
    d, f = ball(6 if big > .24 else 5 if big > .12 else 3)
    n = np.concatenate([np.eye(3), -np.eye(3)]) + g.normal(scale=.17, size=(6, 3))
    more = g.normal(size=(6, 3))
    n = np.concatenate([n, more])
    n /= np.linalg.norm(n, axis=1)[:, None]
    h = np.concatenate([g.uniform(.84, 1.0, 6), g.uniform(.98, 1.32, 6)])
    k = np.maximum(d @ n.T / h, 1e-3)
    which = k.argmax(1)
    radius = np.log(np.exp(k * 34).sum(1)) / 34
    p = d / radius[:, None] * np.asarray(size)
    m = np.array((Matrix.Rotation(turn[2], 3, "Z") @ Matrix.Rotation(turn[1], 3, "Y") @ Matrix.Rotation(turn[0], 3, "X")))
    q = p + seed * 7.3
    s = big ** .5
    h1, k1, t1 = broken(q, .30 * s + .05, seed)
    p = p + d * ((h1 * .055 - k1 * .010) * s + (fbm(q * 9, 4, seed) - .5) * .040 * s)[:, None]
    p, up = p @ m.T, (n[which] @ m.T)[:, 2]
    base = tone * g.uniform(.84, 1.18)
    c = stone_colour(q, up, seed, base) * (.86 + .28 * t1)[:, None]
    fresh = g.random(12) < (.28 if pale is None else pale)
    c = mix(c, SCAR * base * (.55 + .5 * fbm(q * 4, 3, seed + 5))[:, None], fresh[which] * .55)
    p = p + np.asarray(at)
    if parent is mine:
        c = mix(c, [.12, .092, .070], smooth(.12, 0, p[:, 2]) * .5)
        f = on_ground(p, f)
    return add("block", p, f, ROCK, c, parent)


def boulder(at, size, peak, seed, cleft=None):
    """A natural weathered rock that sits on the ground. `peak`: direction of its blunt top; `cleft`: x and depth of the split."""
    d, f = ball(7)
    g = np.random.default_rng(seed)
    n = np.concatenate([g.normal(size=(15, 3)), [[0, 0, -1]]])
    n /= np.linalg.norm(n, axis=1)[:, None]
    h = np.concatenate([g.uniform(.80, 1.0, 15), [.72]])
    top = np.array(peak, float)
    top /= np.linalg.norm(top)
    k = 1 / np.maximum(d @ n.T / h, 1e-3)
    r = -np.log(np.exp(-k * 15).sum(1) + math.exp(-15 * 1.04)) / 15
    r = r + .46 * np.exp(-(np.arccos(np.clip(d @ top, -1, 1)) / .52) ** 1.3)
    p = d * r[:, None] * size
    dark = np.zeros(len(p))
    if cleft:
        x0, depth = cleft
        line = p[:, 0] - x0 - (fbm(p * [0, 1.6, 2.2] + seed, 3, seed) - .5) * .55
        dark = np.exp(-(line / .13) ** 2) * smooth(-.75, .1, p[:, 2] / size[2])
        p = p - d * (np.exp(-(np.abs(line) / .30) ** 1.2) * depth * smooth(-.75, .1, p[:, 2] / size[2]))[:, None]
    q = p + seed * 3.1
    h1, k1, t1 = broken(q, .62, seed + 1)
    h2, k2, t2 = broken(q, .24, seed + 11)
    p = p + d * eased(h1 * .11 + h2 * .045 - k1 * .010 - k2 * .004 + (fbm(q * 7, 4, seed) - .5) * .06, f, 2)[:, None]
    c = stone_colour(q, d[:, 2], seed) * (.82 + .22 * t1 + .18 * t2)[:, None] * (1 - .15 * k1)[:, None]
    c = mix(c, [.045, .034, .028], dark * .9)
    p = p + np.asarray(at)
    c = mix(c, [.13, .10, .078], smooth(.30, 0, p[:, 2]) * .6)
    f = on_ground(p, f)
    add("boulder", p, f, ROCK, c)


def lie(x, y, r, tone=1.0, sink=.28, pale=None):
    """One rough block of about r lying on the ground, turned at will."""
    size = np.array([rnd.uniform(.95, 1.2), rnd.uniform(.72, 1.0), rnd.uniform(.58, .85)]) * r
    block((x, y, size[2] - r * sink), size, (rnd.uniform(-.35, .35), rnd.uniform(-.35, .35), rnd.uniform(0, 6.28)), tone, pale)


def loose_stone():
    boulder((-3.0, 3.05, .82), (1.12, 1.00, 1.00), (-.16, -.12, 1), 7)                  # large boulder [8]
    block((-4.02, 2.62, .36), (.34, .30, .50), (.10, .42, .3), pale=.1)                 # and its slab
    boulder((-3.35, 1.50, .52), (.96, .74, .78), (.55, 0, 1), 15, cleft=(.10, .80))     # split boulder [9]
    block((-4.24, 1.42, .22), (.28, .32, .32), (.05, .45, -.2), pale=.1)                # and its slab
    for x, y, r in ((-2.32, 2.02, .40), (-2.05, 1.38, .44), (-1.82, .78, .36), (-2.36, .92, .27), (-1.62, 1.55, .30)):
        lie(x, y, r, pale=.4)                                                           # rubble of the left arm [10]
    # skirt [11]: along the foot of the right arm, from the mouth of the cut to the far right
    line = [(.92, -1.02), (1.25, -1.36), (1.72, -1.52), (2.20, -1.60), (2.68, -1.48), (3.12, -1.28), (3.55, -1.00), (3.92, -.66), (4.26, -.28), (4.50, .16), (4.62, .62)]
    radii = [.33, .27, .37, .25, .39, .30, .24, .40, .31, .37, .28]
    for i, ((x, y), r) in enumerate(zip(line, radii)):
        inward = Vector((FOOT[0] - x, FOOT[1] - y)).normalized()
        x, y = x - inward.x * .13, y - inward.y * .13
        lie(x + rnd.uniform(-.05, .05), y + rnd.uniform(-.05, .05), r * 1.06, 1.22, rnd.uniform(.10, .45), .4)
        if i % 2 == 0:  # a second one leans on the hill
            s = rnd.uniform(.20, .30)
            block((x + inward.x * .42, y + inward.y * .42, .34), (s, s * .8, s * .7), (rnd.uniform(-.6, .6), rnd.uniform(-.6, .6), rnd.uniform(0, 6)), 1.15)
        for _ in range(4):
            lie(x + rnd.uniform(-.38, .38), y + rnd.uniform(-.34, .12), rnd.uniform(.07, .15))
    # mouth of the cut [12]: a loose handful, two slabs upright
    for x, y, r in ((.42, .62, .27), (.78, .22, .30), (.30, .10, .20), (.52, -.42, .29), (.98, -.30, .25), (.18, -.72, .22), (.62, 1.05, .22)):
        lie(x, y, r, pale=.4)
    block((.92, -.66, .36), (.28, .11, .42), (.22, .10, .5), pale=.4)
    block((.70, .62, .38), (.24, .10, .44), (-.25, -.12, -.6), pale=.4)
    lie(1.10, -2.08, .33)   # stray blocks [13]
    lie(4.72, 1.42, .36)
    # small broken stone round the whole foot, also behind
    for _ in range(330):
        t = rnd.uniform(0, 6.283)
        if 2.75 < t < 4.35:
            continue
        k = rnd.uniform(.97, 1.09)
        x, y = FOOT[0] + RADII[0] * k * math.cos(t), FOOT[1] + RADII[1] * k * math.sin(t)
        r = rnd.choice((.04, .06, .06, .09, .12, .17)) * rnd.uniform(.8, 1.2)
        lie(x, y, r)
    for _ in range(80):  # chips in the cut and before it
        lie(rnd.uniform(-1.5, .9), rnd.uniform(-.9, 1.4), rnd.uniform(.025, .07), pale=.6)


# ---------- wood ----------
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


def pole(mat, a, b, w, t, parent=mine):
    """A squared bar from a to b."""
    a, b = Vector(a), Vector(b)
    o = board(mat, ((b - a).length, w, t), (a + b) / 2, parent=parent, w=.014)
    o.rotation_euler = (b - a).to_track_quat("X", "Z").to_euler()
    return o


def ladder():
    """Two poles, five rungs, free ends above the last one [6]."""
    foot, head = Vector((-.32, .72, 0)), Vector((-.32, 1.62, 2.12))
    side = Vector((.24, 0, 0))
    for s in (-1, 1):
        pole(LADDER, foot + side * s, head + side * s + Vector((s * .01, 0, rnd.uniform(-.05, .05))), .085, .085)
    for i in range(5):
        c = foot + (head - foot) * (.12 + .185 * i)
        pole(LADDER, c - side * 1.28 + Vector((0, -.045, rnd.uniform(-.012, .012))), c + side * 1.28 + Vector((0, -.045, 0)), .06, .07)


def sign():
    """One post, a framed board, a flat panel notched at both sides [19, 20]."""
    x, y = 1.89, -2.57
    pole(LADDER, (x, y, 0), (x + .01, y, 1.64), .13, .12)
    face = y - .10
    for i in range(3):
        board(PLANK, (.84, .05, .17), (x, face, 1.04 + .172 * i), parent=mine)
    for z in (.93, 1.49):
        board(LADDER, (.98, .09, .085), (x, face - .015, z), (0, rnd.uniform(-.012, .012), 0), mine)
    for s in (-1, 1):
        board(LADDER, (.50, .09, .085), (x + s * .445, face - .015, 1.21), (0, math.pi / 2, 0), mine)
    out = [(-.40, -.235), (.40, -.235), (.385, -.12), (.29, -.03), (.29, .03), (.385, .12), (.40, .235), (-.40, .235), (-.385, .12), (-.29, .03), (-.29, -.03), (-.385, -.12)]
    n = len(out)
    v = [(x + a, yy, 1.21 + b) for yy in (face - .026, face - .052) for a, b in out]
    f = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    o = add("panel", v, f, PAINT, None, soft=False)
    import bmesh
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(o.data)
    b.free()


def cart():
    """The cart of the four mines [14, 15, 17, 18], here with iron under the rim and a light ledge below, full of slabs [16]."""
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
        board(PAINT, (2.40, .14, .10), (0, s * .575, 1.05), parent=holder, w=.015)
        board(PAINT, (1.02, .14, .10), (s * 1.135, 0, 1.05), (0, 0, side), holder, .015)
        board(IRON, (2.29, .03, .10), (0, s * .610, .945), parent=holder, w=.006)
        board(IRON, (1.22, .03, .10), (s * 1.128, 0, .945), (0, 0, side), holder, .006)
        board(LADDER, (2.36, .09, .075), (0, s * .64, .475), parent=holder)
        board(LADDER, (1.26, .09, .075), (s * 1.16, 0, .475), (0, 0, side), holder)
        board(PLANK, (2.0, .10, .10), (0, s * .36, .385), parent=holder)
        for x in (-.68, .68):
            wheel(holder, x, s * .765, s)
    for x in (-.68, .68):
        board(IRON, (1.62, .07, .07), (x, 0, .33), (0, 0, side), holder)
    board(PLANK, (2.05, 1.04, .05), (0, 0, .80), parent=holder)
    for x, y, z, size, turn in (  # two layers of slabs lying across each other
            (-.72, .16, .97, (.36, .27, .10), (.10, -.16, .5)), (-.62, -.24, .98, (.33, .20, .11), (-.12, .10, -.3)),
            (.02, .20, .98, (.38, .24, .10), (.14, .12, -.2)), (.08, -.24, .98, (.37, .21, .11), (-.10, -.12, .25)),
            (.72, .18, .98, (.31, .25, .11), (.10, .10, 1.2)), (.74, -.22, .98, (.29, .21, .11), (-.10, .14, .2)),
            (-.42, .02, 1.15, (.42, .29, .09), (.16, -.20, .7)), (.30, .06, 1.17, (.44, .30, .10), (-.14, .22, -.45)),
            (-.02, -.10, 1.31, (.36, .25, .085), (.20, .14, 1.0)), (-.84, -.02, 1.12, (.21, .24, .08), (.0, -.30, .2)),
            (.84, .0, 1.12, (.20, .25, .08), (.1, .28, -.3))):
        block((x, y, z), size, turn, 1.06, .22, holder)
    for _ in range(26):
        s = rnd.uniform(.05, .10)
        block((rnd.uniform(-.92, .92), rnd.uniform(-.44, .44), rnd.uniform(.98, 1.08)), (s, s * .8, s * .6), [rnd.uniform(-.5, .5) for _ in range(3)], 1, .4, holder)
    pole(LADDER, (1.10, 0, .47), (1.84, 0, .30), .10, .09, holder)
    board(IRON, (.44, .11, .11), (1.84, 0, .30), (0, 0, side), holder, .02)
    holder.location = (-1.2, -1.60, 0)
    holder.rotation_euler.z = math.radians(-120)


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
    ROCK = rock_material("rock", 7, .34)
    PLANK = wood_material("plank", (.30, .110, .045), (.080, .028, .012), 0)
    BARREL = wood_material("barrel", (.46, .235, .075), (.23, .10, .030), 2, 45, .22)
    LADDER = wood_material("ladder", (.50, .225, .070), (.20, .075, .022), 0)
    IRON = worn_material("iron", (.055, .05, .048), (.13, .055, .025), .55, .7, .40)
    PAINT = worn_material("paint", BLUE, (.13, .06, .03), .7, 0, .345)
    hill()
    floor()
    loose_stone()
    for part in (ladder, sign, cart):  # stages.py finds the pieces by these names
        before = set(bpy.data.objects)
        part()
        for o in set(bpy.data.objects) - before:
            if o.parent == mine and o.type == "MESH":
                o.name = part.__name__
    barrel(-1.30, .98, .30, .82, .4)  # two kegs without hoops [7]
    barrel(-.90, .60, .21, .57, 1.9)
    hill(1)
    hill(2)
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
    a, b = np.array([-2.0, -4.2]), np.array([-13.0, -10.5])
    d = (b - a) / np.linalg.norm(b - a)
    along = (x - a[0]) * d[0] + (y - a[1]) * d[1]
    across = -(x - a[0]) * d[1] + (y - a[1]) * d[0] + .5 * np.sin(along * .35)
    on = smooth(-.8, .4, along)
    ruts = np.maximum(np.exp(-((across - .6) / .16) ** 2), np.exp(-((across + .6) / .16) ** 2)) * on
    path = np.exp(-(across / 1.25) ** 2) * on
    near = smooth(6.6, 3.8, np.hypot(x * .95, (y + .3) * 1.25))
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


if SHOT == "game":  # camera, place and size of scale/guide-game.png
    s.cycles.samples = 96
    mine.location = (0, -MIDDLE, 0)
    battlefield()
    dwarves()
    back.inputs[0].default_value, back.inputs[1].default_value = (.80, .88, 1, 1), .75
    sun.energy, sun.angle, sun.color = 2.8, math.radians(9), (1, .97, .93)
    so.rotation_euler = (math.radians(46), 0, math.radians(-42))
    cam.angle = math.radians(54)
    shot(38, 0, (0, -.4, .6), 14 / math.tan(math.radians(27)), (2048, 1152))
else:
    s.cycles.samples = 128
    s.render.film_transparent = True
    if SHOT.startswith("side"):  # square, one size and one ground line for all stages; left is the quarry's own left
        side = {"front": 0, "left": 90, "back": 180, "right": 270}[SHOT[5:]]
        pitch, turn, height, size = 0, side, 2.6, (2048, 2048)
    else:
        pitch, turn, height, size = {"front": (0, 0, 1.5, (1536, 614)), "high-front": (38, 0, .9, (1536, 1010)), "high-back": (38, 180, .9, (1536, 1010))}[SHOT]
    back.inputs[0].default_value, back.inputs[1].default_value = (1, 1, 1, 1), .60
    sun.energy, sun.angle = 3.3, math.radians(16)
    so.rotation_euler = (math.radians(40), 0, math.radians(turn - 30))
    cam.type, cam.ortho_scale = "ORTHO", 11.0
    shot(pitch, turn, (0, .9, height), 40, size)
