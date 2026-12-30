"""The curved broad sword of the Orc as a solid, high detail and light, painted by its approved views (T668).

    blender -b --factory-startup --python-exit-code 1 -P make_sword.py -- <views/sword dir> <out dir> [ridge=.22] [cuts=.2,.3,...] [axis=1041] [guard=.177,.205]

The solid follows the outline of front.png (pommel left, point right, cutting edge below) and the thickness of left.png.
1 long, point up (+Z), flat side to +X, cutting edge to -Y, origin at the middle, like the pieces of Tripo.
`ridge`: where the ridge lies between back and cutting edge; `cuts`: where the light blade has a section (Wolfrider, T677).
`axis`: row of the drawing where the grip has its middle; `guard`: where the guard begins and ends along the sword (Orc Hero, T702).
Writes sword-high.glb, sword-light.glb and .blend.
"""
import math, os, sys
import bpy, bmesh
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../dwarves/dwarf-infantry/light'))
from bake import bake_from_high, export

views, out, *more = sys.argv[sys.argv.index('--') + 1:]; more = dict(a.split('=') for a in more); RIDGE = float(more.get('ridge', .22)); os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)


def outline(name):
    im = bpy.data.images.load(os.path.abspath(os.path.join(views, name + '.png'))); n = im.size[0]
    a = np.empty(n * n * 4, np.float32); im.pixels.foreach_get(a); ink = a.reshape(n, n, 4)[::-1, :, :3].min(2) < .92
    cols = np.where(ink.any(0))[0]; e = np.array([np.where(ink[:, x])[0][[0, -1]] for x in range(cols[0], cols[-1] + 1)], float)
    return im, n, cols[0], len(e), e[:, 0] + 1, e[:, 1]


FRONT, SIDE = outline('front'), outline('left'); N, X0, LONG = FRONT[1], FRONT[2], FRONT[3]
AXIS = float(more.get('axis', 1041))                                                     # the row in the drawing where the grip has its middle
def at(e, t): return float(np.interp(t * LONG, np.arange(len(e)), e))
def top(t): return (AXIS - at(FRONT[4], t)) / LONG              # +Y: the back of the blade
def low(t): return (AXIS - at(FRONT[5], t)) / LONG              # -Y: the cutting edge
def thick(t): return (at(SIDE[5], t) - at(SIDE[4], t)) / 2 / LONG
CALM_Y, CALM = top(.55) + (low(.55) - top(.55)) * (.50 if RIDGE == .22 else RIDGE * .5), (top(.55) - low(.55)) * (.20 if RIDGE == .22 else RIDGE * .3) / .085      # iron of the blade between ridge and bevel, for the round faces of guard and pommel: nothing white, no line of the blade
GUARD = tuple(float(v) for v in more.get('guard', '.177,.205').split(','))
S = np.linspace; POMMEL, GRIP = (.0, .030), (.032, GUARD[0] - .001); BLADE = GUARD[1] - .005


def build(name, sides, blade, grip):
    bm = bmesh.new()
    def loft(rows):
        rows = [[bm.verts.new(p) for p in r] for r in rows]
        for a, b in zip(rows, rows[1:]):
            for i in range(len(a)): bm.faces.new((a[i], a[(i + 1) % len(a)], b[(i + 1) % len(a)], b[i]))
        bm.faces.new(rows[0]); bm.faces.new(rows[-1])
    def ring(t, r): return [(r * math.cos(q), r * math.sin(q), t - .5) for q in (2 * math.pi * i / sides for i in range(sides))]
    def section(t):                                               # blunt back, ridge a third below it, one long bevel to the cutting edge
        q = max(t, GUARD[1] + .009); a, b = top(q), low(q); w = max(thick(q) * .8, .0012); ridge = a + (b - a) * RIDGE; bevel = a + (b - a) * (.74 if RIDGE == .22 else RIDGE + (1 - RIDGE) * .67); z = t - .5      # nearer to the guard the drawing gives the guard
        return [(w * .55, a, z), (w, ridge, z), (w * .62, bevel, z), (0, b, z), (-w * .62, bevel, z), (-w, ridge, z), (-w * .55, a, z)]
    big = lambda a, b: max((top(t) - low(t)) / 2 for t in S(a + .004, b - .004, 9))
    if sides < 20: big = lambda a, b, big=big: big(a, b) / math.cos(math.pi / sides) ** .5      # few sides: half inside, half outside the round one, or the bake misses the rim
    r = big(*POMMEL); loft([ring(.0005, r * .82), ring(.008, r), ring(.024, r), ring(.0315, r * .82)])
    loft([ring(t, (top(min(t, GUARD[0] - .012)) - low(min(t, GUARD[0] - .012))) / 2) for t in grip])
    r = big(*GUARD); loft([ring(GUARD[0], r * .9), ring(GUARD[0] + .006, r), ring(GUARD[1] - .006, r), ring(GUARD[1], r * .9)])
    loft([section(t) for t in blade])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(30)); return o


def paint(o):
    """Both flat sides take front.png, the narrow ones left.png, the round faces of guard and pommel a calm piece of the blade."""
    m = bpy.data.materials.new('sword'); m.use_nodes = True; o.data.materials.append(m); nt = m.node_tree; Q, L = nt.nodes, nt.links
    b = next(x for x in Q if x.type == 'BSDF_PRINCIPLED'); me = o.data; pick = []
    def inside(v, e, t, k):                                       # a row of the drawing, kept off its white edge
        a, b = at(e[4], t) + k, at(e[5], t) - k; return min(max(v, a), b) if b > a else (a + b) / 2
    for k, axis, e in (('front', 1, FRONT), ('left', 0, SIDE)):
        uv = me.uv_layers.new(name=k); mid = AXIS if k == 'front' else 1023.0
        for p in me.polygons:
            disc = abs(p.normal.z) > .8 and p.center.z + .5 < .215
            for i in p.loop_indices:
                c = me.vertices[me.loops[i].vertex_index].co; t = min(max(c.z + .5, .003), .997)
                if disc: uv.data[i].uv = ((X0 + (.55 + c.x * CALM) * LONG) / N, 1 - (AXIS - (CALM_Y + c.y * CALM) * LONG) / N) if k == 'front' else ((X0 + .55 * LONG + c.x * 300) / N, 1 - (1023 - c.y * 100) / N); continue
                uv.data[i].uv = ((e[2] + t * LONG) / N, 1 - inside(mid - c[axis] * LONG * .96, e, t, 5) / N)
        u = Q.new('ShaderNodeUVMap'); u.uv_map = k; t = Q.new('ShaderNodeTexImage'); t.image = e[0]; L.new(u.outputs[0], t.inputs[0]); pick.append(t.outputs[0])
    geo = Q.new('ShaderNodeNewGeometry'); xyz = Q.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['True Normal'], xyz.inputs[0])
    def ramp(sock, lo, hi):
        ab = Q.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L.new(sock, ab.inputs[0]); w = Q.new('ShaderNodeMapRange'); w.inputs[1].default_value, w.inputs[2].default_value = lo, hi; L.new(ab.outputs[0], w.inputs[0]); return w.outputs[0]
    w = Q.new('ShaderNodeMath'); w.operation = 'MAXIMUM'; L.new(ramp(xyz.outputs[0], .35, .6), w.inputs[0]); L.new(ramp(xyz.outputs[2], .75, .85), w.inputs[1])
    x = Q.new('ShaderNodeMix'); x.data_type = 'RGBA'; i = [q for q in x.inputs if q.type == 'RGBA']; L.new(w.outputs[0], x.inputs[0]); L.new(pick[1], i[0]); L.new(pick[0], i[1]); colour = next(q for q in x.outputs if q.type == 'RGBA'); L.new(colour, b.inputs['Base Color'])
    hsv = Q.new('ShaderNodeSeparateColor'); hsv.mode = 'HSV'; L.new(colour, hsv.inputs[0]); g = Q.new('ShaderNodeMapRange')      # grey is iron, brown is rust or wood
    g.inputs[1].default_value, g.inputs[2].default_value, g.inputs[3].default_value, g.inputs[4].default_value = .18, .40, .75, 0; L.new(hsv.outputs[1], g.inputs[0]); L.new(g.outputs[0], b.inputs['Metallic'])
    v = Q.new('ShaderNodeMapRange'); v.inputs[3].default_value, v.inputs[4].default_value = .85, .5; L.new(g.outputs[0], v.inputs[0]); L.new(v.outputs[0], b.inputs['Roughness'])
    bw = Q.new('ShaderNodeRGBToBW'); L.new(colour, bw.inputs[0]); bump = Q.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .5; bump.inputs['Distance'].default_value = .0015
    L.new(bw.outputs[0], bump.inputs['Height']); L.new(bump.outputs[0], b.inputs['Normal'])


def fine(): o = build('sword_high', 40, S(BLADE, .9985, 260), S(*GRIP, 40)); paint(o); return o


# the light one first, from the solid itself; then the solid with its paint baked into one set of pictures, for the Hub
nicks = [.2, .225, .268, .29, .40, .53, .65, .7415, .7445, .765, .81, .820, .875, .93, .97, .9985]     # the notch at the root and the bite in the back stay in the outline
if 'cuts' in more: nicks = [float(t) for t in more['cuts'].split(',')]
def ship(name, make, size):
    high = fine(); low = make(); bake_from_high(high, low, out, size, .004, .012, angle=35); export(low, high, out, name); bpy.data.objects.remove(low)


ship('sword-high', lambda: build('sword_solid', 40, S(BLADE, .9985, 260), S(*GRIP, 40)), 2048)
FRONT, SIDE = outline('front'), outline('left')
ship('sword-light', lambda: build('sword_light', 9, nicks, [GRIP[0], GRIP[1]]), 1024)
