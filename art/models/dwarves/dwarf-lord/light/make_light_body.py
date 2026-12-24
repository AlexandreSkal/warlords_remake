"""Build the light body of the Dwarf Lord from its high detail model (T210).

blender -b -P make_light_body.py -- <high.glb> <out dir> [triangles]

Same method as the Dwarf Crossbow (T203): the high model is closed with small voxels
and reduced, with more triangles left on face and hands, then its detail is baked.
Tripo left blue stains on the ring mail skirt: there the approved views/body v001 are
projected on the high model before the bake. Axes: front +X, up +Z.
Writes body-light.glb and body-light.blend, prints STATS.
"""
import os, sys
import bpy, bmesh
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarf-infantry/light'))
from bake import _pixels, bake_from_high, export, load_high, unwrap

args = sys.argv[sys.argv.index('--') + 1:]; src, out = args[:2]; target = int(args[2]) if len(args) > 2 else 5000
HEAD, HANDS, LEGS = 1.6, 1.25, .85                                         # how much larger each part counts when reducing
SKIRT = (.268, .285, .515, .535)                                           # heights over the body height: fade in, full, full, fade out
root = os.path.dirname(os.path.abspath(__file__))
while not os.path.exists(os.path.join(root, 'content/art/unit-standard.json')): root = os.path.dirname(root)
VIEWS = os.path.join(root, 'content/art/dwarves/dwarf-lord/views/body/v001')

high = load_high(src)
co = np.empty(len(high.data.vertices) * 3); high.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
lo, hi = co.min(0), co.max(0); bottom, H = lo[2], hi[2] - lo[2]
low = high.copy(); low.data = high.data.copy(); low.name = low.data.name = 'body_light'; bpy.context.scene.collection.objects.link(low)
low.data.materials.clear()
while low.data.uv_layers: low.data.uv_layers.remove(low.data.uv_layers[0])


def project_views():
    """Mix the four approved views into the base colour of the high model over the skirt."""
    nt = high.data.materials[0].node_tree; new, link = nt.nodes.new, nt.links.new
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); base = bsdf.inputs['Base Color'].links[0].from_socket
    def math(op, a, b=0., c=0.):
        n = new('ShaderNodeMath'); n.operation = op
        for s, v in zip(n.inputs, (a, b, c)):
            if hasattr(v, 'links'): link(v, s)
            else: s.default_value = v
        return n.outputs[0]
    geo = new('ShaderNodeNewGeometry'); p, n = new('ShaderNodeSeparateXYZ'), new('ShaderNodeSeparateXYZ'); link(geo.outputs['Position'], p.inputs[0]); link(geo.outputs['Normal'], n.inputs[0])
    col = wsum = None
    for view, axis, sign, facing in (('front', 1, 1, (0, 1)), ('back', 1, -1, (0, -1)), ('left', 0, -1, (1, 1)), ('right', 0, 1, (1, -1))):
        img = bpy.data.images.load(os.path.join(VIEWS, view + '.png')); a = _pixels(img); s = a.shape[0]
        ink = a[..., :3].min(-1) < .85; rows, cols = np.flatnonzero(ink.sum(1) > 3), np.flatnonzero(ink.sum(0) > 3); k = (rows[-1] - rows[0]) / H
        band = ink[int(rows[0] + .30 * H * k):int(rows[0] + .50 * H * k)]; edges = np.flatnonzero(band.mean(0) > .5); mid = (edges[0] + edges[-1]) / 2
        own = co[(co[:, 2] > bottom + .30 * H) & (co[:, 2] < bottom + .50 * H)][:, axis]; centre = (own.min() + own.max()) / 2
        print('view', view, 'skirt', round((edges[-1] - edges[0]) / k, 3), 'model', round(float(own.max() - own.min()), 3))
        u = math('MULTIPLY_ADD', math('SUBTRACT', p.outputs[axis], centre), sign * k * .95 / s, mid / s)       # a little narrower: never sample the white behind him
        v = math('MULTIPLY_ADD', math('SUBTRACT', p.outputs[2], bottom), k / s, rows[0] / s)
        xy = new('ShaderNodeCombineXYZ'); link(u, xy.inputs[0]); link(v, xy.inputs[1]); t = new('ShaderNodeTexImage'); t.image = img; link(xy.outputs[0], t.inputs[0])
        w = math('POWER', math('MAXIMUM', math('MULTIPLY', n.outputs[facing[0]], facing[1]), 0.), 6.)
        m = new('ShaderNodeVectorMath'); m.operation = 'SCALE'; link(t.outputs[0], m.inputs[0]); link(w, m.inputs['Scale'])
        if col is None: col, wsum = m.outputs[0], w
        else:
            add = new('ShaderNodeVectorMath'); link(col, add.inputs[0]); link(m.outputs[0], add.inputs[1]); col, wsum = add.outputs[0], math('ADD', wsum, w)
    norm = new('ShaderNodeVectorMath'); norm.operation = 'SCALE'; link(col, norm.inputs[0]); link(math('DIVIDE', 1., math('MAXIMUM', wsum, 1e-4)), norm.inputs['Scale'])
    z = math('DIVIDE', math('SUBTRACT', p.outputs[2], bottom), H)
    ramp = lambda a, b: math('MINIMUM', math('MAXIMUM', math('DIVIDE', math('SUBTRACT', z, a), b - a), 0.), 1.)
    seen = math('MINIMUM', math('MULTIPLY', wsum, 20.), 1.)                 # faces looking up or down keep their own colour
    mask = math('MULTIPLY', math('MULTIPLY', ramp(SKIRT[0], SKIRT[1]), ramp(SKIRT[3], SKIRT[2])), seen)
    mix = new('ShaderNodeMix'); mix.data_type = 'RGBA'; link(mask, mix.inputs[0]); colours = [s for s in mix.inputs if s.type == 'RGBA']
    link(base, colours[0]); link(norm.outputs[0], colours[1]); link(next(s for s in mix.outputs if s.type == 'RGBA'), bsdf.inputs['Base Color'])


def biggest(bm):
    """Drop everything but the largest connected piece: hidden inner shells and loose tufts."""
    left, best = set(bm.verts), []
    while left:
        todo = [left.pop()]; part = list(todo)
        while todo:
            for e in todo.pop().link_edges:
                for v in e.verts:
                    if v in left: left.remove(v); todo.append(v); part.append(v)
        if len(part) > len(best): best = part
    keep = set(best); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in keep], context='VERTS')


class Stretch:
    """Smoothly enlarge part of the body along one axis and across it, and undo it: larger parts keep more triangles."""
    def __init__(self, axis, steps, centre):
        self.axis, self.centre = axis, np.array(centre); self.at = np.linspace(-1, 1, 4001)
        self.k = np.interp(self.at, *zip(*steps)); way = np.cumsum(self.k) * (self.at[1] - self.at[0]); self.to = way - np.interp(0, self.at, way)
    def go(self, p, back=False):
        t = p[:, self.axis]; old = np.interp(t, self.to, self.at) if back else t; k = np.interp(old, self.at, self.k)
        q = self.centre + (p - self.centre) * (1 / k if back else k)[:, None]; q[:, self.axis] = old if back else np.interp(t, self.at, self.to); return q


def move(f):
    p = np.empty(len(low.data.vertices) * 3); low.data.vertices.foreach_get('co', p); low.data.vertices.foreach_set('co', f(p.reshape(-1, 3)).ravel()); low.data.update()


project_views()
bpy.ops.object.select_all(action='DESELECT'); low.select_set(True); bpy.context.view_layer.objects.active = low
low.data.remesh_voxel_size = .0032; low.data.remesh_voxel_adaptivity = 0; bpy.ops.object.voxel_remesh()
bm = bmesh.new(); bm.from_mesh(low.data); biggest(bm)
rel = lambda v: (v.co.z - bottom) / H
rough = [v for v in bm.verts if SKIRT[1] < rel(v) < SKIRT[2] or rel(v) > .84 and v.co.x < .02]          # rings of the mail and locks of hair are for the pictures
for _ in range(4): bmesh.ops.smooth_vert(bm, verts=rough, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bm.to_mesh(low.data); bm.free()
Z = lambda r: bottom + r * H
p = np.array([v.co for v in low.data.vertices]); head, hand = p[p[:, 2] > Z(.84)].mean(0), p[abs(p[:, 1]) > .4].mean(0)
warps = [Stretch(1, [(-.40, HANDS), (-.36, 1), (.36, 1), (.40, HANDS)], (hand[0], 0, hand[2])),
         Stretch(2, [(Z(.24), LEGS), (Z(.32), 1), (Z(.76), 1), (Z(.84), HEAD), (Z(.94), HEAD), (Z(1), 1)], (head[0], 0, 0))]
for q in warps: move(q.go)
m = low.modifiers.new('d', 'DECIMATE'); m.ratio = target / sum(len(q.vertices) - 2 for q in low.data.polygons)
bpy.ops.object.modifier_apply(modifier='d')
for q in warps[::-1]: move(lambda v: q.go(v, True))
c = np.array([q.center for q in low.data.polygons]); r = (c[:, 2] - bottom) / H
print('triangles: head', int((r > .82).sum()), 'hands', int((abs(c[:, 1]) > .385).sum()), 'legs', int((r < .28).sum()), 'all', len(c))
bm = bmesh.new(); bm.from_mesh(low.data); bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces)
bmesh.ops.join_triangles(bm, faces=bm.faces, angle_face_threshold=.35, angle_shape_threshold=.6)
print('open edges', sum(len(e.link_faces) == 1 for e in bm.edges), 'edges of more than two faces', sum(len(e.link_faces) > 2 for e in bm.edges)); bm.to_mesh(low.data); bm.free()
unwrap(low, 60, .003)
bake_from_high(high, low, out, 2048, .014, .035, angle=66)

img = next(i for i in bpy.data.images if i.name.endswith('_color')); a = _pixels(img); c = a[..., :3]
grey = c @ np.array([.3, .59, .11], np.float32); cold = np.clip((c[..., 2] - c[..., 0]) / .04, 0, 1)      # iron and mail came out blue: back to the grey of the views
a[..., :3] = c + (grey[..., None] - c) * (.65 * cold)[..., None]; img.pixels.foreach_set(a.ravel()); img.update(); img.pack()
orm = next(i for i in bpy.data.images if i.name.endswith('_orm')); b = _pixels(orm)
skin = np.clip((c[..., 0] - c[..., 2] - .12) / .08, 0, 1) * np.clip((c[..., 0] - .42) / .1, 0, 1)         # Tripo made the skin wet
b[..., 1] = np.maximum(b[..., 1], .68 * skin); b[..., 2] *= 1 - skin; orm.pixels.foreach_set(b.ravel()); orm.update(); orm.pack()
export(low, high, out, 'body-light')
