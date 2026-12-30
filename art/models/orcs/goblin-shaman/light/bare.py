"""The high detail body of the Goblin without what is only his: the body of the Goblin Shaman (T680). No Tripo.

    blender -b --factory-startup --python-exit-code 1 -P bare.py -- <goblin body-high.glb> <views/body dir> <out.glb>

- the row of small teeth goes (`teeth.py` of the Goblin puts back the four beside the tusks);
- the fur collar before the throat is laid flat; throat, hem of the jerkin and the cord on the breast come from front.png;
- the fur at the nape turns into his grey hair as back.png has it, beside the neck as front.png; what spills over flaps and straps takes their colours;
- the thongs of the crown on the back of the cap come from back.png.
Axes: front +X, his left +Y, up +Z. The views fit the model with 1650 px of their 2000 px of height for 1 (`at`).
"""
import os, sys
import bmesh, bpy
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../dwarves/dwarf-infantry/light'))
from bake import load_high

src, views, out = sys.argv[sys.argv.index('--') + 1:]
UNIT, EYE = 1650, 548                                                            # pixels for 1; the row of his eyes, which are at z .38
o = load_high(src); me = o.data; bpy.ops.mesh.customdata_custom_splitnormals_clear()
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
left, gone = set(bm.verts), []
while left:                                                                      # the teeth are pieces of their own
    todo = [left.pop()]; part = list(todo)
    while todo:
        for e in todo.pop().link_edges:
            for v in e.verts:
                if v in left: left.remove(v); todo.append(v); part.append(v)
    c = sum((v.co for v in part), part[0].co * 0) / len(part)
    if len(part) < 60 and c.x > .07 and abs(c.y) < .028 and .31 < c.z < .345: gone += part
print('teeth out', len(gone), 'points'); bmesh.ops.delete(bm, geom=gone, context='VERTS'); bm.to_mesh(me); bm.free()
n = len(me.vertices); co = np.empty(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); no = np.empty(n * 3); me.vertices.foreach_get('normal', no); no = no.reshape(-1, 3)
E = np.empty(len(me.edges) * 2, int); me.edges.foreach_get('vertices', E); E = E.reshape(-1, 2); F = np.array([p.vertices[:] for p in me.polygons])
img = next(x for x in me.materials[0].node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color'].links[0].from_node.image; S = img.size[0]
px = np.empty(S * S * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(S, S, 4); UV = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', UV); UV = UV.reshape(-1, 3, 2) * S


def view(name):
    """The drawing as it is seen, cut to the figure and 2000 px tall."""
    im = Image.open(os.path.join(views, name + '.png')).convert('RGB'); a = np.asarray(im, float); ink = (a.min(2) < 245); r, c = np.where(ink.sum(1) > 3)[0], np.where(ink.sum(0) > 3)[0]
    im = im.crop((c[0], r[0], c[-1] + 1, r[-1] + 1)); return np.asarray(im.resize((round(im.width * 2000 / im.height), 2000), Image.LANCZOS), np.float32) / 255


def blur(a, k):
    w = np.exp(-.5 * (np.arange(-3 * k, 3 * k + 1) / k) ** 2); w /= w.sum()
    for axis in (0, 1): a = np.apply_along_axis(lambda v: np.convolve(v, w, 'same'), axis, a)
    return a


def ramp(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def places(faces):
    """Texel rows, columns and their places in space, for some faces."""
    R, K, P, N = [], [], [], []
    for f in np.flatnonzero(faces):
        a, b, c = UV[f]; lo, hi = np.floor(UV[f].min(0)).astype(int) - 1, np.ceil(UV[f].max(0)).astype(int) + 2
        x, y = [v.ravel() for v in np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]))]; d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9: continue
        u = ((x + .5 - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y + .5 - a[1])) / d; v = ((b[0] - a[0]) * (y + .5 - a[1]) - (x + .5 - a[0]) * (b[1] - a[1])) / d
        k = (u > -.3) & (v > -.3) & (u + v < 1.3); A, B, D = co[F[f]]; p = A + u[k, None] * (B - A) + v[k, None] * (D - A); q = np.cross(B - A, D - A); q /= max(np.linalg.norm(q), 1e-12); R.append(y[k] % S); K.append(x[k] % S); P.append(p); N.append(np.repeat(q[None], k.sum(), 0))
    return np.concatenate(R), np.concatenate(K), np.concatenate(P), np.concatenate(N)


def sample(pic, col, row):
    h, w = pic.shape[:2]; c, r = np.clip(col, 0, w - 1.01), np.clip(row, 0, h - 1.01); i, j = r.astype(int), c.astype(int); u, v = (r - i)[:, None], (c - j)[:, None]
    return pic[i, j] * (1 - u) * (1 - v) + pic[i, j + 1] * (1 - u) * v + pic[i + 1, j] * u * (1 - v) + pic[i + 1, j + 1] * u * v


row = lambda z: EYE + (.38 - z) * UNIT
seen = px[(UV.mean(1)[:, 1].astype(int)) % S, (UV.mean(1)[:, 0].astype(int)) % S, :3]; m = co[F].mean(1)
dark = (seen.max(1) < .42) & (seen[:, 1] > .60 * seen[:, 0]) & (seen[:, 1] < .92 * seen[:, 0])
# the front of the collar: a V from under the straps of the cap to the breast
low = lambda y: .185 + .45 * np.maximum(abs(y) - .02, 0)                          # its lower edge
collar = lambda p: (p[:, 0] > .012) & (abs(p[:, 1]) < .110) & (p[:, 2] > low(p[:, 1])) & (p[:, 2] < .285) & (p[:, 2] < .246 + .35 * abs(p[:, 1]))
hit = np.zeros(n, bool); hit[F[dark & collar(m)]] = True
for _ in range(5): k = hit.copy(); k[E[hit[E[:, 0]], 1]] = True; k[E[hit[E[:, 1]], 0]] = True; hit = k
hit &= collar(co) & (co[:, 0] > .012); first = co.copy(); e = E[hit[E].any(1)]; count = np.maximum(np.bincount(e.ravel(), minlength=n), 1)[:, None]
for _ in range(700): s = np.zeros((n, 3)); np.add.at(s, e[:, 0], co[e[:, 1]]); np.add.at(s, e[:, 1], co[e[:, 0]]); co[hit] = (s / count)[hit]
for side in (1, -1):                                                              # tusks: a fifth shorter than those of the Goblin
    k = (co[:, 0] > .08) & (co[:, 1] * side > .030) & (co[:, 1] * side < .060) & (co[:, 2] > .334) & (co[:, 2] < .372); f = np.zeros(n, bool); r = seen; iv = (r[:, 0] > .62) & (r[:, 1] > .50) & (r[:, 0] > r[:, 1] * 1.03); f[F[iv]] = True; k &= f; z0 = .334; co[k, 2] = z0 + (co[k, 2] - z0) * .72; print('tusk', int(k.sum()))
print('collar', int(hit.sum()), 'points, moved', np.percentile(np.linalg.norm(co - first, axis=1)[hit], [50, 95, 100]).round(4)); m = co[F].mean(1)
me.vertices.foreach_set('co', co.ravel()); me.update(); me.vertices.foreach_get('normal', no.ravel()); 

# the rest of the fur is grey hair
furry = (m[:, 2] > .15) & (m[:, 2] < .37) & (abs(m[:, 1]) < .15)
R, K, P, N = places(furry); c = px[R, K, :3]; y, z, x = P[:, 1], P[:, 2], P[:, 0]; top = c.max(1); red = c[:, 1] / np.maximum(c[:, 0], .01); blue = c[:, 2] / np.maximum(c[:, 0], .01)
rim = .300 + .555 * (.025 - x) - .003                                             # the lower edge of the cap, from the tip of its strap to the nape
drawn = view('back'); a = blur((drawn.min(2) > .80).astype(np.float32), 2) > .08; drawn[a] = (.24, .23, .22); lock = sample(drawn, 806 - y * UNIT, row(z)); edge_ = .078 + .006 * np.sin(z * 900)
nape = (x < .03) * (1 - ramp(abs(y), edge_ - .008, edge_)) * ramp(z, .262, .272) * (1 - ramp(z, rim - .004, rim + .002)) * ramp(np.maximum(-N[:, 0], N[:, 2]), .05, .3)
dull = (top - c.min(1)) / np.maximum(top, .01); wool = (z < rim + .004) & (z < .335) & (z > np.where(x < .03, .255, .238)) & (((red > .60) & (red < .98) & (blue > .44) & (blue < 1.02) & (top < .62) & ~((red > .9) & (blue < .62))) | ((dull < .24) & (top > .26)) | ((dull < .40) & (top > .46))) & ((abs(y) > .072) | (x < .03)); clean = ((blue > 1.12) & (c[:, 2] > .28) & (dull > .42)) | ((red < .57) & (top > .30))
from mathutils.kdtree import KDTree
near = np.zeros_like(c); far = np.full(len(c), 9.); lum = c @ np.array([.3, .59, .11], np.float32); throat = (x > -.035) & (abs(y) < np.where(x > 0, .088, .074)); skin = (red > .98) & (red < 1.25) & (blue < .62) & (top > .30)
for here, good in ((~throat, clean), (throat, skin | ((red < .57) & (top > .30)))):                    # beside the throat there is no blue
    ok = np.flatnonzero(good & (z < rim))[::7]; tree = KDTree(len(ok))
    for i, q in enumerate(ok): tree.insert(P[q], i)
    tree.balance()
    for q in np.flatnonzero(wool & (nape < .99) & here): k = tree.find_n(P[q], 10); near[q] = c[ok[[i for _, i, _ in k]]].mean(0); far[q] = k[0][2]
fill = (far < .045); px[R[fill], K[fill], :3] = near[fill] * np.clip(.8 + 1.0 * lum[fill], .7, 1.15)[:, None]; c = px[R, K, :3]
shade = np.array([.20, .185, .17], np.float32) * np.clip(.8 + lum, .8, 1.2)[:, None]; c = np.where(((z < rim) & (z > rim - .040) & (x < .034) & ((abs(y) > .060) | (x < -.02)) & (z > .285) & (abs(y) < .086) & ~((blue > 1.25) & (abs(y) > .076)))[:, None], shade, c)      # in the shadow of the fringe of adorn.py
px[R, K, :3] = c + (lock - c) * nape[:, None]; print('hair', int((nape > .5).sum()), 'cleaned', int(fill.sum()), 'texels')
front = view('front'); X0 = 700                                                   # column of his middle
# the crystal is a solid of its own: leather like that beside it where it hangs
y0, y1, x0, x1 = 856, 945, 668, 732; patch = front[y0:y1, x0 + 74:x1 + 74] * .82; w = np.zeros(front.shape[:2], np.float32); w[y0 + 8:y1 - 4, x0 + 6:x1 - 6] = 1; w = blur(w[y0 - 20:y1 + 20, x0 - 20:x1 + 20], 4)[20:-20, 20:-20, None]; front[y0:y1, x0:x1] = front[y0:y1, x0:x1] * (1 - w) + patch * w
zone = (m[:, 0] > -.05) & (abs(m[:, 1]) < .125) & (m[:, 2] > .10) & (m[:, 2] < .43)
R, K, P, N = places(zone); y, z = P[:, 1], P[:, 2]
jaw = P[:, 0] > .085 - 1.2 * (z - .285); gullet = (P[:, 0] > -.045) & (abs(y) < .088) & (z > .212 + np.where(P[:, 0] > 0, 1.7, .9) * np.maximum(abs(y) - .035, 0)) & (z < .300) & ~jaw
c = sample(front, X0 + np.where(gullet & (z > .235), np.clip(y, -.050, .050), y) * UNIT, row(z))
wide = front @ np.array([.3, .59, .11], np.float32); wide = blur(np.where(front.min(2) > .97, .42, wide)[600:1300, 350:1050], 28); lit = sample(wide[..., None], X0 + y * UNIT - 350, row(z) - 600)[:, 0]      # the light of the drawing goes, its stains and seams stay
hide = (1 - ramp(z, .215, .235))[:, None]; c = c * (1 - hide) + c * (.335 / np.maximum(lit, .1))[:, None] ** .9 * np.array([1.03, .97, .78], np.float32) * hide; neck = (ramp(z, .215, .235) * (1 - ramp(z, .272, .285)))[:, None]; c = c + neck * (1 - c) * c * .45
lum = c @ np.array([.3, .59, .11], np.float32); under = ramp(z, .225, .245) * (1 - ramp(z, .285, .292)); c = c * (1 + under * (np.maximum(lum, .30 - .5 * np.maximum(.30 - lum, 0) * .5) / np.maximum(lum, .02) - 1))[:, None]      # the shadow under his jaw is the light of the drawing
deep = (under * (1 - ramp(lum, .08, .24)))[:, None]; c = c * (1 - deep) + np.array([.33, .33, .14], np.float32) * (.8 + 1.2 * lum[:, None]) * deep      # its darkest places would turn bright green
was = px[R, K, :3]; sky = ramp(was[:, 2] / np.maximum(was[:, 0], .01), 1.0, 1.2)
breast = ramp(z, .125, .165) * (1 - ramp(z, .285, .292)) * (1 - ramp(abs(y), .078, .090)) * ramp(N[:, 0], .05, .35) * (1 - sky)
at_tusk = (abs(y) > .027) & (abs(y) < .056) & (z > .312) & (z < .365); ivory = at_tusk & (was[:, 0] > .60) & (was[:, 1] > .48) & (was[:, 0] > was[:, 1] * 1.03)
face = ramp(z, .285, .292) * (1 - ramp(z, .392, .400)) * (1 - ramp(abs(y), .052, .066)) * ramp(N[:, 0], .10, .45) * ~ivory * ~(at_tusk & (c[:, 0] > .55) & (c[:, 1] > .42))        # the tusks of the drawing stand a little elsewhere
c = c * np.minimum(1, .50 / np.maximum(c @ np.array([.3, .59, .11], np.float32), .01))[:, None] ** (.75 * (z > .235))[:, None]      # no painted shine
leather = (was[:, 1] / np.maximum(was[:, 0], .01) < .60) & (abs(y) > .058) & (z > .262)      # the straps of the cap
w = np.maximum(np.maximum(breast, face) * (P[:, 0] > 0), gullet * ~leather * (1 - ramp(z, .285, .300))); print('painted from the front', int((w > .5).sum()), 'texels')
px[R, K, :3] = px[R, K, :3] * (1 - w[:, None]) + c * w[:, None]
iris = (abs(y) > .015) & (abs(y) < .055) & (z > .366) & (z < .396) & (P[:, 0] > .05); q = px[R, K, :3]; iris &= (q[:, 0] > .22) & (q[:, 1] < .62 * q[:, 0]); px[R[iris], K[iris], :3] = q[iris] * np.array([1.5, 1.75, .7], np.float32); print('eyes', int(iris.sum()))      # they glow as those of the Goblin
# thongs on the back of the cap
back = view('back'); X1 = 806; zone = (m[:, 0] < .02) & (abs(m[:, 1]) < .08) & (m[:, 2] > .335) & (m[:, 2] < .5); R, K, P, N = places(zone); y, z = P[:, 1], P[:, 2]
c = sample(back, X1 - y * UNIT, row(z)); w = ramp(z, .345, .36) * (1 - ramp(z, .448, .458)) * (1 - ramp(abs(y), .052, .064)) * ramp(-N[:, 0], .25, .5) * ramp(-P[:, 0], .0, .02)
px[R, K, :3] = px[R, K, :3] * (1 - w[:, None]) + c * w[:, None]; print('painted from the back', int((w > .5).sum()), 'texels')
R, K, P, N = places((m[:, 0] > .082) & (abs(m[:, 1]) > .026) & (abs(m[:, 1]) < .057) & (m[:, 2] > .322) & (m[:, 2] < .37)); c = px[R, K, :3]; w = ((c[:, 0] > .60) & (c[:, 1] > .48) & (c[:, 0] > c[:, 1] * 1.03))[:, None]      # old ivory, not yellow
lum = (c @ np.array([.3, .59, .11], np.float32))[:, None]; px[R, K, :3] = np.where(w, lum * np.array([1.08, 1.0, .80], np.float32) * .95, c)
img.pixels.foreach_set(np.clip(px, 0, 1).ravel()); img.update(); img.pack(); bpy.ops.object.shade_smooth(); bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True); print('WROTE', out, len(me.polygons))
