"""A solid of the Eagle that wears its approved pictures: every side comes from the same shape (T338).

    blender -b -P solid.py -- <character/v001 folder> <out folder> [view ...]

Outline and colours come from the front and from the top and bottom of sheet.png (VA02).
Span = 1 unit, beak to -Y, up +Z, centre of the span at x = 0. Writes {front,left,back,right,top,bottom}.png, 2048 px,
the span 90 % of the width in every one, and {left,right}-large.png. The depth of head and body is ours.
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np

src, out = map(Path, sys.argv[sys.argv.index("--") + 1:][:2])
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
wanted = sys.argv[sys.argv.index("--") + 3:]


def load(name):
    im = bpy.data.images.load(str(src / name))
    w, h = im.size
    return np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1, :, :3]


def crop(a):
    solid = a.min(2) < 0.93
    rows, cols = np.flatnonzero(solid.sum(1) > 2), np.flatnonzero(solid.sum(0) > 2)
    return a[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1], solid[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1]


front, fmask = crop(load("character-front.png"))
sheet = load("sheet.png")
half = sheet.shape[0] // 2
top, tmask = crop(sheet[:half])
bottom, bmask = crop(sheet[half:])
W = front.shape[1]


def trim(mask, times):
    """Less rim, so no pale line is left round the feathers."""
    m = mask.copy()
    for _ in range(times):
        m[1:-1, 1:-1] &= m[:-2, 1:-1] & m[2:, 1:-1] & m[1:-1, :-2] & m[1:-1, 2:]
    return m


def smooth(v, n):
    pad = np.pad(v, n, mode="edge")
    return np.convolve(pad, np.ones(2 * n + 1) / (2 * n + 1), "valid")


def edges(mask):
    """First and last solid row of each column, on 401 columns of the span."""
    h, w = mask.shape
    first = np.array([np.flatnonzero(c)[0] if c.any() else 0 for c in mask.T], float)
    last = np.array([np.flatnonzero(c)[-1] if c.any() else 0 for c in mask.T], float)
    at = np.linspace(0, w - 1, 401).astype(int)
    return first[at] / w, last[at] / w


X = np.linspace(-.5, .5, 401)
arm = np.abs(X) > .078                      # the wing itself; the body hides the rest
zl, zt = edges(fmask)
yl, yt = edges(tmask)
for v in (zl, zt, yl, yt):
    v[:] = np.interp(X, X[arm], v[arm])
    v[:] = smooth((v + v[::-1]) / 2, 4)
    line = np.polyfit(X[(X > .30) & (X < .40)], v[(X > .30) & (X < .40)], 1)
    tip = np.clip((np.abs(X) - .38) / .04, 0, 1)      # the fingers stay straight
    v[:] = v * (1 - tip) + np.polyval(line, np.abs(X)) * tip


def material(name, pixels=None, mask=None, colour=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    o, em = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeEmission")
    if pixels is None:
        geo, ramp = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeVectorMath")
        ramp.operation = "DOT_PRODUCT"
        ramp.inputs[1].default_value = (-.2, -.3, .5)
        mix = n.new("ShaderNodeMapRange")
        mix.inputs["From Min"].default_value, mix.inputs["To Min"].default_value = -.6, .55
        mix.inputs["From Max"].default_value, mix.inputs["To Max"].default_value = .6, 1.1
        l.new(geo.outputs["Normal"], ramp.inputs[0])
        l.new(ramp.outputs["Value"], mix.inputs["Value"])
        em.inputs["Color"].default_value = (*colour, 1)
        l.new(mix.outputs["Result"], em.inputs["Strength"])
        l.new(em.outputs[0], o.inputs[0])
        return m
    h, w = mask.shape
    im = bpy.data.images.new(name, w, h, alpha=True)
    im.pixels = np.dstack([pixels, mask.astype(np.float32)])[::-1].ravel()
    im.pack()
    t, clear, mx = n.new("ShaderNodeTexImage"), n.new("ShaderNodeBsdfTransparent"), n.new("ShaderNodeMixShader")
    t.image, t.extension = im, "CLIP"
    l.new(t.outputs["Color"], em.inputs["Color"])
    l.new(t.outputs["Alpha"], mx.inputs[0])
    l.new(clear.outputs[0], mx.inputs[1])
    l.new(em.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], o.inputs[0])
    return m


def mesh(name, verts, faces, mat, uv=None, soft=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in verts], [], faces)
    if uv is not None:
        layer = me.uv_layers.new()
        for loop in me.loops:
            layer.data[loop.index].uv = uv[loop.vertex_index]
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = soft
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    return ob


def grid(n, m):
    return [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)]


H = top.shape[0] / W                         # beak to tail, in spans
Z0 = zl[200]                                 # shoulder height is z = 0


def sheet_mesh(name, pixels, mask, drop, keep):
    """The planform bent to the heights seen from the front."""
    h, w = mask.shape
    m = trim(mask, 1)
    m[~keep(w, h)] = False
    mat = material(name, pixels, m)
    vs, uv = [], []
    for i, x in enumerate(X):
        for y in np.linspace(.03, .26, 41):
            t = (y - yl[i]) / (yt[i] - yl[i])
            bow = math.sin(math.pi * min(max(t, 0), 1))
            z = zl[i] + (zt[i] - zl[i]) * t - .012 * bow
            vs.append((x, y, -(z - Z0) - drop * bow ** .5))
            uv.append((x + .5, 1 - y / H))
    return mesh(name, vs, grid(401, 41), mat, uv)


def wings(w, h):
    ok = np.ones((h, w), bool)
    ys = np.arange(h)[:, None] / w
    near = np.abs(np.arange(w) / w - .5) < .09    # the tail is not wing
    at = np.arange(w) / w - .5
    return ok & (~near[None] | ((ys < np.interp(at, X, yt)[None] + .003) & (ys > np.interp(at, X, yl)[None] - .002)))


sheet_mesh("wing-top", top, tmask, 0, wings)
sheet_mesh("wing-bottom", bottom, bmask, .008, lambda w, h: wings(w, h) & ~(   # nor the folded feet
    (np.abs(np.arange(w) / w - .5) < .05)[None] & (np.arange(h)[:, None] / w > .14)))

# The tail: the blue fan of the top view, level with the lower back.
tail0, tail_z = .235, -.036
for name, pix, msk, dz in (("tail-top", top, tmask, 0), ("tail-bottom", bottom, bmask, -.0015)):
    h, w = msk.shape
    m = msk.copy()
    m[:int(tail0 * w)] = False
    if name == "tail-bottom":                # the folded feet of the sheet are not in this pose
        pix = top[np.minimum(np.arange(h), top.shape[0] - 1)] * .8
        m = tmask[np.minimum(np.arange(h), top.shape[0] - 1)].copy()
        m[:int(tail0 * w)] = False
    at = np.arange(m.shape[1]) / w - .5              # without the white tips of the wings beside it
    m &= (np.abs(at) < .044)[None] | (np.arange(m.shape[0])[:, None] / w > np.interp(at, X, yt)[None] + .004)
    vs, uv = [], []
    for x in np.linspace(-.08, .08, 9):
        for y in np.linspace(tail0, H, 9):
            vs.append((x, y, tail_z + dz - .05 * (y - tail0) - .6 * x * x))
            uv.append((x + .5, 1 - y / (msk.shape[0] / w)))
    mesh(name, vs, grid(9, 9), material(name, pix, m), uv)

brown, white, gold, black = (.12, .065, .045), (.75, .72, .68), (.72, .36, .03), (.01, .01, .012)
mats = {k: material(k, colour=v) for k, v in dict(brown=brown, white=white, gold=gold, black=black).items()}




def feathered(name, pixels):
    """A picture on a round part, darker below."""
    m = material(name, pixels, np.ones(pixels.shape[:2], bool))
    n, l = m.node_tree.nodes, m.node_tree.links
    em = next(x for x in n if x.type == "EMISSION")
    geo, dot, mix = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeVectorMath"), n.new("ShaderNodeMapRange")
    dot.operation = "DOT_PRODUCT"
    dot.inputs[1].default_value = (0, -.2, 1)
    for key, v in {"From Min": -1, "From Max": .6, "To Min": .62, "To Max": 1.05}.items():
        mix.inputs[key].default_value = v
    l.new(geo.outputs["Normal"], dot.inputs[0])
    l.new(dot.outputs["Value"], mix.inputs["Value"])
    l.new(mix.outputs["Result"], em.inputs["Strength"])
    return m


plumage = feathered("plumage", top)


def loft(name, rings, span):
    """Rings: y, half width, top z, bottom z. The feathers of the top view run round the body."""
    n, m = 90, 65
    ys = np.linspace(rings[0][0], rings[-1][0], n)
    cols = np.array(rings).T
    a, t, b = (smooth(np.interp(ys, cols[0], c), 3) for c in cols[1:])
    a[0] = a[-1] = .001
    vs, uv = [], []
    full = span
    for i, y in enumerate(ys):
        row = min(max(y, span_y[name][0]), span_y[name][1])
        span = min(full, .8 * np.count_nonzero(tmask[int(row * W)]) / W / 2, .034 - .25 * max(row - .19, 0))
        for q in np.linspace(-math.pi / 2, 1.5 * math.pi, m):
            vs.append((a[i] * math.cos(q), y, (t[i] + b[i]) / 2 + (t[i] - b[i]) / 2 * math.sin(q)))
            arc = (math.pi / 2 - q) / math.pi * 2 * (a[i] + (t[i] - b[i]) / 2) * .78
            k = arc / span                               # to and fro over the back of the top view
            fold = abs((k + 1) % 4 - 2) - 1
            uv.append((.5 + fold * span, 1 - row / H))
    return mesh(name, vs, grid(n, m), plumage, uv)


belly = -(np.flatnonzero(fmask[:, W // 2])[-1] / W - Z0)
crown = -(np.flatnonzero(fmask[:, W // 2])[0] / W - Z0)
feet = -(fmask.shape[0] / W - Z0)            # tip of the lowest claw
print("shoulder 0, crown %.3f, belly %.3f, length %.3f" % (crown, belly, H))
span_y = {"body": (.082, .245), "head": (.032, .070)}
loft("body", [(.066, .030, crown - .010, -.050), (.075, .036, crown - .003, -.062), (.10, .042, crown + .002, -.080),
              (.14, .043, crown + .003, belly + .006), (.18, .043, crown, belly), (.21, .041, crown - .010, belly + .010),
              (.24, .036, crown - .022, belly + .034), (.262, .027, -.026, -.054), (.274, .018, -.032, -.046), (.284, .004, -.037, -.041)], .034)
loft("head", [(.019, .003, -.020, -.028), (.023, .012, -.008, -.037), (.028, .018, -.002, -.045), (.036, .024, crown, -.050), (.05, .028, crown + .001, -.055),
              (.064, .031, crown - .001, -.060), (.076, .034, crown - .002, -.066), (.084, .030, crown - .010, -.060)], .020)


def tube(name, path, mat, sides=20):
    """Path: x, y, z, half width across, half width along."""
    from mathutils import Vector
    p = np.array(path, float)
    at = np.linspace(0, len(p) - 1, 8 * len(p))
    p = np.stack([smooth(np.interp(at, range(len(p)), c), 3) for c in p.T], 1)
    vs = []
    for i, (x, y, z, rx, ry) in enumerate(p):
        d = Vector(p[min(i + 1, len(p) - 1), :3] - p[max(i - 1, 0), :3]).normalized()
        side = Vector((1, 0, 0)) if abs(d.x) < .8 else Vector((0, 1, 0))
        up = d.cross(side).normalized()
        side = up.cross(d).normalized()
        for q in np.linspace(0, 2 * math.pi, sides):
            vs.append(Vector((x, y, z)) + side * rx * math.cos(q) + up * ry * math.sin(q))
    return mesh(name, vs, grid(len(p), sides), mat)


def ball(loc, r, mat, turn=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=loc, rotation=turn, segments=32, ring_count=16)
    ob = bpy.context.object
    ob.scale = r
    ob.data.materials.append(mats[mat])
    for p in ob.data.polygons:
        p.use_smooth = True


def scales(m):
    """The rings on the yellow legs."""
    n, l = m.node_tree.nodes, m.node_tree.links
    em = next(x for x in n if x.type == "EMISSION")
    pos, wave, ramp = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeTexWave"), n.new("ShaderNodeValToRGB")
    wave.bands_direction = "Z"
    wave.inputs["Scale"].default_value, wave.inputs["Distortion"].default_value = 90, 7
    wave.inputs["Detail Scale"].default_value = 60
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (.52, .235, .02, 1), (.72, .36, .03, 1)
    ramp.color_ramp.elements[1].position = .35
    l.new(pos.outputs["Position"], wave.inputs["Vector"])
    l.new(wave.outputs["Color"], ramp.inputs["Fac"])
    l.new(ramp.outputs["Color"], em.inputs["Color"])


mats["leg"] = material("leg", colour=gold)
scales(mats["leg"])
mats["eye"] = material("eye", colour=(.80, .50, .03))
mats["shade"] = material("shade", colour=(.10, .07, .05))
mats["brow"] = material("brow", colour=(.74, .70, .64))

tube("beak", [(0, .034, -.029, .0125, .0135), (0, .022, -.027, .0115, .0125), (0, .012, -.028, .0085, .0105),
              (0, .006, -.033, .0062, .0075)], mats["gold"])
tube("beak-tip", [(0, .0075, -.031, .0066, .0080), (0, .004, -.037, .0050, .0056), (0, .0032, -.045, .0030, .0034),
                  (0, .0040, -.053, .0004, .0004)], mats["black"])
for s in (-1, 1):
    tube("mouth", [(s * .0215, .038, -.0335, .0007, .0007), (s * .0135, .028, -.0345, .0008, .0008),
                   (s * .0100, .016, -.0350, .0007, .0007)], mats["shade"])
    ball((s * .0112, .020, -.0215), (.0010, .0022, .0011), "shade")
    ball((s * .0180, .0365, -.0180), (.0052, .0052, .0046), "shade")
    ball((s * .0195, .0360, -.0182), (.0045, .0050, .0044), "eye")
    ball((s * .0226, .0345, -.0182), (.0018, .0020, .0020), "black")
    ball((s * .0195, .0365, -.0130), (.0048, .0085, .0026), "brow", (math.radians(14), 0, 0))

# Trousers: the thigh of the front picture, on two crossed cards, over a solid core.
ph, pw = fmask.shape
c0, c1, r0, r1 = int((.5 - .043) * pw), int((.5 - .006) * pw), int((Z0 + .088) * pw), int((Z0 + .143) * pw)
thigh, tm = front[r0:r1, c0:c1], fmask[r0:r1, c0:c1].copy()
yellow = (thigh[..., 0] - thigh[..., 2] > .42) & (thigh[..., 0] > .5)
tm &= ~yellow
tm = trim(tm, 3)
v, u = np.mgrid[0:1:tm.shape[0] * 1j, -1:1:tm.shape[1] * 1j]
tm &= (v < .82) & ((v > .30) | (u ** 2 + ((v - .30) / .30) ** 2 < 1))      # round at the hip
card = material("thigh", thigh, tm)
z1, z0 = -(r0 / pw - Z0), -(r1 / pw - Z0)
half_w = (c1 - c0) / pw / 2
for s in (-1, 1):
    x = s * .0255
    ball((x, .172, belly + .012), (.0135, .021, .030), "brown")
    core = bpy.context.object.data
    core.materials.clear()
    core.materials.append(plumage)
    for loop in core.loops:                           # feathers of the back, pointing down
        co = core.vertices[loop.vertex_index].co
        core.uv_layers.active.data[loop.index].uv = (.5 + .022 * co.y, 1 - (.15 - .035 * co.z) / H)
    uvs = [(0, 0), (1, 0), (1, 1), (0, 1)] if s < 0 else [(1, 0), (0, 0), (0, 1), (1, 1)]
    for off in (.014, -.014):                          # one card behind, one before
        mesh("trouser-back", [(x - half_w, .172 + off, z0), (x + half_w, .172 + off, z0),
                              (x + half_w, .172 + off, z1), (x - half_w, .172 + off, z1)], [(0, 1, 2, 3)], card, uvs)
    for off in (.0142, -.0142):
        mesh("trouser-side", [(x + off, .172 - half_w * 1.25, z0), (x + off, .172 + half_w * 1.25, z0),
                              (x + off, .172 + half_w * 1.25, z1), (x + off, .172 - half_w * 1.25, z1)],
             [(0, 1, 2, 3)], card, [(0, 0), (1, 0), (1, 1), (0, 1)])
    ankle = (x, .166, feet + .030)
    tube("shank", [(x, .172, belly - .010, .0078, .0085), (x, .169, belly - .030, .0068, .0074), (*ankle, .0066, .0070),
                   (x, .165, feet + .024, .0070, .0076)], mats["leg"])
    for dx, dy in ((-.0125, -.017), (0, -.025), (.0125, -.017), (0, .019)):
        a = np.array(ankle) - (0, 0, .004)
        b = a + (dx * .55, dy * .55, -.003)
        c = a + (dx, dy, -.0125)
        d = c + (dx * .16, dy * .16, -.007)
        e = c + (dx * .02, dy * .02, -.0135)
        tube("toe", [(*a, .0052, .0052), (*b, .0050, .0052), (*c, .0040, .0042), (*((c + d) / 2), .0030, .0030)], mats["leg"])
        tube("claw", [(*c, .0032, .0032), (*d, .0025, .0028), (*e, .0003, .0003)], mats["black"])

world = bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (1, 1, 1, 1)
scene.view_settings.view_transform = "Standard"
scene.render.engine = "CYCLES"
scene.cycles.samples = 4
scene.cycles.transparent_max_bounces = 128
scene.cycles.max_bounces = 0
scene.cycles.use_denoising = False
scene.render.resolution_x = scene.render.resolution_y = 2048
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.type = "ORTHO"
cam.data.ortho_scale = 1 / .9
cz = (-(zl.min() - Z0) + feet) / 2
cy = H / 2
views = {"front": ((0, -3, cz), (90, 0, 0)), "back": ((0, 4, cz), (90, 0, 180)),
         "left": ((3, cy, cz), (90, 0, 90)), "right": ((-3, cy, cz), (90, 0, -90)),
         "top": ((0, cy, 3), (0, 0, 180)), "bottom": ((0, cy, -3), (180, 0, 0)),
         "left-large": ((3, cy, cz), (90, 0, 90)), "right-large": ((-3, cy, cz), (90, 0, -90))}
for name, (loc, rot) in views.items():
    if wanted and name not in wanted:
        continue
    cam.data.ortho_scale = H / .88 if "large" in name else 1 / .9
    cam.location, cam.rotation_euler = loc, [math.radians(r) for r in rot]
    scene.render.filepath = str(out / f"{name}.png")
    bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out / "solid.blend"))
