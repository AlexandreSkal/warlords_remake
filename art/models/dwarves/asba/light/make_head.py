"""High detail head of the Battering Ram, modelled in Blender on its four approved drawings (T404).

blender -b --factory-startup -P make_head.py -- <views/head folder> <out/head-high.glb> [voxel]

Tripo made a head from the same drawings, but its file server refused the download, so this one is ours.
The left view is the relief: its outline is exact, and H says how far each place stands out to the side, read
from the front view. Horns, brows, eyes and collar are round shapes melted into it; the drawings colour it.
Picture units (0 to 1, from the top left) are used up to the end: x to the side, u along the left view, v down.
Machine: 1 = a wheel diameter, front -Y, ground 0, collar as in art/concepts/dwarves/asba/machine_sides.py.
"""
import math, os, sys, time
import bpy
import numpy as np
import openvdb
from mathutils import Matrix
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarf-infantry/light'))
from bake import _pixels

T0 = time.time(); args = sys.argv[sys.argv.index('--') + 1:]; views, out = args[:2]; S = float(args[2]) if len(args) > 2 else .003
LOG_Z, COLLAR_BACK, REAR, CV, WIDE = 1.42, -2.73, .7805, .4955, .35 / .189
bpy.ops.wm.read_factory_settings(use_empty=True)
SHOTS = {v: bpy.data.images.load(os.path.join(views, v + '.png')) for v in ('left', 'front', 'back')}

# Side view: where the head is, without horns and collar, and how deep inside its outline each place lies.
u, v = np.arange(.12, .82, S), np.arange(.03, .95, S); U, V = np.meshgrid(u, v, indexing='ij')
pic = _pixels(SHOTS['left'])[::-1, :, :3]; n = pic.shape[0]; at = (V * n).astype(int), (U * n).astype(int); shot = pic[at]
head = (shot.min(-1) < .93) & (U < .712) & (V > np.where(U < .475, .30, np.where(U < .62, .352, .325)))
pad = np.pad(head, 1); edge = head & ~(pad[2:, 1:-1] & pad[:-2, 1:-1] & pad[1:-1, 2:] & pad[1:-1, :-2]); edge &= U < .705
rim = np.stack([U[edge], V[edge]], 1); flat = np.stack([U.ravel(), V.ravel()], 1)
deep = np.concatenate([np.sqrt(((q[:, None] - rim) ** 2).sum(-1).min(1)) for q in np.array_split(flat, 60)]).reshape(U.shape) * np.where(head, 1, -1)
H = np.array([(.16, .72, .066), (.17, .77, .066), (.20, .70, .078), (.20, .76, .082), (.19, .81, .078), (.22, .85, .072), (.23, .91, .036), (.25, .62, .050), (.27, .70, .082), (.27, .80, .086), (.28, .87, .045),
              (.31, .53, .056), (.32, .62, .092), (.35, .72, .100), (.36, .81, .070), (.32, .47, .075), (.37, .44, .098), (.38, .52, .122), (.41, .60, .142), (.44, .69, .128), (.45, .77, .080), (.44, .39, .080), (.46, .45, .125),
              (.48, .54, .150), (.50, .62, .155), (.52, .70, .130), (.53, .76, .080), (.53, .37, .092), (.55, .45, .135), (.58, .55, .165), (.60, .62, .180), (.59, .70, .130), (.63, .36, .120), (.64, .45, .165), (.65, .55, .176), (.66, .63, .172), (.70, .40, .165), (.70, .50, .168), (.70, .60, .165)])
w = 1 / (((U[..., None] - H[:, 0]) ** 2 + (V[..., None] - H[:, 1]) ** 2) + 2e-4) ** 1.6; wide = (w * H[:, 2]).sum(-1) / w.sum(-1)
lum = shot.mean(-1); blur = lambda a, k: np.apply_along_axis(lambda q: np.convolve(np.pad(q, k, 'edge'), np.hanning(2 * k + 3)[1:-1] / np.hanning(2 * k + 3).sum(), 'valid'), 1, np.apply_along_axis(lambda q: np.convolve(np.pad(q, k, 'edge'), np.hanning(2 * k + 3)[1:-1] / np.hanning(2 * k + 3).sum(), 'valid'), 0, a))
wide, deep = blur(wide, round(.036 / S)), blur(deep, round(.007 / S))                                      # no bumps round the numbers of H, no steps along the outline
on = head.astype(float); mean = lambda k: blur(np.where(head, lum, 0), k) / np.maximum(blur(on, k), 1e-3)
horn = np.hypot(U - .555, V - .43) < .11; tuft = np.where(head & ~horn, np.clip(mean(2) - mean(16), -.16, .16), 0)           # light tufts stand out, dark gaps lie deeper
soft = np.interp(U, (.15, .30, .45, .60, .69), (.035, .040, .060, .105, .160)); t = np.clip(deep / soft, 0, 1)
half = np.where(deep > 0, (wide + tuft * .11 * np.interp(U, (.3, .5), (.6, 1)) * np.clip(deep / .03, 0, 1)) * np.sqrt(np.maximum(1 - (1 - t) ** 2, 0)), 0)

x = np.arange(0, .45, S); X = x[:, None, None]; W = np.float32
body = (np.where(deep > 0, X - half, np.hypot(X, deep))).astype(W) * .8
P = [a.astype(W) for a in np.broadcast_arrays(X, U[None], V[None])]


def cone(pts, r, flat=1):
    """Distance to a bent round bar; its radius changes along the way. flat < 1 makes it thinner to the side."""
    best = None
    for (a, ra), (b, rb) in zip(zip(pts, r), zip(pts[1:], r[1:])):
        d = np.array(b) - a; m = np.array((1 / flat, 1, 1)); d = d * m; q = [(p - k) * j for p, k, j in zip(P, a, m)]
        h = np.clip(sum(p * k for p, k in zip(q, d)) / (d @ d), 0, 1); s = (np.sqrt(sum((p - h * k) ** 2 for p, k in zip(q, d))) - (ra + (rb - ra) * h)) * flat; best = s if best is None else np.minimum(best, s)
    return best.astype(W)


def curve(rows, steps=5):
    """Rows (x, u, v, radius) as a smooth line."""
    p = np.array([rows[0], *rows, rows[-1]]); o = [.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3) for i in range(1, len(p) - 2) for t in np.arange(steps) / steps]
    o = np.array(o + [p[-2]]); return o[:, :3], o[:, 3]


def melt(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)


great = cone(*curve([(.08, .56, .436, .064), (.15, .555, .437, .062), (.21, .550, .450, .055), (.29, .548, .463, .050), (.35, .560, .450, .049), (.390, .588, .405, .039), (.393, .590, .355, .027), (.372, .572, .318, .017), (.352, .556, .296, .007)]))
thin = cone(*curve([(.041, .545, .37, .050), (.041, .542, .32, .048), (.044, .552, .25, .043), (.053, .582, .18, .038), (.070, .635, .122, .030), (.090, .700, .082, .021), (.112, .760, .066, .014), (.130, .805, .070, .007)]), .72)
root = cone([(.041, .535, .368), (.041, .545, .352)], (.058, .056), .78)
brow = cone(*curve([(.040, .318, .500, .016), (.070, .350, .492, .023), (.100, .395, .470, .022), (.126, .440, .450, .012)]))
eye = cone([(.103, .383, .510), (.104, .388, .510)], (.0215, .0215)); lid = cone(*curve([(.100, .355, .520, .008), (.119, .385, .533, .009), (.125, .412, .515, .007)]))
nose = cone([(.040, .178, .728), (.048, .180, .735)], (.013, .011))
R = np.hypot(P[0], P[2] - CV); drum = lambda r, a, b, e: np.maximum(np.maximum(R - r, a - P[1]), P[1] - b) - e
rest = body
for shape, k in ((brow, .014), (lid, .008), (root, .012), (eye, .003)): rest = melt(rest, shape, k)
rest = np.maximum(rest, -nose); horns = np.minimum(great, thin); metal = np.minimum(horns, root)
collar = np.maximum(np.minimum(drum(.176, .701, .757, .005), np.hypot(R - .1785, P[1] - .7675) - .0115), -drum(.160, .768, .90, .002)); collar = np.minimum(collar, drum(.166, .70, .768, 0))
field = np.minimum(melt(rest, horns, .012), collar); field = np.concatenate([field[:0:-1], field])
grid = openvdb.FloatGrid(4 * S); grid.copyFromArray(np.clip(field, -4 * S, 4 * S).astype(np.float32)); pts, quads = grid.convertToQuads(0.)
co = np.stack([pts[:, 0] * S - x[-1], pts[:, 1] * S + u[0], pts[:, 2] * S + v[0]], 1)
print('surface', len(co), 'corners', 'x', co[:, 0].min().round(3), co[:, 0].max().round(3), 'u', co[:, 1].min().round(3), co[:, 1].max().round(3), 'v', co[:, 2].min().round(3), co[:, 2].max().round(3))
cell = tuple(np.clip(np.rint(np.stack([np.abs(co[:, 0]), co[:, 1] - u[0], co[:, 2] - v[0]], 1) / S).astype(int), 0, np.array(great.shape) - 1).T); is_horn = np.clip((body[cell] - metal[cell]) / .008 + .5, 0, 1); is_horn[co[:, 1] > .70] = 1

me = bpy.data.meshes.new('head_high'); me.from_pydata(np.stack([co[:, 0], co[:, 1], -co[:, 2]], 1).tolist(), [], quads.tolist()); me.validate(); o = bpy.data.objects.new('head_high', me); bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.objects.active = o; o.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
m = o.modifiers.new('s', 'SMOOTH'); m.factor, m.iterations = .5, 2; bpy.ops.object.modifier_apply(modifier='s'); me.shade_smooth()
at = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', at); at = at.reshape(-1, 3); no = np.empty(len(at) * 3); me.vertices.foreach_get('normal', no); no = no.reshape(-1, 3)

print('shape', round(time.time() - T0), 's', flush=True)

# Each place takes its colour from the drawing it faces. Under a horn the left view shows the horn: filled from around it.
def fill(a, hide):
    """Give hidden places the mean of what lies around them, from ever larger squares; far ones the colour of the whole."""
    a = a.copy(); todo = hide.copy(); w = (~hide).astype(np.float32); c = a * w[..., None]; k = 1
    while todo.any() and k < 128:
        k *= 2; m = len(w) // 2; c = c.reshape(m, 2, m, 2, 3).sum((1, 3)); w = w.reshape(m, 2, m, 2).sum((1, 3))
        i, j = np.nonzero(todo); q = w[i // k, j // k]; got = q > 0; i, j = i[got], j[got]; a[i, j] = c[i // k, j // k] / q[got][:, None]; todo[i, j] = False
    a[todo] = np.median(a[~hide][::50], 0); b = a.copy(); r = 20
    for axis in (0, 1, 0, 1): q = np.cumsum(np.pad(b, [(r + 1, r) if i == axis else (0, 0) for i in range(3)], 'edge'), axis, dtype=np.float64); m = q.shape[axis]; b = ((q.take(range(2 * r + 1, m), axis) - q.take(range(m - 2 * r - 1), axis)) / (2 * r + 1)).astype(np.float32)
    a[hide] = b[hide]; return a


def picture(name, a): im = bpy.data.images.new(name, n, n); q = np.ones((n, n, 4), np.float32); q[..., :3] = a[::-1]; im.pixels.foreach_set(q.ravel()); im.update(); im.pack(); return im


vv, uu = np.mgrid[0:n, 0:n].astype(np.float32) / n; behind_horn = (np.hypot(uu - .553, vv - .425) < .112) & (vv < .53) | (vv < .352) & (uu > .47) & (uu < .62)
under = picture('under', fill(pic, behind_horn | (pic.min(-1) > .8)))
for name in SHOTS: a = _pixels(SHOTS[name])[::-1, :, :3]; SHOTS[name] = picture(name + '_full', fill(a, a.min(-1) > .8))      # white beside the outline would shine on the rims
loop = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', loop)
for name, uv in (('left', np.stack([at[:, 1], 1 + at[:, 2]], 1)), ('front', np.stack([at[:, 0] + .5, 1 + at[:, 2]], 1)), ('back', np.stack([.5 - at[:, 0], 1 + at[:, 2]], 1))): me.uv_layers.new(name=name).data.foreach_set('uv', uv[loop].ravel().astype(np.float32))
side, ahead, behind = np.abs(no[:, 0]) ** 4 + 2e-3, np.maximum(-no[:, 1], 0) ** 4, np.maximum(no[:, 1], 0) ** 4
behind[(at[:, 1] < .5) | (at[:, 1] < .70) & (np.hypot(at[:, 0], at[:, 2] + CV) < .215)] = 0; ahead[(np.abs(at[:, 0]) > .13) & (is_horn < .5)] = 0; total = side + ahead + behind                            # the horn hides the mane from the front, the collar the neck from behind
for name, q in (('ahead', ahead / total), ('behind', behind / total), ('horn', is_horn)): me.attributes.new(name, 'FLOAT', 'POINT').data.foreach_set('value', q.astype(np.float32))
SIZE = 2048; bake = me.uv_layers.new(name='bake'); me.uv_layers.active = bake
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=.001); bpy.ops.object.mode_set(mode='OBJECT')

mat = bpy.data.materials.new('head_high'); mat.use_nodes = True; me.materials.append(mat); N, L = mat.node_tree.nodes, mat.node_tree.links; bsdf = next(q for q in N if q.type == 'BSDF_PRINCIPLED'); end = next(q for q in N if q.type == 'OUTPUT_MATERIAL')
def seen(im, uv): t = N.new('ShaderNodeTexImage'); t.image = im; w = N.new('ShaderNodeUVMap'); w.uv_map = uv; L.new(w.outputs[0], t.inputs[0]); return t.outputs[0]
def mix(f, a, b): q = N.new('ShaderNodeMix'); q.data_type = 'RGBA'; w = N.new('ShaderNodeAttribute'); w.attribute_name = f; L.new(w.outputs['Fac'], q.inputs[0]); L.new(a, q.inputs[6]); L.new(b, q.inputs[7]); return q.outputs[2]
c = mix('horn', seen(under, 'left'), seen(SHOTS['left'], 'left')); c = mix('ahead', c, seen(SHOTS['front'], 'front')); c = mix('behind', c, seen(SHOTS['back'], 'back'))
em = N.new('ShaderNodeEmission'); L.new(c, em.inputs[0]); grey = N.new('ShaderNodeRGBToBW'); L.new(c, grey.inputs[0]); bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .35; bump.inputs['Distance'].default_value = .004; L.new(grey.outputs[0], bump.inputs['Height']); L.new(bump.outputs[0], bsdf.inputs['Normal'])
print('colour', round(time.time() - T0), 's', flush=True)
s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 4; s.render.bake.margin = 6; made = {}
for k, shader in (('color', em), ('normal', bsdf)):
    im = bpy.data.images.new('head_high_' + k, SIZE, SIZE, alpha=False); im.colorspace_settings.name = 'sRGB' if k == 'color' else 'Non-Color'; t = N.new('ShaderNodeTexImage'); t.image = im; N.active = t; made[k] = im
    L.new(shader.outputs[0], end.inputs[0]); bpy.ops.object.bake(type='EMIT' if k == 'color' else 'NORMAL'); im.pack()
new = bpy.data.materials.new('head_high'); new.use_nodes = True; N, L = new.node_tree.nodes, new.node_tree.links; bsdf = next(q for q in N if q.type == 'BSDF_PRINCIPLED'); bsdf.inputs['Metallic'].default_value, bsdf.inputs['Roughness'].default_value = .45, .5
c, q, nm = N.new('ShaderNodeTexImage'), N.new('ShaderNodeTexImage'), N.new('ShaderNodeNormalMap'); c.image, q.image = made['color'], made['normal']; L.new(c.outputs[0], bsdf.inputs['Base Color']); L.new(q.outputs[0], nm.inputs['Color']); L.new(nm.outputs[0], bsdf.inputs['Normal'])
me.materials.clear(); me.materials.append(new)
for name in ('left', 'front', 'back'): me.uv_layers.remove(me.uv_layers[name])
for name in ('ahead', 'behind', 'horn'): me.attributes.remove(me.attributes[name])
me.transform(Matrix.Translation((0, COLLAR_BACK - REAR * WIDE, LOG_Z + CV * WIDE)) @ Matrix.Scale(WIDE, 4))
bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format='GLB'); print('HIGH head', sum(len(p.vertices) - 2 for p in me.polygons), 'triangles')
