"""Standard, war hammer and head band of the Dwarf Hero as solids, from four sides (T572).

    blender -b --factory-startup -P build_parts.py -- <textures> <out_dir> <pictures> [pixels] [samples]

`pictures`: a list like `standard:front,hammer:left`. Metres, front -Y, measured on the pictures of VA02:
standard.png (771 px of 1932 = 1 m), war-hammer.png (1614 px = 1 m, turned upright: the striking face at -X),
head band on the head of views/body. Depths that VA02 does not show come from the sheet of VA01.
Materials and shapes: ../../../common/solid.py. Lights and camera as in ../../atdx/views/build_parts.py.
"""
import math
import sys
import tempfile
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from mathutils.geometry import interpolate_bezier

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "common"))
import solid as S  # noqa: E402
from solid import M, Nodes, finish, group, lathe, rod, stud, tube  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] + [None] * 2
TEX, OUT, VIEWS, PIXELS, SAMPLES = args[0], args[1], args[2], int(args[3] or 2048), int(args[4] or 32)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---------------------------------------------------------------- the emblem, painted on both faces of the cloth
PX, CX, FOOT = 771, 965, 1853  # standard.png: pixels in a metre, the middle of the pole, its tip
STARS = [(963, 280), (845, 286), (1080, 286), (755, 349), (1175, 349)]


def curve(a, c, b, n=10):
    """Points of a bow from a to b that passes c."""
    a, b, c = (Vector((*p, 0)) for p in (a, b, c))
    q = 2 * c - (a + b) / 2
    return [tuple(p)[:2] for p in interpolate_bezier(a, a.lerp(q, 2 / 3), b.lerp(q, 2 / 3), b, n)]


def emblem_shapes():
    half = curve((982, 404), (1035, 402), (1088, 367)) + curve((1088, 367), (1079, 436), (1087, 505)) + curve((1087, 505), (1035, 470), (982, 468))
    axe = [(964, 371)] + half + [(977, 748), (952, 748)] + [(2 * 964 - x, y) for x, y in reversed(half)]
    stars = [[(x + r * math.sin(math.pi * k / 5), y + 3 - r * math.cos(math.pi * k / 5)) for k in range(10) for r in ((44, 18)[k % 2],)] for x, y in STARS]
    return [axe] + stars


def emblem_image(size=2048):
    """White emblem on black, by even-odd fill of the outlines; the square is 600 px of the drawing wide."""
    import numpy as np
    big = np.zeros((size, size), bool)
    ys, xs = np.mgrid[0:size, 0:size]
    xs, ys = 665 + (xs + .5) * 600 / size, 780 - (ys + .5) * 600 / size  # row 0 is the bottom in Blender
    for shape in emblem_shapes():
        inside = np.zeros_like(big)
        for (ax, ay), (bx, by) in zip(shape, shape[1:] + shape[:1]):
            if ay != by:
                inside ^= ((ay > ys) != (by > ys)) & (xs < (bx - ax) * (ys - ay) / (by - ay) + ax)
        big |= inside
    a = big.astype("float32")
    for axis in (0, 1):  # soft over 3 px, so that the sewn edge has a slope
        a = (np.roll(a, 1, axis) + a + np.roll(a, -1, axis)) / 3
    px = np.ones((size, size, 4), "float32")
    px[..., :3] = a[..., None]
    im = bpy.data.images.new("emblem", size, size, is_data=True)
    im.pixels.foreach_set(px.ravel())
    im.filepath_raw, im.file_format = f"{tempfile.mkdtemp()}/emblem.png", "PNG"
    im.save()
    return im


# ---------------------------------------------------------------- materials
def metal(name, dark, light, rough, metallic, scale, dents, edge=.35):
    """Worn metal: broad stains, rubbed edges, dark corners and shallow hammer marks."""
    n = Nodes(name)
    c = n.mix(n.ramp(n.noise(scale, 6), .3, .72), (*dark, 1), (*light, 1))
    c = n.mix(n.math("MULTIPLY", n.edge(.006), edge), c, tuple(min(1, v * 1.5 + .03) for v in light) + (1,))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.crease(.02), .3, .95), .55), c, tuple(v * .3 for v in dark) + (1,))
    return n.finish(c, rough, metallic, n.noise(dents, 3), .45, .006)


def wool(name, colour, sewn=None):
    n = Nodes(name)
    c = n.mix(n.ramp(n.noise(6, 6), .3, .75), tuple(v * .72 for v in colour) + (1,), (*colour, 1))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.crease(.05), .35, .95), .55), c, tuple(v * .25 for v in colour) + (1,))
    height = n.noise(260, 2)
    if sewn:
        side, _, up = (n.add("ShaderNodeSeparateXYZ", {0: n.add("ShaderNodeNewGeometry")}, out=k) for k in range(3))
        # x and z in metres become the picture's 0 to 1
        u = n.math("ADD", n.math("MULTIPLY", side, PX / 600), (CX - 665) / 600)
        v = n.math("ADD", n.math("MULTIPLY", up, PX / 600), (780 - FOOT) / 600)
        node = n.add("ShaderNodeTexImage", {"Vector": n.add("ShaderNodeCombineXYZ", {0: u, 1: v})}, image=sewn, extension="CLIP")
        mask = n.grey(node)
        pale = n.mix(n.ramp(n.noise(9, 5), .3, .75), (.50, .48, .42, 1), (.66, .64, .57, 1))
        c = n.mix(mask, c, pale)
        height = n.math("ADD", n.math("MULTIPLY", height, .5), n.math("MULTIPLY", mask, 1.2))
    return n.finish(c, .93, 0, height, .3, .004)


S.materials(TEX, (.028, .115, .392, 1))
BLUE = (.017, .072, .262)
M.update({
    "pole": S.wood("pole", (.075, .011, .006, 1), (.25, .036, .017, 1), (.33, .075, .036, 1), .5, 0),
    "haft": S.wood("haft", (.090, .024, .010, 1), (.30, .080, .032, 1), (.40, .145, .065, 1), .8, 0),
    "gilt": metal("gilt", (.36, .185, .032), (.68, .39, .085), .40, .78, 11, 38),
    "dark": metal("dark", (.075, .077, .082), (.17, .173, .18), .5, .7, 9, 30),
    "steel": metal("steel", (.115, .118, .124), (.29, .294, .302), .40, .72, 11, 60),
    "bright": metal("bright", (.17, .173, .18), (.38, .385, .395), .34, .75, 14, 70),
    "banner": wool("banner", BLUE, emblem_image()),
    "wool": wool("wool", tuple(v * 1.15 for v in BLUE)),
})
stone = Nodes("amber")
M["amber"] = stone.finish(stone.mix(stone.ramp(stone.noise(28, 4), .3, .75), (.62, .16, .008, 1), (.90, .30, .020, 1)), .22, 0, None, 0)


# ---------------------------------------------------------------- shapes
def loft(mat, rings, bevel=.004):
    """A closed solid through rings with the same number of points."""
    n, k = len(rings[0]), len(rings)
    faces = [tuple(range(n)), tuple(range(n * k - n, n * k))]
    faces += [(r * n + i, r * n + (i + 1) % n, r * n + n + (i + 1) % n, r * n + n + i) for r in range(k - 1) for i in range(n)]
    o = finish([p for r in rings for p in r], faces, mat, (0, 0, 1), bevel=bevel)
    for p in o.data.polygons:
        p.use_smooth = False
    return o


def sheet(mat, point, nu, nv, thick):
    """Cloth: point(u, v) for u from -1 to 1 and v from 0 to 1, with a real thickness."""
    verts = [point(2 * i / nu - 1, j / nv) for j in range(nv + 1) for i in range(nu + 1)]
    w = nu + 1
    o = finish(verts, [(j * w + i, j * w + i + 1, j * w + w + i + 1, j * w + w + i) for j in range(nv) for i in range(nu)], mat, (0, 0, 1))
    m = o.modifiers.new("t", "SOLIDIFY")
    m.thickness, m.offset = thick, 0
    return o


def lerp(table, x):
    for (a, p), (b, q) in zip(table, table[1:]):
        if x <= b:
            f = max(0, (x - a) / (b - a))
            return p + (q - p) * f
    return table[-1][1]


def smooth(f):
    f = min(1, max(0, f))
    return f * f * (3 - 2 * f)


# ---------------------------------------------------------------- standard: its tip at 0, 2.30 m high
group("standard")
up = lambda y: (FOOT - y) / PX
rod("pole", (0, 0, .180), (0, 0, 2.20), .029, .002, 48)
lathe("dark", (0, 0, 0), (0, 0, 1), [(0, .002), (.012, .008), (.165, .030), (.170, .0335), (.186, .0335), (.186, .027)], 48)
for s in (-1, 1):
    stud("bright", (0, s * .0225, up(1744)), (0, s, .15), .008, .6)
BAR = ((.145, up(125)), (.484, up(214)))  # the bars fall away to both sides
for s in (-1, 1):
    a, b = (Vector((s * x, 0, z)) for x, z in BAR)
    rod("pole", a - (b - a) * .10, b, .0185, .002, 40)
    d = (b - a).normalized()
    lathe("dark", b - d * .034, d, [(0, .018), (0, .026), (.010, .026), (.012, .023)], 40)
    f = [math.pi * k / 20 for k in range(21)]
    tube("dark", [b - d * .029 * math.cos(q) for q in f], [max(.0006, .029 * math.sin(q)) for q in f], 40, tuple(d))
# Yoke in front: a flat plate with the ball. Behind: it runs down to a point onto the pole.
front = [(0, up(80)), (.160, up(106)), (.072, up(209)), (-.072, up(209)), (-.160, up(106))]
inner = [(x * .90, 2.232 + (z - 2.232) * .90) for x, z in front]
loft("gilt", [[(x, -.004, z) for x, z in front], [(x, -.060, z) for x, z in front], [(x, -.072, z) for x, z in inner]], .005)
f = [math.pi * k / 24 for k in range(25)]
tube("dark", [(0, -.074 + .046 * math.cos(q), up(146)) for q in f], [max(.0006, .056 * math.sin(q)) for q in f], 56, (0, -1, 0))
back = [(0, up(80)), (-.160, up(106)), (-.036, 2.060), (.036, 2.060), (.160, up(106))]
deep = [.050, .034, .040, .040, .034]
loft("gilt", [[(x, -.004, z) for x, z in back], [(x, d, z) for (x, z), d in zip(back, deep)],
              [(x * .55, d + .016, 2.20 + (z - 2.20) * .86) for (x, z), d in zip(back, deep)]], .005)

HALF = [(0, .462), (.09, .428), (.22, .352), (.38, .276), (.52, .212), (.66, .148), (.80, .092), (.92, .052), (1, .036)]


def banner(u, v):
    x = lerp(HALF, v) * u
    a = abs(x) if v == 0 else abs(u) * HALF[0][1]
    # along the bars at the sides; between them the upper edge hangs free, down to the yoke
    hang = BAR[0][1] + (BAR[1][1] - BAR[0][1]) * (math.hypot(a, .05) - BAR[0][0]) / (BAR[1][0] - BAR[0][0])
    hang -= (hang - up(214)) * max(0, 1 - (a / .30) ** 2) ** 1.3
    z = hang + (up(806) - hang) * v
    pull = smooth(v / .95)
    near = -.050 * (1 - smooth((abs(x) - .06) / .30)) * (1 - pull) - .056 * pull
    folds = .021 * smooth(v * 1.8) * (math.cos(u * 15 + .4) + .45 * math.sin(u * 26 + 1.0)) * (1 - .35 * pull)
    folds += .012 * smooth(v * 5) * (1 - v) ** 2 * math.sin(abs(u) * 9 - v * 6)
    calm = 1 - .75 * math.exp(-(x / .045) ** 2)  # flat in front of the pole
    return x, near + folds * calm * smooth(v * 6) - .022 * math.sin(math.pi * v), z


sheet("banner", banner, 220, 160, .011)
# Knot: three turns of cloth round the pole and the end of the banner; one loose tail on his left side
K = up(824)
for k, (dz, tilt) in enumerate(((.022, .20), (0, -.16), (-.022, .22))):
    pts = [(.040 * math.cos(q), .046 * math.sin(q) - .008, K + dz + .040 * tilt * math.cos(q + .5)) for q in (2 * math.pi * i / 64 for i in range(65))]
    tube("wool", pts, [.0205 + .002 * math.sin(5 * i / 10 + k) for i in range(65)], 20)


def tail(u, v):
    middle = .038 + .056 * v
    wide = .014 + .036 * smooth(v * 1.3)
    x = middle + u * wide
    z = K - .025 - v * (.385 + .040 * -u)
    return x, -.020 + .012 * math.cos(u * 5.2) * smooth(v * 2 + .2) - .010 * v, z


sheet("wool", tail, 48, 80, .012)

# ---------------------------------------------------------------- hammer, upright: striking face at -X, spike at +X
group("hammer")
q = lambda x: (1853 - x) / 1614  # height from a column of war-hammer.png
w = lambda y: (1022 - y) / 1614  # its rows: above the shaft is +X here
rod("haft", (0, 0, q(1800)), (0, 0, q(440)), .0279, .001, 48)
lathe("steel", (0, 0, 0), (0, 0, 1), [(0, .029), (.004, .0335), (.036, .0350), (.040, .033), (.040, .026)], 48)
lathe("steel", (0, 0, q(457)), (0, 0, 1), [(0, .026), (0, .0325), (.004, .0350), (.060, .0350)], 48)
mid, low, high = q(252), q(367), q(138)


def square(x, up_, side):
    return [(x, -side, mid - up_), (x, side, mid - up_), (x, side, mid + up_), (x, -side, mid + up_)]


half = (high - low) / 2
loft("steel", [square(w(1120), half, half * .96), square(w(902), half, half * .96)], .008)
loft("steel", [square(w(1112), .0610, .0590), square(w(1238), .1000, .0880), square(w(1246), .1075, .0950), square(w(1306), .1075, .0950)], .006)
lathe("steel", (w(904), 0, mid), (1, 0, 0), [(0, .0265), (.010, .0265), (.014, .022), (.014, .018)], 48)
point = lambda x, r: [(x, r * math.cos(a), mid + r * math.sin(a)) for a in (math.pi / 3 * k + math.pi / 6 for k in range(6))]
loft("bright", [point(w(884), .0205), point(w(640), .0030), point(w(623), .0008)], 0)
for s in (-1, 1):  # an orange stone in a steel ring on each cheek
    c = Vector((w(1010), s * half * .96, mid))
    lathe("bright", c, (0, s, 0), [(-.004, .0345), (.006, .0345), (.010, .0315), (.009, .0275), (-.004, .0275)], 64, open_=True)
    g = [math.pi / 2 * k / 12 for k in range(13)]
    tube("amber", [c] + [c + Vector((0, s * (.002 + .018 * math.sin(a)), 0)) for a in g], [.028] + [max(.0006, .028 * math.cos(a)) for a in g], 56, (0, s, 0))

# ---------------------------------------------------------------- head band: an oval ring, higher at the brow, and a strap before each ear
group("headband")
RX, RY, TILT, H, T = .0905, .1000, .043, .040, .0060  # his bare head is 0.174 m wide and 0.195 m deep under the band
SLOPE = TILT / (2 * RY)


def ring(a, out, dz):
    """a: 0 at the brow, to his left; the ring sinks towards the back of the head."""
    x, y = (RX + out) * math.sin(a), -(RY + out) * math.cos(a)
    return Vector((x, y, -SLOPE * (y + RY) + dz))


N = 160
section = [(0, -H / 2), (T, -H / 2), (T + .0022, -H / 2 + .001), (T + .0022, -H / 2 + .005), (T, -H / 2 + .0062),
           (T, H / 2 - .0062), (T + .0022, H / 2 - .005), (T + .0022, H / 2 - .001), (T, H / 2), (0, H / 2)]
k = len(section)
finish([ring(2 * math.pi * i / N, *p) for i in range(N) for p in section],
       [(i * k + j, i * k + (j + 1) % k, (i + 1) % N * k + (j + 1) % k, (i + 1) % N * k + j) for i in range(N) for j in range(k)], "bright", (0, 0, 1), bevel=.0006)


def plate(a0, a1, z0, z1, out, thick, steps=8):
    """A piece bent round the band."""
    v = [ring(a0 + (a1 - a0) * i / steps, out + d, z) for i in range(steps + 1) for d, z in ((0, z0), (thick, z0), (thick, z1), (0, z1))]
    f_ = [(0, 1, 2, 3), tuple(range(4 * steps, 4 * steps + 4))]
    f_ += [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(steps) for j in range(4)]
    finish(v, f_, "bright", (0, 0, 1), bevel=.0012)


for dz in (-.008, .009):  # two rivets at the brow, two on the joining plate behind
    stud("bright", ring(0, T, dz), (0, -1, 0), .0042, .7)
    stud("bright", ring(math.pi, T + .0040, dz), (0, 1, 0), .0048, .7)
plate(math.pi - .115, math.pi + .115, -H / 2 - .003, H / 2 + .003, T - .001, .005)
for s in (-1, 1):
    a = s * 1.33  # just before the ear
    stud("bright", ring(a, .0065, 0), ring(a, 1, 0) - ring(a, 0, 0) , .0075, .6)
    top, along = ring(a, .0015, H / 2 - .010), (ring(a + .01, 0, 0) - ring(a - .01, 0, 0)).normalized()
    along.z = 0
    away = (ring(a, 1, 0) - ring(a, 0, 0)).normalized()
    rings = []
    for f, wide, bow in ((0, .0150, 0), (.25, .0160, .0010), (.55, .0145, .0005), (.85, .0125, -.0020), (1, .0090, -.0045)):
        c = top + Vector((0, 0, -.124 * f)) + away * bow
        rings.append([c + along * (e * wide) + away * d for e, d in ((-1, 0), (1, 0), (1, .0055), (-1, .0055))])
    loft("bright", rings, .0014)

# ---------------------------------------------------------------- picture
world = bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value, bg.inputs[1].default_value = (.84, .84, .85, 1), .58
TURNS = {"front": (0, 0), "left": (0, 90), "back": (0, 180), "right": (0, 270), "corner": (38, 35), "rear": (38, 215)}
lights = []
for angle, high_, size in ((-.75, .85, 4), (.8, .5, 5), (0, .05, 6)):
    light = bpy.data.lights.new("soft", "AREA")
    light.size = size
    o = bpy.data.objects.new("soft", light)
    scene.collection.objects.link(o)
    lights.append((o, angle, high_))
cam = bpy.data.cameras.new("cam")
cam.type = "ORTHO"
eye = bpy.data.objects.new("cam", cam)
scene.collection.objects.link(eye)
scene.camera = eye


def aim(part, view):
    """Show one part and put camera and lights round it; one size for all its sides."""
    shown = [o for o in scene.objects if o.type == "MESH" and o["group"] == part]
    for o in scene.objects:
        if o.type == "MESH":
            o.hide_render = o not in shown
    deps = bpy.context.evaluated_depsgraph_get()
    pts = [o.matrix_world @ v.co for o in shown for v in o.evaluated_get(deps).data.vertices]
    lo, hi = (Vector([f_(p[i] for p in pts) for i in range(3)]) for f_ in (min, max))
    print("SIZE", part, [round(v, 3) for v in hi - lo])
    pitch, turn = (math.radians(a) for a in TURNS[view])

    def place(o, angle, high_, dist):
        a = turn + angle
        spot = Vector((math.sin(a) * math.cos(high_), -math.cos(a) * math.cos(high_), math.sin(high_)))
        o.matrix_world = Matrix.LocRotScale((lo + hi) / 2 + spot * dist, (-spot).to_track_quat("-Z", "Y"), None)

    for (o, angle, high_), power in zip(lights, (300, 170, 130)):
        o.data.energy = power
        place(o, angle, high_, 7)
    place(eye, 0, pitch, 20)
    cam.ortho_scale = (hi - lo).length / .92 if view in ("corner", "rear") else max(hi - lo) / .90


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
for picture in VIEWS.split(","):
    part, view = picture.split(":")
    aim(part, view)
    scene.render.filepath = f"{OUT}/{part}-{view}.png"
    bpy.ops.render.render(write_still=True)
