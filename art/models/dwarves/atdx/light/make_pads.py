"""The two shoulder pads of the king, high and light, from one drawing (T539).

blender -b --factory-startup -P make_pads.py -- <high dir> <light dir>

The owner asked for more detail: the leather domes of Tripo read as bare skin in the game. Each pad is a cap of tan hide in sewn
panels with a dark hem, gold rivets and a steel edge, over a second layer of dark leather with a border of worked chevrons.
Places and size come from pose.py (PAD). The high pad is a fine grid whose relief, colour, roughness and metal are drawn here;
the light one has the same surface with few faces. The right pad is the mirror of the left one and uses the same picture.
Writes pads-high.glb, pads-light.glb and .blend, prints STATS.
"""
import math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../dwarf-infantry/light')]
from bake import bake_from_high, export
import pose

high_dir, out = sys.argv[sys.argv.index('--') + 1:][:2]
SIDES, TAU = 14, 2 * math.pi
HIDE, HIDE_LOW, DARK, EDGE, STEEL, GOLD, THREAD = (np.array(c) for c in ((.37, .170, .056), (.125, .042, .017), (.085, .032, .016), (.030, .013, .008), (.36, .37, .385), (.66, .36, .055), (.52, .36, .19)))   # linear


def grid(profile, rows, sides, drop=0):
    """Points of one layer: rows of t by sides."""
    th = np.arange(sides) / sides * TAU; r, h = profile(np.asarray(rows)); return pose.pad_points(r[:, None] * np.ones(sides), h[:, None] * np.ones(sides) - drop, th[None] * np.ones((len(rows), 1)))


def noise(p, scale, seed):
    """Soft noise, -1 to 1, from a few waves in random directions."""
    g = np.random.default_rng(seed); v = 0
    for k in range(7): d = g.normal(size=3); v = v + np.sin(p @ (d / np.linalg.norm(d)) * scale * g.uniform(.6, 1.7) + g.uniform(0, TAU))
    return v / 3.2


def band(x, a, b, s): return pose.ramp(x, a - s, a + s) * (1 - pose.ramp(x, b - s, b + s))


def rivets(d, th, way, at, count, radius, start=.5):
    """Height 0 to 1 and mask of a row of round heads at the distance `at` from the edge."""
    step = way / count; u = (th / TAU * way) / step - start; x = (u - np.round(u)) * step; r = np.hypot(x, d - at) / radius; return np.sqrt(np.clip(1 - r * r, 0, 1)), (r < 1).astype(float), pose.ramp(-r, -1.5, -1)


class Layer:
    """Fine grid of a layer and what is drawn on it: height out of the surface, colour, roughness, metal."""
    def __init__(self, profile, rows, sides):
        t = np.linspace(0, 1, rows); t[0] = 1e-3; self.p = p = grid(profile, t, sides); self.th = np.broadcast_to(np.arange(sides) / sides * TAU, p.shape[:2])
        s = np.cumsum(np.linalg.norm(np.diff(p, axis=0, prepend=p[:1]), axis=2), 0); self.d = s[-1] - s; self.s = s                        # metres to the edge, and from the top
        self.way = np.linalg.norm(p[-1] - np.roll(p[-1], 1, 0), axis=1).sum(); self.t = t[:, None] * np.ones(sides)
        n = np.cross(np.gradient(p, axis=0), np.roll(p, -1, 1) - np.roll(p, 1, 1)); n /= np.linalg.norm(n, axis=2)[..., None] + 1e-12; self.n = n * np.sign((n * (p - pose.PAD['at'] + (0, 0, .1))).sum(2))[..., None]
        self.h = np.zeros(p.shape[:2]); self.c = np.zeros(p.shape); self.r = np.full(self.h.shape, .7); self.m = np.zeros(self.h.shape)
    def paint(self, w, colour, rough=None, metal=None):
        w = np.clip(w, 0, 1); self.c += (colour - self.c) * w[..., None]
        if rough is not None: self.r += (rough - self.r) * w
        if metal is not None: self.m += (metal - self.m) * w
    def studs(self, *a):
        v, on, near = rivets(self.d, self.th, self.way, *a); self.paint(near * .6, EDGE); self.h = np.where(on > 0, self.h + .012 * v, self.h - .0015 * near); self.paint(on, GOLD * (.75 + .35 * v[..., None]), .42, .9)
    def steel(self, wide):
        w = band(self.d, -.01, wide, .0015); self.h += .007 * w; k = 1 + .22 * noise(self.p, 60, 5); self.paint(w, STEEL * k[..., None], .5, .85); self.paint(band(self.d, wide, wide + .004, .002) * .8, EDGE)
    def mesh(self):
        rows, n = self.h.shape; q = self.p + self.n * self.h[..., None]; i = np.arange(rows * n).reshape(rows, n); j = np.roll(i, -1, 1)
        rim = q[-1] + (pose.PAD['at'] - q[-1]) * (.16, .16, 0) - (0, 0, .004); f = np.stack([i[:-1], i[1:], j[1:], j[:-1]], -1).reshape(-1, 4); k = rows * n + np.arange(n)      # the edge turns in
        return np.concatenate([q.reshape(-1, 3), rim]), np.concatenate([f, np.stack([i[-1], k, np.roll(k, -1), j[-1]], -1)]), *(np.concatenate([a.reshape(-1, *a.shape[2:]), b]) for a, b in ((self.c, np.tile(EDGE, (n, 1))), (self.r, np.full(n, .8)), (self.m, np.zeros(n))))


def cap():
    l = Layer(pose.pad_cap, 420, 1500); k = noise(l.p, 34, 1) * .5 + noise(l.p, 90, 2) * .3 + noise(l.p, 230, 3) * .2; shade = pose.ramp(l.t + .05 * k, .30, .92)[..., None]
    l.c = (HIDE * (1 - shade) + HIDE_LOW * shade) * (1 + .20 * k[..., None]); l.h += .0012 * k
    # Six panels: a groove, both sides raised, and stitches across it
    a = (l.th / TAU * 6 + .5) % 1 - .5; x = a * TAU / 6 * np.maximum(l.s, .01) * .95; body = pose.ramp(l.s, .075, .085) * pose.ramp(l.d, .066, .070)
    l.h += body * (.006 * np.exp(-(x / .020) ** 2) - .010 * np.exp(-(x / .0035) ** 2)); l.paint(body * np.exp(-(x / .0055) ** 2) * .9, EDGE); l.paint(body * np.exp(-(x / .022) ** 2) * .35, HIDE_LOW)
    st = body * band(abs(x), -.01, .013, .0012) * band((l.s / .017) % 1, .32, .68, .06); l.h += .004 * st; l.paint(st, THREAD, .8)
    # Round top plate of steel with a gold head
    w = 1 - pose.ramp(l.s, .070, .073); l.h += w * (.010 - .004 * band(l.s, .046, .054, .002)); l.paint(w, STEEL * (1 + .2 * noise(l.p, 60, 4)[..., None]), .5, .85); l.paint(band(l.s, .046, .054, .002) * .7, EDGE); l.paint(band(l.s, .072, .078, .002) * .8, EDGE)
    g = np.sqrt(np.clip(1 - (l.s / .030) ** 2, 0, 1)); l.h += .016 * g; l.paint((l.s < .030).astype(float), GOLD * (.8 + .3 * g[..., None]), .42, .9)
    # Dark hem, sewn on, with rivets, then the steel edge
    w = band(l.d, -.01, .064, .002); l.h += .007 * w; l.paint(w, DARK * (1 + .3 * k[..., None]), .62); l.paint(band(l.d, .064, .069, .002) * .8, EDGE)
    st = band(l.d, .055, .0585, .001) * band(l.th / TAU * l.way / .014 % 1, .25, .75, .08); l.h += .002 * st; l.paint(st, THREAD * .8); l.studs(.036, 24, .0125); l.steel(.017); return l


def skirt():
    l = Layer(pose.pad_skirt, 200, 1500); k = noise(l.p, 34, 7) * .5 + noise(l.p, 90, 8) * .3 + noise(l.p, 230, 9) * .2; l.c = HIDE_LOW * 1.15 * (1 + .25 * k[..., None]); l.h += .0012 * k
    v = abs(l.th / TAU * 30 % 1 - .5) * 2; at = .052 + .026 * v                                                                            # chevrons pressed into the leather
    for a in (0, .016): w = band(l.d - at - a, -.0032, .0032, .0014); l.h -= .004 * w; l.paint(w, EDGE if not a else THREAD * .75)
    w = band(l.d, -.01, .040, .002); l.h += .006 * w; l.paint(w, DARK * (1 + .3 * k[..., None]), .62); l.paint(band(l.d, .040, .045, .002) * .8, EDGE); l.studs(.027, 30, .0085); l.steel(.013); return l


def make(name, verts, faces):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(verts).tolist(), [], [tuple(f) for f in np.asarray(faces, object).tolist()] if isinstance(faces, list) else faces.tolist()); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.update(); return o


def high():
    parts = [cap().mesh(), skirt().mesh()]; at = len(parts[0][0]); o = make('pads_high', np.concatenate([q[0] for q in parts]), np.concatenate([parts[0][1], parts[1][1] + at])); me = o.data
    c, r, m = (np.concatenate([q[i] for q in parts]) for i in (2, 3, 4)); mat = bpy.data.materials.new('pads_high'); mat.use_nodes = True; nt = mat.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); me.materials.append(mat)
    for name, v in (('Color', np.c_[np.clip(c, 0, 1), np.ones(len(c))]), ('orm', np.c_[np.ones(len(c)), r, m, np.ones(len(c))])): me.color_attributes.new(name, 'FLOAT_COLOR', 'POINT').data.foreach_set('color', v.astype(np.float32).ravel())
    n = nt.nodes.new('ShaderNodeVertexColor'); n.layer_name = 'Color'; nt.links.new(n.outputs[0], b.inputs['Base Color'])
    n = nt.nodes.new('ShaderNodeVertexColor'); n.layer_name = 'orm'; s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(n.outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], b.inputs['Roughness']); nt.links.new(s.outputs[2], b.inputs['Metallic']); return o


def light():
    """Few faces: the cap with its lip, the second layer with its lip. The pictures lie as they are seen from above and as strips."""
    v, f, uv = [], [], {}; n = SIDES
    def ring(p): at = len(v); v.extend(p); return at
    def strip(a, b, y0, y1):                                                # a band right round, unrolled
        for i in range(n): f.append((a + i, b + i, b + (i + 1) % n, a + (i + 1) % n)); uv[len(f) - 1] = [(i / n, y0), (i / n, y1), ((i + 1) / n, y1), ((i + 1) / n, y0)]
    push = lambda p, k: p + (p - pose.PAD['at']) * k
    rows = [.36, .68, 1.]; top = ring([push(grid(pose.pad_cap, [1e-3], 1)[0, 0], .035)]); rings = [ring(push(q, .022)) for q in grid(pose.pad_cap, rows, n)]
    flat = lambda i, r: (.31 + .30 * r * math.cos(i / n * TAU), .69 + .30 * r * math.sin(i / n * TAU))
    for i in range(n): f.append((top, rings[0] + i, rings[0] + (i + 1) % n)); uv[len(f) - 1] = [flat(i, 0), flat(i, rows[0]), flat(i + 1, rows[0])]
    for a, b, r0, r1 in zip(rings, rings[1:], rows, rows[1:]):
        for i in range(n): f.append((a + i, b + i, b + (i + 1) % n, a + (i + 1) % n)); uv[len(f) - 1] = [flat(i, r0), flat(i, r1), flat(i + 1, r1), flat(i + 1, r0)]
    turn_in = lambda q: q + (pose.PAD['at'] - q) * (.12, .12, 0) - (0, 0, .004)
    lip = ring(turn_in(np.array(v[rings[-1]:rings[-1] + n]))); strip(rings[-1], lip, .355, .335)
    s0, s1 = (ring(push(q, .016)) for q in grid(pose.pad_skirt, [.03, 1.], n)); strip(s0, s1, .32, .06); lip = ring(turn_in(np.array(v[s1:s1 + n]))); strip(s1, lip, .045, .02)
    return np.array(v), f, uv


bpy.ops.wm.read_factory_settings(use_empty=True); hi = high()
v, f, uv = light(); skip = {i for i, q in enumerate(f) if i >= SIDES * 5 and (abs(v[list(q), 1]) < .235).all()}      # faces inside his chest and neck
keep = [i for i in range(len(f)) if i not in skip]; o = make('pads_light', v, [f[i] for i in keep]); me = o.data; layer = me.uv_layers.new(name='UVMap').data
for p, i in zip(me.polygons, keep):
    for l, c in zip(p.loop_indices, uv[i]): layer[l].uv = c
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[q for q in bm.verts if not q.link_faces], context='VERTS'); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
# outwards
for q in (hi, o):
    m = q.data; s = np.mean([(p.center - Vector(pose.PAD['at'])).dot(p.normal) for p in list(m.polygons)[:: max(1, len(m.polygons) // 400)]])
    if s < 0: m.flip_normals()
bake_from_high(hi, o, out, 2048, .035, .085, angle=50)
twin = o.copy(); twin.data = me.copy(); bpy.context.scene.collection.objects.link(twin); twin.data.transform(Matrix.Diagonal((1, -1, 1, 1))); twin.data.flip_normals()
bpy.ops.object.select_all(action='DESELECT'); twin.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join()
# the high pair, for the pictures beside the light one; a glTF file has no roughness and metal by point
nt = hi.data.materials[0].node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
for k, x in (('Roughness', .6), ('Metallic', 0)): nt.links.remove(b.inputs[k].links[0]); b.inputs[k].default_value = x
c = hi.copy(); c.data = hi.data.copy(); bpy.context.scene.collection.objects.link(c); c.data.transform(Matrix.Diagonal((1, -1, 1, 1))); c.data.flip_normals()
bpy.ops.object.select_all(action='DESELECT'); c.select_set(True); hi.select_set(True); bpy.context.view_layer.objects.active = hi; bpy.ops.object.join()
bpy.ops.export_scene.gltf(filepath=os.path.join(high_dir, 'pads-high.glb'), use_selection=True, export_format='GLB', export_vertex_color='MATERIAL')
export(o, hi, out, 'pads-light')
