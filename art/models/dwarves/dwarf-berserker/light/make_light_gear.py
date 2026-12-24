"""Build the light helmet and forearm blade of the Dwarf Berserker from the high detail models (T227).

blender -b -P make_light_gear.py -- <helmet|blade> <high.glb> <out dir>

Few, planned faces with sizes measured on the high model, then its detail is baked with the
bake.py of the Dwarf Infantry (T165). The eye slit is only in the picture. Axes: front +X, up +Z;
the spikes of the blade point to +Y (left arm hanging); the right blade is this one mirrored.
Writes <piece>-light.glb, <piece>-light.blend and prints STATS.
"""
import math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector

piece, src, out = sys.argv[sys.argv.index('--') + 1:][:3]
os.makedirs(out, exist_ok=True)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarf-infantry/light'))
from bake import _pixels, bake_from_high, export, load_high

high = load_high(src); bm = bmesh.new(); V = lambda p: bm.verts.new(tuple(p))


def skin(rows, loop=True):
    """Quads between rows of points; returns the rows of vertices."""
    rows = [[V(p) for p in r] for r in rows]
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a) if loop else len(a) - 1): j = (i + 1) % len(a); bm.faces.new((a[i], a[j], b[j], b[i]))
    return rows


def fan(ring, p):
    c = V(p)
    for i in range(len(ring)): bm.faces.new((ring[i], ring[(i + 1) % len(ring)], c))


def spike(base, axis, seg, profile, tip):
    """Collar and cone: (distance along the axis, radius) of each ring, closed in a point."""
    axis = Vector(axis).normalized(); s = Vector((1, 0, 0)); t = axis.cross(s); k = 1 + .5 * (1 / math.cos(math.pi / seg) - 1)      # flat sides cut the circle: a little wider
    rows = skin([[Vector(base) + axis * d + (s * math.cos(a) + t * math.sin(a)) * r * k for a in (2 * math.pi * (i + .5) / seg for i in range(seg))] for d, r in profile])
    fan(rows[-1], Vector(base) + axis * tip)


def helmet():
    seg = 16; A = [2 * math.pi * (i + .5) / seg for i in range(seg)]
    ring = lambda z, ax, ay: [(ax * 1.01 * math.cos(t), ay * 1.01 * math.sin(t), z) for t in A]
    r = skin([ring(-.44, .330, .300), ring(-.5, .353, .323), ring(-.425, .359, .330), ring(-.418, .350, .316), ring(-.17, .345, .303), ring(-.05, .327, .280), ring(.045, .280, .234), ring(.128, .150, .142)])
    fan(r[0], (0, 0, -.42))                                                # dark inside: no head in there
    spike((0, 0, 0), (0, 0, 1), 10, [(.122, .144), (.163, .143), (.168, .127), (.47, .029)], .5)
    for s in (1, -1): spike((0, s * .300, -.128), (0, s, .28), 10, [(-.045, .134), (.014, .130), (.016, .108)], .204)


PX = 1189                                                                   # length of the blade in the drawing of blade_views.py (T222): same outline
INNER = [(449, 163), (481, 230), (506, 290), (526, 350), (542, 410), (553, 470), (560, 560), (560, 620), (554, 710), (542, 800), (525, 890), (503, 980), (479, 1070), (452, 1160), (438, 1221)]
OUTER = [(680, 33), (697, 80), (712, 135), (728, 210), (737, 290), (744, 380), (748, 470), (748, 590), (744, 650), (729, 740), (706, 830), (675, 920), (633, 1010), (575, 1100), (489, 1190), (438, 1221)]
HALF = ((-.5, .003), (-.4, .0138), (-.3, .0205), (-.2, .026), (-.1, .031), (0, .042), (.1, .057), (.2, .0755), (.3, .0865), (.42, .0905))      # half thickness by height, read on the high model
WALL = .0145


def blade():
    at = lambda p: np.array([(p[0] - 636) / PX, .5 - (p[1] - 33) / PX])
    def walk(p):
        p = np.array([at(q) for q in p]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        return lambda t: np.array([np.interp(t * d[-1], d, p[:, i]) for i in (0, 1)])
    I, O = walk(INNER), walk(OUTER); half = lambda z: float(np.interp(z, *zip(*HALF)))
    def outside(t, lip):
        """Seven points round the outer face of one section, from one lip over the back to the other."""
        a, b = I(t), O(t); side = [(0, lip), (.45, 1.), (.86, .70)]; pts = side + [(1, 0)] + [(u, -w) for u, w in side[::-1]]
        return [V((w * half((a + (b - a) * u)[1]) * (1.03 if .3 < u < .9 else 1), *(a + (b - a) * u))) for u, w in pts]
    def channel(t):
        a, b = I(t), O(t); pts = [(0, 1.), (.45, 1.), (.78, .55), (.78, -.55), (.45, -1.), (0, -1.)]
        return [V((w * (half((a + (b - a) * u)[1]) - WALL), *(a + (b - a) * u))) for u, w in pts]
    def strip(a, b):
        for i in range(len(a) - 1): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    guard = [outside(t, 1.) for t in (0, .15)] + [outside(.30, .80)]; inside = [channel(t) for t in (0, .15, .30)]
    for a, b in zip(guard, guard[1:]): strip(a, b)
    for a, b, c, d in zip(guard, guard[1:], inside, inside[1:]):
        strip(d, c); bm.faces.new((a[0], b[0], d[0], c[0])); bm.faces.new((a[6], c[5], d[5], b[6]))
    bm.faces.new(inside[2])                                                # floor of the channel
    o, c = guard[0], inside[0]                                             # upper rim
    for q in ((o[0], o[1], c[1], c[0]), (o[1], o[2], c[2], c[1]), (o[2], o[3], c[3], c[2]), (o[3], o[4], c[3]), (o[4], o[5], c[4], c[3]), (o[5], o[6], c[5], c[4])): bm.faces.new(q)
    last = guard[2]
    for t in (.45, .60, .75, .89):                                              # solid blade with one cutting edge
        ring = outside(t, 0.); bm.verts.remove(ring[-1]); ring[-1] = ring[0]; strip(last, ring)
        if t == .45:                                                       # from the lips and the floor to the edge
            for a, b in ((last[6], inside[2][5]), (inside[2][5], inside[2][0]), (inside[2][0], last[0])): bm.faces.new((a, b, ring[0]))
        last = ring
    fan(last[:6], (0, *at((438, 1222))))
    for x, y, tip in ((730, 197, 88), (744, 366, 88), (752, 537, 80)):
        spike((0, *at((x, y))), (0, 1, .12), 8, [(-30 / PX, .054), (6 / PX, .054), (8 / PX, .040)], tip / PX)


{'helmet': helmet, 'blade': blade}[piece]()
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new(piece + '_light'); bm.to_mesh(me); bm.free()
low = bpy.data.objects.new(piece + '_light', me); bpy.context.scene.collection.objects.link(low)
bake_from_high(high, low, out, 1024, *{'helmet': (.03, .07), 'blade': (.020, .042)}[piece], angle=40)

# Tripo made the iron blue: back to the near grey of the approved views
root = os.path.dirname(os.path.abspath(__file__))
while not os.path.exists(os.path.join(root, 'content/art/unit-standard.json')): root = os.path.dirname(root)
pic = bpy.data.images.load(os.path.join(root, f'content/art/dwarves/dwarf-berserker/views/{piece}/v001/front.png')); f = _pixels(pic)[..., :3]
grey = lambda q: q @ np.array([.3, .59, .11], np.float32); f = f[(grey(f) < .4) & (grey(f) > .1)]
img = next(i for i in bpy.data.images if i.name.endswith('_color')); a = _pixels(img); c = a[..., :3].copy(); q = c[(grey(c) < .4) & (grey(c) > .1)]
cold = lambda s: s[s[:, 2] >= s[:, 0]]; ratio = lambda s: np.median(s / grey(s)[:, None], 0)
want, have = ratio(cold(f)), ratio(cold(q)); print('iron over grey', have.round(3), 'to', want.round(3), 'light', np.median(grey(cold(q))).round(3), np.median(grey(cold(f))).round(3))
w = np.clip((c[..., 2] - c[..., 0]) / .02 + .5, 0, 1)[..., None]; a[..., :3] = np.clip(c * (1 + (want / have - 1) * w), 0, 1)
img.pixels.foreach_set(a.ravel()); img.update(); img.pack(); bpy.data.images.remove(pic)
export(low, high, out, piece + '-light')
