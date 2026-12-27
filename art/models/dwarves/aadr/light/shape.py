"""Shapes, colours and pictures shared by make_body.py and make_wing.py of the Dragon (T505).

A shape is a distance field on a grid; the drawings colour the skin that closes round it. Axes of the grid are free;
`skin` hands back corners in the units of the grid.
"""
import math, os, sys
import bpy
import numpy as np
import openvdb
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarf-infantry/light'))
from bake import _pixels


def curve(rows, steps=6):
    """Rows (x, y, z, radius) as a smooth line."""
    p = np.array([rows[0], *rows, rows[-1]], float); t = (np.arange(steps) / steps)[:, None]; o = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]): o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(o + [p[-1:]])


class Field:
    """Distance to a shape, negative inside. Each part is only worked out near itself."""
    def __init__(self, lo, hi, s):
        self.s, self.lo = s, np.array(lo, float); self.axes = [np.arange(a, b, s, dtype=np.float32) for a, b in zip(lo, hi)]
        self.d = np.full([len(a) for a in self.axes], .05, np.float32)

    def near(self, p, room):
        lo, hi = p[:, :3].min(0) - room, p[:, :3].max(0) + room
        cut = tuple(slice(max(0, int((a - o) / self.s)), min(n, max(0, int((b - o) / self.s) + 2))) for a, b, o, n in zip(lo, hi, self.lo, self.d.shape))
        return cut, np.meshgrid(*[a[c] for a, c in zip(self.axes, cut)], indexing='ij', sparse=True)

    def bar(self, rows, flat=(1, 1, 1), smooth=True):
        """A bent round bar; flat below 1 makes it thinner along that axis."""
        p = curve(rows) if smooth else np.array(rows, float); m = 1 / np.array(flat); room = p[:, 3].max() * max(m) + .03; cut, _ = self.near(p, room); best = np.full([c.stop - c.start for c in cut], .05, np.float32)
        for a, b in zip(p, p[1:]):                                          # each piece only near itself: a wing bone would otherwise cross the whole grid
            one, P = self.near(np.array([a, b]), room); at = tuple(slice(max(0, c.start - o.start), min(c.stop, o.stop) - o.start) for c, o in zip(one, cut))
            d = (b[:3] - a[:3]) * m; q = [((x - k) * j).astype(np.float32) for x, k, j in zip(P, a, m)]; h = np.clip(sum(x * k for x, k in zip(q, d)) / max(d @ d, 1e-12), 0, 1)
            r = (np.sqrt(sum((x - h * k) ** 2 for x, k in zip(q, d))) - (a[3] + (b[3] - a[3]) * h)) * min(flat); best[at] = np.minimum(best[at], r)
        return cut, best

    def melt(self, part, k):
        """Join a part with a soft seam of width k; k below 0 cuts it out."""
        cut, b = part; a = self.d[cut]
        if k < 0: k = -k; h = np.clip(.5 - .5 * (a + b) / k, 0, 1); self.d[cut] = a + (-b - a) * h + k * h * (1 - h); return
        h = np.clip(.5 + .5 * (b - a) / k, 0, 1); self.d[cut] = b + (a - b) * h - k * h * (1 - h)

    def skin(self, d=None):
        s = self.s; g = openvdb.FloatGrid(4 * s); g.copyFromArray(np.clip(self.d if d is None else d, -4 * s, 4 * s)); p, q = g.convertToQuads(0.); return p * s + self.lo, q


def seams(f, mark, co):
    """Value of an array of the grid at each corner."""
    i = np.clip(np.rint((co - f.lo) / f.s).astype(int), 0, np.array(f.d.shape) - 1); return mark[tuple(i.T)]


def read(path): return _pixels(bpy.data.images.load(path))[::-1, :, :3].copy()


def shrink(m, k):
    for _ in range(k): m = m & np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)
    return m


def fill(a, good):
    """Places that are not good take the mean of the good ones around them, from ever larger squares."""
    a = a.copy(); todo = ~good; w = good.astype(np.float32); c = a * w[..., None]; k = 1; n = len(a)
    while todo.any() and k < n:
        k *= 2; m = n // k; c = c.reshape(m, 2, m, 2, 3).sum((1, 3)); w = w.reshape(m, 2, m, 2).sum((1, 3)); i, j = np.nonzero(todo); q = w[i // k, j // k]; got = q > (0 if k > 8 else 1)
        i, j = i[got], j[got]; a[i, j] = c[i // k, j // k] / q[got][:, None]; todo[i, j] = False
    b = a.copy(); r = 5
    for axis in (0, 1, 0, 1):
        q = np.cumsum(np.pad(b, [(r + 1, r) if i == axis else (0, 0) for i in range(3)], 'edge'), axis, dtype=np.float64); m = q.shape[axis]
        b = ((q.take(range(2 * r + 1, m), axis) - q.take(range(m - 2 * r - 1), axis)) / (2 * r + 1)).astype(np.float32)
    a[~good] = b[~good]; return a


def calm(a, r):
    """Blur by r pixels."""
    for axis in (0, 1): a = sum(np.roll(a, k, axis) for k in range(-r, r + 1)) / (2 * r + 1)
    return a.astype(np.float32)


def body(name, co, quads):
    me = bpy.data.meshes.new(name); me.from_pydata(co.tolist(), [], quads.tolist()); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); me.shade_smooth(); return o


def points(me, key='vertices', what='co'):
    a = np.empty(len(getattr(me, key)) * 3, np.float32); getattr(me, key).foreach_get(what, a); return a.reshape(-1, 3)


def dress(o, views, size, out, rough=.55, relief=.35, depth=.002):
    """views: name -> (picture, x and y of every corner of the mesh, weight). Bakes one colour and one relief picture and writes the GLB."""
    me = o.data; loop = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', loop); total = sum(w for *_, w in views.values()) + 1e-9
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); me.uv_layers.new(name='bake'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0008); bpy.ops.object.mode_set(mode='OBJECT')
    mat = bpy.data.materials.new(o.name); mat.use_nodes = True; me.materials.append(mat); N, L = mat.node_tree.nodes, mat.node_tree.links; bsdf = next(q for q in N if q.type == 'BSDF_PRINCIPLED'); end = next(q for q in N if q.type == 'OUTPUT_MATERIAL'); last = None
    for name, (a, x, y, w) in views.items():
        n = len(a); im = bpy.data.images.new(name, n, n); q = np.ones((n, n, 4), np.float32); q[..., :3] = a[::-1]; im.pixels.foreach_set(q.ravel()); im.update(); im.pack()
        me.uv_layers.new(name=name).data.foreach_set('uv', np.stack([x, 1 - y], 1)[loop].ravel().astype(np.float32)); me.attributes.new('w_' + name, 'FLOAT', 'POINT').data.foreach_set('value', (w / total).astype(np.float32))
        t, uv, f, s = N.new('ShaderNodeTexImage'), N.new('ShaderNodeUVMap'), N.new('ShaderNodeAttribute'), N.new('ShaderNodeVectorMath'); t.image, uv.uv_map, f.attribute_name, s.operation = im, name, 'w_' + name, 'SCALE'
        L.new(uv.outputs[0], t.inputs[0]); L.new(t.outputs[0], s.inputs[0]); L.new(f.outputs['Fac'], s.inputs['Scale'])
        if last is None: last = s.outputs[0]
        else: add = N.new('ShaderNodeVectorMath'); L.new(last, add.inputs[0]); L.new(s.outputs[0], add.inputs[1]); last = add.outputs[0]
    em, grey, bump = N.new('ShaderNodeEmission'), N.new('ShaderNodeRGBToBW'), N.new('ShaderNodeBump'); L.new(last, em.inputs[0]); L.new(last, grey.inputs[0]); L.new(grey.outputs[0], bump.inputs['Height']); L.new(bump.outputs[0], bsdf.inputs['Normal'])
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = relief, depth * 10
    me.uv_layers.active = me.uv_layers['bake']; me.uv_layers['bake'].active_render = True
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 4; s.render.bake.margin = 6; made = {}
    for k, shader in (('color', em), ('normal', bsdf)):
        im = bpy.data.images.new(o.name + '_' + k, size, size, alpha=False); im.colorspace_settings.name = 'sRGB' if k == 'color' else 'Non-Color'; t = N.new('ShaderNodeTexImage'); t.image = im; N.active = t; made[k] = im
        L.new(shader.outputs[0], end.inputs[0]); bpy.ops.object.bake(type='EMIT' if k == 'color' else 'NORMAL'); im.pack()
    new = bpy.data.materials.new(o.name); new.use_nodes = True; N, L = new.node_tree.nodes, new.node_tree.links; bsdf = next(q for q in N if q.type == 'BSDF_PRINCIPLED'); bsdf.inputs['Metallic'].default_value, bsdf.inputs['Roughness'].default_value = 0, rough
    c, q, nm = N.new('ShaderNodeTexImage'), N.new('ShaderNodeTexImage'), N.new('ShaderNodeNormalMap'); c.image, q.image = made['color'], made['normal']; L.new(c.outputs[0], bsdf.inputs['Base Color']); L.new(q.outputs[0], nm.inputs['Color']); L.new(nm.outputs[0], bsdf.inputs['Normal'])
    me.materials.clear(); me.materials.append(new)
    for name in views: me.uv_layers.remove(me.uv_layers[name]); me.attributes.remove(me.attributes['w_' + name])
    bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format='GLB'); print('HIGH', o.name, sum(len(p.vertices) - 2 for p in me.polygons), 'triangles')
