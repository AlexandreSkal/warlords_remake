"""The round shield of the Wolfrider as a solid painted by its approved views: planks, rim, hide with its own thickness, bar, grip and arm strap (T677).

    blender -b --factory-startup --python-exit-code 1 -P make_shield.py -- <views/shield dir> <out dir>

1 across, face to +X, top +Z, origin in the middle of the planks. Writes shield-high.glb, shield-light.glb and .blend.
"""
import math, os, sys
import bpy, bmesh
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../dwarves/dwarf-infantry/light'))
from bake import bake_from_high, export
views, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)


def picture(name):
    im = bpy.data.images.load(os.path.abspath(os.path.join(views, name + '.png'))); n = im.size[0]; a = np.empty(n * n * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(n, n, 4)[..., :3]
    ink = a.min(2) < .9; r, c = np.flatnonzero(ink.sum(1) > n * .02), np.flatnonzero(ink.sum(0) > n * .02); return im, a, n, (c[0] + c[-1] + 1) / 2, (r[0] + r[-1] + 1) / 2, (c[-1] - c[0] + r[-1] - r[0]) / 4


FRONT, BACK = picture('front'), picture('back')
def hide_edge(turns):                                             # how far the pale hide reaches in each direction
    _, a, n, cx, cy, R = FRONT; got = []
    for t in turns:
        q = np.linspace(.2, .86, 330); x, y = (cx + q * R * math.cos(t)).astype(int), (cy + q * R * math.sin(t)).astype(int); v = np.mean([a[y + i, x + j] for i in (-4, 0, 4) for j in (-4, 0, 4)], 0); pale = (v[:, 2] > .55 * v[:, 0]) & (v.mean(1) > .33); run = np.convolve(pale, np.ones(9) / 9, 'same') > .4; got.append(q[np.flatnonzero(run)[-1]] * .5)
    return np.array(got)


PLANK, RIM, HIDE = .016, .030, .034                                # half thickness of planks and rim, height of the hide
def build(name, n, hide_n, fine):
    bm = bmesh.new(); ring = lambda r, x, m=n: [bm.verts.new((x, r * math.cos(t), r * math.sin(t))) for t in (2 * math.pi * (i + .5) / m for i in range(m))]
    def loft(rows):
        for a, b in zip(rows, rows[1:]):
            for i in range(len(a)): j = (i + 1) % len(a); bm.faces.new((a[i], a[j], b[j], b[i]))
    e = .006 if fine else 0
    body = [ring(.425, PLANK), ring(.432, RIM - e)] + ([ring(.440, RIM)] if fine else []) + ([ring(.488, RIM)] if fine else []) + [ring(.5, RIM - .008), ring(.5, -RIM + .008)] + ([ring(.488, -RIM), ring(.440, -RIM)] if fine else []) + [ring(.432, -RIM + e), ring(.425, -PLANK)]
    loft(body); bm.faces.new(body[0]); bm.faces.new(body[-1])
    t = [2 * math.pi * i / hide_n for i in range(hide_n)]; r = hide_edge(t) if fine else np.array([hide_edge(np.linspace(-.12, .12, 7) + a).mean() for a in t]); wave = lambda a, k: .004 * math.sin(a * 9 + k * 5) + .003 * math.sin(a * 17 + k * 11) if fine else 0
    rows = [[bm.verts.new((x + wave(a, k) * (x > PLANK + .004), q * k * math.cos(a), q * k * math.sin(a))) for a, q in zip(t, r)] for k, x in ([(1, PLANK - .002), (1, PLANK + .010), (.95, HIDE - .004), (.75, HIDE + .002), (.45, HIDE + .004), (.15, HIDE + .005)] if fine else [(1, PLANK - .002), (.97, HIDE - .004)])]
    loft(rows); bm.faces.new(rows[-1])
    def box(x0, x1, y0, y1, z0, z1): v = [bm.verts.new((x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; [bm.faces.new([v[i] for i in f]) for f in ((0, 1, 3, 2), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    box(-PLANK - .020, -PLANK, -.425, .425, -.070, .070)              # places read off back.png: right of the picture is -Y
    def arch(y, half, reach, high, sides):                        # what stands off the back: the grip, the strap
        way = [(-PLANK, reach), (-high * .8, reach * .86), (-high, reach * .5), (-high, -reach * .5), (-high * .8, -reach * .86), (-PLANK, -reach)] if fine else [(-PLANK, reach), (-high, reach * .72), (-high, -reach * .72), (-PLANK, -reach)]
        cut = [(math.cos(a), math.sin(a)) for a in (2 * math.pi * (i + .5) / sides for i in range(sides))]; k = half * 1.414 if sides == 4 else half; thick = .9 if half < .04 else .22; rows = [[bm.verts.new((x + c * k * thick * (0 if x == -PLANK else 1), y + s * k, z)) for c, s in cut] for x, z in way]; loft(rows)
    arch(.155, .034 if fine else .036, .150, .092, 12 if fine else 4); arch(-.210, .062, .150, .092, 4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(35)); return o


def paint(o):
    me = o.data; uv = me.uv_layers.new(name='u'); n = FRONT[2]; im = bpy.data.images.new('both', n * 2, n); px = np.ones((n, n * 2, 4), np.float32); px[:, :n, :3], px[:, n:, :3] = FRONT[1], BACK[1]; im.pixels.foreach_set(px.ravel()); im.update()      # one picture: the bake reads one material
    m = bpy.data.materials.new('shield'); m.use_nodes = True; me.materials.append(m); nt = m.node_tree; Q, L = nt.nodes, nt.links.new; b = next(x for x in Q if x.type == 'BSDF_PRINCIPLED'); t = Q.new('ShaderNodeTexImage'); t.image = im; L(t.outputs[0], b.inputs['Base Color'])
    g = Q.new('ShaderNodeSeparateColor'); g.mode = 'HSV'; L(t.outputs[0], g.inputs[0]); w = Q.new('ShaderNodeMapRange'); w.inputs[1].default_value, w.inputs[2].default_value, w.inputs[3].default_value, w.inputs[4].default_value = .14, .24, .55, 0; L(g.outputs[1], w.inputs[0])
    d = Q.new('ShaderNodeMath'); d.operation = 'LESS_THAN'; d.inputs[1].default_value = .42; L(g.outputs[2], d.inputs[0]); x = Q.new('ShaderNodeMath'); x.operation = 'MULTIPLY'; L(w.outputs[0], x.inputs[0]); L(d.outputs[0], x.inputs[1]); L(x.outputs[0], b.inputs['Metallic']); b.inputs['Roughness'].default_value = .78      # dark grey is iron, pale grey is hide
    bw = Q.new('ShaderNodeRGBToBW'); L(t.outputs[0], bw.inputs[0]); bump = Q.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .5; bump.inputs['Distance'].default_value = .004; L(bw.outputs[0], bump.inputs['Height']); L(bump.outputs[0], b.inputs['Normal'])
    for p in me.polygons:
        side = 1 if p.center.x < -PLANK - .001 and math.hypot(p.center.y, p.center.z) < .43 else 0 if p.normal.x > .25 or (abs(p.normal.x) <= .25 and p.center.x > -.004 and math.hypot(p.center.y, p.center.z) > .43) or (abs(p.normal.x) <= .25 and p.center.x > PLANK - .001) else 1; _, a, n, cx, cy, R = (FRONT, BACK)[side]
        for i in p.loop_indices:
            c = me.vertices[me.loops[i].vertex_index].co; y, z = c.y, c.z; r = math.hypot(y, z)
            if r > .42 and abs(p.normal.x) < .6: k = (.450 + .035 * min(max((abs(c.x) + .002) / RIM, 0), 1)) / r if r > .47 else 1; y, z = y * k, z * k            # the narrow outside goes on with the wood of the rim
            elif r > .492: y, z = y * .984, z * .984
            uv.data[i].uv = (((cx + (y if side == 0 else -y) * 2 * R) / n + side) / 2, (cy + z * 2 * R) / n)


def ship(name, make, size, like=None):                           # the light one reads a painted copy of itself: read from the high one, the bends of the straps met the wrong side
    high = (like or (lambda: build('shield_solid', 96, 180, True)))(); paint(high); low = make(); bake_from_high(high, low, out, size, .006, .020, angle=40); export(low, high, out, name); bpy.data.objects.remove(low)


ship('shield-high', lambda: build('shield_fine', 96, 180, True), 2048)
FRONT, BACK = picture('front'), picture('back')
ship('shield-light', lambda: build('shield_light', 14, 11, False), 1024, lambda: build('shield_copy', 14, 11, False))
