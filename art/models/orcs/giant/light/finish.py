"""Finish the gold of the Giant after the approved concept: worn metal instead of one flat ochre (T727). Between join.py and rig.py of the kit.

    blender -b --factory-startup --python-exit-code 1 -P finish.py -- <dir with giant-joined.blend and grip.json> <out dir>

Only the three pictures change, not the mesh. Gold gets light and dark by its own stains, dirt in the corners, a bright worn rim with a groove, rivets along it, shallow
dents, and a gloss that changes with all that. The rest of him gets shade where parts meet and crisper detail. Lengths in metres at the size of a man (1.85 m).
"""
import os, shutil, sys
import bpy
import numpy as np
from mathutils.kdtree import KDTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../dwarves/dwarf-infantry/light'))
from bake import _fill, _pixels

src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True); N = 2048
RAMP = np.array([(44, 28, 14), (104, 66, 20), (156, 112, 32), (194, 149, 50), (226, 188, 98)]) / 255          # old dirt, brown, gold, lit gold, bare edge
RIM, GROOVE, RIVET, EVERY, BACK = .010, .016, .0085, .085, .032          # width of the rim, end of the groove, a rivet, one from the next, their way from the edge


def maps(o):
    """Where each texel lies on him, how closed in it is, and which piece it is of."""
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    nt = o.data.materials[0].node_tree; mo = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); was = mo.inputs[0].links[0].from_socket; new = [nt.nodes.new('ShaderNode' + k) for k in ('TexImage', 'Emission', 'NewGeometry', 'AmbientOcclusion', 'Attribute', 'VectorMath')]
    t, e, g, a, at, add = new; nt.nodes.active = t; nt.links.new(e.outputs[0], mo.inputs[0]); a.inputs['Distance'].default_value = .22; at.attribute_name = 'part'; add.inputs[1].default_value = (4, 4, 4); nt.links.new(g.outputs['Position'], add.inputs[0])
    b = sc.render.bake; b.margin = 0; b.use_clear = True; b.use_selected_to_active = False; r = {}
    for k, s, n in (('at', add.outputs[0], 1), ('ao', a.outputs['AO'], 20), ('part', at.outputs['Fac'], 1)):
        im = bpy.data.images.new(k, N, N, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.generated_color = (0, 0, 0, 0); t.image = im; nt.links.new(s, e.inputs[0]); sc.cycles.samples = n
        bpy.ops.object.bake(type='EMIT'); r[k] = _pixels(im).copy(); bpy.data.images.remove(im)
    nt.links.new(was, mo.inputs[0])
    for n in new: nt.nodes.remove(n)
    return r['at'][..., 3] > .5, r['at'][..., :3] - 4, r['ao'][..., 0], r['part'][..., 0]


def noise(p, size, seed):
    """Smooth noise in space, -1 to 1, `size` metres from lump to lump: no seam of the texture shows in it."""
    q = p / size + 50; i = np.floor(q).astype(np.int64); f = q - i; f = f * f * (3 - 2 * f); v = np.zeros(len(p), np.float32)
    for c in np.ndindex(2, 2, 2):
        h = (i + c) @ np.array([73856093, 19349663, 83492791]) + seed * 2654435761; h = (h ^ (h >> 13)) * 1274126177 & 0xffffffff; v += np.prod(np.where(c, f, 1 - f), 1) * (h / 0x7fffffff - 1)
    return v


def blur(a, w, n):
    """Mean of the texels round each one that are on him (w), n steps of a small box."""
    a, w = a * w, w.astype(np.float32)
    for _ in range(n):
        for ax in (0, 1): a = (a + np.roll(a, 1, ax) + np.roll(a, -1, ax)) / 3; w = (w + np.roll(w, 1, ax) + np.roll(w, -1, ax)) / 3
    return a / np.maximum(w, 1e-4)


bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'giant-joined.blend')); o = next(x for x in bpy.data.objects if x.type == 'MESH')
im = {k: bpy.data.images['giant_' + k] for k in ('color', 'normal', 'orm')}; hit, at, ao, part = maps(o)
up = lambda a: a.repeat(2, 0).repeat(2, 1); col = _pixels(im['color']).copy(); orm = up(_pixels(im['orm'])).copy(); nor = up(_pixels(im['normal'])).copy()
c = col[..., :3]; r, g, b = np.moveaxis(c, -1, 0); gold = hit & (part < .5) & (orm[..., 2] > .5) & (r > .3) & (r > 1.7 * b) & (r > 1.12 * g); print('gold', round(gold.sum() / hit.sum(), 3)); assert .1 < gold.sum() / hit.sum() < .3, 'not the gold of the armour'
horn = hit & ~gold & (part < .5) & (r > 1.3 * g) & (r > .28) & (at[..., 2] > 1.44)
def share(a, of, size=.011, reach=2):
    """Of the texels round a place in space, how many are `a`: the picture is cut in pieces, he is not."""
    i = np.clip((at[of] + 1.3) / size, 0, 299).astype(int); n = [np.zeros((300,) * 3, np.float32) for _ in 'ab']; np.add.at(n[0], tuple(i.T), a[of]); np.add.at(n[1], tuple(i.T), 1)
    for v in n:
        for ax in range(3): v[:] = sum(np.roll(v, k, ax) for k in range(-reach, reach + 1))
    r_ = np.zeros(hit.shape, np.float32); r_[of] = (n[0] / np.maximum(n[1], 1))[tuple(i.T)]; return r_
body = hit & (part < .5) & ~horn; much = share(gold, body); stray = gold & (much < .35); gold = (gold & ~stray) | (body & (much > .6)); print('stray gold', stray.sum(), 'now', round(gold.sum() / hit.sum(), 3))          # specks of dirt belong to the gold, specks of gold on skin do not
box = [tuple(v) for v in ((at[gold] + 1.3) / .022).astype(int)]; todo = set(box); piece = {}; size_ = []          # pieces of gold that touch nothing else of it
while todo:
    st = [todo.pop()]; n = len(size_); size_.append(0)
    while st:
        v = st.pop(); piece[v] = n; size_[n] += 1
        for d in np.ndindex(3, 3, 3):
            w = tuple(int(a) + e - 1 for a, e in zip(v, d))
            if w in todo: todo.remove(w); st.append(w)
crumb = np.zeros_like(gold); crumb[gold] = [size_[piece[v]] < .04 * max(size_) for v in box]; crumb |= gold & (at[..., 0] > -.34) & (at[..., 0] < -.245) & (at[..., 1] < -.02) & (at[..., 2] > 1.36) & (at[..., 2] < 1.438)          # and a patch on the skin of his right armpit
stray |= crumb; gold &= ~crumb; stray &= (at[..., 2] > 1.1) & (at[..., 2] < 1.46); print('pieces of gold', sorted(size_, reverse=True)[:8], 'crumbs', crumb.sum())
p = at[gold]; lum = c @ np.array([.3, .59, .11], np.float32)

# how far each bit of gold is from its edge, and from a spike that sticks in it
def far(goal, where, most):
    pts = at[goal][::3]; t = KDTree(len(pts))
    for i, q in enumerate(pts): t.insert(q, i)
    t.balance(); return np.array([min(t.find(q)[2], most) for q in where], np.float32)
other = body & ~gold & (share(gold, body, reach=1) < .5)
half = np.zeros_like(gold); half[::2, ::2] = True; few = gold & half; edge, spike = np.zeros((N, N), np.float32), np.zeros((N, N), np.float32)
for a, goal in ((edge, other), (spike, horn)): a[few] = far(goal, at[few], .2); a[:] = blur(a, few, 5)
edge, spike = edge[gold], spike[gold]

# rivets in a row along the edge
row = np.flatnonzero((np.abs(edge - BACK) < .002) & (spike > .03)); rng = np.random.default_rng(7); rng.shuffle(row); nails = []
for i in row:
    if all(np.linalg.norm(p[i] - q) > EVERY for q in nails): nails.append(p[i])
t = KDTree(len(nails)); [t.insert(q, i) for i, q in enumerate(nails)]; t.balance(); nail = np.array([t.find(q)[2] for q in p], np.float32); print('rivets', len(nails))

step = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
stain = (lum / np.maximum(blur(lum, gold, 40), .05) - 1)[gold]; wide, mid, fine = noise(p, .22, 1), noise(p, .07, 2), noise(p, .018, 3); shade = ao[gold]
rim = 1 - step(edge, RIM * .7, RIM); groove = step(edge, RIM * .8, RIM) * (1 - step(edge, GROOVE * .8, GROOVE)); foot = 1 - step(spike, .004, .022); head = 1 - step(nail, RIVET * .75, RIVET); ring = step(nail, RIVET * .8, RIVET) * (1 - step(nail, RIVET * 1.1, RIVET * 1.7))
worn = step(wide * .6 + mid * .5 + fine * .25, .25, .75)                      # patches where old dirt has eaten in
t = .54 + 1.2 * stain + .09 * wide + .07 * mid + .04 * fine - .22 * worn - .42 * (1 - step(shade, .25, .85)) + .22 * rim * (1 - .5 * worn) - .22 * groove - .26 * foot + .22 * head - .20 * ring; t = np.clip(t, 0, 1)
x = t * (len(RAMP) - 1); i = np.minimum(x.astype(int), len(RAMP) - 2); new = RAMP[i] + (RAMP[i + 1] - RAMP[i]) * (x - i)[:, None]; c[gold] = new

lift = (.0014 * rim - .0010 * groove + .0032 * np.sqrt(np.clip(1 - (nail / RIVET) ** 2, 0, 1)) + .0016 * mid + .0006 * fine - .0006 * worn).astype(np.float32); high = np.zeros((N, N), np.float32); high[gold] = lift
me = o.data; uv = np.array([l.uv for l in me.uv_layers.active.data]); me.calc_loop_triangles(); q = uv[np.array([t.loops for t in me.loop_triangles])]; d1, d2 = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]; per = N * np.sqrt(np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]).sum() / 2 / sum(t.area for t in me.loop_triangles)); print('texels a metre', round(per))
solid = gold & np.roll(gold, 1, 0) & np.roll(gold, -1, 0) & np.roll(gold, 1, 1) & np.roll(gold, -1, 1); n = nor[..., :3] * 2 - 1; n[..., :2] /= np.maximum(n[..., 2:], .2); n[gold, :2] *= 1.25
for ax, k in ((1, 0), (0, 1)): n[..., k] -= np.where(solid, (np.roll(high, -1, ax) - np.roll(high, 1, ax)) / 2 * per, 0)
n[..., 2] = 1; n /= np.linalg.norm(n, axis=-1, keepdims=True); nor[..., :3] = n * .5 + .5
orm[gold, 1] = np.clip(.68 - .36 * t + .05 * fine, .30, .72); orm[gold, 2] = np.clip(.55 + .6 * t, .5, 1)

rest = hit & ~gold; crisp = lum - blur(lum, hit, 6); gain = np.where(rest, (.78 + .22 * step(ao, .15, .8)) * (1 + np.clip(crisp / np.maximum(lum, .08), -.3, .3) * .8), 1)[..., None]; skin = body & ~gold & ~stray & (c[..., 1] > 1.5 * c[..., 2]) & (c[..., 1] > .97 * c[..., 0]) & (lum > .22) & (at[..., 2] > 1.1) & (np.abs(at[..., 0]) > .2)
c[stray] = np.median(c[skin], 0) * (1 + .1 * noise(at[stray], .03, 5))[:, None]; orm[stray, 1] = np.median(orm[skin, 1]); orm[stray, 2] = 0; c *= gain
mane = rest & (part < .5) & (c.max(-1) < .2) & (at[..., 2] > 1.35); orm[mane, 1] = np.maximum(orm[mane, 1], .62)

col[..., :3] = np.clip(c, 0, 1); small = lambda a: (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4
im['color'].pixels.foreach_set(np.where(hit[..., None], col, 0).astype(np.float32).ravel()); _fill(im['color'], hit)
for k, a in (('normal', nor), ('orm', orm)): im[k].pixels.foreach_set(small(a).astype(np.float32).ravel())
for i in im.values(): i.update(); i.pack()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'giant-joined.blend'), compress=True); shutil.copy(os.path.join(src, 'grip.json'), out); print('SAVED')
