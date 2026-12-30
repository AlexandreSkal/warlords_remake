"""Mend the slips of Tripo in the high detail body of the Goblin (T669).

    blender -b --factory-startup --python-exit-code 1 -P mend.py -- <in.glb> <out.glb>

- the pegs under the chin and on both front edges of the cap are drawn flat and take the colour around them;
- the left tusk loses its two knobs: it goes back onto the mirror image of the right one; both are ivory without grey patches;
- irises amber-red, jerkin less orange, buckle dull iron, as on the approved views.
The small teeth come after the bake, from `teeth.py`.
Axes: front +X, his left +Y, up +Z. All places are those of this one model.
"""
import os, sys
import bmesh, bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../dwarves/dwarf-infantry/light'))
from bake import load_high

src, out = sys.argv[sys.argv.index('--') + 1:]
o = load_high(src); me = o.data; bpy.ops.mesh.customdata_custom_splitnormals_clear()
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(me); bm.free()
n = len(me.vertices); co = np.empty(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
E = np.empty(len(me.edges) * 2, int); me.edges.foreach_get('vertices', E); E = E.reshape(-1, 2)
F = np.array([p.vertices[:] for p in me.polygons]); assert F.shape[1] == 3
img = next(x for x in me.materials[0].node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color'].links[0].from_node.image; S = img.size[0]
px = np.empty(S * S * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(S, S, 4)
UV = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', UV); UV = UV.reshape(-1, 3, 2) * S


def grow(mask, times):
    for _ in range(times): m = mask.copy(); m[E[mask[E[:, 0]], 1]] = True; m[E[mask[E[:, 1]], 0]] = True; mask = m
    return mask


def flat(mask, times=1500):
    """Pull the skin over what is marked, held by its rim."""
    e = E[mask[E].any(1)]; count = np.maximum(np.bincount(e.ravel(), minlength=n), 1)[:, None]
    for _ in range(times):
        s = np.zeros((n, 3)); np.add.at(s, e[:, 0], co[e[:, 1]]); np.add.at(s, e[:, 1], co[e[:, 0]]); co[mask] = (s / count)[mask]


def texels(faces, wide=1.5):
    """Mask of the texels of some faces, with a margin."""
    im = Image.new('1', (S, S)); pen = ImageDraw.Draw(im)
    for f in np.flatnonzero(faces): q = [tuple(p) for p in UV[f]]; pen.polygon(q, fill=1, outline=1); pen.line(q + q[:1], fill=1, width=int(wide * 2))
    return np.array(im)


def places(faces):
    """Texel rows, columns and their places in space, for a few faces."""
    R, K, P = [], [], []
    for f in np.flatnonzero(faces):
        a, b, c = UV[f]; lo, hi = np.floor(UV[f].min(0)).astype(int) - 1, np.ceil(UV[f].max(0)).astype(int) + 2
        x, y = [v.ravel() for v in np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]))]; d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9: continue
        u = ((x + .5 - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y + .5 - a[1])) / d; v = ((b[0] - a[0]) * (y + .5 - a[1]) - (x + .5 - a[0]) * (b[1] - a[1])) / d
        k = (u > -.3) & (v > -.3) & (u + v < 1.3); A, B, D = co[F[f]]; R.append(y[k] % S); K.append(x[k] % S); P.append(A + u[k, None] * (B - A) + v[k, None] * (D - A))
    return np.concatenate(R), np.concatenate(K), np.concatenate(P)


first = co.copy(); mean = lambda: px[(UV.mean(1)[:, 1].astype(int)) % S, (UV.mean(1)[:, 0].astype(int)) % S, :3]
# pegs
for name, k in dict(chin=(np.hypot(co[:, 0] - .0715, co[:, 1]) < .0085) & (co[:, 2] < .282) & (co[:, 2] > .262),
                    capL=(np.hypot(co[:, 1] - .0586, co[:, 2] - .3453) < .0058) & (co[:, 0] > .0475) & (co[:, 0] < .07),
                    capR=(np.hypot(co[:, 1] + .0595, co[:, 2] - .3466) < .0058) & (co[:, 0] > .0475) & (co[:, 0] < .07)).items():
    own = grow(k, 1 if name == 'chin' else 2); flat(own); print('PEG', name, int(own.sum()), 'moved up to', round(float(np.linalg.norm(co - first, axis=1)[own].max()), 4) if own.any() else 'NOTHING')
    if own.any():  # the rim of the cap was grey under the pegs
        inside = own[F].any(1); ring = grow(own, 4)[F].all(1) & ~grow(own, 1)[F].any(1); c = np.median(mean()[ring], 0); print('  colour', c.round(2)); k = texels(inside, 2); px[k, :3] = c if name == 'chin' else np.where(np.ptp(px[k, :3], axis=1, keepdims=True) < .10, c, px[k, :3])
# tusks: the right one is the pattern
right = (co[:, 0] > .08) & (co[:, 1] < -.03) & (co[:, 1] > -.058) & (co[:, 2] > .318) & (co[:, 2] < .37)
c3 = mean(); ivory = (c3[:, 0] > .62) & (c3[:, 1] > .50) & (c3[:, 2] > .28) & (c3[:, 0] > c3[:, 1] * 1.03)
left = (co[:, 0] > .08) & (co[:, 1] > .03) & (co[:, 1] < .062) & (co[:, 2] > .318) & (co[:, 2] < .37)
hot = np.zeros(n, bool); hot[F[ivory & left[F].all(1)]] = True; hot = grow(hot, 1) & left
k = hot & (co[:, 2] > .3235); mid = co[right & (co[:, 2] > .326) & (co[:, 2] < .345)].mean(0) * (1, -1, 1)  # shrunk into the copy of the right one
for i in np.flatnonzero(k): z = min(co[i, 2], .345); co[i] = (mid[0] + (co[i, 0] - mid[0]) * .35, mid[1] + (co[i, 1] - mid[1]) * .35, z)
print('TUSK shrunk', int(k.sum()))
c3 = mean(); IV = np.median(c3[ivory & (left | right)[F].all(1)], 0); print('ivory', IV.round(2))
tusk = np.zeros(n, bool); tusk[F[ivory & (left | right)[F].all(1)]] = True; T = grow(tusk, 2)[F].all(1) & (co[F].mean(1)[:, 2] > .3215)
r, k, p = places(T); c = px[r, k, :3]; grey = np.clip((.30 - (c.max(1) - c.min(1)) / np.maximum(c.max(1), .01)) / .12, 0, 1) * np.clip((p[:, 2] - .3215) / .002, 0, 1)
px[r, k, :3] = c + (IV * (.62 + .38 * np.clip((p[:, 2] - .322) / .010, 0, 1))[:, None] - c) * grey[:, None]; print('grey texels', int((grey > .5).sum()))
orm = next(x for x in me.materials[0].node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Roughness'].links[0].from_node; orm = orm.inputs[0].links[0].from_node.image if orm.type != 'TEX_IMAGE' else orm.image  # patches of metal there look grey
w = orm.size[0]; q = np.empty(w * w * 4, np.float32); orm.pixels.foreach_get(q); q = q.reshape(w, w, 4); k = np.array(Image.fromarray(texels(T)).resize((w, w))); print('metal on the tusks', int((q[k][:, 2] > .3).sum())); q[k, 1], q[k, 2] = .55, 0; orm.pixels.foreach_set(q.ravel()); orm.update(); orm.pack()
# irises: middle, amber-red, dark pupil
for y, z in ((-.0253, .3804), (.0300, .3796)):
    m = co[F].mean(1); f = (np.hypot(m[:, 1] - y, m[:, 2] - z) < .008) & (m[:, 0] > .07); r, k, p = places(f); d = np.hypot(p[:, 1] - y, p[:, 2] - z)
    w = np.clip((.0040 - d) / .0007, 0, 1) * (p[:, 0] > .07); t = np.clip((d - .0011) / .0006, 0, 1)[:, None]; fire = np.array([.55, .29, .09]) * (1 - .25 * np.clip((d - .0028) / .001, 0, 1))[:, None]
    c = px[r, k, :3]; px[r, k, :3] = c + ((np.array([.06, .03, .02]) * (1 - t) + fire * t) - c) * w[:, None] * .95; print('EYE', int((w > .5).sum()), 'texels')
# jerkin and buckle
m = co[F].mean(1); body = texels((abs(m[:, 1]) < .2) & (m[:, 2] < .27) & (m[:, 2] > -.17)); q = px[..., :3]
w = np.clip((q[..., 0] / np.maximum(q[..., 1], .01) - 1.18) / .12, 0, 1) * np.clip((q[..., 0] - .35) / .15, 0, 1) * np.clip((.62 - q[..., 2] / np.maximum(q[..., 0], .01)) / .1, 0, 1) * body
q *= 1 + (np.array([.84, .90, .76], np.float32) - 1) * w[..., None]
iron = texels((abs(m[:, 1]) < .043) & (m[:, 2] < .092) & (m[:, 2] > .018) & (m[:, 0] > .02)); top = q.max(-1); w = np.clip((q[..., 2] / np.maximum(top, .01) - .60) / .08, 0, 1) * np.clip((top - .30) / .10, 0, 1) * iron  # the whole frame and its prong; belt and jerkin have far less blue
q += ((q @ np.array([.3, .59, .11], np.float32))[..., None] * np.array([.62, .62, .61], np.float32) - q) * w[..., None]; print('jerkin and iron', int(body.sum()), int((w > .5).sum()))
me.vertices.foreach_set('co', co.ravel()); me.update()
# the twin of the right tusk, without what would lie under the lip: the bake would find it there
side = (grow(tusk & right, 1) & (co[:, 2] > .3165) & (co[:, 1] < -.03))[F].all(1); face = BVHTree.FromPolygons([Vector(v) for v in co], [tuple(map(int, t)) for t in F]); mirror = co * (1, -1, 1); under = np.zeros(n, bool)
for i in np.unique(F[side]): h, nr, _, d = face.find_nearest(Vector(mirror[i])); under[i] = (Vector(mirror[i]) - h).dot(nr) < -.0012
side &= ~under[F].all(1); twin, twin_uv = F[side], UV[side] / S
bm = bmesh.new(); bm.from_mesh(me); uv = bm.loops.layers.uv.active; new = {i: bm.verts.new(mirror[i]) for i in np.unique(twin)}
for t, u in zip(twin, twin_uv):
    f = bm.faces.new([new[i] for i in t[::-1]]); f.smooth = True
    for l, q in zip(f.loops, u[::-1]): l[uv].uv = q
rim = [e for e in {e for v in new.values() for e in v.link_edges} if e.is_boundary]; f = bmesh.ops.holes_fill(bm, edges=rim, sides=0)['faces']; print('TWIN', len(twin), 'rim', len(rim), 'closed by', len(f))
for l in (l for x in f for l in x.loops): l[uv].uv = twin_uv[0, 0]
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bm.to_mesh(me); bm.free()
img.pixels.foreach_set(np.clip(px, 0, 1).ravel()); img.update(); img.pack(); bpy.ops.object.shade_smooth(); bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True); print('WROTE', out, len(me.polygons))
